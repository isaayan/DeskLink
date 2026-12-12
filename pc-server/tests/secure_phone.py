"""A test phone that talks to /ws the way securelink.js does."""

import json
from contextlib import contextmanager, suppress
from asyncio import CancelledError
from concurrent.futures import CancelledError as FutureCancelled
from urllib.parse import parse_qs, urlsplit

import securelink


class SecurePhone:
    def __init__(self, ws, pin):
        self.ws = ws
        self.pending = None
        self.channel = None
        spake = securelink.Spake(pin, phone=True)
        ws.send_text(json.dumps({"type": "spake", "t": spake.message.hex()}))
        first = ws.receive()
        if first.get("type") == "websocket.close":
            self.pending = first
            return
        answer = json.loads(first["text"])
        keys = spake.finish(bytes.fromhex(answer["s"]))
        ws.send_text(json.dumps({"type": "confirm", "confirm": keys.phone_proof.hex()}))
        if answer["confirm"] == keys.pc_proof.hex():
            self.channel = securelink.Channel.for_phone(keys)

    def receive(self):
        if self.pending is not None:
            message, self.pending = self.pending, None
            return message
        message = self.ws.receive()
        if message.get("bytes") is not None and self.channel is not None:
            kind, payload = self.channel.open(message["bytes"])
            if kind == securelink.TEXT:
                return {"type": "websocket.send", "text": payload.decode("utf-8")}
            return {"type": "websocket.send", "bytes": payload}
        return message

    def send_text(self, text):
        self.ws.send_bytes(self.channel.seal(securelink.TEXT, text.encode("utf-8")))

    def send_json(self, data):
        self.send_text(json.dumps(data))

    def send_bytes(self, data):
        self.ws.send_bytes(self.channel.seal(securelink.BYTES, data))


@contextmanager
def secure_connect(client, url, headers=None):
    """Open /ws; a ?pin= in the url is proven with the handshake, never sent."""
    parts = urlsplit(url)
    query = parse_qs(parts.query)
    pin = query.pop("pin", [""])[0]
    rest = "&".join(f"{key}={values[0]}" for key, values in query.items())
    path = parts.path + (f"?{rest}" if rest else "")
    # Leaving the test client cancels the endpoint, which it reports as an error.
    with suppress(CancelledError, FutureCancelled):
        with client.websocket_connect(path, headers=headers or {}) as ws:
            yield SecurePhone(ws, pin)
