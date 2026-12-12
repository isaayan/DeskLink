"""End-to-end encryption for phones on the same network.

The PIN never crosses the network. Phone and computer run SPAKE2 on the P-256 curve
with the PIN: both end up with the same fresh key only if both know the PIN. Someone
who records the traffic learns neither the PIN nor the key, and cannot test PINs
offline; someone who guesses gets one try per connection, which the PIN guard counts.

Every message after that is encrypted with ChaCha20 and sealed with HMAC-SHA256.
Messages are numbered, so one that is replayed, dropped or reordered is refused.

mobile-web/securelink.js is the phone's half and must stay in step with this file.
"""

from __future__ import annotations

import hashlib
import hmac
import secrets
from functools import lru_cache
from typing import Optional, Tuple

from cryptography.hazmat.primitives.ciphers import Cipher, algorithms

# NIST P-256
P = 0xFFFFFFFF00000001000000000000000000000000FFFFFFFFFFFFFFFFFFFFFFFF
N = 0xFFFFFFFF00000000FFFFFFFFFFFFFFFFBCE6FAADA7179E84F3B9CAC2FC632551
B = 0x5AC635D8AA3A93E7B3EBBD55769886BC651D06B0CC53B0F63BCE3C3E27D2604B
G = (
    0x6B17D1F2E12C4247F8BCE6E563A440F277037D812DEB33A0F4A13945D898C296,
    0x4FE342E2FE1A7F9B8EE7EB4A7C0F9E162BCE33576B315ECECBB6406837BF51F5,
)

Point = Tuple[int, int]
_INFINITY = (1, 1, 0)

PROTOCOL = b"DeskLink SPAKE2 v1"
TAG_SIZE = 16
TEXT, BYTES = 0, 1


def on_curve(point: Point) -> bool:
    x, y = point
    return 0 <= x < P and 0 <= y < P and (y * y - (x * x * x - 3 * x + B)) % P == 0


def _double(pt):
    x, y, z = pt
    if z == 0 or y == 0:
        return _INFINITY
    yy = y * y % P
    s = 4 * x * yy % P
    zz = z * z % P
    m = 3 * (x - zz) * (x + zz) % P
    x3 = (m * m - 2 * s) % P
    y3 = (m * (s - x3) - 8 * yy * yy) % P
    return x3, y3, 2 * y * z % P


def _add(p1, p2):
    if p1[2] == 0:
        return p2
    if p2[2] == 0:
        return p1
    x1, y1, z1 = p1
    x2, y2, z2 = p2
    z1z1, z2z2 = z1 * z1 % P, z2 * z2 % P
    u1, u2 = x1 * z2z2 % P, x2 * z1z1 % P
    s1, s2 = y1 * z2 * z2z2 % P, y2 * z1 * z1z1 % P
    h, r = (u2 - u1) % P, (s2 - s1) % P
    if h == 0:
        return _double(p1) if r == 0 else _INFINITY
    hh = h * h % P
    hhh = h * hh % P
    v = u1 * hh % P
    x3 = (r * r - hhh - 2 * v) % P
    y3 = (r * (v - x3) - s1 * hhh) % P
    return x3, y3, z1 * z2 * h % P


def _affine(pt) -> Optional[Point]:
    x, y, z = pt
    if z == 0:
        return None
    zi = pow(z, P - 2, P)
    zi2 = zi * zi % P
    return x * zi2 % P, y * zi2 * zi % P


def multiply(k: int, point: Point) -> Optional[Point]:
    result, base = _INFINITY, (point[0], point[1], 1)
    for bit in bin(k % N)[2:]:
        result = _double(result)
        if bit == "1":
            result = _add(result, base)
    return _affine(result)


def add(a: Point, b: Point) -> Optional[Point]:
    return _affine(_add((a[0], a[1], 1), (b[0], b[1], 1)))


def negate(point: Point) -> Point:
    return point[0], (-point[1]) % P


def _point_from_label(label: bytes) -> Point:
    """A point nobody knows the discrete log of: hash, then try until x is on the curve."""
    for i in range(256):
        x = int.from_bytes(hashlib.sha256(label + bytes([i])).digest(), "big") % P
        rhs = (x * x * x - 3 * x + B) % P
        y = pow(rhs, (P + 1) // 4, P)
        if y * y % P == rhs:
            return x, (y if y % 2 == 0 else P - y)
    raise RuntimeError("no point found")  # pragma: no cover - 2**-256 chance


M = _point_from_label(b"DeskLink SPAKE2 M")
N_POINT = _point_from_label(b"DeskLink SPAKE2 N")


def encode(point: Point) -> bytes:
    return b"\x04" + point[0].to_bytes(32, "big") + point[1].to_bytes(32, "big")


def decode(data: bytes) -> Point:
    if len(data) != 65 or data[0] != 4:
        raise ValueError("bad point")
    point = int.from_bytes(data[1:33], "big"), int.from_bytes(data[33:], "big")
    if not on_curve(point):
        raise ValueError("bad point")
    return point


def pin_scalar(pin: str) -> int:
    digest = hashlib.sha256(b"DeskLink PIN v1\x00" + pin.encode("utf-8")).digest()
    return int.from_bytes(digest, "big") % N


def hkdf(key_material: bytes, info: bytes, length: int) -> bytes:
    prk = hmac.new(b"\x00" * 32, key_material, hashlib.sha256).digest()
    out, block, counter = b"", b"", 1
    while len(out) < length:
        block = hmac.new(prk, block + info + bytes([counter]), hashlib.sha256).digest()
        out += block
        counter += 1
    return out[:length]


def _framed(*parts: bytes) -> bytes:
    return b"".join(len(part).to_bytes(4, "big") + part for part in parts)


@lru_cache(maxsize=8)
def _mask(w: int, phone_side: bool) -> Point:
    """w*M or w*N. The same for every connection with this PIN, so worked out once."""
    point = multiply(w, M if phone_side else N_POINT)
    assert point is not None
    return point


class Keys:
    def __init__(self, material: bytes):
        parts = [material[i:i + 32] for i in range(0, 192, 32)]
        self.to_pc_key, self.to_pc_mac, self.to_phone_key, self.to_phone_mac = parts[:4]
        self.phone_proof = hmac.new(parts[4], b"phone", hashlib.sha256).digest()
        self.pc_proof = hmac.new(parts[5], b"computer", hashlib.sha256).digest()


class Spake:
    """One side of the handshake. The phone is the client, the computer the server."""

    def __init__(self, pin: str, phone: bool):
        self.phone = phone
        self.w = pin_scalar(pin)
        self.secret = secrets.randbelow(N - 1) + 1
        mine = multiply(self.secret, G)
        assert mine is not None
        sum_point = add(mine, _mask(self.w, phone))
        assert sum_point is not None
        self.message = encode(sum_point)

    def finish(self, theirs: bytes) -> Keys:
        their_point = decode(theirs)
        unmasked = add(their_point, negate(_mask(self.w, not self.phone)))
        shared = multiply(self.secret, unmasked) if unmasked else None
        if shared is None:
            raise ValueError("bad point")
        phone_msg, pc_msg = (self.message, theirs) if self.phone else (theirs, self.message)
        transcript = _framed(PROTOCOL, phone_msg, pc_msg, encode(shared), self.w.to_bytes(32, "big"))
        return Keys(hkdf(hashlib.sha256(transcript).digest(), b"DeskLink keys v1", 192))


def _xor_stream(key: bytes, nonce: bytes, data: bytes) -> bytes:
    # cryptography wants a 4-byte block counter before the 12-byte nonce (RFC 8439).
    cipher = Cipher(algorithms.ChaCha20(key, b"\x00" * 4 + nonce), mode=None)
    return cipher.encryptor().update(data)


class Channel:
    """Seals what one side sends and opens what it receives."""

    def __init__(self, send_key: bytes, send_mac: bytes, recv_key: bytes, recv_mac: bytes):
        self._send = (send_key, send_mac)
        self._recv = (recv_key, recv_mac)
        self._sent = 0
        self._received = 0

    @classmethod
    def for_pc(cls, keys: Keys) -> "Channel":
        return cls(keys.to_phone_key, keys.to_phone_mac, keys.to_pc_key, keys.to_pc_mac)

    @classmethod
    def for_phone(cls, keys: Keys) -> "Channel":
        return cls(keys.to_pc_key, keys.to_pc_mac, keys.to_phone_key, keys.to_phone_mac)

    def seal(self, kind: int, payload: bytes) -> bytes:
        nonce = b"\x00" * 4 + self._sent.to_bytes(8, "big")
        self._sent += 1
        sealed = _xor_stream(self._send[0], nonce, bytes([kind]) + payload)
        tag = hmac.new(self._send[1], nonce + sealed, hashlib.sha256).digest()[:TAG_SIZE]
        return sealed + tag

    def open(self, packet: bytes) -> Tuple[int, bytes]:
        if len(packet) < 1 + TAG_SIZE:
            raise ValueError("short packet")
        nonce = b"\x00" * 4 + self._received.to_bytes(8, "big")
        sealed, tag = packet[:-TAG_SIZE], packet[-TAG_SIZE:]
        expected = hmac.new(self._recv[1], nonce + sealed, hashlib.sha256).digest()[:TAG_SIZE]
        if not hmac.compare_digest(tag, expected):
            raise ValueError("bad packet")
        self._received += 1
        plain = _xor_stream(self._recv[0], nonce, sealed)
        if plain[0] not in (TEXT, BYTES):
            raise ValueError("bad packet")
        return plain[0], plain[1:]
