"""Assemble the website into _site/, ready to publish.

The live demo runs the real phone client, so it is copied from mobile-web/
with one extra script that swaps the network connection for a pretend computer.
The phone client is also published as-is under app/, so a phone can connect
to a computer from any network without installing anything.

Preview: python scripts/build-site.py && python -m http.server -d _site 8080
"""

import json
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "_site"
PHONE = OUT / "demo" / "phone"
APP = OUT / "app"

SHARED_CHANGES = (
    ("""href="assets/styles.css" onerror="this.href='styles.css'\"""", 'href="styles.css"'),
    ('base = "assets/";', 'base = "";'),
)
DEMO_CHANGES = SHARED_CHANGES + (
    ("<head>", '<head>\n  <meta name="robots" content="noindex">\n  <script src="../phone.js"></script>'),
    ('  <link rel="manifest" href="manifest.json" />\n', ""),
)
APP_CHANGES = SHARED_CHANGES + (
    ("<head>", '<head>\n  <meta name="robots" content="noindex">'),
)
APP_MANIFEST = {
    "start_url": "./",
    "scope": "./",
    "icons": [
        {"src": "icon-192.png", "sizes": "192x192", "type": "image/png", "purpose": "any maskable"},
        {"src": "icon-512.png", "sizes": "512x512", "type": "image/png", "purpose": "any maskable"},
    ],
}


def copy_client(target: Path, changes) -> None:
    shutil.copytree(ROOT / "mobile-web", target)
    page = target / "index.html"
    html = page.read_text(encoding="utf-8")
    for old, new in changes:
        if html.count(old) != 1:
            raise SystemExit(f"mobile-web/index.html changed; expected exactly one: {old}")
        html = html.replace(old, new)
    page.write_text(html, encoding="utf-8")


def main() -> None:
    if OUT.exists():
        shutil.rmtree(OUT)
    shutil.copytree(ROOT / "website", OUT)
    copy_client(PHONE, DEMO_CHANGES)
    (PHONE / "manifest.json").unlink()
    copy_client(APP, APP_CHANGES)
    manifest = json.loads((APP / "manifest.json").read_text(encoding="utf-8"))
    manifest.update(APP_MANIFEST)
    (APP / "manifest.json").write_text(json.dumps(manifest, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"Website ready in {OUT}")


if __name__ == "__main__":
    main()
