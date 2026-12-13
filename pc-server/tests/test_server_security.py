import sys
import unittest
from concurrent.futures import CancelledError
from dataclasses import replace
from contextlib import contextmanager, suppress
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from fastapi.testclient import TestClient
from starlette.websockets import WebSocketDisconnect

import security
import server
from secure_phone import secure_connect

MONITOR = {"left": 0, "top": 0, "width": 1920, "height": 1080}


def make_grab():
    return server.Grab((8, 4), "BGRX", bytes(8 * 4 * 4), (0, 0, 8, 4), (1, 1), 55, 1024)


class EncodeTests(unittest.TestCase):
    def test_same_picture_is_encoded_once(self):
        self.assertIs(server.encode_jpeg(make_grab()), server.encode_jpeg(make_grab()))

    def test_moving_the_cursor_or_the_quality_makes_a_new_frame(self):
        first = server.encode_jpeg(make_grab())
        for change in ({"cursor": (5, 2)}, {"quality": 80}):
            self.assertIsNot(first, server.encode_jpeg(replace(make_grab(), **change)))

    def test_wide_screens_are_scaled_down(self):
        data = server.encode_jpeg(replace(make_grab(), max_width=4))
        self.assertEqual(server.Image.open(server.io.BytesIO(data)).size, (4, 2))

    def test_sharp_picture_matches_what_the_phone_can_show(self):
        grab = replace(make_grab(), max_width=2)
        self.assertEqual(server.sharp_width(grab, 6), 6)
        self.assertEqual(server.sharp_width(grab, 100), 8)  # Never wider than the screen
        self.assertEqual(server.sharp_width(grab, 0), 2)  # Old phones: the normal width
        data = server.encode_sharp(grab, 4)
        self.assertEqual(server.Image.open(server.io.BytesIO(data)).size, (4, 2))

    def test_detail_from_the_phone_is_bounded(self):
        with patch.object(server.state, "detail", 0), patch.object(server.state, "notify"):
            for sent, kept in ((2000, 2000), (99999, server.SHARP_MAX_WIDTH), (-5, 0), ("x", 0)):
                server.state.detail = 0
                server.handle_input_command({"type": "config", "detail": sent})
                self.assertEqual(server.state.detail, kept)


def screen(changed_pixels=0, width=100, height=100):
    pixels = bytearray(width * height * 4)
    for i in range(changed_pixels):
        pixels[i * 4 * 31 + 1] = 200  # Pixels the sampler looks at
    return server.Grab((width, height), "BGRX", bytes(pixels), (0, 0, width, height), None, 55, 1024)


class FramePlanTests(unittest.TestCase):
    def setUp(self):
        self.now = 100.0
        self.plan = server.FramePlan(clock=lambda: self.now)

    def wait(self, seconds):
        self.now += seconds

    def test_calm_screen_gets_one_sharp_picture(self):
        self.assertEqual(self.plan.decide(screen()), "fast")
        self.assertEqual(self.plan.decide(screen()), "skip")
        self.wait(0.4)
        self.assertEqual(self.plan.decide(screen()), "sharp")
        self.assertEqual(self.plan.decide(screen()), "skip")

    def test_small_changes_keep_the_sharp_picture(self):
        self.plan.decide(screen())
        self.wait(0.4)
        self.assertEqual(self.plan.decide(screen()), "sharp")
        self.assertEqual(self.plan.decide(screen(changed_pixels=1)), "skip")
        self.wait(3.1)
        self.assertEqual(self.plan.decide(screen(changed_pixels=1)), "sharp")

    def test_big_changes_and_input_are_smooth(self):
        self.plan.decide(screen())
        self.wait(0.4)
        self.plan.decide(screen())
        self.assertEqual(self.plan.decide(screen(changed_pixels=200)), "fast")
        self.wait(0.4)
        self.assertEqual(self.plan.decide(screen(changed_pixels=200)), "sharp")
        self.plan.touched()
        self.assertEqual(self.plan.decide(screen(changed_pixels=201)), "fast")

    def test_zooming_asks_for_the_sharp_picture_again(self):
        self.plan.decide(screen())
        self.wait(0.4)
        self.plan.decide(screen())
        self.plan.redo_sharp()
        self.assertEqual(self.plan.decide(screen()), "sharp")

    def test_small_change_detection(self):
        self.assertTrue(server.changed_little(screen(), screen(changed_pixels=1)))
        self.assertFalse(server.changed_little(screen(), screen(changed_pixels=50)))
        self.assertFalse(server.changed_little(screen(), screen(width=50)))


class PinGuardTests(unittest.TestCase):
    def setUp(self):
        self.now = 1000.0
        self.guard = security.PinGuard(
            max_failures=3, base_lockout=30, max_lockout=100, clock=lambda: self.now
        )

    def fail_pin(self, times, key="10.0.0.2"):
        for _ in range(times):
            self.guard.record_failure(key)

    def test_locks_after_max_failures(self):
        self.fail_pin(2)
        self.assertEqual(self.guard.retry_after("10.0.0.2"), 0)
        self.fail_pin(1)
        self.assertEqual(self.guard.retry_after("10.0.0.2"), 30)

    def test_other_devices_are_not_locked(self):
        self.fail_pin(3)
        self.assertEqual(self.guard.retry_after("10.0.0.3"), 0)

    def test_lockout_grows_and_is_capped(self):
        self.fail_pin(3)
        self.now += 31
        self.fail_pin(1)
        self.assertEqual(self.guard.retry_after("10.0.0.2"), 60)
        self.now += 61
        self.fail_pin(1)
        self.assertEqual(self.guard.retry_after("10.0.0.2"), 100)

    def test_success_resets_failures(self):
        self.fail_pin(2)
        self.guard.record_success("10.0.0.2")
        self.fail_pin(2)
        self.assertEqual(self.guard.retry_after("10.0.0.2"), 0)

    def test_old_failures_are_forgotten(self):
        self.fail_pin(2)
        self.now += 201
        self.fail_pin(1)
        self.assertEqual(self.guard.retry_after("10.0.0.2"), 0)

    def test_tracked_devices_are_bounded(self):
        for index in range(security.PinGuard.MAX_TRACKED + 50):
            self.guard.record_failure(f"device-{index}")
        self.assertLessEqual(len(self.guard._entries), security.PinGuard.MAX_TRACKED)


class HelperTests(unittest.TestCase):
    def test_pin_comparison_survives_non_ascii_input(self):
        self.assertFalse(security.pin_matches("şifre", "1234"))
        self.assertTrue(security.pin_matches("1234", "1234"))
        self.assertFalse(security.pin_matches("", "1234"))

    def test_origin_rules(self):
        allowed = [
            (None, "192.168.1.5:8765"),
            ("http://192.168.1.5:8765", "192.168.1.5:8765"),
            ("http://localhost", "192.168.1.5:8765"),
            ("capacitor://localhost", "192.168.1.5:8765"),
        ]
        denied = ["https://evil.example", "null", "http://192.168.1.9:8765",
                  "http://localhost.evil.example", "http://[bad"]
        for origin, host in allowed:
            self.assertTrue(security.origin_allowed(origin, host), origin)
        for origin in denied:
            self.assertFalse(security.origin_allowed(origin, "192.168.1.5:8765"), origin)

    def test_a_rebound_domain_is_refused(self):
        # evil.example pointed at this computer: the Host header still names evil.example.
        self.assertFalse(security.origin_allowed("http://evil.example:8765", "evil.example:8765"))
        self.assertTrue(security.origin_allowed("http://[fe80::1]:8765", "[fe80::1]:8765"))

    def test_wrong_pins_from_many_addresses_add_up(self):
        now = [0.0]
        guard = security.PinGuard(max_failures=5, clock=lambda: now[0], all_failures=4)
        for address in range(4):
            guard.record_failure(f"10.0.0.{address}")
        self.assertGreater(guard.retry_after("10.0.0.99"), 0)  # A fresh address waits too.
        now[0] += 61
        self.assertEqual(guard.retry_after("10.0.0.99"), 0)


class EndpointTests(unittest.TestCase):
    def setUp(self):
        for patcher in (
            patch.object(server.state, "pin", "4321"),
            patch.object(server.state, "view_only", False),
            patch.object(server.state, "current_monitor_rect", return_value=MONITOR),
            patch.object(server, "pin_guard", security.PinGuard(max_failures=3)),
            patch.object(server, "grab_screen", side_effect=make_grab),
            patch.object(server.ic, "get_cursor_pos_opt", return_value=(5, 5)),
        ):
            patcher.start()
            self.addCleanup(patcher.stop)
        self.client = TestClient(server.app)

    @contextmanager
    def connect(self, url, headers=None):
        with secure_connect(self.client, url, headers) as ws:
            yield ws

    @staticmethod
    def json_of(ws, kind):
        for _ in range(50):
            message = ws.receive()
            text = message.get("text")
            if text:
                payload = server.json.loads(text)
                if payload["type"] == kind:
                    return payload
        raise AssertionError(f"no {kind} message")

    def test_wrong_pins_lock_the_device_even_for_the_right_pin(self):
        for _ in range(3):
            with self.connect("/ws?pin=0000") as ws:
                self.assertEqual(ws.receive()["code"], 4001)
        with self.connect("/ws?pin=4321") as ws:
            closed = ws.receive()
        self.assertEqual(closed["code"], 4029)
        self.assertTrue(int(closed["reason"]) > 0)

    def test_foreign_website_cannot_open_the_socket(self):
        with self.assertRaises(WebSocketDisconnect):
            with self.connect(
                "/ws?pin=4321", headers={"origin": "https://evil.example"}
            ):
                pass

    def test_non_ascii_pin_is_rejected_cleanly(self):
        with self.connect("/ws?pin=şifre") as ws:
            self.assertEqual(ws.receive()["code"], 4001)

    def test_the_pin_can_no_longer_be_checked_in_plain_text(self):
        self.assertEqual(self.client.post("/api/auth", json={"pin": "4321"}).status_code, 404)
        with suppress(CancelledError):
            with self.client.websocket_connect("/ws?pin=4321") as ws:
                self.assertEqual(ws.receive()["code"], server.CLOSE_OUTDATED)

    def test_everything_after_the_handshake_is_encrypted(self):
        with self.connect("/ws?pin=4321") as ws:
            ws.send_json({"type": "ping", "t": 5})
            raw = ws.ws.receive()
            while raw.get("text") is None and raw.get("bytes") is None:
                raw = ws.ws.receive()
            self.assertIsNone(raw.get("text"))
            self.assertNotIn(b"meta", raw["bytes"])
            self.assertNotIn(b"4321", raw["bytes"])

    def test_a_tampered_message_ends_the_connection(self):
        with self.connect("/ws?pin=4321") as ws:
            self.json_of(ws, "meta")
            packet = bytearray(ws.channel.seal(0, b'{"type":"ping","t":1}'))
            packet[0] ^= 1
            ws.ws.send_bytes(bytes(packet))
            for _ in range(50):
                message = ws.ws.receive()
                if message["type"] == "websocket.close":
                    break
            self.assertEqual(message["type"], "websocket.close")

    def test_a_bad_point_counts_as_a_wrong_pin(self):
        for _ in range(3):
            with suppress(CancelledError):
                with self.client.websocket_connect("/ws") as ws:
                    ws.send_text(server.json.dumps({"type": "spake", "t": "04" + "ff" * 64}))
                    self.assertEqual(ws.receive()["code"], 4001)
        with self.connect("/ws?pin=4321") as ws:
            self.assertEqual(ws.receive()["code"], 4029)

    def test_an_oversized_handshake_is_refused_without_work(self):
        with suppress(CancelledError):
            with self.client.websocket_connect("/ws") as ws:
                ws.send_text("x" * 5000)
                self.assertEqual(ws.receive()["code"], 1008)
        with self.connect("/ws?pin=4321") as ws:  # Not counted against the right PIN
            self.json_of(ws, "meta")

    def test_a_right_pin_does_not_use_up_the_shared_budget(self):
        for _ in range(25):
            with self.connect("/ws?pin=4321") as ws:
                self.json_of(ws, "meta")

    def test_a_handshake_left_unfinished_counts_as_a_wrong_pin(self):
        for _ in range(3):
            with suppress(CancelledError):
                with self.client.websocket_connect("/ws") as ws:
                    spake = server.securelink.Spake("0000", phone=True)
                    ws.send_text(server.json.dumps({"type": "spake", "t": spake.message.hex()}))
                    ws.receive()
        with self.connect("/ws?pin=4321") as ws:
            self.assertEqual(ws.receive()["code"], 4029)

    def test_phones_check_for_a_newer_design(self):
        for path in ("/", "/assets/styles.css", "/assets/app.js"):
            self.assertEqual(self.client.get(path).headers.get("cache-control"), "no-cache")

    def test_other_devices_learn_nothing_before_the_pin(self):
        for path in ("/api/info", "/api/health"):
            self.assertEqual(self.client.get(path).status_code, 404)
        here = TestClient(server.app, client=("127.0.0.1", 50000))
        self.assertTrue(here.get("/api/health", headers={"host": "127.0.0.1:8765"}).json()["ok"])
        # A website whose name points at this computer still gets nothing.
        self.assertEqual(here.get("/api/info", headers={"host": "evil.example:8765"}).status_code, 404)

    def test_pages_cannot_be_framed_or_load_outside_code(self):
        headers = self.client.get("/").headers
        self.assertEqual(headers["x-frame-options"], "DENY")
        self.assertIn("frame-ancestors 'none'", headers["content-security-policy"])
        self.assertIn("script-src 'self'", headers["content-security-policy"])
        self.assertEqual(headers["x-content-type-options"], "nosniff")

    def test_no_cross_origin_read_access(self):
        response = self.client.get("/api/info", headers={"origin": "https://evil.example"})
        self.assertNotIn("access-control-allow-origin", response.headers)

    def test_held_mouse_button_is_released_when_phone_disconnects(self):
        with patch.object(server.ic, "mouse_button") as mouse_button:
            with self.connect("/ws?pin=4321") as ws:
                ws.send_json({"type": "mouse_down", "button": "left"})
                ws.send_json({"type": "ping", "t": 1})
                self.json_of(ws, "pong")
            # The release is queued; wait for it while the mock is active.
            for _ in range(100):
                if mouse_button.call_count >= 2:
                    break
                server.time.sleep(0.02)
        self.assertEqual(
            [call.args for call in mouse_button.call_args_list],
            [("left", "down"), ("left", "up")],
        )

    def test_panel_only_phone_gets_no_picture_but_can_still_type(self):
        grabs = []
        with patch.object(server, "grab_screen", side_effect=lambda: grabs.append(1) or make_grab()), \
                patch.object(server.ic, "type_text") as type_text:
            with self.connect("/ws?pin=4321") as ws:
                ws.send_json({"type": "video", "on": False})
                ws.send_json({"type": "ping", "t": 1})
                self.json_of(ws, "pong")
                before = len(grabs)
                server.time.sleep(0.8)
                ws.send_json({"type": "type", "text": "hi"})
                ws.send_json({"type": "ping", "t": 2})
                self.json_of(ws, "pong")
                self.assertLessEqual(len(grabs) - before, 1)  # At most one already on its way.
                ws.send_json({"type": "video", "on": True})
                for _ in range(50):
                    if len(grabs) > before + 1:
                        break
                    server.time.sleep(0.05)
                self.assertGreater(len(grabs), before + 1)
            for _ in range(50):
                if type_text.called:
                    break
                server.time.sleep(0.02)
        type_text.assert_called_with("hi")

    def test_overflowing_numbers_do_not_kill_the_connection(self):
        with self.connect("/ws?pin=4321") as ws:
            ws.send_text('{"type":"scroll","dy":1e999}')
            ws.send_text('{"type":"move_abs","x":' + "9" * 400 + "}")
            ws.send_text("[" * 100000)
            ws.send_json({"type": "ping", "t": 7})
            self.assertEqual(self.json_of(ws, "pong")["t"], 7)

    def test_input_backend_failure_on_connect_does_not_leak_a_client(self):
        with patch.object(
            server.ic, "get_cursor_pos_opt", side_effect=RuntimeError("wayland")
        ):
            try:
                with self.connect("/ws?pin=4321") as ws:
                    self.assertEqual(self.json_of(ws, "error")["code"], "input_unavailable")
            except WebSocketDisconnect:
                pass
        self.assertEqual(len(server.state.clients), 0)

    def test_view_only_blocks_input_and_tells_the_phone(self):
        server.state.view_only = True
        with patch.object(server.ic, "type_text") as type_text:
            with self.connect("/ws?pin=4321") as ws:
                self.assertTrue(self.json_of(ws, "meta")["view_only"])
                ws.send_json({"type": "type", "text": "x"})
                ws.send_json({"type": "ping", "t": 1})
                self.json_of(ws, "pong")
        type_text.assert_not_called()

    def test_disconnect_all_kicks_connected_phones(self):
        with self.connect("/ws?pin=4321") as ws:
            self.json_of(ws, "meta")
            server.state.disconnect_all()
            for _ in range(50):
                message = ws.receive()
                if message["type"] == "websocket.close":
                    break
        self.assertEqual(message["code"], 4002)

    def test_unchanged_screen_is_sent_once_then_once_sharp(self):
        with self.connect("/ws?pin=4321") as ws:
            frames = []
            for _ in range(5):
                ws.send_json({"type": "ack"})
            server.time.sleep(0.4)
            for _ in range(5):
                ws.send_json({"type": "ack"})
            server.time.sleep(0.6)
            ws.send_json({"type": "ping", "t": 1})
            while True:
                message = ws.receive()
                if message.get("bytes"):
                    frames.append(message["bytes"])
                elif message.get("text") and "pong" in message["text"]:
                    break
        self.assertEqual(len(frames), 2)
        self.assertNotEqual(frames[0], frames[1])  # The second one is the sharp picture

    def test_clipboard_round_trip(self):
        with patch.object(server.clipboard, "get_text", return_value="merhaba"), patch.object(
            server.clipboard, "set_text"
        ) as set_text:
            with self.connect("/ws?pin=4321") as ws:
                ws.send_json({"type": "clipboard_get"})
                self.assertEqual(self.json_of(ws, "clipboard")["text"], "merhaba")
                ws.send_json({"type": "clipboard_set", "text": "ğüş"})
                self.assertTrue(self.json_of(ws, "clipboard_saved")["ok"])
        set_text.assert_called_once_with("ğüş")

    def test_clipboard_failure_is_reported_without_disconnecting(self):
        with patch.object(
            server.clipboard, "get_text", side_effect=server.clipboard.ClipboardError()
        ):
            with self.connect("/ws?pin=4321") as ws:
                ws.send_json({"type": "clipboard_get"})
                self.assertEqual(self.json_of(ws, "error")["code"], "clipboard_unavailable")
                ws.send_json({"type": "ping", "t": 1})
                self.json_of(ws, "pong")


if __name__ == "__main__":
    unittest.main()
