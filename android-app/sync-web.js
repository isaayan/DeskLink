const fs = require("fs");
const path = require("path");

const srcDir = path.resolve(__dirname, "..", "mobile-web");
const dstDir = path.resolve(__dirname, "www");

fs.mkdirSync(dstDir, { recursive: true });
for (const file of ["index.html", "styles.css", "app.js", "manifest.json"]) {
  const src = path.join(srcDir, file);
  const dst = path.join(dstDir, file);
  if (fs.existsSync(src)) {
    let content = fs.readFileSync(src, "utf8");
    if (file === "index.html") {
      // In bundled APK, styles.css and app.js live directly next to index.html
      content = content
        .replace('href="assets/styles.css" onerror="this.href=\'styles.css\'"', 'href="styles.css"')
        .replace(
          '<script src="assets/app.js" onerror="var s=document.createElement(\'script\');s.src=\'app.js\';document.body.appendChild(s);"></script>',
          '<script src="app.js"></script>'
        );
    }
    fs.writeFileSync(dst, content, "utf8");
  }
}
console.log("Synced mobile-web -> android-app/www");
