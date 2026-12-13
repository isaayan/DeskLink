"""Let a connected phone browse, fetch and send files.

Phones see only the folders the user shared. A file is named by the id of its
shared folder plus a path inside it, and every path is resolved and checked
before use, so "..", links and absolute paths cannot reach anything else.
"""

import os
import re
import secrets
import shutil
import subprocess
import sys
import threading
import time
import unicodedata
import json
from collections import deque
from dataclasses import dataclass, field
from pathlib import Path
from typing import Dict, Iterator, List, Optional, Tuple

MAX_FILE_BYTES = 4 * 1024**3
# Size limits a user can pick for one file, in bytes. The last is the most DeskLink allows.
SIZE_LIMITS = (100 * 1024**2, 1024**3, MAX_FILE_BYTES)
# Programs and scripts. Refused from the phone when the user asks for it, since a file
# that runs when opened is the usual way to plant something on a computer.
RISKY_EXTENSIONS = {
    ".exe", ".msi", ".msix", ".bat", ".cmd", ".com", ".scr", ".pif", ".cpl", ".ps1", ".psm1",
    ".vbs", ".vbe", ".js", ".jse", ".wsf", ".wsh", ".hta", ".lnk", ".url", ".reg", ".jar",
    ".dll", ".sys", ".app", ".command", ".sh", ".appimage", ".deb", ".rpm",
    ".py", ".pyw", ".pl", ".rb", ".ps2", ".msc", ".msp", ".mst", ".scf", ".chm", ".inf", ".vb",
    ".wsc", ".application", ".appref-ms", ".gadget", ".jnlp", ".theme", ".library-ms",
    ".search-ms", ".settingcontent-ms", ".xll", ".iso", ".img", ".vhd", ".vhdx", ".apk",
    ".dmg", ".pkg", ".docm", ".xlsm", ".pptm", ".dotm", ".xltm",
}
CHUNK_BYTES = 60 * 1024
MAX_LIST = 2000
MAX_RESULTS = 200
RECENT_COUNT = 60
SCAN_LIMIT = 60000
SCAN_SECONDS = 5.0
SKIP_DIRS = {
    "node_modules", "__pycache__", "$recycle.bin", "system volume information",
    "appdata", ".git", ".venv", "venv", "site-packages", ".cache",
}
# Never reachable through a shared folder, even by typing the path.
PRIVATE_DIRS = {"appdata", "$recycle.bin", "system volume information"} | ({"library"} if sys.platform == "darwin" else set())
_WINDOWS_RESERVED = {
    "con", "prn", "aux", "nul",
    *(f"com{i}" for i in range(1, 10)),
    *(f"lpt{i}" for i in range(1, 10)),
}


class FileAccessError(Exception):
    """A request the phone may not make. The code is shown to the user."""

    def __init__(self, code: str):
        super().__init__(code)
        self.code = code


def _known_folder_windows(guid: str) -> Optional[Path]:
    import ctypes
    from ctypes import wintypes

    class GUID(ctypes.Structure):
        _fields_ = [
            ("Data1", wintypes.DWORD),
            ("Data2", wintypes.WORD),
            ("Data3", wintypes.WORD),
            ("Data4", ctypes.c_ubyte * 8),
        ]

    hex_digits = guid.replace("-", "")
    folder_id = GUID(
        int(hex_digits[0:8], 16),
        int(hex_digits[8:12], 16),
        int(hex_digits[12:16], 16),
        (ctypes.c_ubyte * 8)(*bytes.fromhex(hex_digits[16:])),
    )
    path_ptr = ctypes.c_wchar_p()
    shell32 = ctypes.windll.shell32
    if shell32.SHGetKnownFolderPath(ctypes.byref(folder_id), 0, None, ctypes.byref(path_ptr)):
        return None
    try:
        return Path(path_ptr.value)
    finally:
        ctypes.windll.ole32.CoTaskMemFree(path_ptr)


_WINDOWS_FOLDERS = {
    # Desktop and Documents are often moved into OneDrive, so ask Windows.
    "desktop": "B4BFCC3A-DB2C-424C-B029-7FE99A87C641",
    "documents": "FDD39AD0-238F-46AF-ADB4-6C85480369C7",
    "downloads": "374DE290-123F-4565-9164-39C4925E467B",
    "pictures": "33E28130-4E1E-4676-835A-98395C3BC3BB",
}


def known_folder(name: str) -> Path:
    if sys.platform == "win32":
        try:
            found = _known_folder_windows(_WINDOWS_FOLDERS[name])
            if found:
                return found
        except (OSError, AttributeError, ValueError):
            pass
    return Path.home() / {"desktop": "Desktop", "documents": "Documents", "downloads": "Downloads",
                          "pictures": "Pictures"}[name]


def default_roots() -> List[Dict[str, str]]:
    roots = []
    for key in ("desktop", "documents", "downloads"):
        path = known_folder(key)
        if path.is_dir():
            # Phones may save into the desktop and documents unless the user says otherwise.
            roots.append({"id": key, "name": key, "path": str(path), "write": key != "downloads"})
    return roots


def inbox_dir() -> Path:
    """Files from the phone land in a DeskLink folder on the desktop, easy to find."""
    return known_folder("desktop") / "DeskLink"


HISTORY_LIMIT = 200
BACKUP_INDEX = ".desklink-backup.json"
MAX_BACKUP_CHECK = 5000


def backup_dir() -> Path:
    """Phone backups: one folder per phone, then one per month."""
    return known_folder("pictures") / "DeskLink Backup"


def clean_roots(raw: object) -> List[Dict[str, str]]:
    """Validate shared folders read from the settings file."""
    roots: List[Dict[str, str]] = []
    seen = set()
    if not isinstance(raw, list):
        return roots
    for item in raw[:20]:
        if not isinstance(item, dict):
            continue
        path = str(item.get("path", "")).strip()
        root_id = str(item.get("id", "")).strip()
        if not path or not re.fullmatch(r"[a-z0-9_-]{1,40}", root_id) or root_id in seen:
            continue
        if not Path(path).is_absolute():
            continue
        name = str(item.get("name") or Path(path).name or path)[:60]
        roots.append({"id": root_id, "name": name, "path": path, "write": item.get("write") is True})
        seen.add(root_id)
    return roots


def new_root_id() -> str:
    return "f" + secrets.token_hex(4)


def _is_within(child: Path, parent: Path) -> bool:
    try:
        child.relative_to(parent)
    except ValueError:
        return False
    return True


def safe_name(name: str) -> str:
    """A file name that is safe to create on any system."""
    name = name.replace("\\", "/").split("/")[-1]
    # Also drop invisible format characters such as right-to-left overrides,
    # which can make "photo\u202egpj.exe" look like "photoexe.jpg".
    name = "".join(
        ch for ch in name
        if ch >= " " and ch not in '<>:"|?*' and unicodedata.category(ch) != "Cf"
    )
    name = name.strip(" .")[:180]
    stem = name.split(".")[0].strip().lower()
    if not name or stem in _WINDOWS_RESERVED:
        name = "file" + ("." + name.split(".")[-1] if "." in name else "")
    return name


def unique_path(folder: Path, name: str) -> Path:
    candidate = folder / name
    stem, dot, ext = name.rpartition(".")
    if not dot or not stem:
        stem, ext = name, ""
    number = 1
    while candidate.exists() or candidate.with_name(candidate.name + ".part").exists():
        suffix = f" ({number})"
        candidate = folder / (f"{stem}{suffix}.{ext}" if ext else f"{stem}{suffix}")
        number += 1
    return candidate


def _entry(path: Path, st: os.stat_result, is_dir: bool) -> Dict[str, object]:
    return {
        "name": path.name,
        "dir": is_dir,
        "size": 0 if is_dir else st.st_size,
        "mtime": int(st.st_mtime),
    }


def _hidden_name(name: str) -> bool:
    return name.startswith(".") or name.startswith("~$")


def _attributes(entry_or_path) -> int:
    try:
        if isinstance(entry_or_path, os.DirEntry):
            st = entry_or_path.stat(follow_symlinks=False)
        else:
            st = os.lstat(entry_or_path)
        return getattr(st, "st_file_attributes", 0)
    except OSError:
        return 0


# DeskLink's own settings (PIN, device secrets). Never listed, searched or sent,
# even when someone shares the folder that holds them.
_protected: List[Path] = []


def protect(path: Path) -> None:
    """Keep a file or folder away from phones, whatever is shared."""
    try:
        resolved = Path(path).resolve()
    except OSError:
        return
    if resolved not in _protected:
        _protected.append(resolved)


def autostart_folders() -> List[Path]:
    """Folders whose files run by themselves: a phone may never write there."""
    home = Path.home()
    found = [
        home / "Library" / "LaunchAgents",
        home / ".config" / "autostart",
        Path("/etc/xdg/autostart"),
        Path("/Library/LaunchAgents"),
        Path("/Library/LaunchDaemons"),
    ]
    documents = known_folder("documents")
    found += [documents / "WindowsPowerShell", documents / "PowerShell"]  # Profiles run at start
    for base in (os.environ.get("APPDATA"), os.environ.get("PROGRAMDATA")):
        if base:
            found.append(Path(base) / "Microsoft" / "Windows" / "Start Menu" / "Programs" / "Startup")
            found.append(Path(base) / "Microsoft" / "Windows" / "Start Menu" / "Programs" / "StartUp")
    return found


def _move_without_overwrite(source: Path, target: Path) -> None:
    if os.name == "nt":
        os.rename(source, target)  # Refuses to replace an existing file on Windows
        return
    os.link(source, target)  # Fails if the name is taken
    os.unlink(source)


def mark_as_downloaded(path: Path) -> None:
    """Never let a file from a phone run unnoticed.

    Windows gets the same "from the internet" mark a browser download gets, so
    SmartScreen and Office warn before anything in it runs; macOS gets the
    quarantine flag; elsewhere the file loses any permission to execute.
    DeskLink itself never opens or runs a received file.
    """
    try:
        if sys.platform == "win32":
            with open(f"{path}:Zone.Identifier", "w", encoding="ascii") as mark:
                mark.write("[ZoneTransfer]\r\nZoneId=3\r\nHostUrl=about:internet\r\n")
            return
        os.chmod(path, 0o644)
        if sys.platform == "darwin":
            subprocess.run(
                ["xattr", "-w", "com.apple.quarantine", f"0081;{int(time.time()):x};DeskLink;", str(path)],
                stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=5, check=False,
            )
    except (OSError, subprocess.SubprocessError):
        pass  # The file is still only stored, never run.


def is_protected(path: Path) -> bool:
    try:
        resolved = Path(path).resolve()
    except OSError:
        return True
    return any(_is_within(resolved, item) for item in _protected)


def _hidden(entry: os.DirEntry) -> bool:
    if _hidden_name(entry.name) or (_protected and is_protected(Path(entry.path))):
        return True
    return bool(_attributes(entry) & 0x6)  # Windows: hidden or system


def _is_link(entry: os.DirEntry) -> bool:
    """Symlinks and Windows junctions, which can point outside a shared folder."""
    return entry.is_symlink() or bool(_attributes(entry) & 0x400)


@dataclass
class Upload:
    path: Path
    final: Path
    size: int
    handle: object
    received: int = 0
    size_released: bool = False
    backup_key: str = ""          # Set for a backup: remembered once the file is in
    backup_index: Optional[Path] = None


@dataclass
class FileService:
    roots: List[Dict[str, str]] = field(default_factory=default_roots)
    enabled: bool = True
    inbox: Path = field(default_factory=inbox_dir)
    outbox: Dict[str, Tuple[Path, float]] = field(default_factory=dict)
    _lock: threading.Lock = field(default_factory=threading.Lock)
    _reserved: int = 0  # Bytes promised to uploads still running
    allow_browse: bool = True   # The phone may look through shared folders and take files
    allow_upload: bool = True   # The phone may send files to this computer
    max_bytes: int = MAX_FILE_BYTES
    block_risky: bool = False   # Refuse programs and scripts from the phone
    backup: Path = field(default_factory=backup_dir)
    history: deque = field(default_factory=lambda: deque(maxlen=HISTORY_LIMIT))
    history_path: Optional[Path] = None  # Where the list of received files is kept

    # ----- Received files -----
    def load_history(self, path: Path) -> None:
        self.history_path = path
        try:
            raw = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            return
        if isinstance(raw, list):
            for item in raw[:HISTORY_LIMIT]:
                if isinstance(item, dict) and isinstance(item.get("path"), str):
                    self.history.append({
                        "path": item["path"], "size": int(item.get("size") or 0),
                        "time": float(item.get("time") or 0), "device": str(item.get("device") or "")[:80],
                    })

    def record_received(self, final: Path, size: int, device: str = "") -> None:
        with self._lock:
            self.history.appendleft({"path": str(final), "size": size, "time": time.time(), "device": device[:80]})
            items = list(self.history)
        if self.history_path:
            try:
                self.history_path.parent.mkdir(parents=True, exist_ok=True)
                self.history_path.write_text(json.dumps(items), encoding="utf-8")
            except OSError:
                pass

    def received(self) -> List[Dict[str, object]]:
        with self._lock:
            return list(self.history)

    def clear_history(self) -> None:
        with self._lock:
            self.history.clear()
        if self.history_path:
            try:
                self.history_path.write_text("[]", encoding="utf-8")
            except OSError:
                pass

    # ----- Settings -----
    def apply_config(self, raw: object) -> None:
        """Read the "files" section of the settings file; bad values keep the defaults."""
        raw = raw if isinstance(raw, dict) else {}
        self.roots = clean_roots(raw.get("roots")) if "roots" in raw else default_roots()
        self.enabled = raw.get("enabled") is not False
        self.allow_browse = raw.get("browse") is not False
        self.allow_upload = raw.get("upload") is not False
        self.block_risky = raw.get("block_risky") is True
        limit = raw.get("max_bytes")
        self.max_bytes = limit if type(limit) is int and limit in SIZE_LIMITS else MAX_FILE_BYTES
        inbox = str(raw.get("inbox") or "").strip()
        # Network paths are refused: Windows would send this computer's sign-in to that server.
        usable = inbox and Path(inbox).is_absolute() and not inbox.startswith(("\\\\", "//"))
        self.inbox = Path(inbox) if usable else inbox_dir()
        backup = str(raw.get("backup") or "").strip()
        usable = backup and Path(backup).is_absolute() and not backup.startswith(("\\\\", "//"))
        self.backup = Path(backup) if usable else backup_dir()

    def to_config(self) -> Dict[str, object]:
        return {
            "enabled": self.enabled,
            "roots": self.roots,
            "browse": self.allow_browse,
            "upload": self.allow_upload,
            "block_risky": self.block_risky,
            "max_bytes": self.max_bytes,
            "inbox": str(self.inbox) if self.inbox != inbox_dir() else "",
            "backup": str(self.backup) if self.backup != backup_dir() else "",
        }

    def permissions(self) -> Dict[str, object]:
        """What the phone may do, so it can hide what it cannot use."""
        return {"browse": self.allow_browse, "upload": self.allow_upload, "max_bytes": self.max_bytes}

    def _check_browse(self) -> None:
        if not self.enabled:
            raise FileAccessError("files_off")
        if not self.allow_browse:
            raise FileAccessError("browse_off")

    # ----- Shared folders -----
    def public_roots(self) -> List[Dict[str, object]]:
        if not self.allow_browse:
            return []
        return [
            {"id": r["id"], "name": r["name"], "write": bool(r.get("write")) and self.allow_upload}
            for r in self.roots if Path(r["path"]).is_dir()
        ]

    def _root(self, root_id: object) -> Path:
        if not self.enabled:
            raise FileAccessError("files_off")
        for root in self.roots:
            if root["id"] == root_id:
                path = Path(root["path"])
                try:
                    return path.resolve(strict=True)
                except OSError:
                    raise FileAccessError("not_found")
        raise FileAccessError("not_shared")

    def resolve(self, root_id: object, rel: object) -> Path:
        root = self._root(root_id)
        rel_text = str(rel or "").replace("\\", "/")
        parts = [p for p in rel_text.split("/") if p not in ("", ".")]
        if any(p == ".." or ":" in p for p in parts) or len(rel_text) > 4096:
            raise FileAccessError("bad_path")
        target = root.joinpath(*parts)
        try:
            resolved = target.resolve(strict=True)
        except OSError:
            raise FileAccessError("not_found")
        if not _is_within(resolved, root):
            raise FileAccessError("bad_path")
        if is_protected(resolved):
            raise FileAccessError("not_found")
        # Hidden and system files are not listed, so they cannot be fetched either.
        # Every folder on the way counts too, so "AppData/..." cannot be typed in.
        inside = resolved.relative_to(root).parts
        if any(_hidden_name(part) or part.casefold() in PRIVATE_DIRS for part in inside):
            raise FileAccessError("not_found")
        step = root
        for part in inside:
            step = step / part
            if _attributes(step) & 0x6:
                raise FileAccessError("not_found")
        return resolved

    def _rel(self, root: Path, path: Path) -> str:
        rel = path.relative_to(root).as_posix()
        return "" if rel == "." else rel

    # ----- Browsing -----
    def list_dir(self, root_id: object, rel: object) -> Dict[str, object]:
        self._check_browse()
        folder = self.resolve(root_id, rel)
        if not folder.is_dir():
            raise FileAccessError("not_folder")
        entries = []
        try:
            with os.scandir(folder) as items:
                for item in items:
                    if _hidden(item):
                        continue
                    try:
                        is_dir = item.is_dir()
                        st = item.stat()
                    except OSError:
                        continue
                    entries.append(_entry(Path(item.path), st, is_dir))
                    if len(entries) >= MAX_LIST:
                        break
        except PermissionError:
            raise FileAccessError("denied")
        entries.sort(key=lambda e: (not e["dir"], str(e["name"]).casefold()))
        root = self._root(root_id)
        return {"root": root_id, "path": self._rel(root, folder), "entries": entries}

    def _walk(self, deadline: float) -> Iterator[Tuple[str, Path, Path, os.stat_result]]:
        scanned = 0
        for root_info in self.roots:
            try:
                root = Path(root_info["path"]).resolve(strict=True)
            except OSError:
                continue
            stack = [(root, 0)]
            while stack:
                folder, depth = stack.pop()
                try:
                    with os.scandir(folder) as items:
                        for item in items:
                            scanned += 1
                            if scanned > SCAN_LIMIT or time.monotonic() > deadline:
                                return
                            if _hidden(item) or _is_link(item) or item.name.casefold() in SKIP_DIRS:
                                continue
                            try:
                                if item.is_dir(follow_symlinks=False):
                                    if depth < 6:
                                        stack.append((Path(item.path), depth + 1))
                                    continue
                                if not item.is_file(follow_symlinks=False):
                                    continue
                                st = item.stat()
                            except OSError:
                                continue
                            yield root_info["id"], root, Path(item.path), st
                except OSError:
                    continue

    def _found(self, root_id: str, root: Path, path: Path, st: os.stat_result) -> Dict[str, object]:
        entry = _entry(path, st, False)
        entry["root"] = root_id
        entry["path"] = self._rel(root, path)
        entry["folder"] = self._rel(root, path.parent)
        return entry

    def recent(self) -> List[Dict[str, object]]:
        self._check_browse()
        newest: List[Tuple[float, Dict[str, object]]] = []
        for root_id, root, path, st in self._walk(time.monotonic() + SCAN_SECONDS):
            newest.append((st.st_mtime, self._found(root_id, root, path, st)))
            if len(newest) > RECENT_COUNT * 4:
                newest.sort(key=lambda item: item[0], reverse=True)
                del newest[RECENT_COUNT:]
        newest.sort(key=lambda item: item[0], reverse=True)
        return [entry for _, entry in newest[:RECENT_COUNT]]

    def search(self, query: object) -> List[Dict[str, object]]:
        self._check_browse()
        words = str(query or "").casefold().split()[:6]
        if not words:
            return []
        results = []
        for root_id, root, path, st in self._walk(time.monotonic() + SCAN_SECONDS):
            name = path.name.casefold()
            if all(word in name for word in words):
                results.append(self._found(root_id, root, path, st))
                if len(results) >= MAX_RESULTS:
                    break
        results.sort(key=lambda e: e["mtime"], reverse=True)
        return results

    # ----- Sending files to the phone -----
    def open_for_reading(self, root_id: object, rel: object) -> Tuple[Path, int]:
        if root_id == "outbox":
            path = self._outbox_path(rel)  # Sent from this computer, so always allowed.
        else:
            self._check_browse()
            path = self.resolve(root_id, rel)
        if not path.is_file():
            raise FileAccessError("not_file")
        size = path.stat().st_size
        limit = MAX_FILE_BYTES if root_id == "outbox" else min(self.max_bytes, MAX_FILE_BYTES)
        if size > limit:
            raise FileAccessError("too_large")
        return path, size

    def offer(self, path: Path) -> Dict[str, object]:
        """Make a file on this computer available to the phones."""
        path = Path(path).resolve(strict=True)
        if not path.is_file():
            raise FileAccessError("not_file")
        token = secrets.token_urlsafe(12)
        with self._lock:
            cutoff = time.time() - 24 * 3600
            for key in [k for k, (_, t) in self.outbox.items() if t < cutoff]:
                del self.outbox[key]
            self.outbox[token] = (path, time.time())
        return {"token": token, "name": path.name, "size": path.stat().st_size}

    def _outbox_path(self, token: object) -> Path:
        if not self.enabled:
            raise FileAccessError("files_off")
        with self._lock:
            item = self.outbox.get(str(token))
        if not item:
            raise FileAccessError("not_found")
        return item[0]

    # ----- Receiving files from the phone -----
    def upload_folder(self, root_id: object = None, rel: object = None) -> Path:
        """Where a file from the phone goes: the inbox, or a shared folder that allows it."""
        if root_id in (None, ""):
            return self.inbox
        info = next((r for r in self.roots if r["id"] == root_id), None)
        if info is None or not info.get("write"):
            raise FileAccessError("read_only")
        folder = self.resolve(root_id, rel)
        if not folder.is_dir():
            raise FileAccessError("not_folder")
        return folder

    def make_folder(self, root_id: object, rel: object, name: object) -> Dict[str, str]:
        """A new folder inside a folder the phone may write to."""
        if not self.enabled:
            raise FileAccessError("files_off")
        if not self.allow_upload:
            raise FileAccessError("upload_off")
        if root_id in (None, ""):
            raise FileAccessError("read_only")
        parent = self.upload_folder(root_id, rel)
        if not isinstance(name, str) or not name.strip() or len(name) > 120 or name.strip().startswith("."):
            raise FileAccessError("bad_path")  # Hidden names and "." / ".." are refused outright.
        clean = safe_name(name.strip())
        if clean in (".", "..") or ":" in clean or _hidden_name(clean):
            raise FileAccessError("bad_path")
        target = parent / clean
        if is_protected(parent) or is_protected(target):
            raise FileAccessError("bad_path")
        if target.exists() and not target.is_dir():
            raise FileAccessError("exists")
        target.mkdir(exist_ok=True)
        if not _is_within(target.resolve(), parent.resolve()):
            raise FileAccessError("bad_path")
        rel_text = str(rel or "").strip("/")
        return {"root": str(root_id), "path": f"{rel_text}/{clean}" if rel_text else clean, "name": clean}

    @staticmethod
    def _subfolder(folder: Path, subdir: object) -> Path:
        """A folder sent from the phone keeps its inner folders, inside the target only."""
        if subdir in (None, ""):
            return folder
        if not isinstance(subdir, str) or len(subdir) > 600:
            raise FileAccessError("bad_path")
        parts = [part for part in subdir.replace("\\", "/").split("/") if part]
        if len(parts) > 16:
            raise FileAccessError("bad_path")
        base = folder.resolve()
        current = folder
        for part in parts:
            clean = safe_name(part)
            if part in (".", "..") or ":" in part or _hidden_name(clean):
                raise FileAccessError("bad_path")
            current = current / clean
            if current.exists() or current.is_symlink():
                # Something already there must be a real folder inside the target.
                if not current.is_dir() or not _is_within(current.resolve(), base):
                    raise FileAccessError("bad_path")
        return current  # Created only once the upload is accepted.

    def start_upload(
        self, name: object, size: object, root_id: object = None, rel: object = None, subdir: object = None,
    ) -> Upload:
        if not self.enabled:
            raise FileAccessError("files_off")
        if not self.allow_upload:
            raise FileAccessError("upload_off")
        try:
            total = int(size)
        except (TypeError, ValueError, OverflowError):
            raise FileAccessError("bad_size")
        if total < 0 or total > min(self.max_bytes, MAX_FILE_BYTES):
            raise FileAccessError("too_large")
        clean = safe_name(str(name or ""))
        risky = Path(clean).suffix.casefold() in RISKY_EXTENSIONS
        # Programs may only land in the inbox, never in a shared folder where
        # something else might pick them up; with "refuse programs" not even there.
        if risky and (self.block_risky or root_id not in (None, "")):
            raise FileAccessError("blocked_type")
        target = self.upload_folder(root_id, rel)
        target.mkdir(parents=True, exist_ok=True)
        folder = self._subfolder(target, subdir)
        return self._begin(target, folder, clean, total)

    def _begin(self, target: Path, folder: Path, clean: str, total: int) -> Upload:
        free = shutil.disk_usage(target).free
        with self._lock:
            # Count uploads already running, so several together cannot fill the disk.
            if free < self._reserved + total + 200 * 1024**2:
                raise FileAccessError("disk_full")
            if folder != target:
                folder.mkdir(parents=True, exist_ok=True)
                if not _is_within(folder.resolve(), target.resolve()):
                    raise FileAccessError("bad_path")
            final = unique_path(folder, clean)
            if is_protected(folder) or is_protected(final):
                raise FileAccessError("bad_path")  # e.g. a Startup folder inside a shared one
            part = final.with_name(final.name + ".part")
            handle = open(part, "xb")
            self._reserved += total
        return Upload(path=part, final=final, size=total, handle=handle)

    # ----- Phone backups -----
    def _backup_base(self, device: object) -> Path:
        name = safe_name(str(device or "").strip() or "Phone")
        if _hidden_name(name):
            name = "Phone"
        return self.backup / name

    @staticmethod
    def _month(taken: object) -> str:
        try:
            when = float(taken)
        except (TypeError, ValueError, OverflowError):
            when = time.time()
        if not (946684800 <= when <= time.time() + 86400):  # 2000 .. tomorrow
            when = time.time()
        return time.strftime("%Y-%m", time.localtime(when))

    def _read_index(self, base: Path) -> set:
        try:
            raw = json.loads((base / BACKUP_INDEX).read_text(encoding="utf-8"))
        except (OSError, ValueError):
            return set()
        return {key for key in raw if isinstance(key, str)} if isinstance(raw, list) else set()

    def backup_missing(self, device: object, items: object) -> List[str]:
        """Which of the phone's photos and videos the computer does not have yet."""
        if not self.enabled:
            raise FileAccessError("files_off")
        if not self.allow_upload:
            raise FileAccessError("upload_off")
        if not isinstance(items, list) or len(items) > MAX_BACKUP_CHECK:
            raise FileAccessError("bad_request")
        base = self._backup_base(device)
        known = self._read_index(base)
        missing = []
        for item in items:
            if not isinstance(item, dict):
                continue
            key = item.get("key")
            if not isinstance(key, str) or not key or len(key) > 300 or key in known:
                continue
            # A file already there with the same name and size counts too, even without the list.
            try:
                same = base / self._month(item.get("taken")) / safe_name(str(item.get("name") or ""))
                if same.is_file() and same.stat().st_size == int(item.get("size") or -1):
                    continue
            except (OSError, ValueError, TypeError):
                pass
            missing.append(key)
        return missing

    def start_backup(self, name: object, size: object, device: object, taken: object, key: object) -> Upload:
        if not self.enabled:
            raise FileAccessError("files_off")
        if not self.allow_upload:
            raise FileAccessError("upload_off")
        if not isinstance(key, str) or not key or len(key) > 300:
            raise FileAccessError("bad_request")
        try:
            total = int(size)
        except (TypeError, ValueError, OverflowError):
            raise FileAccessError("bad_size")
        if total < 0 or total > min(self.max_bytes, MAX_FILE_BYTES):
            raise FileAccessError("too_large")
        clean = safe_name(str(name or ""))
        if Path(clean).suffix.casefold() in RISKY_EXTENSIONS:
            raise FileAccessError("blocked_type")  # A backup is for photos and videos, never programs.
        base = self._backup_base(device)
        folder = base / self._month(taken)
        folder.mkdir(parents=True, exist_ok=True)
        if not _is_within(folder.resolve(), self.backup.resolve()):
            raise FileAccessError("bad_path")
        upload = self._begin(folder, folder, clean, total)
        upload.backup_key = key
        upload.backup_index = base / BACKUP_INDEX
        return upload

    def remember_backup(self, upload: Upload) -> None:
        if not upload.backup_key or upload.backup_index is None:
            return
        with self._lock:
            known = self._read_index(upload.backup_index.parent)
            known.add(upload.backup_key)
            try:
                upload.backup_index.write_text(json.dumps(sorted(known)), encoding="utf-8")
            except OSError:
                pass

    def _release(self, upload: Upload) -> None:
        with self._lock:
            self._reserved = max(0, self._reserved - upload.size)
            upload.size_released = True

    @staticmethod
    def write_chunk(upload: Upload, data: bytes) -> None:
        if upload.received + len(data) > upload.size:
            raise FileAccessError("bad_size")
        upload.handle.write(data)
        upload.received += len(data)

    def finish_upload(self, upload: Upload) -> Path:
        upload.handle.close()
        self._release(upload)
        if upload.received != upload.size:
            upload.path.unlink(missing_ok=True)
            raise FileAccessError("incomplete")
        with self._lock:
            final = upload.final
            for _ in range(100):
                if final.exists():
                    final = unique_path(final.parent, final.name)
                try:
                    _move_without_overwrite(upload.path, final)
                    break
                except FileExistsError:
                    continue  # Something appeared there meanwhile: take the next name.
            else:
                raise FileAccessError("busy")
        mark_as_downloaded(final)
        return final

    def abort_upload(self, upload: Upload) -> None:
        if not upload.size_released:
            self._release(upload)
        try:
            upload.handle.close()
        finally:
            upload.path.unlink(missing_ok=True)


for _folder in autostart_folders():
    protect(_folder)
