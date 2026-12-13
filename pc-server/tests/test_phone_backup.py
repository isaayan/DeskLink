"""Phone backups: one folder per phone, one per month, and nothing is copied twice."""

import tempfile
import time
import unittest
from pathlib import Path

import files


class PhoneBackupTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.base = Path(self.tmp.name).resolve()
        self.service = files.FileService(roots=[], inbox=self.base / "inbox")
        self.service.backup = self.base / "backup"

    def tearDown(self):
        self.tmp.cleanup()

    def send(self, name, body, key, taken, device="Ayşe's phone"):
        upload = self.service.start_backup(name, len(body), device, taken, key)
        self.service.write_chunk(upload, body)
        final = self.service.finish_upload(upload)
        self.service.remember_backup(upload)
        return final

    def test_backups_go_to_pictures_by_default(self):
        self.assertEqual(files.backup_dir(), files.known_folder("pictures") / "DeskLink Backup")

    def test_a_photo_lands_in_the_phone_and_month_folder(self):
        taken = time.mktime((2026, 7, 14, 12, 0, 0, 0, 0, -1))
        final = self.send("IMG_0001.jpg", b"photo", "media:1:5", taken)
        self.assertEqual(final.parent, self.service.backup / "Ayşe's phone" / "2026-07")
        self.assertEqual(final.read_bytes(), b"photo")

    def test_only_photos_the_computer_does_not_have_are_asked_for(self):
        taken = time.mktime((2026, 7, 14, 12, 0, 0, 0, 0, -1))
        self.send("IMG_0001.jpg", b"photo", "media:1:5", taken)
        missing = self.service.backup_missing("Ayşe's phone", [
            {"key": "media:1:5", "name": "IMG_0001.jpg", "size": 5, "taken": taken},
            {"key": "media:2:9", "name": "IMG_0002.jpg", "size": 9, "taken": taken},
        ])
        self.assertEqual(missing, ["media:2:9"])

    def test_a_file_already_there_is_not_sent_again_even_without_the_list(self):
        taken = time.mktime((2026, 7, 14, 12, 0, 0, 0, 0, -1))
        self.send("IMG_0001.jpg", b"photo", "media:1:5", taken)
        (self.service.backup / "Ayşe's phone" / files.BACKUP_INDEX).unlink()
        missing = self.service.backup_missing("Ayşe's phone", [
            {"key": "pick:IMG_0001.jpg:5", "name": "IMG_0001.jpg", "size": 5, "taken": taken},
        ])
        self.assertEqual(missing, [])

    def test_phone_names_and_dates_cannot_leave_the_backup_folder(self):
        final = self.send("..\\..\\evil.jpg", b"x", "k1", "not a date", device="../../outside")
        self.assertTrue(final.resolve().is_relative_to(self.service.backup.resolve()))
        final = self.send("a.jpg", b"x", "k2", 1e20, device=".hidden")
        self.assertTrue(final.resolve().is_relative_to(self.service.backup.resolve()))
        self.assertFalse(final.parent.parent.name.startswith("."))

    def test_programs_are_never_backed_up(self):
        with self.assertRaises(files.FileAccessError) as caught:
            self.service.start_backup("setup.exe", 10, "phone", time.time(), "k")
        self.assertEqual(caught.exception.code, "blocked_type")

    def test_backups_stop_when_uploads_are_off(self):
        self.service.allow_upload = False
        with self.assertRaises(files.FileAccessError):
            self.service.start_backup("a.jpg", 1, "phone", time.time(), "k")
        with self.assertRaises(files.FileAccessError):
            self.service.backup_missing("phone", [])

    def test_a_bad_check_list_is_refused(self):
        for bad in ("x", None, [{}] * (files.MAX_BACKUP_CHECK + 1)):
            with self.assertRaises(files.FileAccessError):
                self.service.backup_missing("phone", bad)


if __name__ == "__main__":
    unittest.main()
