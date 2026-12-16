"""Update the packaged app from DeskLink's GitHub releases.

A download comes only from GitHub over HTTPS and is used only when its SHA-256 matches both the
release's checksum list and the one GitHub itself shows. The running app steps aside for the new
one and waits until it has started; when it does not, the old version is put back.
"""

import ctypes
import hashlib
import json
import logging
import os
import platform
import re
import shutil
import subprocess
import sys
import sysconfig
import tarfile
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Callable, List, Optional, Tuple
from urllib.parse import urlsplit
from urllib.request import HTTPRedirectHandler, Request, build_opener

logger = logging.getLogger("desklink.updater")

REPO = "isaayan/DeskLink"
LATEST_URL = f"https://api.github.com/repos/{REPO}/releases/latest"
RELEASES_PAGE = f"https://github.com/{REPO}/releases/latest"
CHECKSUMS = "SHA256SUMS.txt"
STARTED_FLAG = "--updated="
MAX_PACKAGE = 600 * 1024 * 1024
START_SECONDS = 120  # A first start can be slow: the virus scanner reads the whole new file.


class UpdateError(Exception):
    """code: network, checksum, package, folder, signature or start."""

    def __init__(self, code: str, detail: str = "") -> None:
        super().__init__(detail or code)
        self.code = code


@dataclass(frozen=True)
class Release:
    version: str
    name: str
    url: str
    size: int
    sha256: str


def parse_version(text: object) -> Optional[Tuple[int, int, int]]:
    match = re.fullmatch(r"v?(\d{1,4})\.(\d{1,4})\.(\d{1,4})", str(text or "").strip())
    return tuple(int(part) for part in match.groups()) if match else None


def is_newer(candidate: object, current: object) -> bool:
    new, old = parse_version(candidate), parse_version(current)
    return bool(new and old and new > old)


def package_names(system: str = sys.platform, build: str = "", machine: str = "") -> List[str]:
    """This computer's package in a release, signed first."""
    if system == "win32":
        # The architecture this app was built for, which can differ from the computer's.
        arch = "arm64" if (build or sysconfig.get_platform()) == "win-arm64" else "x64"
        return [f"DeskLink-Windows-{arch}.exe", f"DeskLink-Windows-{arch}-unsigned.exe"]
    arch = "arm64" if (machine or platform.machine()).lower() in ("arm64", "aarch64") else "x64"
    if system == "darwin":
        return [f"DeskLink-macOS-{arch}.zip", f"DeskLink-macOS-{arch}-unsigned.zip"]
    return [f"DeskLink-Linux-{arch}.tar.gz"]


# ----- Talking to GitHub -----
def allowed_url(url: str) -> bool:
    parts = urlsplit(url)
    host = parts.hostname or ""
    return parts.scheme == "https" and (
        host in ("github.com", "api.github.com") or host.endswith(".githubusercontent.com"))


class _GitHubOnly(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        if not allowed_url(newurl):
            raise UpdateError("network", "redirected away from GitHub")
        return super().redirect_request(req, fp, code, msg, headers, newurl)


def _open(url: str, timeout: float = 20):
    if not allowed_url(url):
        raise UpdateError("network", "not a GitHub address")
    request = Request(url, headers={"User-Agent": "DeskLink", "Accept": "*/*"})
    return build_opener(_GitHubOnly()).open(request, timeout=timeout)


def _read(url: str, limit: int) -> bytes:
    try:
        with _open(url) as response:
            data = response.read(limit + 1)
    except (OSError, ValueError) as exc:  # URLError is an OSError.
        raise UpdateError("network", str(exc)) from exc
    if len(data) > limit:
        raise UpdateError("network", "answer too large")
    return data


def checksum_for(text: str, name: str) -> str:
    for line in text.splitlines():
        match = re.fullmatch(r"([0-9a-fA-F]{64})\s+\*?(.+)", line.strip())
        if match and match.group(2) == name:
            return match.group(1).lower()
    return ""


def find_update(current: str, names: Optional[List[str]] = None,
                read: Callable[[str, int], bytes] = _read) -> Optional[Release]:
    """The newest release when it is newer than this app and has a package for this computer."""
    try:
        data = json.loads(read(LATEST_URL, 2 * 1024 * 1024).decode("utf-8"))
    except ValueError as exc:
        raise UpdateError("network", "unreadable answer") from exc
    if not isinstance(data, dict) or data.get("draft") or data.get("prerelease"):
        return None
    if not is_newer(data.get("tag_name"), current):
        return None
    assets = {a.get("name"): a for a in data.get("assets") or [] if isinstance(a, dict)}
    asset = next((assets[name] for name in names or package_names() if name in assets), None)
    sums = assets.get(CHECKSUMS)
    if not asset or not sums:
        return None  # Still being uploaded: the next check finds it.
    digest = checksum_for(read(str(sums.get("browser_download_url")), 64 * 1024).decode("utf-8", "replace"),
                          asset["name"])
    shown = str(asset.get("digest") or "")
    if not digest or (shown and shown.lower() != f"sha256:{digest}"):
        raise UpdateError("checksum", "the release's checksums do not agree")
    size = asset.get("size")
    url = str(asset.get("browser_download_url"))
    if not isinstance(size, int) or not 0 < size <= MAX_PACKAGE or not allowed_url(url):
        raise UpdateError("package", "unexpected package")
    version = ".".join(str(part) for part in parse_version(data["tag_name"]))
    return Release(version, asset["name"], url, size, digest)


def file_sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def download(release: Release, folder: Path, progress: Callable[[float], None] = lambda part: None,
             opener: Callable = _open) -> Path:
    """Fetch the package into folder. Returns only when size and checksum are right."""
    folder.mkdir(parents=True, exist_ok=True)
    target = folder / release.name
    if target.is_file() and target.stat().st_size == release.size and file_sha256(target) == release.sha256:
        return target
    partial = folder / (release.name + ".part")
    digest, received = hashlib.sha256(), 0
    try:
        with opener(release.url) as response, open(partial, "wb") as output:
            while True:
                block = response.read(256 * 1024)
                if not block:
                    break
                received += len(block)
                if received > release.size:
                    raise UpdateError("checksum", "larger than announced")
                digest.update(block)
                output.write(block)
                progress(received / release.size)
        if received != release.size or digest.hexdigest() != release.sha256:
            raise UpdateError("checksum", "the download is damaged")
        os.replace(partial, target)
    except (OSError, ValueError) as exc:
        raise UpdateError("network", str(exc)) from exc
    finally:
        partial.unlink(missing_ok=True)
    return target


# ----- The installed app -----
def app_path(executable: Optional[str] = None) -> Optional[Path]:
    """What an update replaces: the .exe, DeskLink.app, or the DeskLink folder on Linux."""
    if executable is None:
        if not getattr(sys, "frozen", False):
            return None
        executable = sys.executable
    exe = Path(executable).resolve()
    if sys.platform == "win32":
        return exe
    if sys.platform == "darwin":
        return next((parent for parent in exe.parents if parent.suffix == ".app"), None)
    return exe.parent


def can_replace(app: Optional[Path]) -> bool:
    """Is the app somewhere this user may change, and nothing of theirs is inside it?"""
    if app is None or "AppTranslocation" in app.parts:
        return False  # macOS runs a fresh download from a read-only copy until it is moved.
    if app.is_dir() and app.suffix != ".app":
        if {item.name for item in app.iterdir()} - {"DeskLink", "_internal"}:
            return False  # Someone keeps other files in the folder; replacing it would take them away.
    probe = app.parent / f".desklink-{os.getpid()}"
    try:
        probe.mkdir()
        probe.rmdir()
    except OSError:
        return False
    return True


def signer(app: Path) -> str:
    """Who signed this app, or "" when it is unsigned. Linux packages are never signed."""
    try:
        if sys.platform == "win32":
            script = ("$s = Get-AuthenticodeSignature -LiteralPath $env:DESKLINK_FILE; "
                      "if ($s.Status -eq 'Valid') { $s.SignerCertificate.Subject }")
            result = subprocess.run(
                ["powershell.exe", "-NoProfile", "-NonInteractive", "-Command", script],
                env={**os.environ, "DESKLINK_FILE": str(app)}, capture_output=True, text=True, timeout=60,
                creationflags=subprocess.CREATE_NO_WINDOW)
            return result.stdout.strip()
        if sys.platform == "darwin":
            valid = subprocess.run(["/usr/bin/codesign", "--verify", "--deep", "--strict", str(app)],
                                   capture_output=True, timeout=120).returncode == 0
            shown = subprocess.run(["/usr/bin/codesign", "-dv", str(app)], capture_output=True, text=True, timeout=30)
            match = re.search(r"^TeamIdentifier=([A-Z0-9]{10})$", shown.stderr, re.MULTILINE)
            return match.group(1) if valid and match else ""
    except (OSError, subprocess.SubprocessError):
        logger.exception("Could not read the signature")
    return ""


def unattended_allowed(app: Optional[Path]) -> bool:
    """May an update go in with nobody at the computer?

    macOS ties screen recording and accessibility to the signature. An app without a developer
    signature loses both with every new build, and a remote user could no longer get in.
    """
    return sys.platform != "darwin" or bool(app and signer(app))


def _remove(path: Path) -> None:
    if path.is_dir() and not path.is_symlink():
        shutil.rmtree(path, ignore_errors=True)
    else:
        path.unlink(missing_ok=True)


# Names nobody else uses, because clean_up deletes them.
OLD = ".desklink-old"
NEW = ".desklink-new"


def _beside(app: Path, ending: str) -> Path:
    # Windows and macOS read a signature only from something that still ends in .exe or .app.
    if app.suffix.lower() in (".exe", ".app"):
        return app.with_name(app.stem + ending + app.suffix)
    return app.with_name(app.name + ending)


def prepare(package: Path, app: Path) -> Path:
    """Put the new version next to the current one, so the switch itself is only a rename."""
    fresh = _beside(app, NEW)
    unpacked = app.parent / ".desklink-update"
    try:
        _remove(fresh)
        _remove(unpacked)
        if package.name.endswith(".exe"):
            shutil.copyfile(package, fresh)
        else:
            unpacked.mkdir()
            if package.name.endswith(".zip"):
                # ditto keeps the links and signature inside the app; zipfile would break both.
                subprocess.run(["/usr/bin/ditto", "-x", "-k", str(package), str(unpacked)],
                               check=True, capture_output=True, timeout=300)
                found = unpacked / "DeskLink.app"
            else:
                with tarfile.open(package) as archive:
                    archive.extractall(unpacked, filter="data")
                found = unpacked / "DeskLink"
            if not program(found).is_file():
                raise UpdateError("package", "the app is not in the package")
            os.replace(found, fresh)
    except (OSError, tarfile.TarError, subprocess.SubprocessError) as exc:
        _remove(fresh)
        raise UpdateError("folder", str(exc)) from exc
    finally:
        _remove(unpacked)
    current = signer(app)
    if current and signer(fresh) != current:
        _remove(fresh)
        raise UpdateError("signature", "the new version is not signed by the same publisher")
    return fresh


def swap(app: Path, fresh: Path) -> Path:
    """Put fresh in place of app. Returns where the old version waits."""
    old = _beside(app, OLD)
    try:
        _remove(old)
        os.replace(app, old)
    except OSError as exc:
        raise UpdateError("folder", str(exc)) from exc
    try:
        os.replace(fresh, app)
    except OSError as exc:
        _patiently(lambda: os.replace(old, app))
        raise UpdateError("folder", str(exc)) from exc
    return old


def _patiently(work: Callable[[], None], seconds: float = 20) -> None:
    """Virus scanners and programs that are still closing hold files for a moment: keep trying."""
    deadline = time.monotonic() + seconds
    while True:
        try:
            return work()
        except OSError:
            if time.monotonic() >= deadline:
                raise
            time.sleep(0.5)


def restore(app: Path, old: Path) -> None:
    broken = _beside(app, NEW)
    if not old.exists():
        return
    _remove(broken)
    if app.exists():
        os.replace(app, broken)
    os.replace(old, app)
    try:
        _remove(broken)
    except OSError:
        pass  # The old version is back; clean_up removes the rest later.


def clean_up(app: Optional[Path]) -> None:
    """Remove what an earlier update left behind. The old version may still be closing: try again later."""
    if app is None:
        return
    for ending in (OLD, NEW):
        try:
            _remove(_beside(app, ending))
        except OSError:
            pass


# ----- Starting the new version -----
def program(app: Path) -> Path:
    if app.suffix == ".app":
        return app / "Contents" / "MacOS" / "DeskLink"
    return app / "DeskLink" if app.is_dir() else app


def clean_environment() -> dict:
    """The environment without what the packaged app set for itself."""
    env = {k: v for k, v in os.environ.items() if not k.startswith(("_PYI_", "_MEIPASS"))}
    for key in ("TCL_LIBRARY", "TK_LIBRARY", "SSL_CERT_FILE"):
        bundled = getattr(sys, "_MEIPASS", "")
        if bundled and env.get(key, "").startswith(bundled):
            del env[key]
    for key in ("LD_LIBRARY_PATH", "DYLD_LIBRARY_PATH"):
        original = env.pop(key + "_ORIG", None)
        if original is not None:
            env[key] = original
        elif getattr(sys, "frozen", False):
            env.pop(key, None)
    env["PYINSTALLER_RESET_ENVIRONMENT"] = "1"
    return env


def launch(app: Path, arguments: List[str]) -> subprocess.Popen:
    if sys.platform == "darwin":
        return subprocess.Popen(["/usr/bin/open", "-n", str(app), "--args", *arguments], env=clean_environment())
    options = {"start_new_session": True}
    if sys.platform == "win32":
        ctypes.windll.kernel32.SetDllDirectoryW(None)  # Or the new app would look in this one's folder.
        options = {"creationflags": subprocess.CREATE_NEW_PROCESS_GROUP}
    return subprocess.Popen([str(program(app)), *arguments], env=clean_environment(), cwd=str(app.parent), **options)


def _stop(process: subprocess.Popen, token: str) -> None:
    """End a new version that never became ready, with everything it started."""
    if sys.platform == "win32":
        subprocess.run(["taskkill", "/PID", str(process.pid), "/T", "/F"], capture_output=True,
                       creationflags=subprocess.CREATE_NO_WINDOW)
    elif sys.platform == "darwin":
        # "open" has already ended. Only the new version was started with this token.
        subprocess.run(["/usr/bin/pkill", "-KILL", "-f", "--", STARTED_FLAG + token], capture_output=True)
    elif process.poll() is None:
        process.kill()


def report_started(folder: Path, arguments: List[str], version: str) -> bool:
    """The new version calls this once it works, so the old one can leave."""
    token = next((a[len(STARTED_FLAG):] for a in arguments if a.startswith(STARTED_FLAG)), "")
    if not re.fullmatch(r"[0-9a-f]{32}", token):
        return False
    folder.mkdir(parents=True, exist_ok=True)
    (folder / "started.json").write_text(json.dumps({"token": token, "version": version}), encoding="utf-8")
    return True


def _has_started(folder: Path, token: str) -> bool:
    try:
        return json.loads((folder / "started.json").read_text(encoding="utf-8")).get("token") == token
    except (OSError, ValueError, AttributeError):
        return False


def failed_version(folder: Path) -> str:
    try:
        return (folder / "failed.txt").read_text(encoding="utf-8").strip()
    except OSError:
        return ""


def switch(app: Path, fresh: Path, folder: Path, version: str, arguments: List[str],
           start: Callable = launch, seconds: float = START_SECONDS) -> bool:
    """Swap, start the new version and wait for it. On failure the old one is back and running.

    The caller has already closed this app's server, so the new version can use its port.
    """
    token = os.urandom(16).hex()
    process = None
    old = None
    try:
        old = swap(app, fresh)
        process = start(app, [*arguments, STARTED_FLAG + token])
        deadline = time.monotonic() + seconds
        while time.monotonic() < deadline:
            if _has_started(folder, token):
                (folder / "failed.txt").unlink(missing_ok=True)
                return True
            # "open" on macOS ends at once; elsewhere an early exit means the app crashed.
            if sys.platform != "darwin" and process.poll() is not None:
                break
            time.sleep(0.3)
        raise UpdateError("start", "the new version did not start")
    except (UpdateError, OSError):
        logger.exception("Update to %s failed; going back", version)
        folder.mkdir(parents=True, exist_ok=True)
        (folder / "failed.txt").write_text(version, encoding="utf-8")
        if process is not None:
            _stop(process, token)
        if old is not None:
            try:
                _patiently(lambda: restore(app, old))
            except OSError:
                logger.exception("The old version could not be put back; it runs from %s", old)
                app = old if old.exists() else app
        start(app, arguments)
        return False
