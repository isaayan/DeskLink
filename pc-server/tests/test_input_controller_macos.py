import importlib
import sys
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock, patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import input_controller_macos as macos
import input_controller as controller


class FakeQuartz:
    kCGHIDEventTap = 0
    kCGMouseButtonLeft = 0
    kCGMouseButtonRight = 1
    kCGMouseButtonCenter = 2
    kCGEventMouseMoved = 5
    kCGEventLeftMouseDown = 1
    kCGEventLeftMouseUp = 2
    kCGEventRightMouseDown = 3
    kCGEventRightMouseUp = 4
    kCGEventOtherMouseDown = 25
    kCGEventOtherMouseUp = 26
    kCGMouseEventClickState = 1
    kCGScrollEventUnitPixel = 0
    kCGEventLeftMouseDragged = 6
    kCGEventFlagMaskShift = 1 << 17
    kCGEventFlagMaskAlternate = 1 << 19
    kCGEventFlagMaskCommand = 1 << 20

    def __init__(self):
        self.posted = []
        self.unicode_events = []

    def CGEventCreateMouseEvent(self, _source, event_type, location, button):
        return SimpleNamespace(
            event_type=event_type, location=location, button=button, flags=0
        )

    def CGEventCreateKeyboardEvent(self, _source, key_code, down):
        return SimpleNamespace(key_code=key_code, down=down, flags=0)

    def CGEventCreateScrollWheelEvent(self, _source, _unit, axes, dy, dx):
        return SimpleNamespace(axes=axes, dy=dy, dx=dx)

    def CGEventSetIntegerValueField(self, event, _field, value):
        event.click_state = value

    def CGEventSetFlags(self, event, flags):
        event.flags = flags

    def CGEventKeyboardSetUnicodeString(self, event, length, value):
        self.unicode_events.append((length, value, event.down))

    def CGEventPost(self, _tap, event):
        self.posted.append(event)

    def CGEventCreate(self, _source):
        return object()

    def CGEventGetLocation(self, _event):
        return SimpleNamespace(x=250, y=100)


class MacInputControllerTests(unittest.TestCase):
    def setUp(self):
        self.quartz = FakeQuartz()
        self.quartz_patcher = patch.object(macos, "_quartz", return_value=self.quartz)
        self.quartz_patcher.start()
        self.addCleanup(self.quartz_patcher.stop)
        self.cursor_patcher = patch.object(macos, "_last_cursor_pos", None)
        self.cursor_patcher.start()
        self.addCleanup(self.cursor_patcher.stop)

    def test_absolute_motion_uses_monitor_origin_and_normalized_coordinates(self):
        macos.move_abs(
            1.0,
            0.5,
            {"left": -1280, "top": 40, "width": 1280, "height": 800},
        )

        self.assertEqual(self.quartz.posted[0].location, (0, 440))

    def test_common_windows_shortcut_maps_to_macos_command(self):
        macos.hotkey(["ctrl", "t"])

        self.assertEqual(
            [(event.key_code, event.down) for event in self.quartz.posted],
            [(0x37, True), (0x11, True), (0x11, False), (0x37, False)],
        )
        self.assertTrue(
            all(event.flags == self.quartz.kCGEventFlagMaskCommand for event in self.quartz.posted)
        )

    def test_unicode_text_sends_press_and_release_events(self):
        macos.type_text("ş")

        self.assertEqual(
            self.quartz.unicode_events,
            [(1, "ş", True), (1, "ş", False)],
        )

    def test_cursor_normalization_respects_negative_monitor_origin(self):
        normalized = macos.get_normalized_cursor(
            {"left": -500, "top": 0, "width": 1000, "height": 400},
        )

        self.assertEqual(normalized, (0.75, 0.25))

    def test_missing_accessibility_permission_requests_access_and_fails_loudly(self):
        self.quartz.CGPreflightPostEventAccess = lambda: False
        self.quartz.CGRequestPostEventAccess = Mock(return_value=False)

        with self.assertRaises(PermissionError):
            macos.move_abs(0.5, 0.5, {"left": 0, "top": 0, "width": 100, "height": 100})

        self.quartz.CGRequestPostEventAccess.assert_called_once_with()

    def test_moving_while_button_is_held_drags(self):
        macos.mouse_button("left", "down")
        macos.move_abs(0.5, 0.5, {"left": 0, "top": 0, "width": 100, "height": 100})
        macos.mouse_button("left", "up")
        macos.move_abs(0.5, 0.5, {"left": 0, "top": 0, "width": 100, "height": 100})

        types = [event.event_type for event in self.quartz.posted]
        self.assertEqual(types, [1, 6, 2, 5])

    def test_media_key_posts_press_and_release(self):
        with patch.object(macos, "_post_media_key") as post_media_key:
            macos.press_key("volume_up")

        post_media_key.assert_called_once_with(0)

    def test_punctuation_is_typed_instead_of_using_wrong_key_code(self):
        macos.press_key(",")

        self.assertEqual(self.quartz.unicode_events, [(1, ",", True), (1, ",", False)])

    def test_scroll_uses_pixels_and_flips_horizontal_direction(self):
        macos.scroll(30, -45)

        self.assertEqual((self.quartz.posted[0].dy, self.quartz.posted[0].dx), (-45, -30))

    def test_platform_dispatcher_can_select_macos_backend(self):
        current_platform = sys.platform
        try:
            with patch.object(sys, "platform", "darwin"):
                importlib.reload(controller)
                self.assertIs(controller._backend, macos)
        finally:
            with patch.object(sys, "platform", current_platform):
                importlib.reload(controller)


if __name__ == "__main__":
    unittest.main()
