import json
import shutil
import subprocess
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
# Loads the phone's files into a small stand-in for a browser page.
PAGE = """
const fs = require("fs"), path = require("path"), vm = require("vm");
const store = {};
const window = { crypto: globalThis.crypto };
const page = vm.createContext({
  window, crypto: globalThis.crypto, TextEncoder, URLSearchParams, URL, Blob, btoa, setTimeout, clearTimeout, console,
  Uint8Array, Uint32Array, DataView,
  navigator: { userAgent: "Android" }, document: {},
  localStorage: { getItem: (k) => store[k] ?? null, setItem: (k, v) => { store[k] = v; } },
});
const load = (name) => vm.runInContext(fs.readFileSync(path.join(process.argv[1], name), "utf8"), page);
const wait = (ms) => new Promise((resolve) => setTimeout(resolve, ms));
const show = (value) => console.log(JSON.stringify(value));
"""

LINKED = PAGE + """
load("transport.js"); load("phonelink.js");
const link = window.DeskLinkPhoneLink;
// Two ends joined directly, the way an open channel behaves.
const pair = () => {
  const make = () => ({ readyState: 1, bufferedAmount: 0, sent: [], send(data) {
    this.sent.push(typeof data);
    const copy = typeof data === "string" ? data : new Blob([data]);
    setTimeout(() => this.other.onmessage({ data: copy }), 0);
  } });
  const a = make(), b = make();
  a.other = b; b.other = a;
  return [a, b];
};
const memory = (limit = 1e9, broken = false) => ({
  limit, files: {}, dropped: [],
  async start(item) { item.parts = []; },
  async write(item, data) { if (broken) throw new Error("full"); item.parts.push(Buffer.from(data)); },
  async end(item) { this.files[item.name] = Buffer.concat(item.parts); },
  abort(item) { this.dropped.push(item.name); },
});
const file = (name, data) => Object.assign(new Blob([data]), { name });
const settled = async (...ends) => { for (let i = 0; i < 400 && ends.some((e) => e.busy); i++) await wait(10); await wait(30); };
const states = (end) => Object.fromEntries(end.items.map((i) => [i.name || i.text, i.state]));
"""


def run(script):
    result = subprocess.run(
        ["node", "-e", script, str(ROOT / "mobile-web")], capture_output=True, text=True, encoding="utf-8", timeout=60)
    if result.returncode:
        raise AssertionError(result.stderr)
    return json.loads(result.stdout)


@unittest.skipUnless(shutil.which("node"), "node is not installed")
class PhoneLinkTests(unittest.TestCase):
    def test_codes_are_read_back_and_kept_apart_from_computers(self):
        result = run(LINKED + """
          const key = link.randomKey(), relay = window.DeskLinkRemote.DEFAULT_RELAY;
          const url = link.linkFor({ pc_id: "123456789", key, relay });
          const own = link.linkFor({ pc_id: "123456789", key, relay: "https://relay.example.org" });
          show({ key, back: link.parseLink(url), own: link.parseLink(own), asComputer: window.DeskLinkRemote.parseCode(url),
            computer: link.parseLink("https://x/#r=123456789." + key), same: link.identity().id === link.identity().id,
            renewed: link.identity().id !== link.identity(true).id });
        """)
        self.assertRegex(result["key"], r"^[A-Z2-7]{26}$")
        self.assertEqual((result["back"]["pc_id"], result["back"]["key"]), ("123456789", result["key"]))
        self.assertEqual(result["own"]["relay"], "https://relay.example.org")
        self.assertIsNone(result["asComputer"])
        self.assertIsNone(result["computer"])
        self.assertTrue(result["same"] and result["renewed"])

    def test_files_and_text_go_both_ways_unchanged(self):
        result = run(LINKED + """(async () => {
          const [s1, s2] = pair(), m1 = memory(), m2 = memory();
          const a = new link.Exchange(s1, m1, () => {}), b = new link.Exchange(s2, m2, () => {});
          const big = Buffer.alloc(300000, "DeskLink!");
          a.sendFiles([file("big", big), file("empty", "")]); b.sendFiles([file("back", "hi")]);
          a.sendText("hello"); b.sendText("   ");
          await settled(a, b);
          show({ a: states(a), b: states(b), big: big.equals(m2.files.big), empty: m2.files.empty.length, back: String(m1.files.back) });
        })()""")
        everything = {"big": "done", "empty": "done", "back": "done", "hello": "done"}
        self.assertEqual((result["a"], result["b"]), (everything, everything))
        self.assertEqual((result["big"], result["empty"], result["back"]), (True, 0, "hi"))

    def test_refused_cancelled_and_broken_files_do_not_block_the_next(self):
        result = run(LINKED + """(async () => {
          const [s1, s2] = pair(), m2 = memory(1000);
          const a = new link.Exchange(s1, memory(), () => {}), b = new link.Exchange(s2, m2, () => {});
          a.sendFiles([file("large", "x".repeat(2000)), file("small", "ok")]);
          await settled(a, b);
          const gone = { name: "gone", size: 10, slice: () => ({ arrayBuffer: async () => { throw new Error("removed"); } }) };
          a.sendFiles([gone, file("last", "ok")]);
          await settled(a, b);
          const [s3, s4] = pair(), full = memory(1e9, true);
          const c = new link.Exchange(s3, memory(), () => {}), d = new link.Exchange(s4, full, () => {});
          c.sendFiles([file("disk full", "x")]);
          await settled(c, d);
          show({ a: states(a), c: states(c), d: states(d), dropped: full.dropped });
        })()""")
        self.assertEqual(result["a"], {"large": "too_big", "small": "done", "gone": "failed", "last": "done"})
        self.assertEqual((result["c"], result["d"]), ({"disk full": "failed"}, {"disk full": "failed"}))
        self.assertEqual(result["dropped"], ["disk full"])

    def test_more_data_than_announced_and_nonsense_are_refused(self):
        result = run(LINKED + """(async () => {
          const [s1, s2] = pair(), m = memory();
          const b = new link.Exchange(s2, m, () => {});
          s1.onmessage = () => {};
          const say = (value) => s1.send(typeof value === "string" ? value : JSON.stringify(value));
          const data = (id, n) => { const p = new Uint8Array(8 + n); p.set([0x44, 0x4c, 0x50, 0x31]); new DataView(p.buffer).setUint32(4, id); return p; };
          say("not json"); say([1]); say({ type: "p_file", id: -1, size: 5 }); say({ type: "p_file", id: 1, size: "x" });
          say({ type: "p_file", id: 2, name: "two", size: 5 }); s1.send(data(2, 6)); say({ type: "p_end", id: 2 });
          say({ type: "p_file", id: 3, name: "three", size: 5 }); s1.send(data(3, 4)); say({ type: "p_end", id: 3 });
          s1.send(data(99, 4));
          await wait(200);
          const sorted = states(b);
          say({ type: "p_file", id: 4, name: "four", size: 5 }); say({ type: "p_file", id: 5, name: "at once", size: 5 });
          for (let i = 0; i < 300; i++) say({ type: "p_text", text: "spam " + i });
          await wait(300);
          const texts = b.items.filter((i) => i.kind === "text");
          const held = link.memorySaver(); held.held = held.limit - 10;
          const [s3, s4] = pair(), c = new link.Exchange(s3, memory(), () => {}), d = new link.Exchange(s4, held, () => {});
          c.sendFiles([file("over", "x".repeat(11))]); await settled(c, d);
          show({ b: sorted, files: Object.keys(m.files), atOnce: b.items.some((i) => i.name === "at once"),
            texts: texts.length, newest: texts[0].text, c: states(c) });
        })()""")
        self.assertEqual(result, {"b": {"two": "failed", "three": "failed"}, "files": [], "atOnce": False,
                                  "texts": 200, "newest": "spam 299", "c": {"over": "too_big"}})


@unittest.skipUnless(shutil.which("node"), "node is not installed")
class PhoneUpdateTests(unittest.TestCase):
    def test_only_a_newer_checked_android_package_is_offered(self):
        result = run(PAGE + """
          load("update.js");
          const { findPackage, isNewer } = window.DeskLinkUpdate;
          const asset = { name: "DeskLink-Android.apk", size: 5, digest: "sha256:" + "A".repeat(64), browser_download_url: "https://github.com/x" };
          const release = (more) => ({ tag_name: "v3.10.0", assets: [asset], ...more });
          show({ found: findPackage(release(), "3.9.9"), newer: [isNewer("3.10.0", "3.9.9"), isNewer("3.9.9", "3.9.9"), isNewer("x", "3.9.9")],
            none: [findPackage(release(), "3.10.0"), findPackage(release({ draft: true }), "3.9.9"), findPackage(null, "3.9.9"),
              findPackage(release({ assets: [] }), "3.9.9"), findPackage(release({ assets: [{ ...asset, digest: null }] }), "3.9.9")] });
        """)
        self.assertEqual((result["found"]["version"], result["found"]["sha256"]), ("3.10.0", "a" * 64))
        self.assertEqual(result["newer"], [True, False, False])
        self.assertEqual(result["none"], [None] * 5)

    def test_the_phone_apps_load_every_script(self):
        page = (ROOT / "mobile-web" / "index.html").read_text(encoding="utf-8")
        sync = (ROOT / "android-app" / "sync-web.js").read_text(encoding="utf-8")
        scripts = json.loads(page.split("var files = ", 1)[1].split("]", 1)[0] + "]")
        for script in scripts:
            self.assertTrue((ROOT / "mobile-web" / script).is_file(), script)
            self.assertIn(f'"{script}"', sync)
        # Without Capacitor's own script the apps cannot reach a single native feature.
        self.assertIn('var files = ["capacitor.js", "', sync)


if __name__ == "__main__":
    unittest.main()
