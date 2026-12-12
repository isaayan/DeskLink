"""DeskLink relay you can run on your own server.

It does the same job as the Cloudflare relay in src/index.js: computers and
phones meet here, swap a few connection messages, then talk directly.
Nothing that passes through can be read or changed undetected, because
both ends sign their messages with a secret the relay never sees.

Run:  pip install fastapi "uvicorn[standard]"
      uvicorn selfhost:app --host 0.0.0.0 --port 8787
Put it behind HTTPS (for example Caddy), then enter its address in DeskLink.

Optional environment variables:
  DESKLINK_TURN_URLS, DESKLINK_TURN_USERNAME, DESKLINK_TURN_CREDENTIAL
      A TURN server for networks where a direct connection is impossible.
  DESKLINK_CLAIMS_FILE
      Where to remember which computer owns which id (default: claims.json).
  DESKLINK_TRUST_PROXY=1
      Read the visitor's address from X-Forwarded-For. Set it only when a
      proxy you control (such as Caddy) sits in front; otherwise anyone
      could fake their address.
"""

import asyncio
import hashlib
import json
import os
import re
import secrets
import time
from pathlib import Path
from typing import Dict, List

from fastapi import FastAPI, Request, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware

MAX_MESSAGE = 64 * 1024
MAX_PHONES = 16
MAX_PHONES_PER_IP = 4
MESSAGES_PER_MINUTE = 120
MAX_CLAIMS = 10000           # Computer ids this relay remembers at most
NEW_CLAIMS_PER_HOUR = 10     # New computer ids one address may claim
PHONE_STALE_SECONDS = 180    # A phone leaves once connected; older ones make room
ID_PATTERN = re.compile(r"[1-9]\d{8}")
STUN = ["stun:stun.cloudflare.com:3478", "stun:stun.l.google.com:19302"]

app = FastAPI(title="DeskLink relay")
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["GET"])
CLAIMS_FILE = Path(os.environ.get("DESKLINK_CLAIMS_FILE", "claims.json"))


class Room:
    def __init__(self) -> None:
        self.pc: WebSocket = None
        self.phones: Dict[str, WebSocket] = {}
        self.joined: Dict[str, float] = {}


rooms: Dict[str, Room] = {}
claims: Dict[str, str] = {}
new_claims: Dict[str, List[float]] = {}


def load_claims() -> None:
    try:
        data = json.loads(CLAIMS_FILE.read_text(encoding="utf-8"))
        if isinstance(data, dict):
            claims.update({str(k): str(v) for k, v in data.items()})
    except (OSError, ValueError):
        pass


def save_claims() -> None:
    temporary = CLAIMS_FILE.with_name(CLAIMS_FILE.name + ".tmp")
    try:
        temporary.write_text(json.dumps(claims), encoding="utf-8")
        os.replace(temporary, CLAIMS_FILE)  # Never leave a half-written file.
    except OSError:
        pass


load_claims()


def client_ip(ws: WebSocket) -> str:
    if os.environ.get("DESKLINK_TRUST_PROXY") == "1":
        forwarded = ws.headers.get("x-forwarded-for", "")
        if forwarded:
            return forwarded.split(",")[0].strip()[:64]
    return ws.client.host if ws.client else ""


def phone_offer(message: dict):
    """Phones may only send an offer, so they cannot pose as the relay."""
    def text(value, limit):
        return isinstance(value, str) and len(value) <= limit

    if message.get("type") != "offer" or not (
        text(message.get("sdp"), 60000) and text(message.get("nonce"), 64) and text(message.get("sig"), 128)
    ):
        return None
    device = message.get("device")
    if device is not None and not text(device, 64):
        return None
    name = message.get("name") if text(message.get("name"), 80) else ""
    # "files" asks for a files-only connection; the phone signs it, so it cannot be changed here.
    mode = "files" if message.get("mode") == "files" else "screen"
    return {
        "type": "offer", "sdp": message["sdp"], "nonce": message["nonce"],
        "sig": message["sig"], "device": device, "name": name, "mode": mode,
    }


def ice_servers() -> List[dict]:
    servers = [{"urls": STUN}]
    turn = os.environ.get("DESKLINK_TURN_URLS")
    if turn:
        servers.append({
            "urls": [u.strip() for u in turn.split(",") if u.strip()],
            "username": os.environ.get("DESKLINK_TURN_USERNAME", ""),
            "credential": os.environ.get("DESKLINK_TURN_CREDENTIAL", ""),
        })
    return servers


@app.get("/ice")
async def ice():
    return {"iceServers": ice_servers()}


@app.get("/ip")
async def my_ip(request: Request):
    return {"ip": client_ip(request)}


@app.get("/")
async def index():
    return {"ok": True, "service": "DeskLink relay"}


class RateLimit:
    def __init__(self) -> None:
        self.times: List[float] = []

    def allow(self) -> bool:
        now = time.monotonic()
        self.times = [t for t in self.times if now - t < 60]
        self.times.append(now)
        return len(self.times) <= MESSAGES_PER_MINUTE


async def send(ws: WebSocket, message: dict) -> None:
    try:
        await ws.send_text(json.dumps(message))
    except Exception:
        pass


async def receive(ws: WebSocket):
    raw = await ws.receive_text()
    if len(raw) > MAX_MESSAGE:
        return None
    try:
        message = json.loads(raw)
    except ValueError:
        return None
    return message if isinstance(message, dict) else None


@app.websocket("/ws/pc/{pc_id}")
async def pc_socket(ws: WebSocket, pc_id: str):
    await ws.accept()
    if not ID_PATTERN.fullmatch(pc_id):
        await ws.close(code=1008)
        return
    try:
        first = await asyncio.wait_for(receive(ws), timeout=10)
    except (asyncio.TimeoutError, WebSocketDisconnect):
        return
    claim = str((first or {}).get("claim", ""))
    if not first or first.get("type") != "register" or len(claim) < 20:
        await ws.close(code=1008)
        return
    digest = hashlib.sha256(claim.encode()).hexdigest()
    owner = claims.get(pc_id)
    if owner and not secrets.compare_digest(owner, digest):
        await send(ws, {"type": "error", "code": "taken"})
        await ws.close(code=4003)
        return
    if not owner:
        # Each new id is written to disk, so fake ones must not pile up.
        ip = client_ip(ws)
        now = time.monotonic()
        recent = [t for t in new_claims.get(ip, []) if now - t < 3600]
        if len(claims) >= MAX_CLAIMS or len(recent) >= NEW_CLAIMS_PER_HOUR:
            await ws.close(code=4029)
            return
        new_claims[ip] = recent + [now]
        if len(new_claims) > 5000:
            new_claims.clear()
        claims[pc_id] = digest
        save_claims()

    room = rooms.setdefault(pc_id, Room())
    if room.pc is not None:
        await send(room.pc, {"type": "error", "code": "replaced"})
        try:
            await room.pc.close(code=4000)
        except Exception:
            pass
    room.pc = ws
    await send(ws, {"type": "registered", "ip": client_ip(ws)})
    for phone in list(room.phones.values()):
        await send(phone, {"type": "pc_status", "online": True})
    limit = RateLimit()
    try:
        while True:
            message = await receive(ws)
            if not message or not limit.allow():
                continue
            target = room.phones.get(str(message.pop("to", "")))
            if target is not None:
                await send(target, message)
    except WebSocketDisconnect:
        pass
    finally:
        if room.pc is ws:
            room.pc = None
            for phone in list(room.phones.values()):
                await send(phone, {"type": "pc_status", "online": False})
        if room.pc is None and not room.phones:
            rooms.pop(pc_id, None)


@app.websocket("/ws/phone/{pc_id}")
async def phone_socket(ws: WebSocket, pc_id: str):
    await ws.accept()
    if not ID_PATTERN.fullmatch(pc_id):
        await ws.close(code=1008)
        return
    room = rooms.setdefault(pc_id, Room())
    ip = client_ip(ws)
    if len(room.phones) >= MAX_PHONES:
        # Sockets someone opened and left idle must not keep real phones out.
        now = time.monotonic()
        oldest = min(room.joined, key=room.joined.get, default=None)
        if oldest is not None and now - room.joined[oldest] > PHONE_STALE_SECONDS:
            stale = room.phones.pop(oldest, None)
            room.joined.pop(oldest, None)
            if stale is not None:
                try:
                    await stale.close(code=1008)
                except Exception:
                    pass
    from_here = sum(1 for other in room.phones.values() if client_ip(other) == ip)
    if len(room.phones) >= MAX_PHONES or from_here >= MAX_PHONES_PER_IP:
        await ws.close(code=4029)
        return
    sid = secrets.token_urlsafe(9)
    room.phones[sid] = ws
    room.joined[sid] = time.monotonic()
    await send(ws, {"type": "pc_status", "online": room.pc is not None})
    limit = RateLimit()
    try:
        while True:
            message = await receive(ws)
            if not message or not limit.allow():
                continue
            offer = phone_offer(message)
            if offer is None:
                continue
            offer["from"] = sid
            if room.pc is None:
                await send(ws, {"type": "pc_status", "online": False})
            else:
                await send(room.pc, offer)
    except WebSocketDisconnect:
        pass
    finally:
        room.phones.pop(sid, None)
        room.joined.pop(sid, None)
        if room.pc is not None:
            await send(room.pc, {"type": "peer_left", "from": sid})
        elif not room.phones:
            rooms.pop(pc_id, None)
