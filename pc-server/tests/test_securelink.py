import json
import os
import secrets
import shutil
import subprocess
import sys
import unittest
from pathlib import Path

from cryptography.hazmat.primitives.asymmetric import ec

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import securelink  # noqa: E402


def pair(phone_pin="123456", pc_pin="123456"):
    phone = securelink.Spake(phone_pin, phone=True)
    pc = securelink.Spake(pc_pin, phone=False)
    return phone.finish(pc.message), pc.finish(phone.message)


class CurveTests(unittest.TestCase):
    def test_multiplication_matches_the_crypto_library(self):
        for _ in range(5):
            k = secrets.randbelow(securelink.N - 1) + 1
            numbers = ec.derive_private_key(k, ec.SECP256R1()).public_key().public_numbers()
            self.assertEqual(securelink.multiply(k, securelink.G), (numbers.x, numbers.y))

    def test_points_that_are_not_on_the_curve_are_refused(self):
        good = securelink.encode(securelink.G)
        for bad in (good[:-1], b"\x02" + good[1:], good[:-1] + bytes([good[-1] ^ 1]), b"\x04" + b"\xff" * 64):
            with self.assertRaises(ValueError):
                securelink.decode(bad)


class HandshakeTests(unittest.TestCase):
    def test_the_same_pin_gives_the_same_keys(self):
        phone, pc = pair()
        self.assertEqual(phone.pc_proof, pc.pc_proof)
        self.assertEqual(phone.phone_proof, pc.phone_proof)
        self.assertEqual(phone.to_pc_key, pc.to_pc_key)

    def test_a_wrong_pin_gives_nothing_in_common(self):
        phone, pc = pair(phone_pin="123457")
        self.assertNotEqual(phone.pc_proof, pc.pc_proof)
        self.assertNotEqual(phone.phone_proof, pc.phone_proof)
        self.assertNotEqual(phone.to_pc_key, pc.to_pc_key)

    def test_the_pin_is_not_in_what_crosses_the_network(self):
        pin = "424242"
        phone = securelink.Spake(pin, phone=True)
        self.assertNotIn(pin.encode(), phone.message)
        self.assertNotIn(securelink.pin_scalar(pin).to_bytes(32, "big"), phone.message)

    def test_every_connection_gets_new_keys(self):
        first, _ = pair()
        second, _ = pair()
        self.assertNotEqual(first.to_pc_key, second.to_pc_key)

    def test_the_point_at_infinity_is_refused(self):
        pc = securelink.Spake("1", phone=False)
        mask = securelink.multiply(securelink.pin_scalar("1"), securelink.M)
        with self.assertRaises(ValueError):
            pc.finish(securelink.encode(mask))  # Unmasks to nothing at all


class ChannelTests(unittest.TestCase):
    def setUp(self):
        phone, pc = pair()
        self.phone = securelink.Channel.for_phone(phone)
        self.pc = securelink.Channel.for_pc(pc)

    def test_messages_go_both_ways(self):
        self.assertEqual(self.pc.open(self.phone.seal(0, b"hello")), (0, b"hello"))
        self.assertEqual(self.phone.open(self.pc.seal(1, b"\x00\xff")), (1, b"\x00\xff"))

    def test_a_changed_byte_is_refused(self):
        packet = bytearray(self.phone.seal(0, b"hello"))
        packet[2] ^= 0x10
        with self.assertRaises(ValueError):
            self.pc.open(bytes(packet))

    def test_a_replayed_or_reordered_message_is_refused(self):
        first = self.phone.seal(0, b"one")
        second = self.phone.seal(0, b"two")
        with self.assertRaises(ValueError):
            self.pc.open(second)
        self.pc.open(first)
        with self.assertRaises(ValueError):
            self.pc.open(first)

    def test_a_message_cannot_be_sent_back_to_its_sender(self):
        with self.assertRaises(ValueError):
            self.phone.open(self.phone.seal(0, b"echo"))

    def test_the_same_text_never_looks_the_same_twice(self):
        self.assertNotEqual(self.phone.seal(0, b"ping"), self.phone.seal(0, b"ping"))


@unittest.skipUnless(shutil.which("node"), "Node.js is not installed")
class PhoneCodeTests(unittest.TestCase):
    """The real phone code (mobile-web/securelink.js) against this computer code."""

    def setUp(self):
        script = Path(__file__).with_name("securelink_node.js")
        self.node = subprocess.Popen(
            ["node", str(script)], stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True,
            env={**os.environ, "NODE_OPTIONS": ""},
        )
        self.addCleanup(self.node.stdout.close)
        self.addCleanup(self.node.stdin.close)
        self.addCleanup(self.node.kill)

    def ask(self, **request):
        self.node.stdin.write(json.dumps(request) + "\n")
        self.node.stdin.flush()
        return json.loads(self.node.stdout.readline())

    def connect(self, phone_pin="735102", pc_pin="735102"):
        hello = self.ask(op="start", pin=phone_pin)
        pc = securelink.Spake(pc_pin, phone=False)
        keys = pc.finish(bytes.fromhex(hello["t"]))
        reply = self.ask(op="finish", s=pc.message.hex(), confirm=keys.pc_proof.hex())
        return keys, reply

    def test_both_sides_derive_the_same_points(self):
        points = self.ask(op="points")
        self.assertEqual([int(v, 16) for v in points["M"]], list(securelink.M))
        self.assertEqual([int(v, 16) for v in points["N"]], list(securelink.N_POINT))

    def test_the_phone_and_the_computer_agree(self):
        keys, reply = self.connect()
        self.assertTrue(reply["pcOk"])
        self.assertEqual(reply["confirm"], keys.phone_proof.hex())
        channel = securelink.Channel.for_pc(keys)
        payload = os.urandom(70000)
        sealed = self.ask(op="seal", kind=1, data=payload.hex())
        self.assertEqual(channel.open(bytes.fromhex(sealed["packet"])), (1, payload))
        back = self.ask(op="open", packet=channel.seal(0, "çalışıyor".encode()).hex())
        self.assertEqual(bytes.fromhex(back["data"]).decode(), "çalışıyor")

    def test_the_phone_keeps_a_key_not_the_pin(self):
        for pin in ("123456", "000001", "çok gizli"):
            key = self.ask(op="key", pin=pin)["key"]
            self.assertEqual(int(key, 16), securelink.pin_scalar(pin))
            self.assertNotIn(pin, key)
        hello = self.ask(op="start", pin="735102", key=True)
        pc = securelink.Spake("735102", phone=False)
        keys = pc.finish(bytes.fromhex(hello["t"]))
        reply = self.ask(op="finish", s=pc.message.hex(), confirm=keys.pc_proof.hex())
        self.assertTrue(reply["pcOk"])

    def test_a_wrong_pin_is_noticed_on_both_sides(self):
        keys, reply = self.connect(phone_pin="111111")
        self.assertFalse(reply["pcOk"])
        self.assertNotEqual(reply["confirm"], keys.phone_proof.hex())

    def test_the_phone_refuses_a_changed_message(self):
        keys, _ = self.connect()
        packet = bytearray(securelink.Channel.for_pc(keys).seal(0, b"{}"))
        packet[-1] ^= 1
        self.assertIn("error", self.ask(op="open", packet=packet.hex()))


if __name__ == "__main__":
    unittest.main()
