// The phone as a control panel: live numbers from the computer, a deck of
// buttons the user can extend, and typing by voice.
(function () {
  "use strict";

  const T = {
    tr: {
      panel: "Panel", voice: "Sesle", site: "Site", close: "Kapat", showScreen: "Ekranı göster", disconnect: "Bağlantıyı kes",
      cpu: "İşlemci", ram: "Bellek", gpu: "Ekran kartı", disk: "Disk", net: "Ağ", battery: "Pil", uptime: "Açık kalma",
      cores: "{n} çekirdek", charging: "Şarj oluyor", onBattery: "Pilde", days: "{d} g {h} sa", hours: "{h} sa {m} dk",
      free: "{n} boş",
      noTemp: "Bu bilgisayar işlemci sıcaklığını paylaşmıyor.",
      waiting: "Bilgisayardan bilgiler geliyor…", oldPc: "Canlı bilgiler için bilgisayardaki DeskLink'i güncelle.",
      watchOnly: "Bu telefon yalnızca izleyebiliyor; butonlar çalışmaz.",
      media: "Medya", system: "Pencereler", edit: "Düzenleme", mine: "Senin butonların",
      prev: "Önceki", play: "Oynat/Durdur", next: "Sonraki", volDown: "Ses −", mute: "Sessiz", volUp: "Ses +",
      desktop: "Masaüstü", switchWin: "Pencere değiştir", taskmgr: "Görev Yöneticisi", snip: "Ekran alıntısı",
      lock: "Kilitle", closeWin: "Pencereyi kapat",
      copy: "Kopyala", paste: "Yapıştır", undo: "Geri al", redo: "Yinele", selectAll: "Tümünü seç", save: "Kaydet", find: "Bul",
      addButton: "Buton ekle", editButtons: "Düzenle", doneEditing: "Bitti", remove: "Sil",
      formName: "Adı", formKind: "Ne yapsın?", kindKeys: "Kısayol", kindText: "Yazı yaz", kindSite: "Site aç",
      keysPlaceholder: "Örn: ctrl+shift+m", textPlaceholder: "Örn: devam et", sitePlaceholder: "Örn: youtube.com",
      pressEnter: "Sonra Enter'a bas", saveButton: "Kaydet", cancel: "Vazgeç",
      badKeys: "Bu kısayolu tanımadım. Tuşları + ile ayır: ctrl+shift+m", badSite: "Geçerli bir site adresi yaz.",
      needName: "Butona bir ad ver.", full: "En fazla {n} buton eklenebilir.", sent: "Gönderildi",
      voiceTitle: "Sesle yaz", tapToTalk: "Dokun ve konuş", listening: "Dinliyorum…", heard: "Gönderebilirsin ya da düzeltebilirsin.",
      voicePlaceholder: "Söylediklerin burada belirir; istersen düzelt.",
      autoSend: "Konuşma bitince kendiliğinden gönder ve Enter'a bas",
      send: "Gönder", sendEnter: "Gönder ve Enter",
      voiceHelp: "Söylediğin yazı, bilgisayarda imlecin olduğu yere yazılır: Claude, not defteri, arama kutusu.",
      noVoice: "Bu sayfa sesi kendisi yazıya çeviremiyor. Kutuya dokun ve klavyendeki mikrofon tuşuyla konuş; sonra Gönder'e bas.",
      noMic: "Mikrofon izni verilmedi. Tarayıcı ayarlarından izin ver ya da klavyenin mikrofonunu kullan.",
      noSpeech: "Ses duyulmadı. Tekrar dene.", voiceNet: "Konuşmayı yazıya çevirmek için telefonun internete bağlı olması gerekiyor.",
    },
    en: {
      panel: "Panel", voice: "Voice", site: "Site", close: "Close", showScreen: "Show the screen", disconnect: "Disconnect",
      cpu: "Processor", ram: "Memory", gpu: "Graphics", disk: "Disk", net: "Network", battery: "Battery", uptime: "Up for",
      cores: "{n} cores", charging: "Charging", onBattery: "On battery", days: "{d} d {h} h", hours: "{h} h {m} min",
      free: "{n} free",
      noTemp: "This computer does not share its processor temperature.",
      waiting: "Getting numbers from the computer…", oldPc: "Update DeskLink on the computer for live numbers.",
      watchOnly: "This phone can only watch; the buttons do nothing.",
      media: "Media", system: "Windows", edit: "Editing", mine: "Your buttons",
      prev: "Previous", play: "Play/Pause", next: "Next", volDown: "Volume −", mute: "Mute", volUp: "Volume +",
      desktop: "Desktop", switchWin: "Switch window", taskmgr: "Task Manager", snip: "Screenshot",
      lock: "Lock", closeWin: "Close window",
      copy: "Copy", paste: "Paste", undo: "Undo", redo: "Redo", selectAll: "Select all", save: "Save", find: "Find",
      addButton: "Add a button", editButtons: "Edit", doneEditing: "Done", remove: "Remove",
      formName: "Name", formKind: "What should it do?", kindKeys: "Shortcut", kindText: "Type text", kindSite: "Open a site",
      keysPlaceholder: "For example: ctrl+shift+m", textPlaceholder: "For example: continue", sitePlaceholder: "For example: youtube.com",
      pressEnter: "Then press Enter", saveButton: "Save", cancel: "Cancel",
      badKeys: "I don't know that shortcut. Join keys with +: ctrl+shift+m", badSite: "Enter a valid website address.",
      needName: "Give the button a name.", full: "You can add up to {n} buttons.", sent: "Sent",
      voiceTitle: "Type by voice", tapToTalk: "Tap and talk", listening: "Listening…", heard: "Send it, or fix it first.",
      voicePlaceholder: "What you say appears here; fix it if you like.",
      autoSend: "Send and press Enter when I stop talking",
      send: "Send", sendEnter: "Send and Enter",
      voiceHelp: "Your words are typed where the cursor is on the computer: Claude, a note, a search box.",
      noVoice: "This page cannot turn speech into text itself. Tap the box and use your keyboard's microphone key, then tap Send.",
      noMic: "Microphone access was not allowed. Allow it in the browser settings, or use your keyboard's microphone.",
      noSpeech: "No speech heard. Try again.", voiceNet: "Turning speech into text needs the phone to be online.",
    },
    de: {
      panel: "Panel", voice: "Sprache", site: "Seite", close: "Schließen", showScreen: "Bildschirm zeigen", disconnect: "Trennen",
      cpu: "Prozessor", ram: "Speicher", gpu: "Grafik", disk: "Festplatte", net: "Netzwerk", battery: "Akku", uptime: "Läuft seit",
      cores: "{n} Kerne", charging: "Lädt", onBattery: "Akkubetrieb", days: "{d} T {h} Std", hours: "{h} Std {m} Min",
      free: "{n} frei",
      noTemp: "Dieser Computer teilt die Prozessortemperatur nicht.",
      waiting: "Werte vom Computer werden geladen…", oldPc: "Aktualisiere DeskLink auf dem Computer für Live-Werte.",
      watchOnly: "Dieses Telefon darf nur zusehen; die Tasten wirken nicht.",
      media: "Medien", system: "Fenster", edit: "Bearbeiten", mine: "Deine Tasten",
      prev: "Zurück", play: "Wiedergabe/Pause", next: "Weiter", volDown: "Leiser", mute: "Stumm", volUp: "Lauter",
      desktop: "Desktop", switchWin: "Fenster wechseln", taskmgr: "Task-Manager", snip: "Bildschirmfoto",
      lock: "Sperren", closeWin: "Fenster schließen",
      copy: "Kopieren", paste: "Einfügen", undo: "Rückgängig", redo: "Wiederholen", selectAll: "Alles", save: "Speichern", find: "Suchen",
      addButton: "Taste hinzufügen", editButtons: "Bearbeiten", doneEditing: "Fertig", remove: "Entfernen",
      formName: "Name", formKind: "Was soll sie tun?", kindKeys: "Tastenkürzel", kindText: "Text tippen", kindSite: "Seite öffnen",
      keysPlaceholder: "Zum Beispiel: ctrl+shift+m", textPlaceholder: "Zum Beispiel: weiter", sitePlaceholder: "Zum Beispiel: youtube.com",
      pressEnter: "Danach Enter drücken", saveButton: "Speichern", cancel: "Abbrechen",
      badKeys: "Dieses Kürzel kenne ich nicht. Tasten mit + verbinden: ctrl+shift+m", badSite: "Gib eine gültige Adresse ein.",
      needName: "Gib der Taste einen Namen.", full: "Höchstens {n} Tasten.", sent: "Gesendet",
      voiceTitle: "Per Sprache tippen", tapToTalk: "Tippen und sprechen", listening: "Ich höre zu…", heard: "Senden oder vorher korrigieren.",
      voicePlaceholder: "Was du sagst, erscheint hier; du kannst es korrigieren.",
      autoSend: "Nach dem Sprechen senden und Enter drücken",
      send: "Senden", sendEnter: "Senden und Enter",
      voiceHelp: "Deine Worte werden dort getippt, wo auf dem Computer der Cursor steht: Claude, Notizen, Suche.",
      noVoice: "Diese Seite kann Sprache nicht selbst umwandeln. Tippe ins Feld und nutze das Mikrofon deiner Tastatur, dann Senden.",
      noMic: "Kein Mikrofonzugriff. Erlaube ihn in den Browsereinstellungen oder nutze das Tastaturmikrofon.",
      noSpeech: "Nichts gehört. Versuch es noch einmal.", voiceNet: "Für die Spracherkennung muss das Telefon online sein.",
    },
  };

  // Keys the computer accepts in a shortcut; anything else is refused there too.
  const KEYS = new Set([
    "ctrl", "alt", "shift", "win", "meta", "tab", "enter", "escape", "backspace", "delete", "home", "end",
    "pageup", "pagedown", "left", "right", "up", "down", "space", "printscreen",
    "f1", "f2", "f3", "f4", "f5", "f6", "f7", "f8", "f9", "f10", "f11", "f12",
    ..."abcdefghijklmnopqrstuvwxyz0123456789",
  ]);
  const KEY_ALIASES = { control: "ctrl", cmd: "meta", command: "meta", windows: "win", super: "win", esc: "escape", return: "enter", del: "delete", option: "alt" };
  const MAX_BUTTONS = 24;
  const STORE = "desklink_deck";
  const AUTO_STORE = "desklink_voice_auto";

  // Each built-in button, per system: a key, a shortcut, or a power action.
  const BUILT_IN = [
    { group: "media", label: "prev", icon: "icon-skip-back", key: "media_prev" },
    { group: "media", label: "play", icon: "icon-play-pause", key: "media_play_pause" },
    { group: "media", label: "next", icon: "icon-skip-forward", key: "media_next" },
    { group: "media", label: "volDown", icon: "icon-volume-down", key: "volume_down" },
    { group: "media", label: "mute", icon: "icon-volume-mute", key: "volume_mute" },
    { group: "media", label: "volUp", icon: "icon-volume-up", key: "volume_up" },
    { group: "system", label: "desktop", icon: "icon-monitor", keys: { windows: "win+d" } },
    { group: "system", label: "switchWin", icon: "icon-window", keys: { windows: "alt+tab", linux: "alt+tab", macos: "meta+tab" } },
    { group: "system", label: "closeWin", icon: "icon-tab-close", keys: { windows: "alt+f4", linux: "alt+f4", macos: "meta+w" } },
    { group: "system", label: "taskmgr", icon: "icon-settings", keys: { windows: "ctrl+shift+escape" } },
    { group: "system", label: "snip", icon: "icon-expand", keys: { windows: "win+shift+s", macos: "meta+shift+4" }, key: { linux: "printscreen" } },
    { group: "system", label: "lock", icon: "icon-power", power: "lock" },
    { group: "edit", label: "copy", icon: "icon-clipboard", keys: "mod+c" },
    { group: "edit", label: "paste", icon: "icon-clipboard", keys: "mod+v" },
    { group: "edit", label: "undo", icon: "icon-arrow-left", keys: "mod+z" },
    { group: "edit", label: "redo", icon: "icon-arrow-right", keys: { windows: "ctrl+y", linux: "ctrl+shift+z", macos: "meta+shift+z" } },
    { group: "edit", label: "selectAll", icon: "icon-file", keys: "mod+a" },
    { group: "edit", label: "save", icon: "icon-download", keys: "mod+s" },
    { group: "edit", label: "find", icon: "icon-address", keys: "mod+f" },
  ];

  let app = null;
  let stats = null;
  let statsTimer = null;
  let clockTimer = null;
  let canPanel = false;
  let watching = false;
  let watchOnly = false;
  let viewOnly = false;
  let editing = false;
  let recognition = null;
  let listening = false;
  const $ = (id) => document.getElementById(id);

  function t(key, values) {
    const table = T[app ? app.lang() : "en"] || T.en;
    let text = table[key] !== undefined ? table[key] : T.en[key] || key;
    for (const [name, value] of Object.entries(values || {})) text = text.replaceAll(`{${name}}`, value);
    return text;
  }

  function el(tag, className, text) {
    const node = document.createElement(tag);
    if (className) node.className = className;
    if (text !== undefined) node.textContent = text;
    return node;
  }

  function icon(name) {
    const svg = document.createElementNS("http://www.w3.org/2000/svg", "svg");
    svg.setAttribute("class", "ui-icon");
    svg.setAttribute("aria-hidden", "true");
    const use = document.createElementNS("http://www.w3.org/2000/svg", "use");
    use.setAttribute("href", `#${name}`);
    svg.appendChild(use);
    return svg;
  }

  function readJson(key, fallback) {
    try {
      const value = JSON.parse(localStorage.getItem(key));
      return value === null ? fallback : value;
    } catch {
      return fallback;
    }
  }

  function writeJson(key, value) {
    try { localStorage.setItem(key, JSON.stringify(value)); } catch {}
  }

  function osName() {
    return (stats && stats.os) || "windows";
  }

  // ===== Shortcuts =====
  function parseKeys(text) {
    const keys = String(text || "").toLowerCase().split("+").map((k) => k.trim()).filter(Boolean)
      .map((k) => KEY_ALIASES[k] || k)
      .map((k) => (k === "mod" ? (osName() === "macos" ? "meta" : "ctrl") : k));
    if (!keys.length || keys.length > 6 || !keys.every((k) => KEYS.has(k))) return null;
    return keys;
  }

  function pick(value) {
    return value && typeof value === "object" ? value[osName()] : value;
  }

  function runBuiltIn(item) {
    if (item.power) return app.send({ type: "power", action: item.power });
    const keys = pick(item.keys);
    if (keys) return app.send({ type: "hotkey", keys: parseKeys(keys) });
    const key = pick(item.key);
    if (key) app.send({ type: "key", key });
  }

  function builtInAvailable(item) {
    if (item.power || typeof item.keys === "string" || typeof item.key === "string") return true;
    return Boolean(pick(item.keys) || pick(item.key));
  }

  function typeText(text, enter) {
    for (let i = 0; i < text.length; i += 4000) app.send({ type: "type", text: text.slice(i, i + 4000) });
    if (enter) app.send({ type: "key", key: "enter" });
  }

  function siteUrl(value) {
    const text = String(value || "").trim();
    if (!text || /\s/.test(text)) return null;
    try {
      const url = new URL(/^https?:\/\//i.test(text) ? text : `https://${text}`);
      return url.hostname.includes(".") || url.hostname === "localhost" ? url.href : null;
    } catch {
      return null;
    }
  }

  function runCustom(button) {
    if (button.kind === "keys") {
      const keys = parseKeys(button.value);
      if (keys) app.send({ type: "hotkey", keys });
    } else if (button.kind === "text") {
      typeText(button.value, button.enter);
    } else if (button.kind === "site") {
      const url = siteUrl(button.value);
      if (url) app.send({ type: "open_url", url });
    }
  }

  function customButtons() {
    const list = readJson(STORE, []);
    return Array.isArray(list) ? list.filter((b) => b && typeof b.name === "string" && ["keys", "text", "site"].includes(b.kind)).slice(0, MAX_BUTTONS) : [];
  }

  // ===== Panel sheet =====
  function press(tile, action) {
    tile.addEventListener("click", () => {
      if (editing && tile.dataset.custom) return;
      if (!app.isOpen() || watching) return;
      action();
      if (navigator.vibrate) navigator.vibrate(12);
      tile.classList.remove("deck-fired");
      void tile.offsetWidth;
      tile.classList.add("deck-fired");
    });
  }

  function renderDeck() {
    const deck = $("deckButtons");
    if (!deck) return;
    deck.replaceChildren();
    for (const group of ["media", "system", "edit"]) {
      const items = BUILT_IN.filter((item) => item.group === group && builtInAvailable(item));
      const section = el("section", "deck-group");
      section.appendChild(el("h4", "deck-group-title", t(group)));
      const grid = el("div", `deck-grid deck-${group}`);
      for (const item of items) {
        const tile = el("button", "deck-tile");
        tile.type = "button";
        tile.append(icon(item.icon), el("span", "deck-tile-label", t(item.label)));
        press(tile, () => runBuiltIn(item));
        grid.appendChild(tile);
      }
      section.appendChild(grid);
      deck.appendChild(section);
    }
    const mine = el("section", "deck-group");
    const head = el("div", "deck-group-head");
    head.appendChild(el("h4", "deck-group-title", t("mine")));
    const list = customButtons();
    if (list.length) {
      const editBtn = el("button", "link-btn", editing ? t("doneEditing") : t("editButtons"));
      editBtn.type = "button";
      editBtn.addEventListener("click", () => { editing = !editing; renderDeck(); });
      head.appendChild(editBtn);
    }
    mine.appendChild(head);
    const grid = el("div", "deck-grid deck-mine");
    list.forEach((button, index) => {
      const tile = el("button", "deck-tile deck-custom");
      tile.type = "button";
      tile.dataset.custom = "1";
      const glyph = button.kind === "site" ? "icon-globe" : button.kind === "text" ? "icon-keyboard" : "icon-windows";
      tile.append(icon(glyph), el("span", "deck-tile-label", button.name));
      if (editing) {
        const remove = el("span", "deck-remove", "×");
        remove.setAttribute("role", "button");
        remove.setAttribute("aria-label", `${t("remove")}: ${button.name}`);
        tile.appendChild(remove);
        tile.addEventListener("click", () => {
          const next = customButtons();
          next.splice(index, 1);
          writeJson(STORE, next);
          if (!next.length) editing = false;
          renderDeck();
        });
      }
      press(tile, () => runCustom(button));
      grid.appendChild(tile);
    });
    const add = el("button", "deck-tile deck-add");
    add.type = "button";
    add.append(icon("icon-plus"), el("span", "deck-tile-label", t("addButton")));
    add.addEventListener("click", openForm);
    grid.appendChild(add);
    mine.appendChild(grid);
    deck.appendChild(mine);
    deck.appendChild(buildForm());
  }

  function buildForm() {
    const form = el("form", "deck-form hidden");
    form.id = "deckForm";
    form.noValidate = true;
    const name = el("input");
    name.id = "deckName";
    name.maxLength = 24;
    name.autocomplete = "off";
    const kind = el("div", "seg-row deck-kinds");
    for (const value of ["keys", "text", "site"]) {
      const option = el("button", `seg-btn${value === "text" ? " active" : ""}`, t(`kind${value[0].toUpperCase()}${value.slice(1)}`));
      option.type = "button";
      option.dataset.kind = value;
      option.addEventListener("click", () => setKind(value));
      kind.appendChild(option);
    }
    const value = el("input");
    value.id = "deckValue";
    value.maxLength = 500;
    value.autocomplete = "off";
    value.autocapitalize = "off";
    value.spellcheck = false;
    const enterRow = el("label", "deck-check");
    const enter = el("input");
    enter.type = "checkbox";
    enter.id = "deckEnter";
    enterRow.append(enter, el("span", "", t("pressEnter")));
    const error = el("p", "deck-error hidden");
    error.id = "deckError";
    error.setAttribute("role", "alert");
    const actions = el("div", "deck-form-actions");
    const cancel = el("button", "seg-btn", t("cancel"));
    cancel.type = "button";
    cancel.addEventListener("click", () => form.classList.add("hidden"));
    const save = el("button", "btn-primary", t("saveButton"));
    save.type = "submit";
    actions.append(cancel, save);
    form.append(
      labelled(t("formName"), name), el("span", "deck-label", t("formKind")), kind,
      value, enterRow, error, actions,
    );
    form.addEventListener("submit", (event) => { event.preventDefault(); saveForm(); });
    return form;
  }

  function labelled(text, input) {
    const label = el("label", "deck-label");
    label.append(el("span", "", text), input);
    return label;
  }

  function setKind(kind) {
    const form = $("deckForm");
    form.dataset.kind = kind;
    form.querySelectorAll("[data-kind]").forEach((b) => b.classList.toggle("active", b.dataset.kind === kind));
    $("deckValue").placeholder = t(`${kind}Placeholder`);
    $("deckValue").inputMode = kind === "site" ? "url" : "text";
    $("deckEnter").closest("label").classList.toggle("hidden", kind !== "text");
  }

  function openForm() {
    const form = $("deckForm");
    if (customButtons().length >= MAX_BUTTONS) {
      showFormError(t("full", { n: MAX_BUTTONS }));
      form.classList.remove("hidden");
      return;
    }
    form.reset();
    $("deckError").classList.add("hidden");
    setKind("text");
    form.classList.remove("hidden");
    form.scrollIntoView({ block: "nearest", behavior: "smooth" });
    $("deckName").focus();
  }

  function showFormError(text) {
    const error = $("deckError");
    error.textContent = text;
    error.classList.remove("hidden");
  }

  function saveForm() {
    const form = $("deckForm");
    const kind = form.dataset.kind || "text";
    const name = $("deckName").value.trim().slice(0, 24);
    let value = $("deckValue").value.trim().slice(0, 500);
    if (!name) return showFormError(t("needName"));
    if (kind === "keys" && !parseKeys(value)) return showFormError(t("badKeys"));
    if (kind === "site" && !siteUrl(value)) return showFormError(t("badSite"));
    if (kind === "text" && !value) return showFormError(t("textPlaceholder"));
    if (kind === "keys") value = value.toLowerCase();
    const list = customButtons();
    if (list.length >= MAX_BUTTONS) return showFormError(t("full", { n: MAX_BUTTONS }));
    list.push({ name, kind, value, enter: kind === "text" && $("deckEnter").checked });
    writeJson(STORE, list);
    renderDeck();
  }

  // ===== Live numbers =====
  function size(bytes) {
    const units = ["B", "KB", "MB", "GB", "TB"];
    let value = Number(bytes) || 0;
    let unit = 0;
    while (value >= 1024 && unit < units.length - 1) { value /= 1024; unit += 1; }
    return `${value >= 100 || unit === 0 ? Math.round(value) : value.toFixed(1)} ${units[unit]}`;
  }

  // Turkish writes the sign first: %40; English and German write 40%.
  function pct(value) {
    const n = Math.round(Number(value) || 0);
    return app.lang() === "tr" ? `%${n}` : `${n}%`;
  }

  function percent(part, whole) {
    return whole > 0 ? Math.round((part / whole) * 100) : 0;
  }

  function tile(title, value, detail, load, temp) {
    const box = el("div", "stat-tile");
    const top = el("div", "stat-top");
    top.append(el("span", "stat-title", title));
    if (temp !== undefined && temp !== null) {
      const hot = temp >= 85 ? " hot" : temp >= 70 ? " warm" : "";
      top.append(el("span", `stat-temp${hot}`, `${Math.round(temp)}°C`));
    }
    box.append(top, el("strong", "stat-value", value));
    if (load !== undefined) {
      const bar = el("div", "stat-bar");
      const fill = el("span", load >= 90 ? "high" : load >= 70 ? "mid" : "");
      fill.style.width = `${Math.max(2, Math.min(100, load))}%`;
      bar.appendChild(fill);
      box.appendChild(bar);
    }
    if (detail) box.appendChild(el("span", "stat-detail", detail));
    return box;
  }

  function uptime(seconds) {
    const d = Math.floor(seconds / 86400);
    const h = Math.floor((seconds % 86400) / 3600);
    const m = Math.floor((seconds % 3600) / 60);
    return d ? t("days", { d, h }) : t("hours", { h, m });
  }

  function renderStats() {
    const box = $("deckStats");
    if (!box) return;
    box.replaceChildren();
    if (!stats) {
      box.appendChild(el("p", "deck-note", canPanel ? t("waiting") : t("oldPc")));
      return;
    }
    if (typeof stats.cpu === "number") {
      box.appendChild(tile(t("cpu"), pct(stats.cpu), stats.cores ? t("cores", { n: stats.cores }) : "", stats.cpu, stats.cpu_temp));
    }
    for (const card of (stats.gpu || []).slice(0, 2)) {
      box.appendChild(tile(t("gpu"), pct(card.load), `${card.name} · ${size(card.mem_used)} / ${size(card.mem_total)}`, card.load, card.temp));
    }
    if (stats.ram) {
      box.appendChild(tile(t("ram"), pct(percent(stats.ram.used, stats.ram.total)), `${size(stats.ram.used)} / ${size(stats.ram.total)}`, percent(stats.ram.used, stats.ram.total)));
    }
    if (stats.disk) {
      box.appendChild(tile(t("disk"), pct(percent(stats.disk.used, stats.disk.total)), t("free", { n: size(stats.disk.total - stats.disk.used) }), percent(stats.disk.used, stats.disk.total)));
    }
    if (stats.net) {
      box.appendChild(tile(t("net"), `↓ ${size(stats.net.down)}/s`, `↑ ${size(stats.net.up)}/s`));
    }
    if (stats.battery) {
      box.appendChild(tile(t("battery"), pct(stats.battery.percent), stats.battery.plugged ? t("charging") : t("onBattery"), stats.battery.percent));
    }
    if (stats.uptime) box.appendChild(tile(t("uptime"), uptime(stats.uptime)));
    if (typeof stats.cpu === "number" && (stats.cpu_temp === undefined || stats.cpu_temp === null) && stats.os === "windows") {
      box.appendChild(el("p", "deck-note", t("noTemp")));
    }
  }

  function tickClock() {
    const now = new Date();
    const locale = { tr: "tr-TR", en: "en-GB", de: "de-DE" }[app.lang()] || "en-GB";
    $("deckTime").textContent = now.toLocaleTimeString(locale, { hour: "2-digit", minute: "2-digit" });
    $("deckDate").textContent = now.toLocaleDateString(locale, { weekday: "long", day: "numeric", month: "long" });
  }

  function askStats() {
    if (canPanel && app.isOpen() && !$("panelModal").classList.contains("hidden")) app.send({ type: "stats" });
  }

  function openPanel() {
    $("panelModal").classList.remove("hidden");
    $("deckWatch").classList.toggle("hidden", !watching);
    renderStats();
    renderDeck();
    tickClock();
    askStats();
    clearInterval(statsTimer);
    clearInterval(clockTimer);
    statsTimer = setInterval(askStats, 2000);
    clockTimer = setInterval(tickClock, 1000);
  }

  // Panel only: no picture is sent; the panel is the whole page until "Show the screen".
  let panelOnly = false;
  function openOnly() {
    panelOnly = true;
    document.body.classList.add("panel-only-mode");
    openPanel();
  }
  function showScreen() {
    panelOnly = false;
    document.body.classList.remove("panel-only-mode");
    app.send({ type: "video", on: true });
    closePanel();
  }

  function closePanel() {
    $("panelModal").classList.add("hidden");
    clearInterval(statsTimer);
    clearInterval(clockTimer);
    $("deckForm") && $("deckForm").classList.add("hidden");
    editing = false;
  }

  // ===== Voice =====
  function speechSupported() {
    return Boolean(window.SpeechRecognition || window.webkitSpeechRecognition) && window.isSecureContext !== false;
  }

  function voiceState(text) {
    $("voiceState").textContent = text;
  }

  function stopListening() {
    if (recognition) {
      try { recognition.abort(); } catch {}
    }
    recognition = null;
    listening = false;
    $("voiceMic").classList.remove("listening");
    $("voiceMic").setAttribute("aria-pressed", "false");
  }

  function sendVoice(enter) {
    const text = $("voiceText").value.trim();
    if (!text || !app.isOpen() || watching) return;
    typeText(text, enter);
    $("voiceText").value = "";
    voiceState(t("sent"));
  }

  function startListening() {
    const Recognition = window.SpeechRecognition || window.webkitSpeechRecognition;
    if (!speechSupported()) {
      voiceState(t("noVoice"));
      $("voiceText").focus();
      return;
    }
    stopListening();
    recognition = new Recognition();
    recognition.lang = { tr: "tr-TR", en: "en-US", de: "de-DE" }[app.lang()] || "en-US";
    recognition.interimResults = true;
    recognition.continuous = false;
    recognition.maxAlternatives = 1;
    const before = $("voiceText").value.trim();
    let finalText = "";
    recognition.onresult = (event) => {
      let interim = "";
      for (let i = event.resultIndex; i < event.results.length; i += 1) {
        const part = event.results[i][0].transcript;
        if (event.results[i].isFinal) finalText += part;
        else interim += part;
      }
      $("voiceText").value = [before, (finalText + interim).trim()].filter(Boolean).join(" ");
    };
    recognition.onerror = (event) => {
      const code = event.error;
      voiceState(code === "not-allowed" || code === "service-not-allowed" ? t("noMic")
        : code === "no-speech" ? t("noSpeech") : code === "network" ? t("voiceNet") : t("tapToTalk"));
    };
    recognition.onend = () => {
      const wasListening = listening;
      stopListening();
      if (!wasListening) return;
      if (finalText.trim()) {
        voiceState(t("heard"));
        if ($("voiceAuto").checked) sendVoice(true);
      } else if ($("voiceState").textContent === t("listening")) {
        voiceState(t("noSpeech"));
      }
    };
    try {
      recognition.start();
      listening = true;
      $("voiceMic").classList.add("listening");
      $("voiceMic").setAttribute("aria-pressed", "true");
      voiceState(t("listening"));
    } catch {
      stopListening();
      voiceState(t("noVoice"));
    }
  }

  function openVoice() {
    $("voiceModal").classList.remove("hidden");
    $("voiceAuto").checked = readJson(AUTO_STORE, false) === true;
    voiceState(speechSupported() ? t("tapToTalk") : t("noVoice"));
    $("voiceMic").classList.toggle("hidden", !speechSupported());
    if (!speechSupported()) $("voiceText").focus();
  }

  function closeVoice() {
    stopListening();
    $("voiceModal").classList.add("hidden");
  }

  // ===== Wiring =====
  function applyLanguage() {
    document.querySelectorAll("[data-p]").forEach((node) => { node.textContent = t(node.dataset.p); });
    document.querySelectorAll("[data-p-placeholder]").forEach((node) => { node.placeholder = t(node.dataset.pPlaceholder); });
    document.querySelectorAll("[data-p-label]").forEach((node) => { node.setAttribute("aria-label", t(node.dataset.pLabel)); });
    if (!$("panelModal").classList.contains("hidden")) { renderStats(); renderDeck(); tickClock(); }
  }

  function onMessage(msg) {
    if (msg.type === "meta") {
      // The computer says whether this phone may only watch.
      if (Array.isArray(msg.features)) {
        canPanel = msg.features.includes("stats");
        watchOnly = msg.mode === "files" || msg.access === "view";
        if (app.mode() === "panel" && !panelOnly) {
          // An older computer has no panel: show its screen as usual instead.
          if (canPanel) setTimeout(openOnly);
          else app.send({ type: "video", on: true });
        }
      }
      if (typeof msg.view_only === "boolean") viewOnly = msg.view_only;
      watching = watchOnly || viewOnly;
      $("voiceBtn").classList.toggle("hidden", watching);
      $("panelVoice").classList.toggle("hidden", watching);
      $("deckWatch").classList.toggle("hidden", !watching);
      return false;
    }
    if (msg.type === "stats") {
      stats = msg;
      if (!$("panelModal").classList.contains("hidden")) renderStats();
      return true;
    }
    return false;
  }

  function onDisconnected() {
    panelOnly = false;
    document.body.classList.remove("panel-only-mode");
    closePanel();
    closeVoice();
    stats = null;
    canPanel = false;
    watching = watchOnly = viewOnly = false;
  }

  function bind() {
    $("panelBtn").addEventListener("click", openPanel);
    $("closePanelModal").addEventListener("click", () => (panelOnly ? app.disconnect() : closePanel()));
    $("panelModal").addEventListener("click", (e) => { if (e.target === $("panelModal") && !panelOnly) closePanel(); });
    $("panelShowScreen").addEventListener("click", showScreen);
    $("panelVoice").addEventListener("click", openVoice);
    $("voiceBtn").addEventListener("click", openVoice);
    $("closeVoiceModal").addEventListener("click", closeVoice);
    $("voiceModal").addEventListener("click", (e) => { if (e.target === $("voiceModal")) closeVoice(); });
    $("voiceMic").addEventListener("click", () => (listening ? stopListening() : startListening()));
    $("voiceSend").addEventListener("click", () => sendVoice(false));
    $("voiceSendEnter").addEventListener("click", () => sendVoice(true));
    $("voiceAuto").addEventListener("change", () => writeJson(AUTO_STORE, $("voiceAuto").checked));
  }

  function init(api) {
    if (app) return;
    app = api;
    bind();
    applyLanguage();
  }

  window.DeskLinkPanel = { init, onMessage, onDisconnected, applyLanguage, parseKeys, siteUrl };
})();
