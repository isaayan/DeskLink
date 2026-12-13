import tempfile
import time
import unittest
from pathlib import Path
from unittest.mock import patch

from fastapi.testclient import TestClient

import desktop_background
import files
import server


class ReceivedFilesTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        base = Path(self.tmp.name).resolve()
        self.shared = base / "shared"
        self.shared.mkdir()
        self.inbox = base / "inbox"
        self.service = files.FileService(
            roots=[{"id": "shared", "name": "Shared", "path": str(self.shared), "write": True},
                   {"id": "ro", "name": "Read only", "path": str(base), "write": False}],
            inbox=self.inbox,
        )

    def tearDown(self):
        self.tmp.cleanup()

    def test_received_files_go_to_a_folder_on_the_desktop_by_default(self):
        self.assertEqual(files.inbox_dir(), files.known_folder("desktop") / "DeskLink")

    def test_new_installs_may_save_into_desktop_and_documents_but_not_downloads(self):
        writable = {root["id"]: root.get("write") for root in files.default_roots()}
        for key, value in writable.items():
            self.assertEqual(value, key != "downloads")

    def test_each_received_file_is_listed_newest_first_and_kept(self):
        history = Path(self.tmp.name) / "received.json"
        self.service.load_history(history)
        for name in ("a.jpg", "b.pdf"):
            upload = self.service.start_upload(name, 3)
            self.service.write_chunk(upload, b"abc")
            final = self.service.finish_upload(upload)
            self.service.record_received(final, 3, "iPhone")
        items = self.service.received()
        self.assertEqual([Path(i["path"]).name for i in items], ["b.pdf", "a.jpg"])
        self.assertEqual(items[0]["device"], "iPhone")
        again = files.FileService(roots=[], inbox=self.inbox)
        again.load_history(history)
        self.assertEqual(len(again.received()), 2)
        again.clear_history()
        self.assertEqual(again.received(), [])

    def test_history_file_with_junk_is_ignored(self):
        history = Path(self.tmp.name) / "received.json"
        history.write_text('[1, {"path": 5}, {"path": "C:/x.txt", "size": 2}]', encoding="utf-8")
        self.service.load_history(history)
        self.assertEqual([i["path"] for i in self.service.received()], ["C:/x.txt"])

    def test_phone_can_make_a_folder_where_it_may_write(self):
        made = self.service.make_folder("shared", "", "Resimlerim")
        self.assertEqual(made["path"], "Resimlerim")
        self.assertTrue((self.shared / "Resimlerim").is_dir())
        inner = self.service.make_folder("shared", "Resimlerim", "2026")
        self.assertEqual(inner["path"], "Resimlerim/2026")
        upload = self.service.start_upload("photo.jpg", 1, "shared", "Resimlerim/2026")
        self.service.write_chunk(upload, b"x")
        self.assertEqual(self.service.finish_upload(upload), self.shared / "Resimlerim" / "2026" / "photo.jpg")

    def test_new_folders_cannot_escape_or_hide(self):
        for name in ("..", ".secret", "", "a" * 200, None, 5):
            with self.assertRaises(files.FileAccessError):
                self.service.make_folder("shared", "", name)
        made = self.service.make_folder("shared", "", "a/../../evil")
        self.assertNotIn("/", made["name"])
        self.assertFalse((Path(self.tmp.name).parent / "evil").exists())
        with self.assertRaises(files.FileAccessError):
            self.service.make_folder("ro", "", "nope")
        with self.assertRaises(files.FileAccessError):
            self.service.make_folder("", "", "inbox")
        self.service.allow_upload = False
        with self.assertRaises(files.FileAccessError):
            self.service.make_folder("shared", "", "off")


class DoubleClickTests(unittest.TestCase):
    def setUp(self):
        server._last_click.update(button="", time=0.0, x=None, y=None)

    tearDown = setUp

    def test_second_quick_click_at_one_spot_is_the_second_of_a_pair(self):
        msg = {"type": "click", "x": 0.5, "y": 0.5}
        self.assertFalse(server._second_click("left", msg))
        self.assertTrue(server._second_click("left", msg))
        # A third click starts a new pair.
        self.assertFalse(server._second_click("left", msg))

    def test_far_slow_or_other_button_clicks_stay_single(self):
        self.assertFalse(server._second_click("left", {"x": 0.1, "y": 0.1}))
        self.assertFalse(server._second_click("left", {"x": 0.9, "y": 0.9}))
        self.assertFalse(server._second_click("right", {"x": 0.9, "y": 0.9}))
        server._last_click["time"] = time.monotonic() - 2
        self.assertFalse(server._second_click("right", {"x": 0.9, "y": 0.9}))

    def test_bad_coordinates_do_not_crash(self):
        self.assertFalse(server._second_click("left", {"x": "nan?", "y": None}))

    def test_pair_reaches_the_input_controller(self):
        mon = server.state.current_monitor_rect()
        # A fixed clock: a slow test machine must not turn the pair into two single clicks.
        with patch.object(server.ic, "mouse_button") as mouse_button, patch.object(server.ic, "move_abs"), \
                patch.object(server, "_make_cursor_msg"), patch.object(server.time, "monotonic", return_value=100.0):
            server._handle_mouse_button("click", {"type": "click", "x": 0.3, "y": 0.3}, mon)
            server._handle_mouse_button("click", {"type": "click", "x": 0.3, "y": 0.3}, mon)
        self.assertEqual([c.args[1] for c in mouse_button.call_args_list], ["click", "click2"])


class BackgroundTests(unittest.TestCase):
    def test_running_from_source_never_registers_itself(self):
        self.assertIsNone(desktop_background.launch_command())
        self.assertFalse(desktop_background.set_autostart(True))

    def test_frozen_app_starts_hidden(self):
        with patch.object(desktop_background.sys, "frozen", True, create=True), \
                patch.object(desktop_background.sys, "platform", "win32"), \
                patch.object(desktop_background.sys, "executable", r"C:\Apps\DeskLink.exe"):
            command = desktop_background.launch_command()
        self.assertEqual(command[-1], desktop_background.BACKGROUND_FLAG)
        self.assertTrue(command[0].endswith("DeskLink.exe"))

    def test_linux_autostart_entry_quotes_paths(self):
        self.assertEqual(desktop_background._desktop_quote("/opt/Desk Link/x"), '"/opt/Desk Link/x"')
        self.assertEqual(desktop_background._desktop_quote("/opt/x"), "/opt/x")

    def test_only_this_computer_can_bring_the_window_back(self):
        shown = []
        server.state.on_show_window = lambda: shown.append(True)
        self.addCleanup(setattr, server.state, "on_show_window", None)
        outside = TestClient(server.app)
        self.assertEqual(outside.post("/api/local/show").status_code, 404)
        here = TestClient(server.app, client=("127.0.0.1", 50000))
        local = {"host": "127.0.0.1:8765"}
        # Web pages always send an Origin with a POST, so they are refused.
        self.assertEqual(here.post("/api/local/show", headers={**local, "origin": "https://evil.example"}).status_code, 404)
        self.assertEqual(here.post("/api/local/show", headers=local).status_code, 204)
        self.assertEqual(shown, [True])


if __name__ == "__main__":
    unittest.main()
