import importlib
import sys
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import input_controller as controller
import input_controller_linux as linux


class FakeMouseController:
    def __init__(self):
        self.position = (0, 0)
        self.moves = []
        self.pressed = []
        self.released = []
        self.clicks = []
        self.scrolls = []

    def move(self, dx, dy):
        self.moves.append((dx, dy))

    def press(self, button):
        self.pressed.append(button)

    def release(self, button):
        self.released.append(button)

    def click(self, button, count=1):
        self.clicks.append((button, count))

    def scroll(self, dx, dy):
        self.scrolls.append((dx, dy))


class FakeKeyboardController:
    def __init__(self):
        self.pressed = []
        self.released = []
        self.typed = []

    def press(self, key):
        self.pressed.append(key)

    def release(self, key):
        self.released.append(key)

    def type(self, text):
        self.typed.append(text)


class LinuxInputControllerTests(unittest.TestCase):
    def setUp(self):
        self.mouse_controller = FakeMouseController()
        self.keyboard_controller = FakeKeyboardController()
        self.mouse_module = SimpleNamespace(
            Button=SimpleNamespace(left="left", right="right", middle="middle")
        )
        self.keyboard_module = SimpleNamespace(
            Key=SimpleNamespace(ctrl="ctrl", enter="enter", tab="tab"),
            KeyCode=SimpleNamespace(from_char=lambda char: f"char:{char}"),
        )
        self.controllers_patcher = patch.object(
            linux,
            "_controllers",
            return_value=(
                self.mouse_controller,
                self.keyboard_controller,
                self.mouse_module,
                self.keyboard_module,
            ),
        )
        linux._scroll_remainder[:] = [0.0, 0.0]
        self.controllers_patcher.start()
        self.addCleanup(self.controllers_patcher.stop)

    def test_environment_check_rejects_wayland_even_with_xwayland(self):
        error = linux.environment_error(
            {
                "XDG_SESSION_TYPE": "wayland",
                "WAYLAND_DISPLAY": "wayland-0",
                "DISPLAY": ":0",
            }
        )

        self.assertIn("X11/Xorg", error)

    def test_environment_check_accepts_xorg_display(self):
        error = linux.environment_error(
            {"XDG_SESSION_TYPE": "x11", "DISPLAY": ":0"}
        )

        self.assertIsNone(error)

    def test_environment_check_requires_display(self):
        error = linux.environment_error({"XDG_SESSION_TYPE": "x11"})

        self.assertIn("DISPLAY", error)

    def test_absolute_motion_uses_selected_monitor_bounds(self):
        linux.move_abs(
            0.5,
            0.25,
            {"left": 100, "top": 40, "width": 800, "height": 600},
        )

        self.assertEqual(self.mouse_controller.position, (500, 190))

    def test_hotkey_releases_modifiers_in_reverse_order(self):
        linux.hotkey(["ctrl", "t"])

        self.assertEqual(self.keyboard_controller.pressed, ["ctrl", "char:t"])
        self.assertEqual(self.keyboard_controller.released, ["char:t", "ctrl"])

    def test_unicode_text_and_control_characters_are_sent(self):
        linux.type_text("Hi é\n\t")

        self.assertEqual(self.keyboard_controller.typed, ["H", "i", " ", "é"])
        self.assertEqual(self.keyboard_controller.pressed, ["enter", "tab"])
        self.assertEqual(self.keyboard_controller.released, ["enter", "tab"])

    def test_mouse_buttons_and_scroll_are_forwarded(self):
        linux.mouse_button("right", "click")
        linux.scroll(120, -240)

        self.assertEqual(
            self.mouse_controller.clicks,
            [(self.mouse_module.Button.right, 1)],
        )
        self.assertEqual(self.mouse_controller.scrolls, [(1, -2)])

    def test_small_scroll_steps_accumulate_into_wheel_notches(self):
        for _ in range(8):
            linux.scroll(0, 15)

        self.assertEqual(self.mouse_controller.scrolls, [(0, 1)])

    def test_media_keys_sent_by_the_phone_are_known(self):
        self.keyboard_module.Key.media_volume_mute = "vol-mute"
        self.keyboard_module.Key.media_previous = "prev"
        linux.press_key("volume_mute")
        linux.press_key("media_prev")

        self.assertEqual(self.keyboard_controller.pressed, ["vol-mute", "prev"])

    def test_platform_dispatcher_can_select_linux_backend(self):
        current_platform = sys.platform
        try:
            with patch.object(sys, "platform", "linux"):
                importlib.reload(controller)
                self.assertIs(controller._backend, linux)
        finally:
            with patch.object(sys, "platform", current_platform):
                importlib.reload(controller)


if __name__ == "__main__":
    unittest.main()
