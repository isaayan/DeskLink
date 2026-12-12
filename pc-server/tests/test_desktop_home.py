import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import desktop_home
import desktop_ui


class DesktopTextTests(unittest.TestCase):
    def test_every_language_has_every_text(self):
        english = set(desktop_home.TEXT["en"])
        for language, table in desktop_home.TEXT.items():
            self.assertEqual(set(table), english, language)

    def test_every_page_has_a_side_bar_label(self):
        for page in desktop_home.PAGES:
            self.assertIn(f"nav_{page}", desktop_home.TEXT["en"])

    def test_app_fonts_ship_with_their_licenses(self):
        fonts = Path(desktop_home.__file__).resolve().parent / "assets" / "fonts"
        for name in desktop_ui.FONT_FILES + ("OFL-gabarito.txt", "OFL-instrument-sans.txt"):
            self.assertTrue((fonts / name).is_file(), name)


if __name__ == "__main__":
    unittest.main()
