"""Linux X11 mouse and keyboard control through pynput."""

import os
import webbrowser
from typing import List, Mapping, Optional, Tuple


def environment_error(environ: Optional[Mapping[str, str]] = None) -> Optional[str]:
    env = os.environ if environ is None else environ
    session_type = env.get("XDG_SESSION_TYPE", "").lower()
    if session_type == "wayland" or (
        env.get("WAYLAND_DISPLAY") and session_type != "x11"
    ):
        return (
            "DeskLink currently supports Linux X11/Xorg sessions only. "
            "Log out and choose an Xorg session to use remote control."
        )
    if not env.get("DISPLAY"):
        return (
            "DeskLink needs an active X11 display. Start it from a graphical "
            "desktop session with DISPLAY set."
        )
    return None


def _controllers():
    error = environment_error()
    if error:
        raise RuntimeError(error)
    try:
        from pynput import keyboard, mouse
    except ImportError as exc:
        raise RuntimeError(
            "Linux input control requires pynput. Reinstall DeskLink dependencies."
        ) from exc
    return mouse.Controller(), keyboard.Controller(), mouse, keyboard


def _virtual_screen_rect() -> Tuple[int, int, int, int]:
    import mss

    with (getattr(mss, "MSS", None) or mss.mss)() as screen:
        virtual = screen.monitors[0]
    return (
        int(virtual["left"]),
        int(virtual["top"]),
        max(int(virtual["width"]), 1),
        max(int(virtual["height"]), 1),
    )


def move_abs(nx: float, ny: float, monitor: Optional[dict] = None) -> None:
    nx = max(0.0, min(1.0, float(nx)))
    ny = max(0.0, min(1.0, float(ny)))
    if monitor:
        left = int(monitor["left"])
        top = int(monitor["top"])
        width = max(int(monitor["width"]), 1)
        height = max(int(monitor["height"]), 1)
    else:
        left, top, width, height = _virtual_screen_rect()
    mouse_controller, _, _, _ = _controllers()
    mouse_controller.position = (
        int(round(left + nx * width)),
        int(round(top + ny * height)),
    )


def move_rel(dx: float, dy: float) -> None:
    mouse_controller, _, _, _ = _controllers()
    mouse_controller.move(int(round(dx)), int(round(dy)))


def mouse_button(button: str, action: str) -> None:
    mouse_controller, _, mouse, _ = _controllers()
    button_map = {
        "right": mouse.Button.right,
        "middle": mouse.Button.middle,
        "left": mouse.Button.left,
    }
    selected_button = button_map.get(button.lower(), mouse.Button.left)
    if action == "down":
        mouse_controller.press(selected_button)
    elif action == "up":
        mouse_controller.release(selected_button)
    elif action in ("click", "click2"):
        mouse_controller.click(selected_button)
    elif action == "dblclick":
        mouse_controller.click(selected_button, count=2)


_WHEEL_NOTCH = 120  # Phones send Windows wheel units; X11 scrolls whole notches.
_scroll_remainder = [0.0, 0.0]


def scroll(dx: float = 0, dy: float = 0) -> None:
    mouse_controller, _, _, _ = _controllers()
    notches = []
    for axis, delta in enumerate((dx, dy)):
        total = _scroll_remainder[axis] + delta
        whole = int(total / _WHEEL_NOTCH)
        _scroll_remainder[axis] = total - whole * _WHEEL_NOTCH
        notches.append(whole)
    if any(notches):
        mouse_controller.scroll(*notches)


_KEY_ALIASES = {
    "control": "ctrl",
    "win": "cmd",
    "meta": "cmd",
    "return": "enter",
    "escape": "esc",
    "pageup": "page_up",
    "pagedown": "page_down",
    "capslock": "caps_lock",
    "printscreen": "print_screen",
    "volume_up": "media_volume_up",
    "volume_down": "media_volume_down",
    "volume_mute": "media_volume_mute",
    "media_prev": "media_previous",
}


def _key(key_name: str, keyboard):
    normalized = key_name.lower().strip()
    alias = _KEY_ALIASES.get(normalized, normalized)
    if len(alias) == 1:
        return keyboard.KeyCode.from_char(alias)
    return getattr(keyboard.Key, alias, None)


def press_key(key_name: str) -> None:
    _, keyboard_controller, _, keyboard = _controllers()
    key = _key(key_name, keyboard)
    if key is not None:
        keyboard_controller.press(key)
        keyboard_controller.release(key)
    elif len(key_name) == 1:
        keyboard_controller.type(key_name)


def hotkey(keys: List[str]) -> None:
    _, keyboard_controller, _, keyboard = _controllers()
    pressed = []
    try:
        for key_name in keys:
            key = _key(key_name, keyboard)
            if key is not None:
                keyboard_controller.press(key)
                pressed.append(key)
    finally:
        for key in reversed(pressed):
            keyboard_controller.release(key)


def type_text(text: str) -> None:
    if not text:
        return
    _, keyboard_controller, _, _ = _controllers()
    for character in text:
        if character == "\n":
            press_key("enter")
        elif character == "\t":
            press_key("tab")
        else:
            keyboard_controller.type(character)


def open_url(url: str) -> bool:
    url = url.strip()
    if not url:
        return False
    if not (url.startswith("http://") or url.startswith("https://")):
        url = "https://" + url
    return webbrowser.open_new_tab(url)


def get_cursor_pos_opt() -> Optional[Tuple[int, int]]:
    mouse_controller, _, _, _ = _controllers()
    x, y = mouse_controller.position
    return int(x), int(y)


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
        left, top, width, height = _virtual_screen_rect()
    nx = max(0.0, min(1.0, (cur[0] - left) / float(width)))
    ny = max(0.0, min(1.0, (cur[1] - top) / float(height)))
    return nx, ny
