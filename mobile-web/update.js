// DeskLink: keep the phone app up to date.
// Android: new versions come from DeskLink's GitHub releases and install over the old one.
// iPhone: the App Store installs updates; this only says when one is waiting.
// The web app needs nothing: every visit loads the newest version.
(() => {
  const TEXT = {
    tr: {
      version: "DeskLink {version}",
      current: "DeskLink {version}, güncel",
      checking: "Yeni sürüm aranıyor…",
      available: "Yeni sürüm var: {version}",
      downloading: "{version} indiriliyor: %{percent}",
      ready: "{version} indi, kurulmaya hazır",
      readyQuiet: "{version} indi. Uygulamadan çıkınca kendiliğinden kurulur.",
      installing: "Kuruluyor…",
      auto: "Otomatik güncelle",
      update: "Güncelle",
      check: "Denetle",
      openStore: "App Store'u aç",
      openPage: "İndirme sayfası",
      privacy: "Gizlilik politikası",
      allowFirst: "Açılan ekranda DeskLink için izni aç, geri dön ve yeniden Güncelle'ye dokun. Bunu bir kez yapman yeterli.",
      error_network: "Yeni sürüme bakılamadı. Bağlantını kontrol edip yeniden dene.",
      error_checksum: "İnen dosya doğrulanamadı, kurulmadı.",
      error_package: "Yayındaki paket beklendiği gibi değil, kurulmadı.",
      error_conflict: "Yüklü uygulama farklı bir anahtarla imzalanmış. Bir kereliğine uygulamayı silip indirme sayfasından yeniden kur.",
      error_failed: "Kurulamadı. Yeniden dene ya da indirme sayfasından al.",
    },
    en: {
      version: "DeskLink {version}",
      current: "DeskLink {version}, up to date",
      checking: "Looking for a new version…",
      available: "New version available: {version}",
      downloading: "Downloading {version}: {percent}%",
      ready: "{version} is downloaded and ready to install",
      readyQuiet: "{version} is downloaded. It installs by itself when you leave the app.",
      installing: "Installing…",
      auto: "Update automatically",
      update: "Update",
      check: "Check",
      openStore: "Open the App Store",
      openPage: "Download page",
      privacy: "Privacy policy",
      allowFirst: "On the screen that opens, allow DeskLink, come back and tap Update again. You only do this once.",
      error_network: "Could not look for a new version. Check your connection and try again.",
      error_checksum: "The download could not be verified and was not installed.",
      error_package: "The published package is not as expected and was not installed.",
      error_conflict: "The installed app was signed with a different key. Remove it once and install it again from the download page.",
      error_failed: "It could not be installed. Try again or get it from the download page.",
    },
    de: {
      version: "DeskLink {version}",
      current: "DeskLink {version}, aktuell",
      checking: "Neue Version wird gesucht…",
      available: "Neue Version verfügbar: {version}",
      downloading: "{version} wird geladen: {percent} %",
      ready: "{version} ist geladen und kann installiert werden",
      readyQuiet: "{version} ist geladen. Installiert wird, sobald du die App verlässt.",
      installing: "Wird installiert…",
      auto: "Automatisch aktualisieren",
      update: "Aktualisieren",
      check: "Suchen",
      openStore: "App Store öffnen",
      openPage: "Download-Seite",
      privacy: "Datenschutz",
      allowFirst: "Erlaube DeskLink auf der nächsten Seite das Installieren, komm zurück und tippe erneut auf Aktualisieren. Das ist nur einmal nötig.",
      error_network: "Die Suche nach einer neuen Version ging nicht. Prüfe deine Verbindung und versuche es erneut.",
      error_checksum: "Der Download konnte nicht geprüft werden und wurde nicht installiert.",
      error_package: "Das veröffentlichte Paket ist nicht wie erwartet und wurde nicht installiert.",
      error_conflict: "Die installierte App ist mit einem anderen Schlüssel signiert. Entferne sie einmalig und installiere sie neu von der Download-Seite.",
      error_failed: "Die Installation hat nicht geklappt. Versuche es erneut oder nutze die Download-Seite.",
    },
  };

  const LATEST = "https://api.github.com/repos/isaayan/DeskLink/releases/latest";
  const PAGE = "https://github.com/isaayan/DeskLink/releases/latest";
  // The App Store asks for the privacy policy inside the app, too.
  const PRIVACY = {
    tr: "https://github.com/isaayan/DeskLink/blob/main/docs/CODE_SIGNING.tr.md#gizlilik-politikası",
    en: "https://github.com/isaayan/DeskLink/blob/main/docs/CODE_SIGNING.md#privacy-policy",
  };
  const APK = "DeskLink-Android.apk";
  const LOOK_EVERY = 6 * 3600 * 1000;
  const AUTO_KEY = "desklink_auto_update";

  const cap = window.Capacitor;
  const platform = cap && cap.isNativePlatform && cap.isNativePlatform() ? cap.getPlatform() : "web";
  const plugin = platform === "web" || !cap.registerPlugin ? null
    : cap.registerPlugin(platform === "ios" ? "DeskLinkNative" : "DeskLinkUpdate");

  let app = null;
  let info = { version: "" };
  let state = "idle"; // idle, checking, current, available, downloading, ready, installing, error
  let error = "";
  let percent = 0;
  let release = null;
  let lastLook = 0;

  function t(key, values) {
    const lang = app && app.lang ? app.lang() : "en";
    let text = (TEXT[lang] || TEXT.en)[key] || TEXT.en[key] || key;
    for (const [name, value] of Object.entries(values || {})) text = text.replaceAll(`{${name}}`, value);
    return text;
  }

  // ----- Comparing versions -----
  function parse(text) {
    const match = /^v?(\d{1,4})\.(\d{1,4})\.(\d{1,4})$/.exec(String(text || "").trim());
    return match ? match.slice(1).map(Number) : null;
  }

  function isNewer(candidate, current) {
    const a = parse(candidate);
    const b = parse(current);
    if (!a || !b) return false;
    for (let i = 0; i < 3; i += 1) {
      if (a[i] !== b[i]) return a[i] > b[i];
    }
    return false;
  }

  // The Android package of a GitHub release when it is newer than this app.
  function findPackage(data, current) {
    if (!data || data.draft || data.prerelease || !isNewer(data.tag_name, current)) return null;
    const asset = (data.assets || []).find((item) => item && item.name === APK);
    const digest = /^sha256:([0-9a-f]{64})$/i.exec((asset && asset.digest) || "");
    if (!asset || !digest) return null;
    return {
      version: parse(data.tag_name).join("."),
      url: String(asset.browser_download_url),
      size: Number(asset.size),
      sha256: digest[1].toLowerCase(),
    };
  }

  // ----- Settings -----
  function auto() {
    try {
      return localStorage.getItem(AUTO_KEY) !== "off";
    } catch {
      return true;
    }
  }

  function setAuto(on) {
    try {
      localStorage.setItem(AUTO_KEY, on ? "on" : "off");
    } catch {}
    render();
    if (on) look(false);
  }

  // ----- Looking -----
  async function look(asked) {
    if (!plugin || ["checking", "downloading", "installing"].includes(state)) return;
    lastLook = Date.now();
    set("checking");
    try {
      if (platform === "ios") {
        info = await plugin.storeVersion();
        release = isNewer(info.latest, info.version) ? { version: info.latest, id: info.id } : null;
        set(release ? "available" : "current");
        return;
      }
      info = await plugin.info();
      if (info.store) {
        set("current");
        return;
      }
      const response = await fetch(LATEST, { cache: "no-store" });
      if (!response.ok) throw new Error("network");
      release = findPackage(await response.json(), info.version);
      if (!release) {
        set("current");
        return;
      }
    } catch {
      // Without internet there is nothing to say, unless someone asked.
      if (asked) fail("network");
      else set("idle");
      return;
    }
    // On mobile data the person decides; the package is a few megabytes.
    const mobile = navigator.connection && navigator.connection.type === "cellular";
    if (auto() && !mobile) await download();
    else set("available");
  }

  async function download() {
    percent = 0;
    set("downloading");
    try {
      await plugin.download({ url: release.url, size: release.size, sha256: release.sha256 });
      set("ready");
      return true;
    } catch (problem) {
      fail(problem && problem.message);
      return false;
    }
  }

  // ----- Installing -----
  async function update() {
    if (platform === "ios") {
      plugin.openStore({ id: release.id }).catch(() => {});
      return;
    }
    if (state !== "ready" && !(await download())) return;
    info = await plugin.info().catch(() => info);
    if (!info.allowed) {
      window.alert(t("allowFirst"));
      plugin.allow().catch(() => fail("failed"));
      return;
    }
    install(false);
  }

  function install(silent) {
    set("installing");
    plugin.install({ silent }).catch((problem) => {
      const code = problem && problem.message;
      if (code === "needs_user" || code === "not_allowed") set("ready");
      else fail(code === "package" ? "package" : "failed");
    });
  }

  function onInstalled(result) {
    const code = result && result.code;
    if (code === "ok") return;
    if (code === "cancelled" || code === "needs_user") set("ready");
    else fail(code);
  }

  // Nothing open, nothing connected: only the connect screen is showing.
  function nobodyDisturbed() {
    const screen = document.getElementById("connectScreen");
    return !app.isOpen() && screen && !screen.classList.contains("hidden")
      && !document.querySelector(".modal-backdrop:not(.hidden)");
  }

  function onVisibility() {
    if (document.hidden) {
      if (state === "ready" && auto() && info.silent && nobodyDisturbed()) install(true);
      return;
    }
    if (platform === "android") {
      plugin.info().then((now) => {
        info = now;
        render();
      }).catch(() => {});
    }
    if (Date.now() - lastLook > LOOK_EVERY && (platform === "ios" || auto())) look(false);
  }

  // ----- The line at the bottom of the connect screen -----
  function el(tag, className, text) {
    const node = document.createElement(tag);
    if (className) node.className = className;
    if (text !== undefined) node.textContent = text;
    return node;
  }

  function statusText() {
    const version = (release && release.version) || info.version;
    if (state === "error") return t(`error_${error}`);
    if (state === "idle") return t("version", { version: info.version });
    if (state === "current") return t("current", { version: info.version });
    if (state === "ready" && auto() && info.silent) return t("readyQuiet", { version });
    return t(state, { version, percent });
  }

  function action() {
    if (["available", "ready"].includes(state)) return [t(platform === "ios" ? "openStore" : "update"), update];
    if (state === "error" && ["conflict", "failed", "package"].includes(error)) {
      return [t("openPage"), () => window.open(PAGE, "_blank")];
    }
    if (["idle", "current", "error"].includes(state) && !info.store) return [t("check"), () => look(true)];
    return null;
  }

  function render() {
    if (!plugin || !app) return;
    let box = document.getElementById("appUpdate");
    if (!box) {
      box = el("div", "app-update");
      box.id = "appUpdate";
      document.querySelector("#connectScreen .connect-card").appendChild(box);
    }
    box.classList.toggle("waiting", ["available", "ready"].includes(state));
    const line = el("div", "app-update-line");
    const status = el("span", "app-update-text", statusText());
    status.setAttribute("role", "status");
    line.appendChild(status);
    const next = action();
    if (next) {
      const button = el("button", "app-update-btn", next[0]);
      button.type = "button";
      button.addEventListener("click", next[1]);
      line.appendChild(button);
    }
    box.replaceChildren(line);
    if (platform === "android" && !info.store) {
      const label = el("label", "app-update-auto");
      const check = el("input");
      check.type = "checkbox";
      check.checked = auto();
      check.addEventListener("change", () => setAuto(check.checked));
      label.append(check, el("span", "", t("auto")));
      box.appendChild(label);
    }
    const privacy = el("a", "app-update-privacy", t("privacy"));
    privacy.href = PRIVACY[app.lang()] || PRIVACY.en;
    privacy.target = "_blank";
    privacy.rel = "noopener";
    box.appendChild(privacy);
  }

  function set(next) {
    state = next;
    render();
  }

  function fail(code) {
    error = TEXT.en[`error_${code}`] ? code : "failed";
    set("error");
  }

  async function init(api) {
    if (app || !plugin) return;
    app = api;
    if (platform === "android") {
      plugin.addListener("progress", (event) => {
        percent = event.percent;
        if (state === "downloading") render();
      });
      plugin.addListener("installed", onInstalled);
      info = await plugin.info().catch(() => info);
    }
    render();
    document.addEventListener("visibilitychange", onVisibility);
    if (platform === "ios" || auto()) setTimeout(() => look(false), 2500);
  }

  window.DeskLinkUpdate = { init, applyLanguage: render, isNewer, findPackage };
})();
