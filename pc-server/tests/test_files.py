import json
import os
import struct
import sys
import tempfile
import time
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import features  # noqa: E402
import files  # noqa: E402


class FileServiceTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        base = Path(self.tmp.name)
        self.shared = base / "shared"
        self.secret = base / "secret"
        (self.shared / "Reports").mkdir(parents=True)
        self.secret.mkdir()
        (self.shared / "Reports" / "budget 2026.xlsx").write_bytes(b"x" * 10)
        (self.shared / "notes.txt").write_text("hello", encoding="utf-8")
        (self.shared / ".hidden").write_text("no", encoding="utf-8")
        (self.secret / "passwords.txt").write_text("nope", encoding="utf-8")
        self.inbox = base / "inbox"
        self.service = files.FileService(
            roots=[{"id": "shared", "name": "Shared", "path": str(self.shared)}],
            inbox=self.inbox,
        )

    def tearDown(self):
        self.tmp.cleanup()

    def test_protected_settings_cannot_be_listed_found_or_fetched(self):
        settings = self.shared / "config.json"
        settings.write_text('{"pin": "1"}', encoding="utf-8")
        self.addCleanup(files._protected.remove, settings.resolve())
        files.protect(settings)
        names = [e["name"] for e in self.service.list_dir("shared", "")["entries"]]
        self.assertNotIn("config.json", names)
        self.assertEqual(self.service.search("config"), [])
        with self.assertRaises(files.FileAccessError):
            self.service.open_for_reading("shared", "config.json")

    def test_lists_folders_first_and_hides_dot_files(self):
        listing = self.service.list_dir("shared", "")
        names = [e["name"] for e in listing["entries"]]
        self.assertEqual(names, ["Reports", "notes.txt"])
        self.assertTrue(listing["entries"][0]["dir"])

    def test_refuses_paths_outside_the_shared_folder(self):
        for bad in ("../secret/passwords.txt", "..", "Reports/../../secret", "C:/Windows", "a/:b"):
            with self.subTest(path=bad):
                with self.assertRaises(files.FileAccessError):
                    self.service.open_for_reading("shared", bad)

    def test_refuses_folders_that_are_not_shared(self):
        with self.assertRaises(files.FileAccessError) as caught:
            self.service.list_dir("secret", "")
        self.assertEqual(caught.exception.code, "not_shared")

    @unittest.skipIf(sys.platform == "win32", "symlinks need admin rights on Windows")
    def test_refuses_links_that_point_outside(self):
        os.symlink(self.secret / "passwords.txt", self.shared / "link.txt")
        with self.assertRaises(files.FileAccessError):
            self.service.open_for_reading("shared", "link.txt")

    def test_switching_file_access_off_blocks_everything(self):
        self.service.enabled = False
        for call in (
            lambda: self.service.list_dir("shared", ""),
            lambda: self.service.recent(),
            lambda: self.service.search("notes"),
            lambda: self.service.start_upload("a.txt", 1),
        ):
            with self.assertRaises(files.FileAccessError):
                call()

    def test_search_matches_every_word_ignoring_case(self):
        found = self.service.search("BUDGET 2026")
        self.assertEqual([e["path"] for e in found], ["Reports/budget 2026.xlsx"])
        self.assertEqual(found[0]["folder"], "Reports")
        self.assertEqual(self.service.search("budget 2025"), [])

    def test_recent_lists_newest_first(self):
        old = time.time() - 3600
        os.utime(self.shared / "notes.txt", (old, old))
        names = [e["name"] for e in self.service.recent()]
        self.assertEqual(names, ["budget 2026.xlsx", "notes.txt"])

    def test_a_received_program_is_marked_and_never_runnable(self):
        upload = self.service.start_upload("setup.exe", 2)
        self.service.write_chunk(upload, b"MZ")
        final = self.service.finish_upload(upload)
        if sys.platform == "win32":
            mark = Path(f"{final}:Zone.Identifier").read_text(encoding="ascii")
            self.assertIn("ZoneId=3", mark)
        else:
            self.assertFalse(os.stat(final).st_mode & 0o111)

    def test_nothing_can_be_sent_into_a_startup_folder(self):
        startup = self.shared / "Startup"
        startup.mkdir()
        files.protect(startup)
        self.addCleanup(files._protected.remove, startup.resolve())
        self.service.roots[0]["write"] = True
        with self.assertRaises(files.FileAccessError):
            self.service.start_upload("run.bat", 1, "shared", "Startup")
        with self.assertRaises(files.FileAccessError):
            self.service.start_upload("run.bat", 1, "shared", "", "Startup")
        self.assertEqual(list(startup.iterdir()), [])

    def test_private_folders_cannot_be_typed_in(self):
        private = self.shared / "AppData" / "Local"
        private.mkdir(parents=True)
        (private / "Login Data").write_text("secret", encoding="utf-8")
        with self.assertRaises(files.FileAccessError):
            self.service.resolve("shared", "AppData/Local/Login Data")

    def test_programs_go_only_to_the_inbox(self):
        self.service.roots[0]["write"] = True
        with self.assertRaises(files.FileAccessError):
            self.service.start_upload("tool.exe", 1, "shared", "")
        with self.assertRaises(files.FileAccessError):
            self.service.start_upload("profile.ps1", 1, "shared", "Reports")
        upload = self.service.start_upload("photo.jpg", 1, "shared", "")
        self.service.abort_upload(upload)
        upload = self.service.start_upload("tool.exe", 1)  # The inbox still takes it
        self.service.abort_upload(upload)

    def test_the_real_startup_folders_are_protected(self):
        for folder in files.autostart_folders():
            self.assertTrue(files.is_protected(folder / "evil.bat"))

    def test_upload_is_saved_under_a_safe_unique_name(self):
        (self.inbox).mkdir()
        (self.inbox / "photo.jpg").write_bytes(b"old")
        upload = self.service.start_upload("../../photo.jpg", 4)
        self.service.write_chunk(upload, b"ab")
        self.service.write_chunk(upload, b"cd")
        final = self.service.finish_upload(upload)
        self.assertEqual(final, self.inbox / "photo (1).jpg")
        self.assertEqual(final.read_bytes(), b"abcd")
        self.assertEqual((self.inbox / "photo.jpg").read_bytes(), b"old")

    def code_of(self, call, *args, **kwargs):
        with self.assertRaises(files.FileAccessError) as caught:
            call(*args, **kwargs)
        return caught.exception.code

    def test_browsing_can_be_switched_off_while_uploads_still_work(self):
        self.service.allow_browse = False
        self.assertEqual(self.service.public_roots(), [])
        self.assertEqual(self.code_of(self.service.list_dir, "shared", ""), "browse_off")
        self.assertEqual(self.code_of(self.service.search, "notes"), "browse_off")
        self.assertEqual(self.code_of(self.service.recent), "browse_off")
        self.assertEqual(self.code_of(self.service.open_for_reading, "shared", "notes.txt"), "browse_off")
        upload = self.service.start_upload("a.txt", 1)
        self.service.write_chunk(upload, b"a")
        self.assertEqual(self.service.finish_upload(upload).parent.resolve(), self.inbox.resolve())

    def test_uploads_can_be_switched_off(self):
        self.service.allow_upload = False
        self.assertEqual(self.code_of(self.service.start_upload, "a.txt", 1), "upload_off")
        self.assertFalse(self.service.permissions()["upload"])

    def test_size_limit_is_chosen_on_the_computer(self):
        self.service.max_bytes = files.SIZE_LIMITS[0]
        self.assertEqual(self.code_of(self.service.start_upload, "big.bin", files.SIZE_LIMITS[0] + 1), "too_large")
        self.assertEqual(self.service.permissions()["max_bytes"], files.SIZE_LIMITS[0])

    def test_risky_files_can_be_blocked(self):
        self.service.block_risky = True
        for name in ("setup.EXE", "run.ps1", "a.tar.bat", "x.lnk"):
            self.assertEqual(self.code_of(self.service.start_upload, name, 1), "blocked_type", name)
        self.service.start_upload("photo.jpg", 1)
        self.service.block_risky = False
        self.service.start_upload("setup.exe", 1)

    def test_phone_saves_into_a_folder_only_when_allowed(self):
        self.assertEqual(self.code_of(self.service.start_upload, "a.txt", 1, "shared", "Reports"), "read_only")
        self.service.roots[0]["write"] = True
        self.assertTrue(self.service.public_roots()[0]["write"])
        upload = self.service.start_upload("a.txt", 1, "shared", "Reports")
        self.service.write_chunk(upload, b"a")
        self.assertEqual(self.service.finish_upload(upload).resolve(), (self.shared / "Reports" / "a.txt").resolve())
        self.assertEqual(self.code_of(self.service.start_upload, "a.txt", 1, "shared", "../../secret"), "bad_path")
        self.assertEqual(self.code_of(self.service.start_upload, "a.txt", 1, "shared", "notes.txt"), "not_folder")
        self.service.allow_upload = False
        self.assertFalse(self.service.public_roots()[0]["write"])

    def test_a_sent_folder_keeps_its_inner_folders_inside_the_target(self):
        upload = self.service.start_upload("a.txt", 1, subdir="Trip/Day 1")
        self.service.write_chunk(upload, b"a")
        final = self.service.finish_upload(upload)
        self.assertEqual(final.resolve(), (self.inbox / "Trip" / "Day 1" / "a.txt").resolve())
        for bad in ("../x", "Trip/../../x", "a/./b", "C:/x", "/".join(["d"] * 17), 5):
            self.assertEqual(self.code_of(self.service.start_upload, "a.txt", 1, subdir=bad), "bad_path", bad)
        (self.inbox / "file.txt").write_text("x")
        self.assertEqual(self.code_of(self.service.start_upload, "a.txt", 1, subdir="file.txt"), "bad_path")

    def test_a_sent_folder_cannot_follow_a_link_out(self):
        self.inbox.mkdir(exist_ok=True)
        try:
            os.symlink(self.secret, self.inbox / "out", target_is_directory=True)
        except (OSError, NotImplementedError):
            self.skipTest("cannot make links here")
        self.assertEqual(self.code_of(self.service.start_upload, "a.txt", 1, subdir="out"), "bad_path")
        self.assertEqual(list(self.secret.iterdir()), [self.secret / "passwords.txt"])

    def test_file_settings_survive_a_round_trip_and_drop_junk(self):
        self.service.roots[0]["write"] = True
        self.service.allow_browse = False
        self.service.block_risky = True
        self.service.max_bytes = files.SIZE_LIMITS[1]
        saved = json.loads(json.dumps(self.service.to_config()))
        again = files.FileService()
        again.apply_config(saved)
        self.assertEqual(again.roots[0]["write"], True)
        self.assertEqual((again.allow_browse, again.allow_upload, again.block_risky), (False, True, True))
        self.assertEqual(again.max_bytes, files.SIZE_LIMITS[1])
        self.assertEqual(again.inbox.resolve(), self.inbox.resolve())
        junk = files.FileService()
        junk.apply_config({"browse": "no", "upload": 0, "max_bytes": 10**15, "inbox": 5, "roots": "x"})
        self.assertEqual((junk.allow_browse, junk.allow_upload), (True, True))
        self.assertIn(junk.max_bytes, files.SIZE_LIMITS)
        junk.apply_config({"max_bytes": float(files.SIZE_LIMITS[0]), "inbox": "\\\\server\\share"})
        self.assertIs(type(junk.max_bytes), int)
        self.assertEqual(junk.inbox, files.inbox_dir())

    def test_upload_rejects_extra_bytes_and_cleans_up(self):
        upload = self.service.start_upload("a.txt", 2)
        with self.assertRaises(files.FileAccessError):
            self.service.write_chunk(upload, b"abc")
        self.service.abort_upload(upload)
        self.assertEqual(list(self.inbox.iterdir()), [])

    def test_unfinished_upload_is_not_kept(self):
        upload = self.service.start_upload("a.txt", 5)
        self.service.write_chunk(upload, b"ab")
        with self.assertRaises(files.FileAccessError):
            self.service.finish_upload(upload)
        self.assertEqual(list(self.inbox.iterdir()), [])

    def test_upload_refuses_files_that_do_not_fit(self):
        with mock.patch.object(files.shutil, "disk_usage", return_value=mock.Mock(free=10)):
            with self.assertRaises(files.FileAccessError) as caught:
                self.service.start_upload("big.bin", 1000)
        self.assertEqual(caught.exception.code, "disk_full")

    def test_safe_name_removes_paths_and_reserved_names(self):
        self.assertEqual(files.safe_name("..\\..\\evil.exe"), "evil.exe")
        self.assertEqual(files.safe_name("CON.txt"), "file.txt")
        self.assertEqual(files.safe_name('a<b>:c?.txt'), "abc.txt")
        self.assertEqual(files.safe_name("   "), "file")

    def test_offered_files_can_be_fetched_by_token_only(self):
        offer = self.service.offer(self.shared / "notes.txt")
        path, size = self.service.open_for_reading("outbox", offer["token"])
        self.assertEqual((path.name, size), ("notes.txt", 5))
        with self.assertRaises(files.FileAccessError):
            self.service.open_for_reading("outbox", "guess")

    def test_uploads_running_together_cannot_overfill_the_disk(self):
        free = mock.Mock(free=files.MAX_FILE_BYTES // 2 + 300 * 1024**2)
        with mock.patch.object(files.shutil, "disk_usage", return_value=free):
            first = self.service.start_upload("one.bin", files.MAX_FILE_BYTES // 4)
            second = self.service.start_upload("two.bin", files.MAX_FILE_BYTES // 4)
            with self.assertRaises(files.FileAccessError):
                self.service.start_upload("three.bin", files.MAX_FILE_BYTES // 4)
            self.service.abort_upload(first)
            third = self.service.start_upload("three.bin", files.MAX_FILE_BYTES // 4)
        for upload in (second, third):
            self.service.abort_upload(upload)
        self.assertEqual(self.service._reserved, 0)

    def test_safe_name_drops_invisible_direction_marks(self):
        self.assertEqual(files.safe_name("photo\u202egpj.exe"), "photogpj.exe")
        self.assertEqual(files.safe_name("con .txt"), "file.txt")

    def test_hidden_files_cannot_be_fetched_by_name(self):
        with self.assertRaises(files.FileAccessError):
            self.service.open_for_reading("shared", ".hidden")

    def test_offered_files_stop_when_file_access_is_off(self):
        offer = self.service.offer(self.shared / "notes.txt")
        self.service.enabled = False
        with self.assertRaises(files.FileAccessError):
            self.service.open_for_reading("outbox", offer["token"])

    def test_clean_roots_drops_bad_entries(self):
        roots = files.clean_roots([
            {"id": "ok", "path": str(self.shared)},
            {"id": "ok", "path": str(self.shared)},
            {"id": "Bad Id", "path": str(self.shared)},
            {"id": "rel", "path": "relative/path"},
            "nope",
        ])
        self.assertEqual([r["id"] for r in roots], ["ok"])


class FeatureProtocolTest(unittest.TestCase):
    def test_chunks_carry_their_transfer_id(self):
        packed = features.pack(features.UPLOAD_TAG, 7, b"data")
        self.assertEqual(features.unpack(packed), (b"DLU1", 7, b"data"))
        self.assertEqual(packed[4:8], struct.pack(">I", 7))

    def test_transfer_ids_must_be_positive_numbers(self):
        self.assertEqual(features.transfer_id("5"), 5)
        for bad in (0, -1, "x", None, 2**31):
            self.assertIsNone(features.transfer_id(bad))

    def test_only_upload_steps_wait_in_line(self):
        self.assertTrue(features.must_wait({"type": "fs_put_end"}))
        self.assertFalse(features.must_wait({"type": "fs_recent"}))
        self.assertTrue(features.owns({"type": "power"}))
        self.assertFalse(features.owns({"type": "click"}))


if __name__ == "__main__":
    unittest.main()
