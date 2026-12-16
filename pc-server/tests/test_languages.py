import json
import re
import shutil
import subprocess
import unittest
from pathlib import Path

import desktop_app
import desktop_files
import desktop_home
import desktop_panels
import desktop_updates

WEB = Path(__file__).resolve().parents[2] / "mobile-web"
TABLES = {"app.js": "translations", "features-text.js": "T", "panel.js": "T", "sendto.js": "TEXT", "backup.js": "TEXT",
          "update.js": "TEXT", "phonelink.js": "TEXT"}
# Prints every text table of the phone app as JSON, without running the rest of the file.
READ_TABLES = """
const fs = require("fs"), path = require("path"), vm = require("vm");
const tables = JSON.parse(process.argv[2]), out = {};
for (const [file, name] of Object.entries(tables)) {
  const source = fs.readFileSync(path.join(process.argv[1], file), "utf8").replace(/\\r\\n/g, "\\n");
  if (file === "features-text.js") {
    const window = {};
    vm.runInNewContext(source, { window });
    out[file] = window.DeskLinkFeatureText;
    continue;
  }
  const start = source.indexOf(`const ${name} = {`);
  const end = source.indexOf("\\n  };", start);
  out[file] = vm.runInNewContext("(" + source.slice(source.indexOf("{", start), end) + "\\n})");
}
console.log(JSON.stringify(out));
"""


def flat(texts, prefix=""):
    result = {}
    for key, value in texts.items():
        result.update(flat(value, f"{key}.") if isinstance(value, dict) else {prefix + key: value})
    return result


class LanguageTests(unittest.TestCase):
    """Every text exists in Turkish, English and German, and none is an English leftover."""

    def check(self, name, table):
        english = flat(table["en"])
        for lang in ("tr", "de"):
            texts = flat(table[lang])
            self.assertEqual(set(texts), set(english), f"{name} {lang}")
            for key, value in english.items():
                where = f"{name} {lang} {key}"
                self.assertTrue(texts[key].strip(), where)
                self.assertEqual(
                    sorted(re.findall(r"{\w+}", texts[key])), sorted(re.findall(r"{\w+}", value)), where)
                if len(re.sub(r"{\w+}", "", value).split()) > 2:
                    self.assertNotEqual(texts[key], value, where)

    def test_desktop_window(self):
        self.check("desktop_app", desktop_app.LANGUAGES)
        for module in (desktop_home, desktop_files, desktop_panels, desktop_updates):
            self.check(module.__name__, module.TEXT)

    @unittest.skipUnless(shutil.which("node"), "node is not installed")
    def test_phone_app(self):
        result = subprocess.run(
            ["node", "-e", READ_TABLES, str(WEB), json.dumps(TABLES)],
            capture_output=True, text=True, encoding="utf-8", check=True)
        for name, table in json.loads(result.stdout).items():
            self.check(name, table)


if __name__ == "__main__":
    unittest.main()
