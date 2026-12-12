import json
import re
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import desktop_app


class DesktopConfigTests(unittest.TestCase):
    def load_from_text(self, text):
        temporary_directory = tempfile.TemporaryDirectory()
        self.addCleanup(temporary_directory.cleanup)
        config_path = Path(temporary_directory.name) / "config.json"
        config_path.write_text(text, encoding="utf-8")
        with patch.object(desktop_app, "CONFIG_PATH", config_path):
            return desktop_app.load_config()

    def test_non_object_config_uses_safe_defaults(self):
        config = self.load_from_text("[]")

        self.assertEqual(config["port"], 8765)
        self.assertRegex(config["pin"], re.compile(r"^[0-9]{6}$"))

    def test_invalid_settings_are_replaced_with_safe_defaults(self):
        config = self.load_from_text(
            json.dumps(
                {
                    "pin": "12x4",
                    "port": "not-a-port",
                    "quality": 1000,
                    "fps": 24,
                    "max_width": 1280,
                    "language": "fr",
                }
            )
        )

        self.assertRegex(config["pin"], re.compile(r"^[0-9]{6}$"))
        self.assertEqual(config["port"], 8765)
        self.assertEqual(config["quality"], 62)
        self.assertEqual(config["fps"], 24)
        self.assertEqual(config["language"], "tr")

    def test_server_config_supports_windowed_process_without_stdout(self):
        with patch.object(desktop_app.sys, "stdout", None):
            config = desktop_app.create_server_config()

        self.assertIsNone(config.log_config)

    def test_save_config_creates_missing_application_data_directory(self):
        temporary_directory = tempfile.TemporaryDirectory()
        self.addCleanup(temporary_directory.cleanup)
        config_path = Path(temporary_directory.name) / "DeskLink" / "config.json"

        with patch.object(desktop_app, "CONFIG_PATH", config_path):
            saved = desktop_app.save_config({"language": "en"})

        self.assertTrue(saved)
        self.assertEqual(json.loads(config_path.read_text(encoding="utf-8")), {"language": "en"})


    def test_busy_port_moves_to_the_next_free_port(self):
        import socket

        with socket.socket() as busy:
            busy.bind(("0.0.0.0", 0))
            busy.listen()
            port = busy.getsockname()[1]
            self.assertFalse(desktop_app.port_is_free(port))
            self.assertNotEqual(desktop_app.find_free_port(port), port)

    def test_settings_never_live_next_to_the_app(self):
        path = desktop_app.resolve_config_path()
        self.assertNotEqual(path.parent, desktop_app.APP_DIR)
        self.assertEqual(path.parent.name, "DeskLink")

    def test_settings_next_to_the_app_are_moved_away(self):
        temporary_directory = tempfile.TemporaryDirectory()
        self.addCleanup(temporary_directory.cleanup)
        base = Path(temporary_directory.name)
        old, new = base / "Downloads" / "config.json", base / "AppData" / "DeskLink" / "config.json"
        old.parent.mkdir()
        old.write_text('{"pin": "482913"}', encoding="utf-8")
        desktop_app.move_legacy_config(old, new)
        self.assertFalse(old.exists())
        self.assertEqual(json.loads(new.read_text(encoding="utf-8")), {"pin": "482913"})
        if sys.platform != "win32":
            self.assertEqual(new.stat().st_mode & 0o777, 0o600)

    def test_settings_are_hidden_from_phones(self):
        import files

        self.assertTrue(files.is_protected(desktop_app.CONFIG_PATH))
        self.assertTrue(files.is_protected(desktop_app.LEGACY_CONFIG_PATH))


if __name__ == "__main__":
    unittest.main()
