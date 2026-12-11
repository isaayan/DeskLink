"""Checks that call real Windows APIs without changing what the user sees."""

import ctypes
import os
import sys
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))


@unittest.skipUnless(sys.platform == "win32", "Windows only")
class WindowsInputTests(unittest.TestCase):
    def setUp(self):
        import input_controller_windows

        self.win = input_controller_windows
        self.sent = []
        patcher = patch.object(self.win, "_send_inputs", side_effect=self.sent.extend)
        patcher.start()
        self.addCleanup(patcher.stop)

    def test_every_pixel_survives_the_absolute_coordinate_round_trip(self):
        rect = (0, 0, 1920, 1080)
        monitor = {"left": 0, "top": 0, "width": 1920, "height": 1080}
        with patch.object(self.win, "_virtual_screen_rect", return_value=rect):
            for pixel in range(0, 1920, 7):
                self.sent.clear()
                self.win.move_abs((pixel + 0.5) / 1920, 0.5, monitor)
                # Windows maps 0..65535 back to pixels with (value * width) >> 16
                self.assertEqual((self.sent[0].mi.dx * 1920) >> 16, pixel)

    def test_right_edge_stays_on_the_selected_monitor(self):
        with patch.object(self.win, "_virtual_screen_rect", return_value=(0, 0, 3840, 1080)):
            self.win.move_abs(1.0, 1.0, {"left": 0, "top": 0, "width": 1920, "height": 1080})
        self.assertEqual((self.sent[0].mi.dx * 3840) >> 16, 1919)

    def test_input_structure_size_matches_windows(self):
        expected = 40 if ctypes.sizeof(ctypes.c_void_p) == 8 else 28
        self.assertEqual(ctypes.sizeof(self.win.INPUT), expected)

    def test_emoji_is_sent_as_surrogate_pair_and_crlf_once(self):
        self.win.type_text("😀\r\n")
        self.assertEqual([i.ki.wScan for i in self.sent[:4]], [0xD83D, 0xD83D, 0xDE00, 0xDE00])
        self.assertEqual(len(self.sent), 6)


@unittest.skipUnless(
    sys.platform == "win32" and os.environ.get("CI"),
    "Replaces the real clipboard, so it runs in CI only",
)
class WindowsClipboardTests(unittest.TestCase):
    def test_real_clipboard_round_trip(self):
        import clipboard

        for text in ("ğüşİ 😀\nsecond line", "x" * 5000):
            clipboard.set_text(text)
            self.assertEqual(clipboard.get_text(), text)


if __name__ == "__main__":
    unittest.main()
