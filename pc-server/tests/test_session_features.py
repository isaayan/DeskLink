"""Files and power requests over a real phone connection."""

import json
import sys
import tempfile
import unittest
from asyncio import CancelledError
from concurrent.futures import CancelledError as FutureCancelled
from contextlib import contextmanager, suppress
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parent))

from fastapi.testclient import TestClient  # noqa: E402

import features  # noqa: E402
import files  # noqa: E402
import power  # noqa: E402
import security  # noqa: E402
import server  # noqa: E402
from secure_phone import secure_connect  # noqa: E402
from test_server_security import MONITOR, make_grab  # noqa: E402


class SessionFeatureTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        base = Path(self.tmp.name)
        (base / "shared").mkdir()
        (base / "shared" / "report.pdf").write_bytes(b"%PDF" + b"x" * (files.CHUNK_BYTES + 10))
        self.inbox = base / "inbox"
        service = files.FileService(
            roots=[{"id": "shared", "name": "Shared", "path": str(base / "shared")}], inbox=self.inbox
        )
        received = []
        self.received = received
        for patcher in (
            patch.object(server.state, "pin", "4321"),
            patch.object(server.state, "view_only", False),
            patch.object(server.state, "files", service),
            patch.object(server.state.features, "files", service),
            patch.object(server.state, "on_event", lambda event, info: received.append(event)),
            patch.object(server.state, "current_monitor_rect", return_value=MONITOR),
            patch.object(server, "pin_guard", security.PinGuard(max_failures=3)),
            patch.object(server, "grab_screen", side_effect=make_grab),
            patch.object(server.ic, "get_cursor_pos_opt", return_value=(5, 5)),
        ):
            patcher.start()
            self.addCleanup(patcher.stop)
        self.client = TestClient(server.app)

    @contextmanager
    def connect(self):
        with suppress(CancelledError, FutureCancelled):
            with secure_connect(self.client, "/ws?pin=4321") as ws:
                yield ws

    @staticmethod
    def next_json(ws, kind):
        for _ in range(200):
            message = ws.receive()
            if message.get("text"):
                payload = json.loads(message["text"])
                if payload["type"] == kind:
                    return payload
            elif message.get("bytes") is not None and kind == "bytes":
                if message["bytes"][:4] == features.DOWNLOAD_TAG:
                    return message["bytes"]
            elif "code" in message:
                raise AssertionError(f"closed while waiting for {kind}")
        raise AssertionError(f"no {kind} message")

    def test_meta_announces_the_new_features(self):
        with self.connect() as ws:
            meta = self.next_json(ws, "meta")
        self.assertEqual(meta["features"], ["files", "power", "wake", "stats"])
        self.assertEqual(meta["connection"], "local")
        self.assertIn("connected", self.received)

    def test_phone_can_read_how_busy_the_computer_is(self):
        with self.connect() as ws:
            ws.send_text(json.dumps({"type": "stats", "req": 7}))
            stats = self.next_json(ws, "stats")
        self.assertEqual(stats["req"], 7)
        self.assertIn(stats["os"], ("windows", "macos", "linux"))
        self.assertGreaterEqual(stats["cpu"], 0)
        self.assertGreater(stats["ram"]["total"], 0)

    def test_view_only_computer_still_shares_its_numbers(self):
        with patch.object(server.state, "view_only", True), self.connect() as ws:
            ws.send_text(json.dumps({"type": "stats"}))
            self.assertIn("cpu", self.next_json(ws, "stats"))

    def test_phone_can_browse_and_download_a_file(self):
        with self.connect() as ws:
            ws.send_text(json.dumps({"type": "fs_roots", "req": 1}))
            roots = self.next_json(ws, "fs_roots")
            self.assertEqual(roots["roots"], [{"id": "shared", "name": "Shared", "write": False}])
            self.assertEqual(roots["req"], 1)
            ws.send_text(json.dumps({"type": "fs_list", "root": "shared", "path": ""}))
            listing = self.next_json(ws, "fs_list")
            self.assertEqual([e["name"] for e in listing["entries"]], ["report.pdf"])

            ws.send_text(json.dumps({"type": "fs_get", "id": 9, "root": "shared", "path": "report.pdf"}))
            header = self.next_json(ws, "fs_file")
            self.assertEqual((header["name"], header["id"]), ("report.pdf", 9))
            data = b""
            while len(data) < header["size"]:
                tag, ident, body = features.unpack(self.next_json(ws, "bytes"))
                self.assertEqual((tag, ident), (features.DOWNLOAD_TAG, 9))
                data += body
            self.assertTrue(data.startswith(b"%PDF"))
            self.assertEqual(self.next_json(ws, "fs_done")["size"], header["size"])

    def test_computer_can_offer_a_file_to_the_phone(self):
        outside = Path(self.tmp.name) / "notes.txt"
        outside.write_bytes(b"from the computer")
        with self.connect() as ws:
            self.next_json(ws, "meta")
            server.state.offer_file(str(outside))
            offer = self.next_json(ws, "fs_offer")["file"]
            self.assertEqual((offer["name"], offer["size"]), ("notes.txt", 17))
            ws.send_text(json.dumps({"type": "fs_get", "id": 3, "root": "outbox", "path": offer["token"]}))
            header = self.next_json(ws, "fs_file")
            _, _, body = features.unpack(self.next_json(ws, "bytes"))
            self.next_json(ws, "fs_done")
        self.assertEqual((header["name"], body), ("notes.txt", b"from the computer"))

    def test_phone_cannot_guess_an_offered_file(self):
        with self.connect() as ws:
            ws.send_text(json.dumps({"type": "fs_get", "id": 2, "root": "outbox", "path": "guess"}))
            error = self.next_json(ws, "fs_error")
        self.assertNotEqual(error["code"], "")

    def test_phone_cannot_leave_the_shared_folder(self):
        with self.connect() as ws:
            ws.send_text(json.dumps({"type": "fs_get", "id": 1, "root": "shared", "path": "../../x"}))
            error = self.next_json(ws, "fs_error")
        self.assertEqual(error["code"], "bad_path")

    def test_phone_can_send_a_file_to_the_computer(self):
        with self.connect() as ws:
            ws.send_text(json.dumps({"type": "fs_put", "id": 4, "name": "photo.jpg", "size": 6}))
            self.next_json(ws, "fs_put_ready")
            ws.send_bytes(features.pack(features.UPLOAD_TAG, 4, b"abc"))
            ws.send_bytes(features.pack(features.UPLOAD_TAG, 4, b"def"))
            ws.send_text(json.dumps({"type": "fs_put_end", "id": 4}))
            saved = self.next_json(ws, "fs_saved")
        self.assertEqual(saved["name"], "photo.jpg")
        self.assertEqual((self.inbox / "photo.jpg").read_bytes(), b"abcdef")
        self.assertIn("file", self.received)

    @contextmanager
    def connect_files_only(self):
        with suppress(CancelledError, FutureCancelled):
            with secure_connect(self.client, "/ws?pin=4321&mode=files") as ws:
                yield ws

    def test_files_only_connection_moves_files_but_nothing_else(self):
        with self.connect_files_only() as ws:
            meta = self.next_json(ws, "meta")
            self.assertEqual(meta["mode"], "files")
            self.assertEqual(meta["features"], ["files", "wake", "stats"])
            ws.send_text(json.dumps({"type": "power", "action": "lock"}))
            self.assertEqual(self.next_json(ws, "power_error")["code"], "files_only")
            ws.send_text(json.dumps({"type": "fs_roots"}))
            roots = self.next_json(ws, "fs_roots")
            self.assertEqual(roots["roots"][0]["id"], "shared")
            self.assertTrue(roots["upload"])
            ws.send_text(json.dumps({"type": "fs_put", "id": 7, "name": "a.txt", "size": 2}))
            self.next_json(ws, "fs_put_ready")
            ws.send_bytes(features.pack(features.UPLOAD_TAG, 7, b"hi"))
            ws.send_text(json.dumps({"type": "fs_put_end", "id": 7}))
            self.next_json(ws, "fs_saved")
            # Mouse and keys are ignored; the next answer is still for files.
            ws.send_text(json.dumps({"type": "click", "x": 0.5, "y": 0.5}))
            ws.send_text(json.dumps({"type": "ping", "t": 1}))
            self.next_json(ws, "pong")
        self.assertEqual((self.inbox / "a.txt").read_bytes(), b"hi")

    def test_files_only_connection_sends_no_screen(self):
        with self.connect_files_only() as ws:
            self.next_json(ws, "meta")
            ws.send_text(json.dumps({"type": "ping", "t": 1}))
            for _ in range(20):
                message = ws.receive()
                self.assertIsNone(message.get("bytes"), "a screen frame was sent")
                if message.get("text") and json.loads(message["text"])["type"] == "pong":
                    break

    def test_a_watching_phone_sees_but_cannot_touch(self):
        with patch.object(server.state, "watching", return_value=True), \
                patch.object(server, "handle_input_command", return_value=None) as handle, \
                patch.object(power, "run_action") as run:
            with self.connect() as ws:
                meta = self.next_json(ws, "meta")
                self.assertTrue(meta["view_only"])
                self.assertNotIn("power", meta["features"])
                ws.send_text(json.dumps({"type": "click", "x": 0.5, "y": 0.5}))
                ws.send_text(json.dumps({"type": "clipboard_get"}))
                ws.send_text(json.dumps({"type": "power", "action": "shutdown"}))
                self.assertEqual(self.next_json(ws, "power_error")["code"], "watch_only")
                ws.send_text(json.dumps({"type": "fs_roots"}))
                self.assertEqual(self.next_json(ws, "fs_roots")["roots"][0]["id"], "shared")
                ws.send_text(json.dumps({"type": "config", "quality": 20, "monitor": 1, "detail": 900}))
                ws.send_text(json.dumps({"type": "fs_roots"}))
                self.next_json(ws, "fs_roots")
        handle.assert_called_once_with({"type": "config", "detail": 900})
        run.assert_not_called()

    def test_same_network_phones_can_be_asked_about(self):
        answers = []

        async def approve(request):
            answers.append(request)
            return len(answers) > 1  # No the first time, yes the second.

        server._local_approved.clear()
        server._local_refused.clear()
        self.addCleanup(server._local_approved.clear)
        self.addCleanup(server._local_refused.clear)
        with patch.object(server.state.remote_settings, "ask_local", True), \
                patch.object(server.state, "approve_device", approve):
            with self.connect() as ws:
                self.assertEqual(self.next_json(ws, "waiting")["seconds"], 60)
                closed = ws.receive()
            self.assertEqual(closed.get("code"), 4402)
            with self.connect() as ws:  # Asking again at once is refused without a question.
                self.assertEqual(ws.receive().get("code"), 4429)
            server._local_refused.clear()
            with self.connect() as ws:
                self.next_json(ws, "waiting")
                self.next_json(ws, "meta")
            with self.connect() as ws:  # Back within the grace period: not asked again.
                first = json.loads(ws.receive()["text"])
            self.assertEqual(first["type"], "meta")
        self.assertEqual(len(answers), 2)
        self.assertTrue(answers[0]["local"])
        self.assertEqual(answers[0]["mode"], "screen")

    def test_a_device_that_leaves_while_waiting_frees_the_question(self):
        import asyncio
        import time

        async def never(request):
            await asyncio.sleep(3600)

        server._local_refused.clear()
        self.addCleanup(server._local_refused.clear)
        with patch.object(server.state.remote_settings, "ask_local", True), \
                patch.object(server.state, "approve_device", never):
            with self.connect() as ws:
                self.next_json(ws, "waiting")
            deadline = time.time() + 5
            while server._local_asking["lock"].locked() and time.time() < deadline:
                time.sleep(0.05)
        self.assertFalse(server._local_asking["lock"].locked())

    def test_view_only_blocks_files_and_power(self):
        with patch.object(server.state, "view_only", True), patch.object(power, "run_action") as run:
            with self.connect() as ws:
                ws.send_text(json.dumps({"type": "power", "action": "shutdown"}))
                error = self.next_json(ws, "fs_error")
        self.assertEqual(error["code"], "view_only")
        run.assert_not_called()

    def test_power_request_runs_the_action(self):
        with patch.object(power, "run_action") as run:
            with self.connect() as ws:
                ws.send_text(json.dumps({"type": "power", "action": "lock"}))
                done = self.next_json(ws, "power_done")
        run.assert_called_once_with("lock")
        self.assertEqual(done["action"], "lock")

    def test_unknown_power_action_is_refused(self):
        with patch.object(power, "run_action") as run:
            with self.connect() as ws:
                ws.send_text(json.dumps({"type": "power", "action": "format_disk"}))
                error = self.next_json(ws, "power_error")
        self.assertEqual(error["code"], "bad_action")
        run.assert_not_called()

    def test_computer_can_wake_another_computer(self):
        with patch.object(power, "send_magic_packet", return_value=3) as send, \
                patch.object(server.state.features, "wake_info", {}):
            with self.connect() as ws:
                ws.send_text(json.dumps({"type": "wake", "mac": "aa-bb-cc-dd-ee-ff", "broadcast": "192.168.1.255"}))
                sent = self.next_json(ws, "wake_sent")
        send.assert_called_once_with("aa-bb-cc-dd-ee-ff", ["192.168.1.255"])
        self.assertEqual(sent["mac"], "AA:BB:CC:DD:EE:FF")


    def test_wake_signals_are_limited(self):
        with patch.object(power, "send_magic_packet", return_value=2), \
                patch.object(server.state.features, "_wakes", []):
            with self.connect() as ws:
                for _ in range(7):
                    ws.send_text(json.dumps({"type": "wake", "mac": "aa-bb-cc-dd-ee-ff"}))
                # Replies can arrive in any order: the refusal does not wait for the network.
                replies = []
                while len(replies) < 7:
                    message = ws.receive()
                    if message.get("text"):
                        payload = json.loads(message["text"])
                        if payload["type"] in ("wake_sent", "power_error"):
                            replies.append((payload["type"], payload.get("code")))
        self.assertEqual(replies.count(("wake_sent", None)), 6)
        self.assertEqual(replies.count(("power_error", "busy")), 1)


class WakeTargetTests(unittest.TestCase):
    def test_helper_sends_only_to_its_home_network(self):
        self.assertEqual(power.wake_targets("192.168.1.255", "192.168.1.255"), ["192.168.1.255"])
        self.assertEqual(power.wake_targets("8.8.8.8", "10.0.0.255"), ["10.0.0.255"])
        self.assertEqual(power.wake_targets("127.0.0.1", None), [])
        self.assertEqual(power.wake_targets("not an ip", "169.254.1.255"), [])


class PowerTests(unittest.TestCase):
    def test_magic_packet_layout(self):
        packet = power.magic_packet("01:23:45:67:89:ab")
        self.assertEqual(len(packet), 102)
        self.assertEqual(packet[:6], b"\xff" * 6)
        self.assertEqual(packet[6:12], bytes.fromhex("0123456789ab"))

    def test_bad_mac_addresses_are_refused(self):
        for bad in ("", "12:34", "zz:zz:zz:zz:zz:zz", "00:00:00:00:00:00", "ff:ff:ff:ff:ff:ff"):
            with self.assertRaises(power.PowerError):
                power.normalize_mac(bad)

    def test_every_system_has_a_command_for_each_action(self):
        for platform in ("win32", "darwin", "linux"):
            for action in power.ACTIONS:
                commands = power.commands_for(action, platform)
                if not (platform == "darwin" and action == "cancel"):
                    self.assertTrue(commands, (platform, action))

    def test_shutdown_leaves_time_to_cancel(self):
        self.assertIn(str(power.DELAY_SECONDS), power.commands_for("shutdown", "win32")[0])

    def test_broadcast_address(self):
        self.assertEqual(power.broadcast_for("192.168.1.107", 24), "192.168.1.255")
        self.assertEqual(power.broadcast_for("10.0.5.9", 16), "10.0.255.255")

    def test_first_working_command_wins(self):
        results = [OSError(), type("R", (), {"returncode": 0})()]

        def fake_run(args, timeout=10):
            result = results.pop(0)
            if isinstance(result, Exception):
                raise result
            return result

        with patch.object(power, "_run", side_effect=fake_run):
            power.run_action("lock") if sys.platform.startswith("linux") else None
        with patch.object(power, "_run", side_effect=OSError()):
            with self.assertRaises(power.PowerError):
                power.run_action("lock")


if __name__ == "__main__":
    unittest.main()
