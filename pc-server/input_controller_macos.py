"""Native macOS mouse and keyboard events using CoreGraphics."""

from importlib import import_module
import time
import webbrowser
from typing import List, Optional, Tuple


_last_cursor_pos: Optional[Tuple[int, int]] = None

_KEY_CODES = {
    "a": 0x00, "s": 0x01, "d": 0x02, "f": 0x03, "h": 0x04, "g": 0x05,
    "z": 0x06, "x": 0x07, "c": 0x08, "v": 0x09, "b": 0x0B, "q": 0x0C,
    "w": 0x0D, "e": 0x0E, "r": 0x0F, "y": 0x10, "t": 0x11, "1": 0x12,
    "2": 0x13, "3": 0x14, "4": 0x15, "6": 0x16, "5": 0x17, "9": 0x19,
    "7": 0x1A, "0": 0x1D, "8": 0x1C, "o": 0x1F, "u": 0x20, "i": 0x22,
    "p": 0x23, "l": 0x25, "j": 0x26, "k": 0x28, "n": 0x2D, "m": 0x2E,
    "return": 0x24, "enter": 0x24, "tab": 0x30, "space": 0x31,
    "backspace": 0x33, "delete": 0x75, "esc": 0x35, "escape": 0x35,
    "shift": 0x38, "ctrl": 0x3B, "control": 0x3B, "alt": 0x37,
    "option": 0x3A, "command": 0x37, "meta": 0x37, "win": 0x37,
    "capslock": 0x39, "left": 0x7B, "right": 0x7C, "down": 0x7D,
    "up": 0x7E, "home": 0x73, "end": 0x77, "pageup": 0x74,
    "pagedown": 0x79, "insert": 0x72, "f1": 0x7A, "f2": 0x78,
    "f3": 0x63, "f4": 0x76, "f5": 0x60, "f6": 0x61, "f7": 0x62,
    "f8": 0x64, "f9": 0x65, "f10": 0x6D, "f11": 0x67, "f12": 0x6F,
}

# NX_KEYTYPE_* values from IOKit's ev_keymap.h
_MEDIA_KEYS = {
    "volume_up": 0, "volume_down": 1, "volume_mute": 7,
    "media_play_pause": 16, "media_next": 17, "media_prev": 18,
}

_held_button: Optional[str] = None

_MODIFIERS = {
    "shift": ("kCGEventFlagMaskShift", 0x38),
    "ctrl": ("kCGEventFlagMaskCommand", 0x37),
    "control": ("kCGEventFlagMaskCommand", 0x37),
    "alt": ("kCGEventFlagMaskCommand", 0x37),
    "command": ("kCGEventFlagMaskCommand", 0x37),
    "meta": ("kCGEventFlagMaskCommand", 0x37),
    "win": ("kCGEventFlagMaskCommand", 0x37),
    "option": ("kCGEventFlagMaskAlternate", 0x3A),
}


def _quartz():
    try:
        return import_module("Quartz")
    except ImportError as exc:
        raise RuntimeError(
            "DeskLink on macOS requires pyobjc-framework-Quartz. "
            "Install the dependencies from pc-server/requirements.txt."
        ) from exc


def _ensure_access(q) -> None:
    preflight = getattr(q, "CGPreflightPostEventAccess", None)
    if preflight is not None and not preflight():
        request = getattr(q, "CGRequestPostEventAccess", None)
        if request is not None:
            request()
        raise PermissionError(
            "DeskLink needs Accessibility permission to control this Mac. "
            "Enable it in System Settings > Privacy & Security > Accessibility."
        )


def _post(q, event) -> None:
    if event is None:
        raise RuntimeError("macOS could not create the requested input event.")
    _ensure_access(q)
    q.CGEventPost(q.kCGHIDEventTap, event)


def _send_key(key_code: int, down: bool, flags: int = 0) -> None:
    q = _quartz()
    event = q.CGEventCreateKeyboardEvent(None, key_code, down)
    if flags:
        q.CGEventSetFlags(event, flags)
    _post(q, event)


def _key_code(key_name: str) -> Optional[int]:
    key = key_name.lower().strip()
    return _KEY_CODES.get(key)


def _post_media_key(key_type: int) -> None:
    """Media keys are system-defined events, not ordinary key codes."""
    q = _quartz()
    app_kit = import_module("AppKit")
    make_event = (
        app_kit.NSEvent.otherEventWithType_location_modifierFlags_timestamp_windowNumber_context_subtype_data1_data2_
    )
    for state, flags in ((0xA, 0xA00), (0xB, 0xB00)):
        event = make_event(
            14, (0, 0), flags, 0, 0, None, 8, (key_type << 16) | (state << 8), -1
        )
        _post(q, event.CGEvent())


def _move_to(q, position) -> None:
    """macOS needs a drag event instead of a move while a button is held."""
    event_type, button = {
        "left": ("kCGEventLeftMouseDragged", "kCGMouseButtonLeft"),
        "right": ("kCGEventRightMouseDragged", "kCGMouseButtonRight"),
        "middle": ("kCGEventOtherMouseDragged", "kCGMouseButtonCenter"),
    }.get(_held_button, ("kCGEventMouseMoved", "kCGMouseButtonLeft"))
    event = q.CGEventCreateMouseEvent(
        None, getattr(q, event_type), position, getattr(q, button)
    )
    _post(q, event)


def move_abs(nx: float, ny: float, monitor: Optional[dict] = None) -> None:
    """Move the pointer to a normalized position in a monitor rectangle."""
    global _last_cursor_pos
    nx = max(0.0, min(1.0, float(nx)))
    ny = max(0.0, min(1.0, float(ny)))
    if monitor:
        px = int(round(monitor["left"] + nx * monitor["width"]))
        py = int(round(monitor["top"] + ny * monitor["height"]))
    else:
        px = int(round(nx * 1920))
        py = int(round(ny * 1080))
    _move_to(_quartz(), (px, py))
    _last_cursor_pos = (px, py)


def move_rel(dx: float, dy: float) -> None:
    global _last_cursor_pos
    pos = get_cursor_pos_opt()
    if pos is None:
        return
    move_to = (pos[0] + int(round(dx)), pos[1] + int(round(dy)))
    _move_to(_quartz(), move_to)
    _last_cursor_pos = move_to


def _mouse_event(button: str, down: bool, click_state: int = 1) -> None:
    q = _quartz()
    pos = get_cursor_pos_opt() or (0, 0)
    normalized_button = button.lower()
    if normalized_button == "right":
        button_code = q.kCGMouseButtonRight
        event_type = q.kCGEventRightMouseDown if down else q.kCGEventRightMouseUp
    elif normalized_button == "middle":
        button_code = q.kCGMouseButtonCenter
        event_type = q.kCGEventOtherMouseDown if down else q.kCGEventOtherMouseUp
    else:
        button_code = q.kCGMouseButtonLeft
        event_type = q.kCGEventLeftMouseDown if down else q.kCGEventLeftMouseUp
    event = q.CGEventCreateMouseEvent(None, event_type, pos, button_code)
    q.CGEventSetIntegerValueField(event, q.kCGMouseEventClickState, click_state)
    _post(q, event)


def mouse_button(button: str, action: str) -> None:
    """Perform a mouse down/up, click, or double-click."""
    global _held_button
    if action == "down":
        _mouse_event(button, True)
        _held_button = button.lower()
    elif action == "up":
        _held_button = None
        _mouse_event(button, False)
    elif action == "click":
        _mouse_event(button, True)
        _mouse_event(button, False)
    elif action == "click2":
        # The second click of a double click: macOS needs the click count.
        _mouse_event(button, True, 2)
        _mouse_event(button, False, 2)
    elif action == "dblclick":
        _mouse_event(button, True)
        _mouse_event(button, False)
        time.sleep(0.04)
        _mouse_event(button, True, 2)
        _mouse_event(button, False, 2)


def scroll(dx: float = 0, dy: float = 0) -> None:
    """Scroll in pixels. Positive values scroll up and right, as on Windows."""
    q = _quartz()
    event = q.CGEventCreateScrollWheelEvent(
        None,
        q.kCGScrollEventUnitPixel,
        2,
        int(round(dy)),
        -int(round(dx)),  # CoreGraphics counts left as positive.
    )
    _post(q, event)


def press_key(key_name: str) -> None:
    key = key_name.lower().strip()
    if key in _MEDIA_KEYS:
        _post_media_key(_MEDIA_KEYS[key])
        return
    key_code = _key_code(key)
    if key_code is None:
        if len(key_name) == 1:
            type_text(key_name)
        return
    modifier = _MODIFIERS.get(key)
    if modifier:
        q = _quartz()
        flags = getattr(q, modifier[0])
    else:
        flags = 0
    _send_key(key_code, True, flags)
    _send_key(key_code, False, flags)


def hotkey(keys: List[str]) -> None:
    """Send a key combination, mapping common Windows shortcuts to macOS."""
    normalized = [key.lower().strip() for key in keys]
    key_codes = [
        (key, _MODIFIERS[key][1] if key in _MODIFIERS else _key_code(key))
        for key in normalized
    ]
    key_codes = [(key, code) for key, code in key_codes if code is not None]
    if not key_codes:
        return

    q = _quartz()
    flags = 0
    for key, (flag_name, _) in _MODIFIERS.items():
        if key in normalized:
            flags |= getattr(q, flag_name)
    for _, key_code in key_codes:
        _send_key(key_code, True, flags)
    for _, key_code in reversed(key_codes):
        _send_key(key_code, False, flags)


def type_text(text: str) -> None:
    """Type text through CoreGraphics, including non-ASCII Unicode characters."""
    if not text:
        return
    q = _quartz()
    for character in text:
        if character == "\n":
            press_key("enter")
            continue
        if character == "\t":
            press_key("tab")
            continue
        for down in (True, False):
            event = q.CGEventCreateKeyboardEvent(None, 0, down)
            q.CGEventKeyboardSetUnicodeString(
                event, len(character.encode("utf-16-le")) // 2, character
            )
            _post(q, event)


def open_url(url: str) -> bool:
    url = url.strip()
    if not url:
        return False
    if not (url.startswith("http://") or url.startswith("https://")):
        url = "https://" + url
    return webbrowser.open_new_tab(url)


def get_cursor_pos_opt() -> Optional[Tuple[int, int]]:
    global _last_cursor_pos
    q = _quartz()
    event = q.CGEventCreate(None)
    if event is None:
        return _last_cursor_pos
    point = q.CGEventGetLocation(event)
    try:
        x, y = point.x, point.y
    except AttributeError:
        x, y = point
    _last_cursor_pos = (int(round(x)), int(round(y)))
    return _last_cursor_pos


def get_cursor_pos() -> Tuple[int, int]:
    return get_cursor_pos_opt() or (-1, -1)


def get_normalized_cursor(
    mon: Optional[dict] = None,
    pos: Optional[Tuple[int, int]] = None,
) -> Optional[Tuple[float, float]]:
    cur = pos if pos is not None else get_cursor_pos_opt()
    if cur is None:
        return None
    if mon:
        left = int(mon.get("left", 0))
        top = int(mon.get("top", 0))
        width = max(int(mon.get("width", 1)), 1)
        height = max(int(mon.get("height", 1)), 1)
    else:
        left, top, width, height = 0, 0, 1920, 1080
    nx = max(0.0, min(1.0, (cur[0] - left) / float(width)))
    ny = max(0.0, min(1.0, (cur[1] - top) / float(height)))
    return nx, ny
