// DeskLink: back up the phone's photos and videos to the computer, on a schedule.
// In the Android app it finds new photos by itself; elsewhere the phone picks them.
// The computer keeps them in Pictures › DeskLink Backup › <phone> › <month> and never takes the same one twice.
(() => {
  const TEXT = {
    tr: {
      row: "Yedekleme:",
      set: "Ayarla",
      off: "Kapalı",
      day: "Her gün",
      week: "Her hafta",
      month: "Her ay",
      title: "Telefonu bilgisayara yedekle",
      intro: "Fotoğraf ve videolar bilgisayarda Resimler › DeskLink Backup içinde, telefon ve ay klasörlerine gider. Aynı dosya iki kez gönderilmez; telefonda hiçbir şey silinmez.",
      how: "Ne sıklıkla?",
      wifiOnly: "Sadece aynı Wi-Fi'dayken yedekle",
      wifiHint: "Uzaktan bağlantıda mobil veri harcanmasın.",
      now: "Şimdi yedekle",
      pick: "Fotoğraf ve video seç",
      autoAndroid: "Zamanı gelince DeskLink'i açıp bilgisayara bağlandığında yedekleme kendiliğinden başlar.",
      autoManual: "Zamanı gelince bağlandığında hatırlatırız. Bu telefonda fotoğrafları sen seçersin; DeskLink yalnızca yeni olanları gönderir.",
      never: "Henüz yedeklenmedi.",
      last: "Son yedek: {when} · {count} dosya",
      checking: "Yeni fotoğraf ve videolar aranıyor…",
      nothing: "Yeni bir şey yok, hepsi zaten bilgisayarda.",
      found: "{count} yeni dosya, toplam {size}. Tahmini süre: {time}.",
      started: "Yedekleme başladı: {count} dosya ({size})",
      done: "Yedekleme bitti: {count} dosya",
      partly: "Yedekleme bitti: {done} dosya gönderildi, {failed} dosya gönderilemedi",
      due: "Yedekleme zamanı geldi.",
      dueAction: "Yedekle",
      noAccess: "Fotoğraflara erişim izni verilmedi. Telefon ayarlarından DeskLink'e fotoğraf ve video izni ver.",
      noUpload: "Bu bilgisayar telefondan dosya almıyor. Bilgisayarda Dosyalar sayfasında gelen dosyalara izin ver.",
      notWifi: "Şu an uzaktan bağlısın; ayarın gereği yedekleme aynı Wi-Fi'da yapılacak.",
      failed: "Yedekleme olmadı, tekrar dene.",
      minutes: "yaklaşık {n} dk",
      underMinute: "1 dakikadan az",
      hours: "yaklaşık {h} sa {m} dk",
      close: "Kapat",
    },
    en: {
      row: "Backup:",
      set: "Set up",
      off: "Off",
      day: "Every day",
      week: "Every week",
      month: "Every month",
      title: "Back up the phone to the computer",
      intro: "Photos and videos go to Pictures › DeskLink Backup on the computer, in a folder for this phone and one for each month. Nothing is sent twice, and nothing is deleted from the phone.",
      how: "How often?",
      wifiOnly: "Only back up on the same Wi-Fi",
      wifiHint: "So a remote connection does not use mobile data.",
      now: "Back up now",
      pick: "Choose photos and videos",
      autoAndroid: "When it is time, the backup starts by itself once DeskLink is open and connected to the computer.",
      autoManual: "When it is time, you get a reminder once connected. On this phone you choose the photos; DeskLink only sends the new ones.",
      never: "Not backed up yet.",
      last: "Last backup: {when} · {count} files",
      checking: "Looking for new photos and videos…",
      nothing: "Nothing new: everything is already on the computer.",
      found: "{count} new files, {size} in total. About {time}.",
      started: "Backup started: {count} files ({size})",
      done: "Backup finished: {count} files",
      partly: "Backup finished: {done} files sent, {failed} could not be sent",
      due: "It is time for a backup.",
      dueAction: "Back up",
      noAccess: "DeskLink may not see the photos. Allow photos and videos for DeskLink in the phone's settings.",
      noUpload: "This computer does not take files from the phone. On the computer, allow received files in Files.",
      notWifi: "You are connected remotely; as you asked, the backup waits for the same Wi-Fi.",
      failed: "The backup did not work. Try again.",
      minutes: "{n} min",
      underMinute: "under a minute",
      hours: "{h} h {m} min",
      close: "Close",
    },
    de: {
      row: "Sicherung:",
      set: "Einrichten",
      off: "Aus",
      day: "Täglich",
      week: "Wöchentlich",
      month: "Monatlich",
      title: "Handy auf dem Computer sichern",
      intro: "Fotos und Videos landen auf dem Computer unter Bilder › DeskLink Backup, in einem Ordner für dieses Handy und einem pro Monat. Nichts wird doppelt gesendet und nichts auf dem Handy gelöscht.",
      how: "Wie oft?",
      wifiOnly: "Nur im selben WLAN sichern",
      wifiHint: "Damit der Fernzugriff keine mobilen Daten verbraucht.",
      now: "Jetzt sichern",
      pick: "Fotos und Videos wählen",
      autoAndroid: "Wenn es so weit ist, startet die Sicherung von selbst, sobald DeskLink offen und verbunden ist.",
      autoManual: "Wenn es so weit ist, kommt eine Erinnerung, sobald du verbunden bist. Auf diesem Handy wählst du die Fotos; DeskLink sendet nur neue.",
      never: "Noch nicht gesichert.",
      last: "Letzte Sicherung: {when} · {count} Dateien",
      checking: "Suche neue Fotos und Videos…",
      nothing: "Nichts Neues: alles ist schon auf dem Computer.",
      found: "{count} neue Dateien, insgesamt {size}. Etwa {time}.",
      started: "Sicherung gestartet: {count} Dateien ({size})",
      done: "Sicherung fertig: {count} Dateien",
      partly: "Sicherung fertig: {done} Dateien gesendet, {failed} nicht",
      due: "Zeit für eine Sicherung.",
      dueAction: "Sichern",
      noAccess: "DeskLink darf die Fotos nicht sehen. Erlaube Fotos und Videos in den Handyeinstellungen.",
      noUpload: "Dieser Computer nimmt keine Dateien vom Handy an. Erlaube empfangene Dateien unter Dateien.",
      notWifi: "Du bist per Fernzugriff verbunden; wie gewünscht wartet die Sicherung auf dasselbe WLAN.",
      failed: "Die Sicherung hat nicht geklappt. Versuche es noch einmal.",
      minutes: "{n} Min.",
      underMinute: "unter einer Minute",
      hours: "{h} Std. {m} Min.",
      close: "Schließen",
    },
  };

  const EVERY = { off: 0, day: 86400000, week: 7 * 86400000, month: 30 * 86400000 };
  const CHECK_BATCH = 1000;
  // Rough speeds for the estimate: the same Wi-Fi, and a connection through the internet.
  const SPEED_LOCAL = 8 * 1024 * 1024;
  const SPEED_ANYWHERE = 2 * 1024 * 1024;

  const $ = (id) => document.getElementById(id);
  let files = null;
  let running = false;
  let remindedThisLink = false;
  let pendingCheck = null;

  function t(key, values) {
    const lang = window.DeskLinkApp && window.DeskLinkApp.lang ? window.DeskLinkApp.lang() : "en";
    let text = (TEXT[lang] || TEXT.en)[key] || TEXT.en[key] || key;
    for (const [name, value] of Object.entries(values || {})) text = text.replaceAll(`{${name}}`, value);
    return text;
  }

  function el(tag, className, text) {
    const node = document.createElement(tag);
    if (className) node.className = className;
    if (text !== undefined) node.textContent = text;
    return node;
  }

  // Only the Android app can look through the gallery by itself.
  let mediaPlugin;
  function media() {
    if (mediaPlugin !== undefined) return mediaPlugin;
    mediaPlugin = null;
    try {
      const cap = window.Capacitor;
      if (cap && cap.isNativePlatform && cap.isNativePlatform() && cap.getPlatform && cap.getPlatform() === "android"
        && cap.registerPlugin) {
        mediaPlugin = cap.registerPlugin("DeskLinkMedia");
      }
    } catch {}
    return mediaPlugin;
  }

  // ----- Settings, kept per computer -----
  function storeKey() {
    return `desklink_backup_${(files && files.hostname()) || "pc"}`;
  }

  function settings() {
    let value = {};
    try {
      value = JSON.parse(localStorage.getItem(storeKey()) || "{}") || {};
    } catch {}
    return {
      every: Object.hasOwn(EVERY, value.every) ? value.every : "off",
      wifiOnly: value.wifiOnly !== false,
      lastRun: Number(value.lastRun) || 0,
      since: Number(value.since) || 0,
      lastCount: Number(value.lastCount) || 0,
    };
  }

  function saveSettings(changes) {
    const value = { ...settings(), ...changes };
    try {
      localStorage.setItem(storeKey(), JSON.stringify(value));
    } catch {}
    renderRow();
    return value;
  }

  function due() {
    const value = settings();
    return value.every !== "off" && Date.now() - value.lastRun >= EVERY[value.every];
  }

  function onSameWifi() {
    return !(window.DeskLinkApp && window.DeskLinkApp.isAnywhere && window.DeskLinkApp.isAnywhere());
  }

  function estimate(bytes) {
    const seconds = bytes / (onSameWifi() ? SPEED_LOCAL : SPEED_ANYWHERE);
    if (seconds < 60) return t("underMinute");
    const minutes = Math.ceil(seconds / 60);
    if (minutes < 60) return t("minutes", { n: minutes });
    return t("hours", { h: Math.floor(minutes / 60), m: minutes % 60 });
  }

  // ----- The row in the files sheet -----
  function renderRow() {
    let row = $("filesBackup");
    const limit = $("filesLimit");
    if (!row && limit) {
      row = el("div", "files-dest files-backup");
      row.id = "filesBackup";
      row.appendChild(el("span", "files-dest-where"));
      row.appendChild(el("span", "files-dest-name"));
      const button = el("button", "seg-btn");
      button.type = "button";
      button.addEventListener("click", openSheet);
      row.appendChild(button);
      limit.parentNode.insertBefore(row, limit);
    }
    if (!row || !files) return;
    row.classList.toggle("hidden", !files.canUpload());
    row.children[0].textContent = t("row");
    row.children[1].textContent = t(settings().every);
    row.children[2].textContent = t("set");
  }

  // ----- The backup sheet -----
  function ensureSheet() {
    let modal = $("backupModal");
    if (modal) return modal;
    modal = el("div", "modal-backdrop sheet-backdrop hidden");
    modal.id = "backupModal";
    const card = el("div", "modal-card sheet-card dest-sheet backup-sheet");
    card.setAttribute("role", "dialog");
    card.setAttribute("aria-modal", "true");
    card.setAttribute("aria-labelledby", "backupTitle");
    card.appendChild(el("div", "sheet-handle"));
    const header = el("div", "modal-header");
    const title = el("h3");
    title.id = "backupTitle";
    header.appendChild(title);
    const close = el("button", "icon-btn square-btn", "×");
    close.type = "button";
    close.id = "backupClose";
    close.addEventListener("click", closeSheet);
    header.appendChild(close);
    card.appendChild(header);

    card.appendChild(el("p", "backup-intro")).id = "backupIntro";
    card.appendChild(el("p", "dest-heading")).id = "backupHow";
    const choices = el("div", "backup-every");
    choices.id = "backupEvery";
    choices.setAttribute("role", "radiogroup");
    for (const key of Object.keys(EVERY)) {
      const button = el("button", "seg-btn");
      button.type = "button";
      button.dataset.every = key;
      button.setAttribute("role", "radio");
      button.addEventListener("click", () => {
        saveSettings({ every: key });
        renderSheet();
      });
      choices.appendChild(button);
    }
    card.appendChild(choices);

    const wifi = el("label", "backup-wifi");
    const box = el("input");
    box.type = "checkbox";
    box.id = "backupWifi";
    box.addEventListener("change", () => saveSettings({ wifiOnly: box.checked }));
    wifi.appendChild(box);
    const wifiText = el("span");
    wifiText.appendChild(el("span", "backup-wifi-label")).id = "backupWifiLabel";
    wifiText.appendChild(el("span", "file-sub")).id = "backupWifiHint";
    wifi.appendChild(wifiText);
    card.appendChild(wifi);

    card.appendChild(el("p", "backup-auto")).id = "backupAuto";
    card.appendChild(el("p", "backup-status")).id = "backupStatus";

    const actions = el("div", "dest-actions");
    const now = el("button", "btn-primary");
    now.type = "button";
    now.id = "backupNow";
    now.addEventListener("click", () => runBackup(true));
    actions.appendChild(now);
    card.appendChild(actions);

    const picker = el("input");
    picker.type = "file";
    picker.id = "backupPicker";
    picker.multiple = true;
    picker.accept = "image/*,video/*";
    picker.hidden = true;
    picker.addEventListener("change", () => {
      const chosen = [...picker.files];
      picker.value = "";
      if (chosen.length) backupPicked(chosen);
    });
    card.appendChild(picker);

    modal.appendChild(card);
    modal.addEventListener("click", (e) => {
      if (e.target === modal) closeSheet();
    });
    document.body.appendChild(modal);
    return modal;
  }

  function renderSheet() {
    const value = settings();
    $("backupTitle").textContent = t("title");
    $("backupClose").setAttribute("aria-label", t("close"));
    $("backupIntro").textContent = t("intro");
    $("backupHow").textContent = t("how");
    for (const button of $("backupEvery").children) {
      button.textContent = t(button.dataset.every);
      const on = button.dataset.every === value.every;
      button.classList.toggle("active", on);
      button.setAttribute("aria-checked", on ? "true" : "false");
    }
    $("backupWifi").checked = value.wifiOnly;
    $("backupWifiLabel").textContent = t("wifiOnly");
    $("backupWifiHint").textContent = t("wifiHint");
    $("backupAuto").textContent = media() ? t("autoAndroid") : t("autoManual");
    $("backupNow").textContent = media() ? t("now") : t("pick");
    $("backupNow").disabled = running;
    if (!running) {
      $("backupStatus").textContent = value.lastRun
        ? t("last", { when: new Date(value.lastRun).toLocaleString(), count: value.lastCount })
        : t("never");
    }
  }

  function status(text) {
    const node = $("backupStatus");
    if (node) node.textContent = text;
  }

  function openSheet() {
    ensureSheet().classList.remove("hidden");
    renderSheet();
  }

  function closeSheet() {
    const modal = $("backupModal");
    if (modal) modal.classList.add("hidden");
  }

  // ----- Asking the computer which ones it lacks -----
  function askMissing(items) {
    return new Promise((resolve, reject) => {
      pendingCheck = { resolve, reject };
      files.request({ type: "fs_backup_check", items });
      setTimeout(() => {
        if (pendingCheck && pendingCheck.resolve === resolve) {
          pendingCheck = null;
          reject(new Error("timeout"));
        }
      }, 30000);
    });
  }

  function onFileMessage(msg) {
    if (!pendingCheck) return false;
    if (msg.type === "fs_backup_missing") {
      const { resolve } = pendingCheck;
      pendingCheck = null;
      resolve(Array.isArray(msg.keys) ? msg.keys : []);
      return true;
    }
    if (msg.type === "fs_error" && msg.op === "fs_backup_check") {
      const { reject } = pendingCheck;
      pendingCheck = null;
      reject(new Error(msg.code || "error"));
      return true;
    }
    return false;
  }

  async function missingOf(entries) {
    const wanted = new Set();
    for (let i = 0; i < entries.length; i += CHECK_BATCH) {
      const part = entries.slice(i, i + CHECK_BATCH).map((entry) => ({
        key: entry.key, name: entry.name, size: entry.size, taken: entry.taken,
      }));
      for (const key of await askMissing(part)) wanted.add(key);
    }
    return entries.filter((entry) => wanted.has(entry.key));
  }

  // ----- Sending -----
  function bytesOf(base64) {
    const raw = atob(base64 || "");
    const out = new Uint8Array(raw.length);
    for (let i = 0; i < raw.length; i += 1) out[i] = raw.charCodeAt(i);
    return out;
  }

  // Looks like a File to features.js, but reads the photo from the phone a piece at a time.
  function nativeFile(plugin, item) {
    return {
      name: item.name,
      size: item.size,
      slice(start, end) {
        return {
          arrayBuffer: async () => {
            const piece = await plugin.read({ uri: item.uri, offset: start, length: Math.max(1, end - start) });
            return bytesOf(piece.data).buffer;
          },
        };
      },
    };
  }

  function send(entries, since) {
    running = true;
    const total = entries.reduce((sum, entry) => sum + entry.size, 0);
    status(t("found", { count: entries.length, size: files.formatSize(total), time: estimate(total) }));
    files.notice(t("started", { count: entries.length, size: files.formatSize(total) }));
    let done = 0;
    let failed = 0;
    const plugin = media();
    const finish = () => {
      running = false;
      // Only move the "since" mark when everything went; otherwise the next run tries again.
      saveSettings({ lastRun: Date.now(), lastCount: done, ...(failed ? {} : { since }) });
      files.notice(failed ? t("partly", { done, failed }) : t("done", { count: done }));
      if (!$("backupModal") || $("backupModal").classList.contains("hidden")) return;
      renderSheet();
    };
    files.send(entries.map((entry) => ({
      file: entry.file,
      backup: { key: entry.key, taken: entry.taken },
      onDone: (ok) => {
        if (ok) done += 1;
        else failed += 1;
        if (plugin && entry.uri) plugin.done({ uri: entry.uri }).catch(() => {});
        if (done + failed === entries.length) finish();
      },
    })));
  }

  function ready(manual) {
    if (running || !files || !files.connected()) return false;
    if (!files.canUpload()) {
      if (manual) status(t("noUpload"));
      return false;
    }
    if (settings().wifiOnly && !onSameWifi() && !manual) return false;
    return true;
  }

  async function runBackup(manual) {
    if (!ready(manual)) return;
    const plugin = media();
    if (!plugin) {
      $("backupPicker").click();
      return;
    }
    running = true;
    if (manual) renderSheet();
    status(t("checking"));
    try {
      const access = await plugin.access();
      if (!access || !access.granted) {
        running = false;
        status(t("noAccess"));
        if (manual) files.notice(t("noAccess"));
        return;
      }
      const since = settings().since;
      const listed = ((await plugin.list({ since })) || {}).items || [];
      const entries = listed.map((item) => ({
        key: `m:${item.uri.split("/").pop()}:${item.size}:${item.modified}`,
        name: item.name || "photo",
        size: Number(item.size) || 0,
        taken: Number(item.added) || 0,
        uri: item.uri,
      }));
      const newest = entries.reduce((max, entry) => Math.max(max, entry.taken), since);
      const missing = await missingOf(entries);
      running = false;
      if (!missing.length) {
        saveSettings({ lastRun: Date.now(), lastCount: 0, since: newest });
        status(t("nothing"));
        if (manual) renderSheet();
        return;
      }
      for (const entry of missing) entry.file = nativeFile(plugin, entry);
      send(missing, newest);
      if (manual) renderSheet();
    } catch {
      running = false;
      status(t("failed"));
      if (manual) files.notice(t("failed"));
    }
  }

  async function backupPicked(chosen) {
    if (!ready(true)) return;
    running = true;
    renderSheet();
    status(t("checking"));
    try {
      const entries = chosen.map((file) => ({
        key: `p:${file.name}:${file.size}:${file.lastModified}`,
        name: file.name,
        size: file.size,
        taken: Math.floor((file.lastModified || Date.now()) / 1000),
        file,
      }));
      const missing = await missingOf(entries);
      running = false;
      if (!missing.length) {
        saveSettings({ lastRun: Date.now(), lastCount: 0 });
        status(t("nothing"));
        renderSheet();
        return;
      }
      send(missing, settings().since);
      renderSheet();
    } catch {
      running = false;
      status(t("failed"));
    }
  }

  // ----- When it is time -----
  function tick() {
    if (!files) return;
    if (!files.connected()) {
      remindedThisLink = false;
      return;
    }
    renderRow();
    if (remindedThisLink || running || !due() || !files.canUpload()) return;
    if (settings().wifiOnly && !onSameWifi()) return;
    remindedThisLink = true;
    if (media()) runBackup(false);
    else files.notice(t("due"), t("dueAction"), openSheet, 12000);
  }

  function init() {
    files = window.DeskLinkFiles;
    if (!files) return;
    files.onMessage(onFileMessage);
    renderRow();
    // The computer says what it allows a moment after connecting; look again every few seconds.
    setInterval(tick, 4000);
  }

  function applyLanguage() {
    renderRow();
    if ($("backupModal")) renderSheet();
  }

  window.DeskLinkBackup = { applyLanguage, open: openSheet, run: () => runBackup(true), estimate, due };
  init();
})();
