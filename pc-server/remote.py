"""Reach this computer from any network, with nothing else to install.

The phone and the computer meet through a small relay server, then talk over
a direct WebRTC data channel, encrypted end to end with DTLS. The relay only
passes a few connection messages between them and never sees the screen,
the keystrokes or the files.

The relay is not trusted either. Each side signs the encryption fingerprint
it sends with a secret only the two devices know: the connection key the
first time, then a per-phone secret. A relay that swaps in its own
fingerprint fails that check, so it cannot listen in or take control.
"""

import asyncio
import base64
import hashlib
import ipaddress
import hmac
import json
import logging
import re
import secrets
import time
import unicodedata
from dataclasses import dataclass, field
from typing import Any, Awaitable, Callable, Dict, List, Optional, Tuple
from urllib.parse import urlsplit
from urllib.request import Request, urlopen

logger = logging.getLogger("desklink.remote")

DEFAULT_RELAY = "https://desklink-relay.isaayan.workers.dev"
APP_URL = "https://isaayan.github.io/DeskLink/app/"
CHUNK = 60000
MAX_BUFFERED = 4 * 1024 * 1024
FALLBACK_ICE = [{"urls": ["stun:stun.cloudflare.com:3478", "stun:stun.l.google.com:19302"]}]
CLOSE_REVOKED = 4003
CLOSE_FILES_ONLY = 4403  # The phone may now reach files only.
CLOSE_REJECTED = 4402  # Nobody at the computer said yes.
CLOSE_BUSY = 4429


class RemoteClosed(Exception):
    """The phone went away."""


# ----- Secrets and links -----
def new_pc_id() -> str:
    return str(100_000_000 + secrets.randbelow(900_000_000))


def new_key() -> str:
    """128 random bits, written with letters and digits that are hard to confuse."""
    return base64.b32encode(secrets.token_bytes(16)).decode().rstrip("=")


def format_key(key: str) -> str:
    return "-".join(key[i:i + 4] for i in range(0, len(key), 4))


def clean_key(raw: object) -> str:
    return re.sub(r"[^A-Z2-7]", "", str(raw or "").upper())


def format_id(pc_id: str) -> str:
    return " ".join(pc_id[i:i + 3] for i in range(0, len(pc_id), 3))


def relay_host(url: str) -> str:
    parts = urlsplit(url if "://" in url else "https://" + url)
    return parts.netloc


def clean_relay(raw: object) -> str:
    """https://host[:port] from what the user typed, or "" if it is not usable."""
    text = str(raw or "").strip().rstrip("/")
    if not text:
        return ""
    parts = urlsplit(text if "://" in text else "https://" + text)
    if parts.scheme not in ("https", "http") or not parts.hostname:
        return ""
    if parts.scheme == "http" and parts.hostname not in ("localhost", "127.0.0.1"):
        return ""  # Only a relay on this computer may skip encryption, for testing.
    return f"{parts.scheme}://{parts.netloc}"


def pairing_link(pc_id: str, key: str, relay: str, app_url: str = APP_URL) -> str:
    fragment = f"r={pc_id}.{key}"
    if relay and relay != DEFAULT_RELAY:
        # id.key.relay: the id and key contain no dots, so the relay may.
        fragment += "." + (relay_host(relay) if relay.startswith("https://") else relay)
    # The secret is after "#", which browsers never send to any server.
    return f"{app_url}#{fragment}"


def sdp_fingerprints(sdp: str) -> str:
    found = sorted(
        {
            line.split(":", 1)[1].strip().lower()
            for line in sdp.splitlines()
            if line.lower().startswith("a=fingerprint:")
        }
    )
    return ",".join(found)


def sign(key: str, *parts: str) -> str:
    return hmac.new(key.encode(), "\n".join(parts).encode(), hashlib.sha256).hexdigest()


def signature_matches(key: str, supplied: object, *parts: str) -> bool:
    return isinstance(supplied, str) and hmac.compare_digest(sign(key, *parts), supplied)


# ----- Settings -----
# What a paired phone may open: everything; the screen to watch (no mouse, keys or
# power) and files; or files only.
ACCESS = ("all", "view", "files")
# Which connections a phone may open without anyone at this computer saying yes.
UNATTENDED = ("off", "files", "all")
MODES = ("screen", "files")


def mode_allowed(mode: str, level: str) -> bool:
    """Is a connection of this mode covered by an access or unattended level?"""
    return level in ("all", "view") or (level == "files" and mode == "files")


def offer_parts(pc_id: str, nonce: str, offer_print: str, mode: str) -> Tuple[str, ...]:
    # Screen offers keep the 3.0 format, so older phones still connect.
    parts = ("offer", pc_id, nonce, offer_print)
    return parts + ("files",) if mode == "files" else parts


@dataclass
class RemoteSettings:
    enabled: bool = False
    relay: str = DEFAULT_RELAY
    pc_id: str = field(default_factory=new_pc_id)
    claim: str = field(default_factory=lambda: secrets.token_urlsafe(24))
    key: str = field(default_factory=new_key)
    # Ask on this computer before a phone pairs or connects, unless that phone is trusted.
    ask_to_connect: bool = True
    ask_local: bool = False  # Also ask before a phone on the same network connects.
    devices: Dict[str, Dict[str, Any]] = field(default_factory=dict)

    @classmethod
    def from_config(cls, raw: object) -> "RemoteSettings":
        settings = cls()
        if not isinstance(raw, dict):
            return settings
        settings.enabled = raw.get("enabled") is True
        settings.ask_to_connect = raw.get("ask_to_connect") is not False
        settings.ask_local = raw.get("ask_local") is True
        relay = clean_relay(raw.get("relay"))
        if relay:
            settings.relay = relay
        if re.fullmatch(r"[1-9]\d{8}", str(raw.get("pc_id", ""))):
            settings.pc_id = str(raw["pc_id"])
        if isinstance(raw.get("claim"), str) and len(raw["claim"]) >= 20:
            settings.claim = raw["claim"]
        if len(clean_key(raw.get("key"))) == 26:
            settings.key = clean_key(raw["key"])
        devices = raw.get("devices")
        if isinstance(devices, dict):
            for device_id, info in list(devices.items())[:50]:
                if (
                    re.fullmatch(r"[A-Za-z0-9_-]{8,40}", str(device_id))
                    and isinstance(info, dict)
                    and isinstance(info.get("secret"), str)
                    and len(info["secret"]) >= 32
                ):
                    settings.devices[str(device_id)] = {
                        "name": str(info.get("name", ""))[:40],
                        "secret": info["secret"],
                        "added": int(info.get("added", 0) or 0),
                        "last_seen": int(info.get("last_seen", 0) or 0),
                        "access": info.get("access") if info.get("access") in ACCESS else "all",
                        "unattended": (
                            info.get("unattended") if info.get("unattended") in UNATTENDED else "off"
                        ),
                    }
        return settings

    def to_config(self) -> Dict[str, Any]:
        return {
            "enabled": self.enabled,
            "relay": self.relay,
            "pc_id": self.pc_id,
            "claim": self.claim,
            "key": self.key,
            "ask_to_connect": self.ask_to_connect,
            "ask_local": self.ask_local,
            "devices": {key: dict(value) for key, value in self.devices.items()},
        }

    def link(self) -> str:
        return pairing_link(self.pc_id, self.key, self.relay)

    def renew_key(self) -> None:
        self.key = new_key()


MAX_DEVICES = 20


def public_address(raw: object) -> str:
    """The relay's view of our internet address, only if it is a real public IPv4."""
    try:
        address = ipaddress.IPv4Address(str(raw or "").strip())
    except ValueError:
        return ""
    return str(address) if address.is_global else ""


def device_name(raw: object) -> str:
    # No control or invisible format characters, which could disguise the name.
    name = "".join(
        ch for ch in str(raw or "") if ch >= " " and unicodedata.category(ch) not in ("Cf", "Cc")
    )[:40].strip()
    return name or "Phone"


# ----- Data channel as a session transport -----
class ChannelTransport:
    """Gives a WebRTC data channel the same shape as the local WebSocket.

    Binary messages are split into parts that every browser accepts. The first
    byte of each part says whether more parts follow.
    """

    kind = "remote"

    MAX_WAITING = 64 * 1024 * 1024  # Bytes received but not handled yet

    def __init__(self, channel):
        self.channel = channel
        self.queue: asyncio.Queue = asyncio.Queue()
        self.parts: List[bytes] = []
        self.parts_size = 0
        self.waiting = 0
        self.too_big = False
        self.closed = False
        channel.on("message", self._on_message)
        channel.on("close", self._on_close)

    def _on_close(self) -> None:
        self.closed = True
        self.queue.put_nowait(None)

    def _put(self, kind: str, data) -> None:
        self.waiting += len(data)
        if self.waiting > self.MAX_WAITING:
            # A phone sending faster than the computer can handle, on purpose or not:
            # end the session instead of letting memory fill up.
            self.parts.clear()
            if not self.closed:
                self.closed = True
                self.queue.put_nowait(None)
                try:
                    self.channel.close()
                except Exception:
                    pass
            return
        self.queue.put_nowait((kind, data))

    def _on_message(self, data) -> None:
        if self.closed:
            return
        if isinstance(data, str):
            self._put("text", data)
            return
        if not data:
            return
        flag, body = data[0], bytes(data[1:])
        if flag == 0:
            self._put("bytes", body)
        elif flag == 1:
            self.parts.append(body)
            self.parts_size += len(body)
            if self.parts_size > 70 * 1024 * 1024:
                self.parts.clear()
                self.parts_size = 0
                self.too_big = True  # Drop the rest of this message too.
        elif flag == 2:
            self.parts.append(body)
            whole = b"".join(self.parts)
            self.parts.clear()
            self.parts_size = 0
            if self.too_big:
                self.too_big = False
                return
            self._put("bytes", whole)

    async def receive(self) -> Tuple[str, Any]:
        item = await self.queue.get()
        if item is None:
            raise RemoteClosed()
        self.waiting -= len(item[1])
        return item

    async def _drain(self) -> None:
        while not self.closed and self.channel.bufferedAmount > MAX_BUFFERED:
            await asyncio.sleep(0.01)
        if self.closed or self.channel.readyState != "open":
            raise RemoteClosed()

    async def send_text(self, text: str) -> None:
        await self._drain()
        self.channel.send(text)

    async def send_bytes(self, data: bytes) -> None:
        await self._drain()
        if len(data) <= CHUNK:
            self.channel.send(b"\x00" + data)
            return
        last = len(data) - CHUNK
        for start in range(0, len(data), CHUNK):
            flag = b"\x02" if start >= last else b"\x01"
            self.channel.send(flag + data[start:start + CHUNK])

    async def close(self, code: Optional[int] = None) -> None:
        if not self.closed and self.channel.readyState == "open":
            try:
                self.channel.send(json.dumps({"type": "bye", "code": code or 1000}))
                await asyncio.sleep(0.2)
            except Exception:
                pass
        self.closed = True
        try:
            self.channel.close()
        except Exception:
            pass


# ----- Talking to the relay -----
def fetch_ice_servers(relay: str) -> List[Dict[str, Any]]:
    try:
        request = Request(f"{relay}/ice", headers={"User-Agent": "DeskLink"})
        with urlopen(request, timeout=6) as response:
            data = json.loads(response.read().decode("utf-8"))
        servers = data.get("iceServers")
        if isinstance(servers, list) and servers:
            return servers
    except (OSError, ValueError, AttributeError):
        logger.info("Relay gave no ICE servers; using public STUN only")
    return FALLBACK_ICE


def fetch_public_ipv4(relay: str) -> str:
    """Ask the relay for our address over IPv4 only.

    A computer that reaches the relay over IPv6 is otherwise told only its IPv6
    address, and a wake-up signal from the internet needs the IPv4 one.
    """
    import http.client
    import socket
    import ssl

    parts = urlsplit(relay)
    if parts.scheme != "https" or not parts.hostname:
        return ""
    host, port = parts.hostname, parts.port or 443

    class IPv4Connection(http.client.HTTPSConnection):
        def connect(self) -> None:
            family, kind, proto, _, address = socket.getaddrinfo(
                host, port, socket.AF_INET, socket.SOCK_STREAM)[0]
            raw = socket.socket(family, kind, proto)
            raw.settimeout(self.timeout)
            try:
                raw.connect(address)
                self.sock = ssl.create_default_context().wrap_socket(raw, server_hostname=host)
            except BaseException:
                raw.close()
                raise

    connection = IPv4Connection(host, port, timeout=6)
    try:
        connection.request("GET", "/ip", headers={"User-Agent": "DeskLink"})
        response = connection.getresponse()
        if response.status != 200:
            return ""
        data = json.loads(response.read(4096).decode("utf-8"))
        return public_address(data.get("ip") if isinstance(data, dict) else "")
    except (OSError, ValueError, http.client.HTTPException):
        return ""
    finally:
        connection.close()


def _rtc_ice_servers(servers: List[Dict[str, Any]]):
    from aiortc import RTCIceServer

    result = []
    for server in servers:
        urls = server.get("urls")
        urls = [urls] if isinstance(urls, str) else list(urls or [])
        # aiortc cannot use TURN over TLS; plain TURN is still encrypted by DTLS.
        urls = [u for u in urls if isinstance(u, str) and u.split(":")[0] in ("stun", "turn")]
        if urls:
            result.append(
                RTCIceServer(urls=urls, username=server.get("username"), credential=server.get("credential"))
            )
    return result


def _main_address() -> str:
    import socket

    try:
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as probe:
            probe.connect(("192.0.2.1", 9))  # No packet is sent; this only picks a route.
            return probe.getsockname()[0]
    except OSError:
        return ""


def use_main_network_only() -> None:
    """Gather connection routes on the network card that reaches the internet.

    Virtual adapters (Hyper-V, WSL, VPN leftovers with 169.254 addresses) make
    every connection wait about five seconds for replies that never come.
    """
    import aioice.ice

    original = getattr(aioice.ice, "_desklink_original", aioice.ice.get_host_addresses)
    aioice.ice._desklink_original = original

    def addresses(use_ipv4: bool, use_ipv6: bool) -> List[str]:
        main = _main_address()
        if use_ipv4 and main and not main.startswith(("127.", "169.254.")):
            return [main]
        return original(use_ipv4=use_ipv4, use_ipv6=use_ipv6)

    aioice.ice.get_host_addresses = addresses


async def close_peer(peer) -> None:
    """Close a WebRTC connection without waiting forever for the other side."""
    try:
        await asyncio.wait_for(peer.close(), timeout=5)
    except (asyncio.TimeoutError, Exception):
        logger.info("WebRTC connection did not close cleanly")


SessionRunner = Callable[[ChannelTransport, Dict[str, Any]], Awaitable[Optional[int]]]
# approve({"name", "mode", "pairing"}) resolves to True when someone at this computer says yes.
Approver = Callable[[Dict[str, Any]], Awaitable[bool]]

# A phone that someone approved may come back this long after it left, without a new
# question, so a dropped mobile connection does not need someone at the computer again.
RECONNECT_GRACE = 2 * 60
APPROVAL_SECONDS = 60


class RemoteAgent:
    """Keeps this computer reachable through the relay while remote access is on."""

    def __init__(
        self,
        settings: RemoteSettings,
        run_session: SessionRunner,
        save: Callable[[], None] = lambda: None,
        approve: Optional[Approver] = None,
        on_change: Callable[[], None] = lambda: None,
    ):
        self.settings = settings
        self.run_session = run_session
        self.save = save
        self.approve = approve
        self.on_change = on_change
        self.status = "off"  # off, connecting, online, error, taken
        self.public_ip = ""
        self.task: Optional[asyncio.Task] = None
        self.loop: Optional[asyncio.AbstractEventLoop] = None
        self.peers: Dict[str, Any] = {}
        self._socket = None
        self._ice: Tuple[float, List[Dict[str, Any]]] = (0.0, [])
        self._offers: List[float] = []
        self._failures: List[float] = []
        self._nonces: Dict[str, float] = {}
        self._registered = False
        self._approving = asyncio.Lock()
        self._approved: Dict[str, Tuple[str, float]] = {}  # device -> (mode, when it left)

    # Called from any thread
    def restart(self) -> None:
        if self.loop:
            self.loop.call_soon_threadsafe(self._restart)

    def start(self, loop: asyncio.AbstractEventLoop) -> None:
        self.loop = loop
        self._restart()

    def _restart(self) -> None:
        if self.task:
            self.task.cancel()
        self.task = None
        if self.settings.enabled:
            self.task = asyncio.get_running_loop().create_task(self._run())
        else:
            self._set_status("off")

    def _set_status(self, status: str) -> None:
        if status != self.status:
            self.status = status
            try:
                self.on_change()
            except Exception:
                pass

    async def _run(self) -> None:
        import websockets

        delay = 2.0
        while self.settings.enabled:
            relay = self.settings.relay
            url = relay.replace("https://", "wss://", 1).replace("http://", "ws://", 1)
            self._set_status("connecting")
            try:
                async with websockets.connect(
                    f"{url}/ws/pc/{self.settings.pc_id}", max_size=256 * 1024,
                    open_timeout=15, ping_interval=25, ping_timeout=20,
                ) as socket:
                    self._socket = socket
                    self._registered = False
                    await socket.send(json.dumps({"type": "register", "claim": self.settings.claim}))
                    async for raw in socket:
                        delay = 2.0
                        await self._on_relay_message(raw)
            except asyncio.CancelledError:
                raise
            except Exception as exc:  # Network trouble: try again later.
                logger.info("Relay connection failed: %s", exc)
            finally:
                self._socket = None
            if self.status == "taken":
                return
            self._set_status("error")
            await asyncio.sleep(delay)
            delay = min(delay * 2, 60.0)

    async def _send_relay(self, message: Dict[str, Any]) -> None:
        if self._socket is not None:
            await self._socket.send(json.dumps(message))

    async def _on_relay_message(self, raw) -> None:
        try:
            msg = json.loads(raw)
        except (ValueError, TypeError):
            return
        if not isinstance(msg, dict):
            return
        kind = msg.get("type")
        if "from" in msg:
            # Phones can reach this socket through the relay. Only their offers count;
            # anything else that claims to come from the relay itself is ignored.
            if kind == "offer" and isinstance(msg.get("from"), str):
                asyncio.get_running_loop().create_task(self._handle_offer(msg["from"], msg))
            return
        if kind == "registered" and not self._registered:
            self._registered = True
            self.public_ip = public_address(msg.get("ip"))
            self._set_status("online")
            if not self.public_ip:
                asyncio.get_running_loop().create_task(self._learn_ipv4(self.settings.relay))
        elif kind == "error" and msg.get("code") == "taken" and not self._registered:
            self._set_status("taken")

    async def _learn_ipv4(self, relay: str) -> None:
        address = await asyncio.get_running_loop().run_in_executor(None, fetch_public_ipv4, relay)
        # Keep it only if we are still connected to that same relay.
        if address and self._registered and self.settings.relay == relay:
            self.public_ip = address
            try:
                self.on_change()
            except Exception:
                pass

    @staticmethod
    def _over_limit(times: List[float], limit: int) -> bool:
        now = time.monotonic()
        times[:] = [t for t in times if now - t < 60]
        times.append(now)
        return len(times) > limit

    def _fresh_nonce(self, nonce: str) -> bool:
        """Refuse an offer that was already used, so a relay cannot replay it."""
        now = time.monotonic()
        if len(self._nonces) > 512:
            self._nonces = {n: t for n, t in self._nonces.items() if now - t < 600}
        if nonce in self._nonces:
            return False
        self._nonces[nonce] = now
        return True

    async def _ice_servers(self) -> List[Dict[str, Any]]:
        fetched_at, servers = self._ice
        if not servers or time.monotonic() - fetched_at > 600:
            loop = asyncio.get_running_loop()
            servers = await loop.run_in_executor(None, fetch_ice_servers, self.settings.relay)
            self._ice = (time.monotonic(), servers)
        return servers

    async def _handle_offer(self, sid: str, msg: Dict[str, Any]) -> None:
        from aiortc import RTCConfiguration, RTCPeerConnection, RTCSessionDescription

        use_main_network_only()
        offer_sdp = str(msg.get("sdp", ""))
        nonce = str(msg.get("nonce", ""))
        device_id = msg.get("device")
        mode = "files" if msg.get("mode") == "files" else "screen"
        pc_id = self.settings.pc_id
        if len(offer_sdp) > 60000 or not re.fullmatch(r"[A-Za-z0-9_-]{16,64}", nonce):
            return
        pairing = device_id is None
        if pairing:
            key = self.settings.key
        else:
            device = self.settings.devices.get(str(device_id))
            if not device:
                await self._send_relay({"to": sid, "type": "denied", "reason": "unknown_device"})
                return
            key = device["secret"]
        offer_print = sdp_fingerprints(offer_sdp)
        parts = offer_parts(pc_id, nonce, offer_print, mode)
        if not offer_print or not signature_matches(key, msg.get("sig"), *parts):
            # Wrong keys are counted apart, so junk cannot lock real phones out.
            if not self._over_limit(self._failures, 30):
                await self._send_relay({"to": sid, "type": "denied", "reason": "key"})
            return
        if not self._fresh_nonce(nonce):
            return
        if self._over_limit(self._offers, 30):
            await self._send_relay({"to": sid, "type": "denied", "reason": "busy"})
            return
        if pairing and len(self.settings.devices) >= MAX_DEVICES:
            await self._send_relay({"to": sid, "type": "denied", "reason": "full"})
            return
        name = device_name(msg.get("name"))
        if not pairing and not mode_allowed(mode, self.settings.devices[str(device_id)].get("access", "all")):
            await self._send_relay({"to": sid, "type": "denied", "reason": "files_only"})
            return
        if self._must_ask(None if pairing else str(device_id), mode):
            if self._approving.locked():  # One question on screen at a time.
                await self._send_relay({"to": sid, "type": "denied", "reason": "busy"})
                return
            # Tell the phone to keep waiting while someone here decides.
            await self._send_relay({"to": sid, "type": "waiting", "seconds": APPROVAL_SECONDS})
            async with self._approving:
                try:
                    allowed = await asyncio.wait_for(
                        self.approve({
                            "name": name, "mode": mode, "pairing": pairing,
                            "access": "all" if pairing else self.settings.devices[str(device_id)].get("access", "all"),
                        }),
                        timeout=APPROVAL_SECONDS,
                    )
                except asyncio.TimeoutError:
                    allowed = False
            if not allowed:
                await self._send_relay({"to": sid, "type": "denied", "reason": "rejected"})
                return

        config = RTCConfiguration(iceServers=_rtc_ice_servers(await self._ice_servers()))
        peer = RTCPeerConnection(configuration=config)
        self.peers[sid] = peer
        opened: asyncio.Future = asyncio.get_running_loop().create_future()

        @peer.on("datachannel")
        def on_channel(channel):
            if not opened.done():
                opened.set_result(channel)

        try:
            await peer.setRemoteDescription(RTCSessionDescription(sdp=offer_sdp, type="offer"))
            await peer.setLocalDescription(await peer.createAnswer())
            answer_sdp = peer.localDescription.sdp
            signature = sign(key, "answer", pc_id, nonce, offer_print, sdp_fingerprints(answer_sdp))
            await self._send_relay({"to": sid, "type": "answer", "sdp": answer_sdp, "sig": signature})
            channel = await asyncio.wait_for(opened, timeout=40)
            transport = ChannelTransport(channel)
            if pairing:
                if key != self.settings.key:  # Another phone used this link first.
                    raise RemoteClosed()
                # A link pairs one phone only; the next phone needs the new link.
                self.settings.renew_key()
                self._changed()
                device_id = secrets.token_urlsafe(12)
                secret = secrets.token_urlsafe(32)
                # A phone approved for files only stays files-only until someone here widens it.
                self.settings.devices[device_id] = {
                    "name": name, "secret": secret, "added": int(time.time()), "last_seen": 0,
                    "access": "files" if mode == "files" else "all", "unattended": "off",
                }
                await transport.send_text(json.dumps({
                    "type": "paired", "device": device_id, "secret": secret, "pc_id": pc_id,
                }))
            self.settings.devices[str(device_id)]["last_seen"] = int(time.time())
            self.save()
            code = None
            try:
                code = await self.run_session(
                    transport, {"kind": "remote", "name": name, "device": str(device_id), "mode": mode}
                )
            finally:
                # A phone the owner cut off must not walk back in during the grace period.
                if code != CLOSE_REVOKED and str(device_id) in self.settings.devices:
                    self._approved[str(device_id)] = (mode, time.monotonic())
            await transport.close(code)
        except (asyncio.TimeoutError, RemoteClosed):
            pass
        except Exception:
            logger.exception("Remote session failed")
        finally:
            self.peers.pop(sid, None)
            await close_peer(peer)

    def _must_ask(self, device_id: Optional[str], mode: str) -> bool:
        """Does someone at this computer have to say yes to this connection?"""
        if self.approve is None or not self.settings.ask_to_connect:
            return False
        if device_id is None:
            return True  # Pairing a new phone.
        device = self.settings.devices.get(device_id, {})
        if mode_allowed(mode, device.get("unattended", "off")):
            return False  # Trusted while someone was at both ends.
        recent = self._approved.get(device_id)
        if recent and time.monotonic() - recent[1] < RECONNECT_GRACE and mode_allowed(
            mode, "all" if recent[0] == "screen" else "files"
        ):
            return False
        return True

    def forget_approval(self, device_id: str) -> None:
        """The next connection from this phone asks again."""
        self._approved.pop(device_id, None)

    def _changed(self) -> None:
        try:
            self.on_change()
        except Exception:
            pass

    def revoke(self, device_id: str) -> None:
        self.settings.devices.pop(device_id, None)
        self._approved.pop(device_id, None)
        self.save()
