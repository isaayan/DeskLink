"""The phone panel's own rules: which shortcuts and sites a custom button may hold."""

import json
import shutil
import subprocess
import unittest
from pathlib import Path

PANEL = Path(__file__).resolve().parents[2] / "mobile-web" / "panel.js"
SCRIPT = """
global.window = {}; global.document = { querySelectorAll: () => [] };
require(process.argv[1]);
const P = window.DeskLinkPanel;
const cases = JSON.parse(process.argv[2]);
console.log(JSON.stringify({
  keys: cases.keys.map((k) => P.parseKeys(k)),
  sites: cases.sites.map((s) => P.siteUrl(s)),
}));
"""


@unittest.skipUnless(shutil.which("node"), "Node.js is not installed")
class PhonePanelRules(unittest.TestCase):
    def run_panel(self, keys=(), sites=()):
        out = subprocess.run(
            ["node", "-e", SCRIPT, str(PANEL), json.dumps({"keys": list(keys), "sites": list(sites)})],
            capture_output=True, text=True, timeout=30, check=True,
        )
        return json.loads(out.stdout)

    def test_shortcuts_are_known_keys_only(self):
        result = self.run_panel(keys=["Ctrl+Shift+M", "cmd+q", "esc", "ctrl+rm -rf", "", "a+b+c+d+e+f+g"])
        self.assertEqual(result["keys"], [["ctrl", "shift", "m"], ["meta", "q"], ["escape"], None, None, None])

    def test_buttons_open_web_sites_only(self):
        result = self.run_panel(sites=["youtube.com", "http://192.168.1.5:8080/x", "javascript:alert(1)", "file:///C:/x", "a b"])
        self.assertEqual(result["sites"][:2], ["https://youtube.com/", "http://192.168.1.5:8080/x"])
        self.assertEqual(result["sites"][2:], [None, None, None])


if __name__ == "__main__":
    unittest.main()
