"""
DeskLink - Native Windows Input Controller (ctypes SendInput)
Supports DPI-aware absolute & relative mouse control, scrolling,
full Unicode typing (including Turkish characters), hotkeys, and media keys.
"""

import ctypes
from ctypes import wintypes
import time
import webbrowser
from typing import Dict, List, Optional, Tuple

user32 = ctypes.windll.user32

# Make process DPI-aware so screen capture & mouse coordinates align 1:1
try:
    user32.SetProcessDpiAwarenessContext.argtypes = [ctypes.c_void_p]
    user32.SetProcessDpiAwarenessContext.restype = wintypes.BOOL
    if not user32.SetProcessDpiAwarenessContext(ctypes.c_void_p(-4)):  # PER_MONITOR_AWARE_V2
        user32.SetProcessDPIAware()
except Exception:
    try:
        user32.SetProcessDPIAware()
    except Exception:
        pass

# Track last-known cursor position as fallback if GetCursorPos fails (e.g. UAC/elevated window)
_last_cursor_pos: Optional[Tuple[int, int]] = None

# System metrics for virtual desktop
SM_XVIRTUALSCREEN = 76
SM_YVIRTUALSCREEN = 77
SM_CXVIRTUALSCREEN = 78
SM_CYVIRTUALSCREEN = 79

# Input types
INPUT_MOUSE = 0
INPUT_KEYBOARD = 1

# Mouse event flags
MOUSEEVENTF_MOVE = 0x0001
MOUSEEVENTF_LEFTDOWN = 0x0002
MOUSEEVENTF_LEFTUP = 0x0004
MOUSEEVENTF_RIGHTDOWN = 0x0008
MOUSEEVENTF_RIGHTUP = 0x0010
MOUSEEVENTF_MIDDLEDOWN = 0x0020
MOUSEEVENTF_MIDDLEUP = 0x0040
MOUSEEVENTF_WHEEL = 0x0800
MOUSEEVENTF_HWHEEL = 0x1000
MOUSEEVENTF_VIRTUALDESK = 0x4000
MOUSEEVENTF_ABSOLUTE = 0x8000

# Keyboard event flags
KEYEVENTF_EXTENDEDKEY = 0x0001
KEYEVENTF_KEYUP = 0x0002
KEYEVENTF_UNICODE = 0x0004

ULONG_PTR = ctypes.c_ulonglong if ctypes.sizeof(ctypes.c_void_p) == 8 else ctypes.c_ulong


class MOUSEINPUT(ctypes.Structure):
    _fields_ = [
        ("dx", wintypes.LONG),
        ("dy", wintypes.LONG),
        ("mouseData", wintypes.DWORD),
        ("dwFlags", wintypes.DWORD),
        ("time", wintypes.DWORD),
        ("dwExtraInfo", ULONG_PTR),
    ]


class KEYBDINPUT(ctypes.Structure):
    _fields_ = [
        ("wVk", wintypes.WORD),
        ("wScan", wintypes.WORD),
        ("dwFlags", wintypes.DWORD),
        ("time", wintypes.DWORD),
        ("dwExtraInfo", ULONG_PTR),
    ]


class HARDWAREINPUT(ctypes.Structure):
    _fields_ = [
        ("uMsg", wintypes.DWORD),
        ("wParamL", wintypes.WORD),
        ("wParamH", wintypes.WORD),
    ]


class _INPUTunion(ctypes.Union):
    _fields_ = [
        ("mi", MOUSEINPUT),
        ("ki", KEYBDINPUT),
        ("hi", HARDWAREINPUT),
    ]


class INPUT(ctypes.Structure):
    _anonymous_ = ("union",)
    _fields_ = [
        ("type", wintypes.DWORD),
        ("union", _INPUTunion),
    ]


# Virtual key map
VK_MAP: Dict[str, int] = {
    "backspace": 0x08,
    "tab": 0x09,
    "enter": 0x0D,
    "return": 0x0D,
    "shift": 0x10,
    "ctrl": 0x11,
    "control": 0x11,
    "alt": 0x12,
    "pause": 0x13,
    "capslock": 0x14,
    "esc": 0x1B,
    "escape": 0x1B,
    "space": 0x20,
    "pageup": 0x21,
    "pagedown": 0x22,
    "end": 0x23,
    "home": 0x24,
    "left": 0x25,
    "up": 0x26,
    "right": 0x27,
    "down": 0x28,
    "printscreen": 0x2C,
    "insert": 0x2D,
    "delete": 0x2E,
    "del": 0x2E,
    "win": 0x5B,
    "meta": 0x5B,
    "lwin": 0x5B,
    "f1": 0x70,
    "f2": 0x71,
    "f3": 0x72,
    "f4": 0x73,
    "f5": 0x74,
    "f6": 0x75,
    "f7": 0x76,
    "f8": 0x77,
    "f9": 0x78,
    "f10": 0x79,
    "f11": 0x7A,
    "f12": 0x7B,
    # Media keys
    "volume_mute": 0xAD,
    "volume_down": 0xAE,
    "volume_up": 0xAF,
    "media_next": 0xB0,
    "media_prev": 0xB1,
    "media_stop": 0xB2,
    "media_play_pause": 0xB3,
}

# Add A-Z and 0-9
for c in "abcdefghijklmnopqrstuvwxyz":
    VK_MAP[c] = ord(c.upper())
for d in "0123456789":
    VK_MAP[d] = ord(d)

EXTENDED_VKS = {
    0x21, 0x22, 0x23, 0x24, 0x25, 0x26, 0x27, 0x28,
    0x2D, 0x2E, 0x5B, 0x5C,
}


def _send_inputs(inputs: List[INPUT]) -> None:
    if not inputs:
        return
    arr = (INPUT * len(inputs))(*inputs)
    user32.SendInput(len(inputs), arr, ctypes.sizeof(INPUT))


def _virtual_screen_rect():
    vx = user32.GetSystemMetrics(SM_XVIRTUALSCREEN)
    vy = user32.GetSystemMetrics(SM_YVIRTUALSCREEN)
    vw = user32.GetSystemMetrics(SM_CXVIRTUALSCREEN)
    vh = user32.GetSystemMetrics(SM_CYVIRTUALSCREEN)
    return vx, vy, max(vw, 1), max(vh, 1)


def move_abs(nx: float, ny: float, monitor: Optional[dict] = None) -> None:
    """Move cursor to normalized [0..1, 0..1] position within the given monitor."""
    global _last_cursor_pos
    nx = max(0.0, min(1.0, float(nx)))
    ny = max(0.0, min(1.0, float(ny)))
    vx, vy, vw, vh = _virtual_screen_rect()

    if monitor:
        left, top = int(monitor["left"]), int(monitor["top"])
        width, height = max(int(monitor["width"]), 1), max(int(monitor["height"]), 1)
    else:
        left, top, width, height = vx, vy, vw, vh
    px = left + min(int(nx * width), width - 1)
    py = top + min(int(ny * height), height - 1)

    # Windows converts back with (value * size) >> 16, so aim at the pixel center.
    abs_x = max(0, min(65535, ((px - vx) * 65536 + 32768) // vw))
    abs_y = max(0, min(65535, ((py - vy) * 65536 + 32768) // vh))

    inp = INPUT(
        type=INPUT_MOUSE,
        mi=MOUSEINPUT(
            dx=abs_x,
            dy=abs_y,
            mouseData=0,
            dwFlags=MOUSEEVENTF_MOVE | MOUSEEVENTF_ABSOLUTE | MOUSEEVENTF_VIRTUALDESK,
            time=0,
            dwExtraInfo=0,
        ),
    )
    _send_inputs([inp])
    _last_cursor_pos = (px, py)


def move_rel(dx: float, dy: float) -> None:
    """Move cursor relative to its current position (trackpad mode)."""
    global _last_cursor_pos
    ix = int(round(dx))
    iy = int(round(dy))
    if ix == 0 and iy == 0:
        return
    inp = INPUT(
        type=INPUT_MOUSE,
        mi=MOUSEINPUT(
            dx=ix,
            dy=iy,
            mouseData=0,
            dwFlags=MOUSEEVENTF_MOVE,
            time=0,
            dwExtraInfo=0,
        ),
    )
    _send_inputs([inp])
    if _last_cursor_pos is not None:
        vx, vy, vw, vh = _virtual_screen_rect()
        nx = max(vx, min(vx + vw - 1, _last_cursor_pos[0] + ix))
        ny = max(vy, min(vy + vh - 1, _last_cursor_pos[1] + iy))
        _last_cursor_pos = (nx, ny)


def mouse_button(button: str, action: str) -> None:
    """action: 'down', 'up', 'click', 'dblclick'"""
    btn = button.lower()
    if btn == "right":
        down_flag, up_flag = MOUSEEVENTF_RIGHTDOWN, MOUSEEVENTF_RIGHTUP
    elif btn == "middle":
        down_flag, up_flag = MOUSEEVENTF_MIDDLEDOWN, MOUSEEVENTF_MIDDLEUP
    else:
        down_flag, up_flag = MOUSEEVENTF_LEFTDOWN, MOUSEEVENTF_LEFTUP

    def _ev(flag: int) -> INPUT:
        return INPUT(
            type=INPUT_MOUSE,
            mi=MOUSEINPUT(dx=0, dy=0, mouseData=0, dwFlags=flag, time=0, dwExtraInfo=0),
        )

    if action == "down":
        _send_inputs([_ev(down_flag)])
    elif action == "up":
        _send_inputs([_ev(up_flag)])
    elif action in ("click", "click2"):
        _send_inputs([_ev(down_flag), _ev(up_flag)])
    elif action == "dblclick":
        _send_inputs([_ev(down_flag), _ev(up_flag)])
        time.sleep(0.04)
        _send_inputs([_ev(down_flag), _ev(up_flag)])


def scroll(dx: float = 0, dy: float = 0) -> None:
    """Scroll vertically (dy) and/or horizontally (dx). Positive dy scrolls up."""
    inputs: List[INPUT] = []
    if dy:
        delta_y = int(round(dy))
        inputs.append(
            INPUT(
                type=INPUT_MOUSE,
                mi=MOUSEINPUT(
                    dx=0,
                    dy=0,
                    mouseData=ctypes.c_uint32(delta_y).value,
                    dwFlags=MOUSEEVENTF_WHEEL,
                    time=0,
                    dwExtraInfo=0,
                ),
            )
        )
    if dx:
        delta_x = int(round(dx))
        inputs.append(
            INPUT(
                type=INPUT_MOUSE,
                mi=MOUSEINPUT(
                    dx=0,
                    dy=0,
                    mouseData=ctypes.c_uint32(delta_x).value,
                    dwFlags=MOUSEEVENTF_HWHEEL,
                    time=0,
                    dwExtraInfo=0,
                ),
            )
        )
    _send_inputs(inputs)


def _vk_input(vk: int, key_up: bool = False) -> INPUT:
    flags = KEYEVENTF_KEYUP if key_up else 0
    if vk in EXTENDED_VKS:
        flags |= KEYEVENTF_EXTENDEDKEY
    return INPUT(
        type=INPUT_KEYBOARD,
        ki=KEYBDINPUT(wVk=vk, wScan=0, dwFlags=flags, time=0, dwExtraInfo=0),
    )


def press_key(key_name: str) -> None:
    """Press and release a named virtual key."""
    k = key_name.lower().strip()
    vk = VK_MAP.get(k)
    if vk is not None:
        _send_inputs([_vk_input(vk, False), _vk_input(vk, True)])
    elif len(key_name) == 1:
        type_text(key_name)


def hotkey(keys: List[str]) -> None:
    """Press a key combination like ['ctrl', 't'] or ['ctrl', 'shift', 'tab']."""
    vks: List[int] = []
    for k in keys:
        vk = VK_MAP.get(k.lower().strip())
        if vk is not None:
            vks.append(vk)
    if not vks:
        return
    downs = [_vk_input(vk, False) for vk in vks]
    ups = [_vk_input(vk, True) for vk in reversed(vks)]
    _send_inputs(downs)
    time.sleep(0.02)
    _send_inputs(ups)


def type_text(text: str) -> None:
    """Type arbitrary Unicode text (supports Turkish chars: ğüşıöçİĞÜŞÖÇ)."""
    if not text:
        return
    inputs: List[INPUT] = []
    for ch in text.replace("\r\n", "\n"):
        if ch == "\n":
            inputs.append(_vk_input(VK_MAP["enter"], False))
            inputs.append(_vk_input(VK_MAP["enter"], True))
            continue
        if ch == "\t":
            inputs.append(_vk_input(VK_MAP["tab"], False))
            inputs.append(_vk_input(VK_MAP["tab"], True))
            continue
        # Encode as UTF-16 code units for KEYEVENTF_UNICODE
        encoded = ch.encode("utf-16-le")
        for i in range(0, len(encoded), 2):
            code_unit = int.from_bytes(encoded[i : i + 2], "little")
            inputs.append(
                INPUT(
                    type=INPUT_KEYBOARD,
                    ki=KEYBDINPUT(
                        wVk=0,
                        wScan=code_unit,
                        dwFlags=KEYEVENTF_UNICODE,
                        time=0,
                        dwExtraInfo=0,
                    ),
                )
            )
            inputs.append(
                INPUT(
                    type=INPUT_KEYBOARD,
                    ki=KEYBDINPUT(
                        wVk=0,
                        wScan=code_unit,
                        dwFlags=KEYEVENTF_UNICODE | KEYEVENTF_KEYUP,
                        time=0,
                        dwExtraInfo=0,
                    ),
                )
            )
    _send_inputs(inputs)


def open_url(url: str) -> bool:
    """Open a URL in a new browser tab on the PC."""
    url = url.strip()
    if not url:
        return False
    if not (url.startswith("http://") or url.startswith("https://")):
        url = "https://" + url
    return webbrowser.open_new_tab(url)


class POINT(ctypes.Structure):
    _fields_ = [("x", wintypes.LONG), ("y", wintypes.LONG)]


class CURSORINFO(ctypes.Structure):
    _fields_ = [
        ("cbSize", wintypes.DWORD),
        ("flags", wintypes.DWORD),
        ("hCursor", wintypes.HANDLE),
        ("ptScreenPos", POINT),
    ]


def get_cursor_pos_opt() -> Optional[Tuple[int, int]]:
    """Return current cursor (x, y) in virtual screen pixels, or None if unavailable.

    Uses GetCursorPos first, then GetCursorInfo, then falls back to the last
    tracked cursor position (avoids sentinel (-1, -1) colliding with negative
    multi-monitor coordinates and handles transient UAC/elevated focus).
    """
    global _last_cursor_pos
    pt = POINT()
    if user32.GetCursorPos(ctypes.byref(pt)):
        pos = (int(pt.x), int(pt.y))
        _last_cursor_pos = pos
        return pos

    ci = CURSORINFO(cbSize=ctypes.sizeof(CURSORINFO))
    if user32.GetCursorInfo(ctypes.byref(ci)):
        pos = (int(ci.ptScreenPos.x), int(ci.ptScreenPos.y))
        _last_cursor_pos = pos
        return pos

    return _last_cursor_pos


def get_cursor_pos() -> Tuple[int, int]:
    """Return current cursor (x, y) in virtual screen pixels."""
    pos = get_cursor_pos_opt()
    if pos is not None:
        return pos
    return -1, -1


def get_normalized_cursor(
    mon: Optional[dict] = None,
    pos: Optional[Tuple[int, int]] = None,
) -> Optional[Tuple[float, float]]:
    """Return cursor position normalized to [0.0..1.0, 0.0..1.0] for the given monitor."""
    cur = pos if pos is not None else get_cursor_pos_opt()
    if cur is None:
        return None
    cx, cy = cur
    if mon:
        left = int(mon.get("left", 0))
        top = int(mon.get("top", 0))
        width = max(int(mon.get("width", 1)), 1)
        height = max(int(mon.get("height", 1)), 1)
    else:
        left, top, width, height = _virtual_screen_rect()

    nx = max(0.0, min(1.0, (cx - left) / float(width)))
    ny = max(0.0, min(1.0, (cy - top) / float(height)))
    return nx, ny

