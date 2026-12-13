"""The phone's QR scanner only follows DeskLink codes for computers on the home network."""

import json
import shutil
import subprocess
import unittest
from pathlib import Path

SCANNER = Path(__file__).resolve().parents[2] / "mobile-web" / "scanner.js"
SCRIPT = """
global.window = {}; global.document = { getElementById: () => null };
require(process.argv[1]);
const urls = JSON.parse(process.argv[2]);
console.log(JSON.stringify(urls.map((u) => window.DeskLinkScanner.localTarget(u))));
"""


@unittest.skipUnless(shutil.which("node"), "Node.js is not installed")
class PhoneScannerRules(unittest.TestCase):
    def targets(self, *urls):
        out = subprocess.run(["node", "-e", SCRIPT, str(SCANNER), json.dumps(urls)],
                             capture_output=True, text=True, timeout=30, check=True)
        return json.loads(out.stdout)

    def test_reads_the_same_wifi_code(self):
        [found] = self.targets("http://192.168.1.35:8765/#pin=482913")
        self.assertEqual(found, {"host": "192.168.1.35:8765", "pin": "482913", "url": "http://192.168.1.35:8765/#pin=482913"})

    def test_ignores_other_addresses_and_schemes(self):
        found = self.targets(
            "http://example.com:8765/#pin=1234",
            "https://192.168.1.35:8765/#pin=1234",
            "http://192.168.1.35/#pin=1234",
            "http://192.168.1.35:8765/#pin=12",
            "http://8.8.8.8:8765/#pin=1234",
            "javascript:alert(1)",
        )
        self.assertEqual(found, [None] * 6)


if __name__ == "__main__":
    unittest.main()


JSQR = SCANNER.parent / "jsqr.js"
DECODE = """
const jsQR = require(process.argv[1]);
const [w, h, ...px] = JSON.parse(require("fs").readFileSync(0, "utf8"));
const found = jsQR(Uint8ClampedArray.from(px), w, h);
console.log(JSON.stringify(found ? found.data : null));
"""


@unittest.skipUnless(shutil.which("node"), "Node.js is not installed")
class PhoneQrReader(unittest.TestCase):
    """Browsers without their own QR reader (iPhone Safari, desktop browsers) use jsQR."""

    def decode(self, text):
        import qrcode

        image = qrcode.make(text, box_size=6, border=4).convert("RGBA")
        data = [image.width, image.height, *image.tobytes()]
        out = subprocess.run(["node", "-e", DECODE, str(JSQR)], input=json.dumps(data),
                             capture_output=True, text=True, timeout=60, check=True)
        return json.loads(out.stdout)

    def test_reads_the_same_wifi_code(self):
        url = "http://192.168.1.35:8765/#pin=482913"
        self.assertEqual(self.decode(url), url)

    def test_reads_the_anywhere_code(self):
        url = "https://isaayan.github.io/DeskLink/app/#c=abcdefghijklmnopqrstuvwxyz0123456789"
        self.assertEqual(self.decode(url), url)
