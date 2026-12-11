"""Select the native input controller for the current desktop platform."""

import sys

if sys.platform == "win32":
    import input_controller_windows as _backend
elif sys.platform == "darwin":
    import input_controller_macos as _backend
elif sys.platform.startswith("linux"):
    import input_controller_linux as _backend
else:
    raise RuntimeError(f"DeskLink input control is not supported on {sys.platform}.")

move_abs = _backend.move_abs
move_rel = _backend.move_rel
mouse_button = _backend.mouse_button
scroll = _backend.scroll
type_text = _backend.type_text
press_key = _backend.press_key
hotkey = _backend.hotkey
open_url = _backend.open_url
get_cursor_pos_opt = _backend.get_cursor_pos_opt
get_cursor_pos = _backend.get_cursor_pos
get_normalized_cursor = _backend.get_normalized_cursor


def get_environment_error():
    check = getattr(_backend, "environment_error", None)
    return check() if check else None
