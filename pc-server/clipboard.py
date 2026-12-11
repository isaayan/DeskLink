"""Plain-text clipboard access for Windows, macOS, and Linux."""

import shutil
import subprocess
import sys
import time
from typing import List, Optional

MAX_CHARS = 100_000


class ClipboardError(Exception):
    """The clipboard could not be read or written."""


def get_text() -> str:
    text = _win_get() if sys.platform == "win32" else _run(_command("get"))
    return text.replace("\r\n", "\n")[:MAX_CHARS]


def set_text(text: str) -> None:
    text = text[:MAX_CHARS]
    if sys.platform == "win32":
        _win_set(text.replace("\r\n", "\n").replace("\n", "\r\n"))
    else:
        _run(_command("set"), text)


def _command(action: str) -> List[str]:
    if sys.platform == "darwin":
        return ["pbpaste"] if action == "get" else ["pbcopy"]
    if shutil.which("xclip"):
        base = ["xclip", "-selection", "clipboard"]
        return base + ["-o"] if action == "get" else base
    if shutil.which("xsel"):
        return ["xsel", "-b", "-o" if action == "get" else "-i"]
    raise ClipboardError("Install xclip or xsel to share the clipboard.")


def _run(command: List[str], text: Optional[str] = None) -> str:
    try:
        result = subprocess.run(
            command,
            input=None if text is None else text.encode("utf-8", "replace"),
            # xclip keeps running in the background and would hold a pipe open.
            stdout=subprocess.PIPE if text is None else subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            timeout=3,
            check=True,
        )
    except (OSError, subprocess.SubprocessError) as exc:
        raise ClipboardError(str(exc)) from exc
    return result.stdout.decode("utf-8", "replace") if text is None else ""


_CF_UNICODETEXT = 13
_GMEM_MOVEABLE = 0x0002


def _win_api():
    import ctypes
    from ctypes import wintypes

    user32 = ctypes.WinDLL("user32", use_last_error=True)
    kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
    user32.OpenClipboard.argtypes = [wintypes.HWND]
    user32.GetClipboardData.argtypes = [wintypes.UINT]
    user32.GetClipboardData.restype = wintypes.HANDLE
    user32.SetClipboardData.argtypes = [wintypes.UINT, wintypes.HANDLE]
    user32.SetClipboardData.restype = wintypes.HANDLE
    kernel32.GlobalAlloc.argtypes = [wintypes.UINT, ctypes.c_size_t]
    kernel32.GlobalAlloc.restype = wintypes.HGLOBAL
    kernel32.GlobalLock.argtypes = [wintypes.HGLOBAL]
    kernel32.GlobalLock.restype = wintypes.LPVOID
    kernel32.GlobalUnlock.argtypes = [wintypes.HGLOBAL]
    kernel32.GlobalFree.argtypes = [wintypes.HGLOBAL]
    kernel32.GlobalSize.argtypes = [wintypes.HGLOBAL]
    kernel32.GlobalSize.restype = ctypes.c_size_t
    return user32, kernel32


def _win_open(user32) -> None:
    for _ in range(10):  # Another program may be holding the clipboard briefly.
        if user32.OpenClipboard(None):
            return
        time.sleep(0.03)
    raise ClipboardError("The clipboard is in use by another program.")


def _win_get() -> str:
    import ctypes

    user32, kernel32 = _win_api()
    _win_open(user32)
    try:
        handle = user32.GetClipboardData(_CF_UNICODETEXT)
        if not handle:
            return ""  # Empty, or holds something that is not text.
        pointer = kernel32.GlobalLock(handle)
        if not pointer:
            raise ClipboardError("The clipboard could not be read.")
        try:
            # Other programs may forget the terminator, so never read past the block.
            raw = ctypes.string_at(pointer, kernel32.GlobalSize(handle) & ~1)
            return raw.decode("utf-16-le", "replace").split("\0", 1)[0]
        finally:
            kernel32.GlobalUnlock(handle)
    finally:
        user32.CloseClipboard()


def _win_set(text: str) -> None:
    import ctypes

    user32, kernel32 = _win_api()
    data = text.encode("utf-16-le", "replace") + b"\0\0"
    handle = kernel32.GlobalAlloc(_GMEM_MOVEABLE, len(data))
    if not handle:
        raise ClipboardError("Out of memory.")
    owned = True
    try:
        pointer = kernel32.GlobalLock(handle)
        if not pointer:
            raise ClipboardError("The clipboard could not be written.")
        ctypes.memmove(pointer, data, len(data))
        kernel32.GlobalUnlock(handle)
        _win_open(user32)
        try:
            user32.EmptyClipboard()
            if not user32.SetClipboardData(_CF_UNICODETEXT, handle):
                raise ClipboardError("The clipboard could not be written.")
            owned = False  # Windows owns the memory from here on.
        finally:
            user32.CloseClipboard()
    finally:
        if owned:
            kernel32.GlobalFree(handle)
