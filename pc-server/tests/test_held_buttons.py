import asyncio
import time
import unittest
from unittest.mock import patch

import server


class HeldButtonTests(unittest.TestCase):
    """The left button must never stay pressed on the computer."""

    def setUp(self):
        self.loop = asyncio.new_event_loop()
        self.session = server.ClientSession(self.loop)
        self.buttons = []
        for target in (
            patch.object(server.ic, "mouse_button", lambda b, a: self.buttons.append((b, a))),
            patch.object(server.ic, "move_abs", lambda *a: None),
            patch.object(server, "_make_cursor_msg", lambda *a, **k: None),
            patch.object(server.state, "view_only", False),
        ):
            target.start()
            self.addCleanup(target.stop)
        self.addCleanup(self.loop.close)

    def flush(self):
        server._input_executor.submit(lambda: None).result()

    def test_up_at_an_impossible_point_still_lets_go(self):
        self.session.run_input({"type": "mouse_down", "button": "left"})
        self.session.run_input({"type": "mouse_up", "button": "left", "x": "?", "y": None})
        self.assertEqual(self.buttons, [("left", "down"), ("left", "up")])
        self.assertFalse(self.session.held_buttons)

    def test_a_failed_up_is_tried_again_when_the_phone_leaves(self):
        self.session.run_input({"type": "mouse_down", "button": "left"})
        with patch.object(server.ic, "mouse_button", side_effect=OSError):
            with self.assertRaises(OSError):
                self.session.run_input({"type": "mouse_up", "button": "left"})
        self.session.release_buttons()
        self.assertEqual(self.buttons[-1], ("left", "up"))

    def test_a_silent_phone_lets_go_but_a_talking_one_keeps_dragging(self):
        self.session.run_input({"type": "mouse_down", "button": "left"})
        self.session.release_if_silent()
        self.flush()
        self.assertEqual(self.buttons, [("left", "down")])
        self.session.last_heard = time.monotonic() - server.SILENT_SECONDS - 1
        self.session.release_if_silent()
        self.flush()
        self.assertEqual(self.buttons, [("left", "down"), ("left", "up")])

    def test_switching_the_screen_tells_the_other_phones(self):
        told = []
        self.session.post = told.append
        screens = [{"left": 0, "top": 0, "width": 10, "height": 10}] * 3
        with patch.object(server.state, "get_monitors", lambda: screens), \
                patch.object(server.state, "active_monitor", 1), \
                patch.object(server.state, "clients", {self.session}):
            server.handle_input_command({"type": "config", "monitor": 2})
            server.handle_input_command({"type": "config", "monitor": 2})
        self.assertEqual(told, [{"type": "meta", "active_monitor": 2}])


if __name__ == "__main__":
    unittest.main()
