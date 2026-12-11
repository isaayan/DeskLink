"""Assemble the website into _site/, ready to publish.

The live demo runs the real phone client, so it is copied from mobile-web/
with one extra script that swaps the network connection for a pretend computer.

Preview: python scripts/build-site.py && python -m http.server -d _site 8080
"""

import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "_site"
PHONE = OUT / "demo" / "phone"

PAGE_CHANGES = (
    ("<head>", '<head>\n  <meta name="robots" content="noindex">\n  <script src="../phone.js"></script>'),
    ('  <link rel="manifest" href="manifest.json" />\n', ""),
    ("""href="assets/styles.css" onerror="this.href='styles.css'\"""", 'href="styles.css"'),
)


def main() -> None:
    if OUT.exists():
        shutil.rmtree(OUT)
    shutil.copytree(ROOT / "website", OUT)
    shutil.copytree(ROOT / "mobile-web", PHONE)
    page = PHONE / "index.html"
    html = page.read_text(encoding="utf-8")
    for old, new in PAGE_CHANGES:
        if html.count(old) != 1:
            raise SystemExit(f"mobile-web/index.html changed; expected exactly one: {old}")
        html = html.replace(old, new)
    start = html.index('<script src="assets/app.js"')
    end = html.index("</script>", start)
    html = html[:start] + '<script src="app.js">' + html[end:]
    page.write_text(html, encoding="utf-8")
    (PHONE / "manifest.json").unlink()
    print(f"Website ready in {OUT}")


if __name__ == "__main__":
    main()
