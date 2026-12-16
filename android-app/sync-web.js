const fs = require("fs");
const path = require("path");

const srcDir = path.resolve(__dirname, "..", "mobile-web");
const dstDir = path.resolve(__dirname, "www");

fs.mkdirSync(dstDir, { recursive: true });
for (const file of ["index.html", "styles.css", "securelink.js", "transport.js", "features-text.js", "features.js", "sendto.js", "backup.js", "panel.js", "jsqr.js", "qrcode.js", "scanner.js", "phonelink.js", "phones.js", "update.js", "app.js", "manifest.json"]) {
  const src = path.join(srcDir, file);
  const dst = path.join(dstDir, file);
  if (fs.existsSync(src)) {
    let content = fs.readFileSync(src, "utf8");
    if (file === "index.html") {
      // In bundled APK, styles.css and app.js live directly next to index.html
      content = content
        .replace('href="assets/styles.css" onerror="this.href=\'styles.css\'"', 'href="styles.css"')
        .replace('base = "assets/";', 'base = "";')
        // Capacitor's own part of the page comes first: without it no native feature is found.
        .replace('var files = ["', 'var files = ["capacitor.js", "');
      if (!content.includes('"capacitor.js"')) throw new Error("index.html no longer lists its scripts as expected");
    }
    fs.writeFileSync(dst, content, "utf8");
  }
}
fs.copyFileSync(require.resolve("@capacitor/core/dist/capacitor.js"), path.join(dstDir, "capacitor.js"));
// The website's typefaces, under their open font licence.
const fontSrc = path.join(srcDir, "fonts");
const fontDst = path.join(dstDir, "fonts");
fs.mkdirSync(fontDst, { recursive: true });
for (const file of fs.readdirSync(fontSrc)) {
  if (/\.(woff2|txt)$/.test(file)) fs.copyFileSync(path.join(fontSrc, file), path.join(fontDst, file));
}
console.log("Synced mobile-web -> android-app/www");
