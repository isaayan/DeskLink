import hashlib
import io
import json
import os
import sys
import tarfile
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

import desktop_updates
import server
import updater

PACKAGE = b"new version" * 5000
DIGEST = hashlib.sha256(PACKAGE).hexdigest()
NAME = "DeskLink-Windows-x64-unsigned.exe"
URL = f"https://github.com/isaayan/DeskLink/releases/download/v9.0.0/{NAME}"
SUMS = "https://github.com/isaayan/DeskLink/releases/download/v9.0.0/SHA256SUMS.txt"


def github(digest=DIGEST, listed=DIGEST, **changes):
    release = {"tag_name": "v9.0.0", "draft": False, "prerelease": False, "assets": [
        {"name": NAME, "size": len(PACKAGE), "browser_download_url": URL, "digest": f"sha256:{digest}"},
        {"name": "SHA256SUMS.txt", "size": 1, "browser_download_url": SUMS},
    ], **changes}
    answers = {updater.LATEST_URL: json.dumps(release).encode(), SUMS: f"{listed}  {NAME}\n".encode()}
    return lambda url, limit: answers[url]


class FindTests(unittest.TestCase):
    def test_versions_compare_as_numbers(self):
        self.assertTrue(updater.is_newer("v3.10.0", "3.9.9"))
        for other in ("3.9.9", "3.9.8", "", None, "v4", "4.0.0-beta", "4.0.0.1"):
            self.assertFalse(updater.is_newer(other, "3.9.9"), other)

    def test_every_system_has_its_own_package(self):
        names = updater.package_names
        self.assertEqual(names("win32", "win-amd64")[0], "DeskLink-Windows-x64.exe")
        self.assertEqual(names("win32", "win-arm64")[1], "DeskLink-Windows-arm64-unsigned.exe")
        self.assertEqual(names("darwin", machine="arm64")[1], "DeskLink-macOS-arm64-unsigned.zip")
        self.assertEqual(names("linux", machine="aarch64"), ["DeskLink-Linux-arm64.tar.gz"])

    def test_newer_release_is_found(self):
        found = updater.find_update("3.5.1", [NAME], github())
        self.assertEqual((found.version, found.sha256, found.size), ("9.0.0", DIGEST, len(PACKAGE)))

    def test_nothing_for_current_unfinished_or_foreign_releases(self):
        self.assertIsNone(updater.find_update("9.0.0", [NAME], github()))
        self.assertIsNone(updater.find_update("3.5.1", [NAME], github(assets=[])))
        self.assertIsNone(updater.find_update("3.5.1", [NAME], github(prerelease=True)))
        self.assertIsNone(updater.find_update("3.5.1", ["other.zip"], github()))

    def test_checksums_must_agree(self):
        for answers in (github(digest="0" * 64), github(listed="0" * 64)):
            with self.assertRaises(updater.UpdateError) as caught:
                updater.find_update("3.5.1", [NAME], answers)
            self.assertEqual(caught.exception.code, "checksum")

    def test_only_github_over_https(self):
        self.assertTrue(updater.allowed_url(URL))
        self.assertTrue(updater.allowed_url("https://release-assets.githubusercontent.com/x"))
        for url in ("http://github.com/x", "https://github.com.evil.example/x", "https://evilgithubusercontent.com/x",
                    "file:///C:/x", "https://evil.example/?github.com"):
            self.assertFalse(updater.allowed_url(url), url)


class Folder(unittest.TestCase):
    def setUp(self):
        holder = tempfile.TemporaryDirectory()
        self.addCleanup(holder.cleanup)
        self.root = Path(holder.name).resolve()
        self.data = self.root / "data"


class DownloadTests(Folder):
    release = updater.Release("9.0.0", NAME, URL, len(PACKAGE), DIGEST)

    def test_good_package_is_kept(self):
        parts = []
        path = updater.download(self.release, self.data, parts.append, lambda url: io.BytesIO(PACKAGE))
        self.assertEqual(path.read_bytes(), PACKAGE)
        self.assertEqual(parts[-1], 1)
        # A second time nothing is fetched.
        updater.download(self.release, self.data, opener=mock.Mock(side_effect=AssertionError))

    def test_damaged_short_or_long_packages_leave_nothing(self):
        for body in (b"x" * len(PACKAGE), PACKAGE[:-1], PACKAGE + b"x"):
            with self.assertRaises(updater.UpdateError):
                updater.download(self.release, self.data, opener=lambda url: io.BytesIO(body))
            self.assertEqual(list(self.data.iterdir()), [])


class SwitchTests(Folder):
    def setUp(self):
        super().setUp()
        self.app = self.root / "DeskLink.exe"
        self.app.write_text("old")
        self.fresh = self.root / "DeskLink.desklink-new.exe"
        self.fresh.write_text("new")
        self.started = []

    def start(self, works):
        def launch(app, arguments):
            self.started.append((app.read_text(), arguments))
            if works and app.read_text() == "new":
                updater.report_started(self.data, arguments, "9.0.0")
            return SimpleNamespace(pid=2**31 - 2, poll=lambda: None if works else 1, kill=lambda: None)
        return launch

    def test_new_version_takes_over_once_it_reports(self):
        self.assertTrue(updater.switch(self.app, self.fresh, self.data, "9.0.0", ["--background"], self.start(True), 5))
        self.assertEqual(self.app.read_text(), "new")
        self.assertEqual([content for content, _ in self.started], ["new"])
        self.assertEqual(self.started[0][1][0], "--background")
        updater.clean_up(self.app)
        self.assertEqual([p.name for p in self.root.iterdir() if p.is_file()], ["DeskLink.exe"])

    def test_old_version_returns_when_the_new_one_fails(self):
        self.assertFalse(updater.switch(self.app, self.fresh, self.data, "9.0.0", [], self.start(False), 5))
        self.assertEqual(self.app.read_text(), "old")
        self.assertEqual([content for content, _ in self.started], ["new", "old"])
        self.assertEqual(updater.failed_version(self.data), "9.0.0")

    def test_old_version_returns_when_the_new_one_cannot_be_started(self):
        def launch(app, arguments):
            if app.read_text() == "new":
                raise OSError("blocked")
            self.started.append(app.read_text())
        self.assertFalse(updater.switch(self.app, self.fresh, self.data, "9.0.0", [], launch, 5))
        self.assertEqual((self.app.read_text(), self.started), ("old", ["old"]))

    def test_old_version_returns_once_a_scanner_lets_go(self):
        real, refused = updater.os.replace, []

        def replace(source, target):
            if self.started and len(refused) < 3:
                refused.append(source)
                raise PermissionError("in use")
            real(source, target)
        with mock.patch.object(updater.os, "replace", replace), mock.patch.object(updater.time, "sleep"):
            self.assertFalse(updater.switch(self.app, self.fresh, self.data, "9.0.0", [], self.start(False), 5))
        self.assertEqual((self.app.read_text(), len(refused)), ("old", 3))

    def test_old_version_still_runs_when_it_cannot_be_put_back(self):
        with mock.patch.object(updater, "restore", side_effect=PermissionError("in use")), \
                mock.patch.object(updater, "_patiently", lambda work: work()):
            self.assertFalse(updater.switch(self.app, self.fresh, self.data, "9.0.0", [], self.start(False), 5))
        self.assertEqual([content for content, _ in self.started], ["new", "old"])

    def test_clean_up_leaves_other_files_alone(self):
        mine = self.root / "DeskLink.old.exe"
        mine.write_text("mine")
        updater.clean_up(self.app)
        self.assertTrue(mine.exists())

    def test_missing_new_file_leaves_the_old_app(self):
        self.fresh.unlink()
        with self.assertRaises(updater.UpdateError):
            updater.swap(self.app, self.fresh)
        self.assertEqual(self.app.read_text(), "old")

    def test_only_a_real_token_counts_as_started(self):
        self.assertFalse(updater.report_started(self.data, ["--updated=../x"], "9.0.0"))
        self.assertFalse(updater.report_started(self.data, [], "9.0.0"))


class PrepareTests(Folder):
    def test_windows_package_is_placed_beside_the_app(self):
        app = self.root / "My DeskLink.exe"
        app.write_text("old")
        package = self.root / NAME
        package.write_bytes(PACKAGE)
        with mock.patch.object(updater, "signer", return_value=""):
            fresh = updater.prepare(package, app)
        self.assertEqual((fresh.name, fresh.read_bytes()), ("My DeskLink.desklink-new.exe", PACKAGE))

    def test_a_signed_app_never_becomes_unsigned(self):
        app = self.root / "DeskLink.exe"
        app.write_text("old")
        package = self.root / NAME
        package.write_bytes(PACKAGE)
        with mock.patch.object(updater, "signer", side_effect=lambda path: "CN=A" if path == app else ""):
            with self.assertRaises(updater.UpdateError) as caught:
                updater.prepare(package, app)
        self.assertEqual(caught.exception.code, "signature")
        self.assertFalse((self.root / "DeskLink.desklink-new.exe").exists())

    def archive(self, *names):
        package = self.root / "DeskLink-Linux-x64.tar.gz"
        with tarfile.open(package, "w:gz") as archive:
            for name in names:
                info = tarfile.TarInfo(name)
                info.size, info.mode = 3, 0o755
                archive.addfile(info, io.BytesIO(b"new"))
        return package

    def test_linux_folder_is_unpacked(self):
        app = self.root / "DeskLink"
        app.mkdir()
        with mock.patch.object(updater, "signer", return_value=""):
            fresh = updater.prepare(self.archive("DeskLink/DeskLink", "DeskLink/_internal/lib"), app)
        self.assertEqual((fresh / "DeskLink").read_text(), "new")
        if sys.platform != "win32":
            self.assertTrue(os.access(fresh / "DeskLink", os.X_OK))
        self.assertFalse((self.root / ".desklink-update").exists())

    def test_archives_cannot_write_outside(self):
        app = self.root / "inner" / "DeskLink"
        app.mkdir(parents=True)
        with self.assertRaises(updater.UpdateError):
            updater.prepare(self.archive("../../stolen", "DeskLink/DeskLink"), app)
        self.assertFalse((self.root / "stolen").exists())

    def test_folders_with_other_files_are_left_alone(self):
        app = self.root / "DeskLink"
        (app / "_internal").mkdir(parents=True)
        (app / "DeskLink").write_text("old")
        self.assertTrue(updater.can_replace(app))
        (app / "holiday.jpg").write_text("mine")
        self.assertFalse(updater.can_replace(app))
        self.assertFalse(updater.can_replace(None))
        self.assertFalse(updater.can_replace(Path("/private/var/folders/AppTranslocation/X/DeskLink.app")))


class TimingTests(Folder):
    """Nobody loses a connection to an update they did not ask for."""

    def updates(self, state="withdrawn", auto=True):
        root = SimpleNamespace(state=lambda: state, after=lambda delay, action: None)
        gui = SimpleNamespace(root=root, cfg={"auto_update": auto}, closing=False, language="en")
        with mock.patch.object(updater, "app_path", return_value=self.root / "DeskLink.exe"):
            updates = desktop_updates.Updates(gui, self.data)
        updates.release = DownloadTests.release
        updates.state, updates._unattended, updates.last_look = "ready", True, 10**9
        updates.quiet_since = -10**6
        updates.install = mock.Mock()
        return updates

    def test_installs_when_hidden_and_quiet(self):
        updates = self.updates()
        updates._tick()
        updates.install.assert_called_once()

    def test_waits_for_window_phone_switch_and_permissions(self):
        waiting = [self.updates(state="normal"), self.updates(auto=False), self.updates(), self.updates()]
        waiting[2]._unattended = False
        for updates in waiting[:3]:
            updates._tick()
            updates.install.assert_not_called()
        with mock.patch.object(server.state, "clients", {object()}):
            waiting[3]._tick()
        waiting[3]._tick()  # The phone has only just left.
        waiting[3].install.assert_not_called()

    def test_every_state_has_a_text(self):
        updates = self.updates()
        for state in ("idle", "checking", "current", "available", "manual", "downloading", "ready", "installing"):
            updates.state = state
            self.assertTrue(updates.status_text() and updates.button_text())
        updates.state = "error"
        for code in ("network", "checksum", "package", "folder", "signature", "start"):
            updates.error = code
            self.assertTrue(updates.status_text())


if __name__ == "__main__":
    unittest.main()
