import sys
from pathlib import Path
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import server


MONITOR = {"left": 0, "top": 0, "width": 1920, "height": 1080}


class InputValidationTests(unittest.TestCase):
    def setUp(self):
        self.monitor_patcher = patch.object(
            server.state, "current_monitor_rect", return_value=MONITOR
        )
        self.cursor_patcher = patch.object(
            server, "_make_cursor_msg", return_value={"type": "cursor", "x": 0.5, "y": 0.5}
        )
        self.monitor_patcher.start()
        self.cursor_patcher.start()
        self.addCleanup(self.monitor_patcher.stop)
        self.addCleanup(self.cursor_patcher.stop)

    def test_non_finite_mouse_coordinates_are_ignored(self):
        with patch.object(server.ic, "move_abs") as move_abs:
            result = server.handle_input_command(
                {"type": "move_abs", "x": float("nan"), "y": 0.5}
            )

        self.assertIsNone(result)
        move_abs.assert_not_called()

    def test_non_finite_relative_mouse_values_are_ignored(self):
        with patch.object(server.ic, "move_rel") as move_rel:
            result = server.handle_input_command(
                {"type": "move_rel", "dx": float("inf"), "dy": 1}
            )

        self.assertIsNone(result)
        move_rel.assert_not_called()

    def test_absolute_mouse_coordinates_are_clamped(self):
        with patch.object(server.ic, "move_abs") as move_abs:
            server.handle_input_command({"type": "move_abs", "x": 2, "y": -1})

        move_abs.assert_called_once_with(1.0, 0.0, MONITOR)

    def test_invalid_double_click_count_falls_back_to_single_click(self):
        with patch.object(server.ic, "mouse_button") as mouse_button, patch.object(
            server.time, "sleep"
        ):
            server.handle_input_command(
                {"type": "click", "button": "left", "count": "invalid"}
            )

        mouse_button.assert_called_once_with("left", "click")

    def test_non_http_url_is_not_opened(self):
        with patch.object(server.ic, "open_url") as open_url:
            server.handle_input_command({"type": "open_url", "url": "file:///etc/passwd"})

        open_url.assert_not_called()

    def test_malformed_scroll_values_are_ignored(self):
        with patch.object(server.ic, "scroll") as scroll:
            result = server.handle_input_command({"type": "scroll", "dx": "invalid"})

        self.assertIsNone(result)
        scroll.assert_not_called()

    def test_http_url_is_allowed(self):
        with patch.object(server.ic, "open_url") as open_url:
            server.handle_input_command({"type": "open_url", "url": "https://example.com"})

        open_url.assert_called_once_with("https://example.com")


if __name__ == "__main__":
    unittest.main()
