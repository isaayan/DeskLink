"""Remote access: signing, settings, and a full connection through a relay."""

import asyncio
import json
import os
import secrets
import socket
import sys
import tempfile
import threading
import time
import unittest
from unittest import mock
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "pc-server"))

import remote  # noqa: E402

try:
    import aiortc  # noqa: F401
    import uvicorn
    import websockets

    HAVE_WEBRTC = True
except ImportError:
    HAVE_WEBRTC = False

OFFER = "v=0\r\na=fingerprint:sha-256 AA:BB\r\na=fingerprint:sha-256 AA:BB\r\n"


class SigningTests(unittest.TestCase):
    def test_fingerprints_are_collected_once_in_lowercase(self):
        self.assertEqual(remote.sdp_fingerprints(OFFER), "sha-256 aa:bb")

    def test_signature_covers_every_part(self):
        sig = remote.sign("key", "offer", "123", "nonce", "fp")
        self.assertTrue(remote.signature_matches("key", sig, "offer", "123", "nonce", "fp"))
        self.assertFalse(remote.signature_matches("other", sig, "offer", "123", "nonce", "fp"))
        self.assertFalse(remote.signature_matches("key", sig, "offer", "123", "nonce", "fp2"))
        self.assertFalse(remote.signature_matches("key", None, "offer"))

    def test_keys_are_long_and_readable(self):
        key = remote.new_key()
        self.assertEqual(len(key), 26)
        self.assertEqual(remote.clean_key(remote.format_key(key).lower()), key)
        self.assertRegex(remote.new_pc_id(), r"^[1-9]\d{8}$")

    def test_link_keeps_the_secret_out_of_server_logs(self):
        link = remote.pairing_link("123456789", "KEY", remote.DEFAULT_RELAY)
        self.assertEqual(link, remote.APP_URL + "#r=123456789.KEY")
        custom = remote.pairing_link("123456789", "KEY", "https://relay.example.com")
        self.assertTrue(custom.endswith("#r=123456789.KEY.relay.example.com"))

    def test_relay_address_must_be_encrypted_unless_local(self):
        self.assertEqual(remote.clean_relay("relay.example.com/"), "https://relay.example.com")
        self.assertEqual(remote.clean_relay("http://localhost:8787"), "http://localhost:8787")
        self.assertEqual(remote.clean_relay("http://relay.example.com"), "")
        self.assertEqual(remote.clean_relay("ftp://x"), "")

    def test_settings_survive_a_round_trip_and_drop_junk(self):
        settings = remote.RemoteSettings(enabled=True)
        settings.devices["abcdefgh12"] = {"name": "Pixel", "secret": "s" * 40, "added": 1, "last_seen": 2}
        raw = settings.to_config()
        raw["devices"]["bad id!"] = {"secret": "x" * 40}
        raw["devices"]["shortsecret"] = {"secret": "x"}
        loaded = remote.RemoteSettings.from_config(json.loads(json.dumps(raw)))
        self.assertEqual(loaded.to_config()["devices"], settings.devices)
        self.assertEqual((loaded.pc_id, loaded.key, loaded.enabled), (settings.pc_id, settings.key, True))
        self.assertFalse(remote.RemoteSettings.from_config({"pc_id": "012345678"}).pc_id.startswith("0"))


class FakeChannel:
    def __init__(self):
        self.sent = []
        self.handlers = {}
        self.readyState = "open"
        self.bufferedAmount = 0

    def on(self, name, handler):
        self.handlers[name] = handler

    def send(self, data):
        self.sent.append(data)


class ChannelTransportTests(unittest.TestCase):
    def test_large_binary_messages_are_split_and_joined_again(self):
        async def scenario():
            sender_channel = FakeChannel()
            sender = remote.ChannelTransport(sender_channel)
            data = secrets.token_bytes(remote.CHUNK * 2 + 5)
            await sender.send_bytes(data)
            await sender.send_bytes(b"small")
            self.assertEqual([part[0] for part in sender_channel.sent], [1, 1, 2, 0])

            receiver_channel = FakeChannel()
            receiver = remote.ChannelTransport(receiver_channel)
            for part in sender_channel.sent:
                receiver_channel.handlers["message"](part)
            self.assertEqual(await receiver.receive(), ("bytes", data))
            self.assertEqual(await receiver.receive(), ("bytes", b"small"))
            receiver_channel.handlers["close"]()
            with self.assertRaises(remote.RemoteClosed):
                await receiver.receive()

        asyncio.run(scenario())


class SafetyTests(unittest.TestCase):
    def test_ipv4_lookup_needs_a_secure_relay(self):
        self.assertEqual(remote.fetch_public_ipv4("http://127.0.0.1:9"), "")
        self.assertEqual(remote.fetch_public_ipv4("not a url"), "")

    def test_ipv4_lookup_keeps_only_public_addresses(self):
        class Fake:
            status = 200
            def __init__(self, body): self.body = body
            def read(self, _limit): return self.body
        for body, expected in ((b'{"ip":"8.8.8.8"}', "8.8.8.8"), (b'{"ip":"2001:db8::1"}', ""),
                               (b'{"ip":"10.0.0.1"}', ""), (b"not json", "")):
            with mock.patch("http.client.HTTPSConnection.request"), \
                    mock.patch("http.client.HTTPSConnection.getresponse", return_value=Fake(body)):
                self.assertEqual(remote.fetch_public_ipv4("https://relay.example"), expected)

    def test_only_real_public_addresses_are_kept(self):
        self.assertEqual(remote.public_address("8.8.8.8"), "8.8.8.8")
        for junk in ("127.0.0.1", "192.168.1.5", "evil.example.com", "", None, "1.2.3.4 x"):
            self.assertEqual(remote.public_address(junk), "")

    def test_an_oversized_message_is_dropped_whole(self):
        async def scenario():
            channel = FakeChannel()
            receiver = remote.ChannelTransport(channel)
            part = b"\x01" + b"x" * (36 * 1024 * 1024)
            channel.handlers["message"](part)
            channel.handlers["message"](part)  # Now over the limit.
            channel.handlers["message"](b"\x02tail")
            channel.handlers["message"](b"\x00next")
            self.assertEqual(await receiver.receive(), ("bytes", b"next"))

        asyncio.run(scenario())

    def test_a_replayed_offer_is_ignored(self):
        agent = remote.RemoteAgent(remote.RemoteSettings(), self._never)
        self.assertTrue(agent._fresh_nonce("n" * 16))
        self.assertFalse(agent._fresh_nonce("n" * 16))

    @staticmethod
    async def _never(transport, info):
        return None


def free_port() -> int:
    with socket.socket() as probe:
        probe.bind(("127.0.0.1", 0))
        return probe.getsockname()[1]


@unittest.skipUnless(HAVE_WEBRTC, "aiortc is not installed")
class EndToEndTests(unittest.TestCase):
    """A phone pairs, reconnects, and is refused after being removed."""

    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        os.environ["DESKLINK_CLAIMS_FILE"] = str(Path(cls.tmp.name) / "claims.json")
        sys.path.insert(0, str(ROOT / "relay"))
        import selfhost

        cls.port = free_port()
        config = uvicorn.Config(selfhost.app, host="127.0.0.1", port=cls.port, log_level="warning")
        cls.relay = uvicorn.Server(config)
        threading.Thread(target=cls.relay.run, daemon=True).start()
        deadline = time.time() + 10
        while not cls.relay.started and time.time() < deadline:
            time.sleep(0.05)

    @classmethod
    def tearDownClass(cls):
        cls.relay.should_exit = True
        time.sleep(0.3)
        cls.tmp.cleanup()

    def setUp(self):
        self.settings = remote.RemoteSettings(enabled=True, relay=f"http://127.0.0.1:{self.port}")
        self.saved = 0
        self.sessions = []

    async def echo_session(self, transport, info):
        self.sessions.append(info)
        try:
            while True:
                kind, data = await transport.receive()
                if kind == "text":
                    await transport.send_text("echo:" + data)
                else:
                    await transport.send_bytes(data[::-1])
        except remote.RemoteClosed:
            return None

    def count_save(self):
        self.saved += 1

    async def phone(self, key, device=None, payload=b""):
        from aiortc import RTCConfiguration, RTCPeerConnection, RTCSessionDescription

        url = f"ws://127.0.0.1:{self.port}/ws/phone/{self.settings.pc_id}"
        async with websockets.connect(url) as relay:
            for _ in range(100):
                status = json.loads(await relay.recv())
                if status.get("online"):
                    break
                await asyncio.sleep(0.05)
                await relay.close()
                return {"error": "offline"}
            peer = RTCPeerConnection(RTCConfiguration(iceServers=[]))
            channel = peer.createDataChannel("desklink")
            opened = asyncio.get_running_loop().create_future()
            inbox: asyncio.Queue = asyncio.Queue()
            channel.on("open", lambda: opened.done() or opened.set_result(True))
            channel.on("message", inbox.put_nowait)
            await peer.setLocalDescription(await peer.createOffer())
            nonce = secrets.token_urlsafe(16)
            offer_sdp = peer.localDescription.sdp
            offer_print = remote.sdp_fingerprints(offer_sdp)
            sig = remote.sign(key, "offer", self.settings.pc_id, nonce, offer_print)
            await relay.send(json.dumps({
                "type": "offer", "sdp": offer_sdp, "nonce": nonce, "sig": sig,
                "device": device, "name": "Test phone",
            }))
            answer = json.loads(await asyncio.wait_for(relay.recv(), 20))
            if answer["type"] != "answer":
                await remote.close_peer(peer)
                return answer
            self.assertTrue(remote.signature_matches(
                key, answer["sig"], "answer", self.settings.pc_id, nonce, offer_print,
                remote.sdp_fingerprints(answer["sdp"]),
            ))
            await peer.setRemoteDescription(RTCSessionDescription(answer["sdp"], "answer"))
            await asyncio.wait_for(opened, 20)
            result = {"type": "connected"}
            if device is None:
                result["paired"] = json.loads(await asyncio.wait_for(inbox.get(), 10))
            channel.send("hello")
            result["echo"] = await asyncio.wait_for(inbox.get(), 10)
            if payload:
                channel.send(b"\x00" + payload[:10])
                result["binary"] = await asyncio.wait_for(inbox.get(), 10)
            await remote.close_peer(peer)
            return result

    def test_pair_then_reconnect_then_revoke(self):
        async def scenario():
            agent = remote.RemoteAgent(self.settings, self.echo_session, save=self.count_save)
            agent.start(asyncio.get_running_loop())
            for _ in range(100):
                if agent.status == "online":
                    break
                await asyncio.sleep(0.05)
            self.assertEqual(agent.status, "online")
            self.assertEqual(agent.public_ip, "")  # A local relay sees no public address.

            # A phone cannot pretend to be the relay.
            url = f"ws://127.0.0.1:{self.port}/ws/phone/{self.settings.pc_id}"
            async with websockets.connect(url) as fake:
                await fake.recv()
                await fake.send(json.dumps({"type": "error", "code": "taken"}))
                await fake.send(json.dumps({"type": "registered", "ip": "8.8.8.8"}))
                await asyncio.sleep(0.3)
            self.assertEqual((agent.status, agent.public_ip), ("online", ""))

            link_key = self.settings.key
            wrong = await self.phone(remote.new_key())
            self.assertEqual((wrong["type"], wrong["reason"]), ("denied", "key"))

            first = await self.phone(self.settings.key, payload=b"0123456789")
            paired = first["paired"]
            self.assertEqual(paired["type"], "paired")
            self.assertEqual(first["echo"], "echo:hello")
            self.assertEqual(first["binary"], b"\x00" + b"9876543210")
            self.assertIn(paired["device"], self.settings.devices)
            self.assertEqual(self.settings.devices[paired["device"]]["name"], "Test phone")
            self.assertGreaterEqual(self.saved, 1)

            # The link pairs one phone only.
            self.assertNotEqual(self.settings.key, link_key)
            reused = await self.phone(link_key)
            self.assertEqual((reused["type"], reused["reason"]), ("denied", "key"))

            again = await self.phone(paired["secret"], device=paired["device"])
            self.assertEqual(again["echo"], "echo:hello")
            self.assertNotIn("paired", again)

            agent.revoke(paired["device"])
            refused = await self.phone(paired["secret"], device=paired["device"])
            self.assertEqual(refused["reason"], "unknown_device")

            self.settings.enabled = False
            agent.restart()
            await asyncio.sleep(0.2)
            self.assertEqual(agent.status, "off")

        asyncio.run(scenario())
        self.assertEqual([s["kind"] for s in self.sessions], ["remote", "remote"])

    def test_another_computer_cannot_take_over_an_id(self):
        async def scenario():
            mine = remote.RemoteAgent(self.settings, self.echo_session)
            mine.start(asyncio.get_running_loop())
            for _ in range(100):
                if mine.status == "online":
                    break
                await asyncio.sleep(0.05)
            impostor_settings = remote.RemoteSettings(
                enabled=True, relay=self.settings.relay, pc_id=self.settings.pc_id
            )
            impostor = remote.RemoteAgent(impostor_settings, self.echo_session)
            impostor.start(asyncio.get_running_loop())
            for _ in range(100):
                if impostor.status == "taken":
                    break
                await asyncio.sleep(0.05)
            self.assertEqual(impostor.status, "taken")
            self.assertEqual(mine.status, "online")
            mine.settings.enabled = False
            mine.restart()
            await asyncio.sleep(0.1)

        asyncio.run(scenario())


if __name__ == "__main__":
    unittest.main()
