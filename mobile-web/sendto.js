// DeskLink: where files from the phone go on the computer, and how far along they are.
// Uses window.DeskLinkFiles from features.js.
(() => {
  const TEXT = {
    tr: {
      where: "Nereye:",
      change: "Değiştir",
      inbox: "Gelen dosyalar (Masaüstü › DeskLink)",
      inboxShort: "Gelen dosyalar",
      pickTitle: "Nereye gönderilsin?",
      recent: "Son kullanılanlar",
      folders: "Klasörler",
      noWritable: "Telefonun kaydedebileceği bir klasör yok. Bilgisayarda Dosyalar sayfasında bir klasör için \"Telefon bu klasöre de dosya kaydedebilsin\" kutusunu işaretle.",
      chooseThis: "Bu klasörü seç",
      newFolder: "Yeni klasör",
      newFolderName: "Yeni klasörün adı",
      back: "Geri",
      loading: "Yükleniyor…",
      noSubfolders: "Bu klasörde başka klasör yok.",
      failed: "Olmadı, tekrar dene.",
      sending: "Gönderiliyor: {done}/{total} dosya · %{percent}",
      sendingOne: "Gönderiliyor: %{percent}",
      sent: "{count} dosya gönderildi: {folder}",
      sentOne: "Gönderildi: {folder}",
      partly: "{done} dosya gönderildi, {failed} dosya gönderilemedi",
      noneSent: "Dosyalar gönderilemedi",
      destSet: "Dosyalar artık buraya gidecek: {name}",
    },
    en: {
      where: "To:",
      change: "Change",
      inbox: "Received files (Desktop › DeskLink)",
      inboxShort: "Received files",
      pickTitle: "Where should files go?",
      recent: "Recently used",
      folders: "Folders",
      noWritable: "There is no folder the phone may save into. On the computer, open Files and tick \"The phone may also save files into this folder\" for a folder.",
      chooseThis: "Choose this folder",
      newFolder: "New folder",
      newFolderName: "Name of the new folder",
      back: "Back",
      loading: "Loading…",
      noSubfolders: "No folders inside this one.",
      failed: "That did not work. Try again.",
      sending: "Sending {done} of {total} files · {percent}%",
      sendingOne: "Sending · {percent}%",
      sent: "{count} files sent to {folder}",
      sentOne: "Sent to {folder}",
      partly: "{done} files sent, {failed} could not be sent",
      noneSent: "The files could not be sent",
      destSet: "Files will now go to {name}",
    },
    de: {
      where: "Nach:",
      change: "Ändern",
      inbox: "Empfangene Dateien (Schreibtisch › DeskLink)",
      inboxShort: "Empfangene Dateien",
      pickTitle: "Wohin sollen die Dateien?",
      recent: "Zuletzt benutzt",
      folders: "Ordner",
      noWritable: "Es gibt keinen Ordner, in den das Handy speichern darf. Öffne am Computer Dateien und erlaube es für einen Ordner.",
      chooseThis: "Diesen Ordner wählen",
      newFolder: "Neuer Ordner",
      newFolderName: "Name des neuen Ordners",
      back: "Zurück",
      loading: "Lädt…",
      noSubfolders: "Keine Ordner darin.",
      failed: "Das hat nicht geklappt. Versuche es noch einmal.",
      sending: "Sende {done} von {total} Dateien · {percent} %",
      sendingOne: "Sende · {percent} %",
      sent: "{count} Dateien gesendet nach {folder}",
      sentOne: "Gesendet nach {folder}",
      partly: "{done} Dateien gesendet, {failed} nicht",
      noneSent: "Die Dateien konnten nicht gesendet werden",
      destSet: "Dateien gehen jetzt nach {name}",
    },
  };

  const $ = (id) => document.getElementById(id);
  let files = null;
  let picker = { open: false, waiting: null, root: null, path: "" };
  let hideTimer = 0;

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

  // ----- The chosen destination, kept per computer -----
  function storeKey(kind) {
    return `desklink_${kind}_${(files && files.hostname()) || "pc"}`;
  }

  function load(kind, fallback) {
    try {
      const value = JSON.parse(localStorage.getItem(storeKey(kind)) || "null");
      return value === null ? fallback : value;
    } catch {
      return fallback;
    }
  }

  function save(kind, value) {
    try {
      localStorage.setItem(storeKey(kind), JSON.stringify(value));
    } catch {}
  }

  function validTarget(value) {
    return value && typeof value.root === "string" && typeof value.path === "string" ? value : null;
  }

  function destination() {
    const chosen = validTarget(load("dest", null));
    // A folder that is no longer shared for writing falls back to the received files.
    if (chosen && files && !files.writableRoots().includes(chosen.root)) return null;
    return chosen ? { root: chosen.root, path: chosen.path } : null;
  }

  function label(target) {
    if (!target) return t("inboxShort");
    const parts = target.path ? target.path.split("/") : [];
    return [files.rootName(target.root), ...parts].join(" › ");
  }

  function setDestination(target) {
    save("dest", target);
    if (target) {
      const recent = load("dest_recent", []).filter((item) => validTarget(item)
        && !(item.root === target.root && item.path === target.path));
      recent.unshift({ root: target.root, path: target.path });
      save("dest_recent", recent.slice(0, 5));
    }
    renderRow();
    files.notice(t("destSet", { name: label(target) }));
  }

  // ----- The "To:" row in the files sheet -----
  function ensureRow() {
    let row = $("filesDest");
    if (row) return row;
    const limit = $("filesLimit");
    if (!limit) return null;
    row = el("div", "files-dest");
    row.id = "filesDest";
    row.appendChild(el("span", "files-dest-where"));
    row.appendChild(el("span", "files-dest-name"));
    const button = el("button", "seg-btn");
    button.type = "button";
    button.addEventListener("click", openPicker);
    row.appendChild(button);
    limit.parentNode.insertBefore(row, limit);
    return row;
  }

  function renderRow() {
    const row = ensureRow();
    if (!row || !files) return;
    const uploadLabel = $("filesUploadLabel");
    // Inside a folder the phone may write to, files go there and the row would only confuse.
    const sendingHere = uploadLabel && $("filesUploadBtn") && !$("filesUploadBtn").classList.contains("hidden")
      && uploadLabel.dataset.here === "1";
    row.classList.toggle("hidden", !files.canUpload() || sendingHere);
    row.children[0].textContent = t("where");
    row.children[1].textContent = label(destination());
    row.children[2].textContent = t("change");
  }

  // ----- Choosing a folder -----
  function ensurePicker() {
    let modal = $("destModal");
    if (modal) return modal;
    modal = el("div", "modal-backdrop sheet-backdrop hidden");
    modal.id = "destModal";
    const card = el("div", "modal-card sheet-card dest-sheet");
    card.setAttribute("role", "dialog");
    card.setAttribute("aria-modal", "true");
    card.appendChild(el("div", "sheet-handle"));
    const header = el("div", "modal-header");
    const title = el("h3", "", "");
    title.id = "destTitle";
    card.setAttribute("aria-labelledby", "destTitle");
    header.appendChild(title);
    const close = el("button", "icon-btn square-btn");
    close.type = "button";
    close.setAttribute("aria-label", "×");
    close.textContent = "×";
    close.addEventListener("click", closePicker);
    header.appendChild(close);
    card.appendChild(header);
    const path = el("div", "files-path");
    path.id = "destPath";
    card.appendChild(path);
    const list = el("div", "files-list");
    list.id = "destList";
    card.appendChild(list);
    const actions = el("div", "dest-actions");
    actions.id = "destActions";
    card.appendChild(actions);
    modal.appendChild(card);
    modal.addEventListener("click", (e) => {
      if (e.target === modal) closePicker();
    });
    document.body.appendChild(modal);
    return modal;
  }

  function openPicker() {
    const modal = ensurePicker();
    $("destTitle").textContent = t("pickTitle");
    modal.classList.remove("hidden");
    picker = { open: true, waiting: "roots", root: null, path: "" };
    showMessage(t("loading"));
    files.request({ type: "fs_roots" });
  }

  function closePicker() {
    picker = { open: false, waiting: null, root: null, path: "" };
    const modal = $("destModal");
    if (modal) modal.classList.add("hidden");
  }

  function showMessage(text) {
    const list = $("destList");
    list.replaceChildren(el("p", "files-message", text));
    $("destActions").replaceChildren();
    $("destPath").classList.add("hidden");
  }

  function row(text, sub, onClick, kind) {
    const button = el("button", "file-row");
    button.type = "button";
    const icon = document.createElementNS("http://www.w3.org/2000/svg", "svg");
    icon.setAttribute("class", "ui-icon");
    const use = document.createElementNS("http://www.w3.org/2000/svg", "use");
    use.setAttribute("href", `#icon-${kind || "folder"}`);
    icon.appendChild(use);
    button.appendChild(icon);
    const textBox = el("span", "file-text");
    textBox.appendChild(el("span", "file-name", text));
    if (sub) textBox.appendChild(el("span", "file-sub", sub));
    button.appendChild(textBox);
    button.addEventListener("click", onClick);
    return button;
  }

  function choose(target) {
    setDestination(target);
    closePicker();
  }

  function renderStart(roots) {
    const list = $("destList");
    list.replaceChildren();
    $("destPath").classList.add("hidden");
    $("destActions").replaceChildren();
    const current = destination();
    list.appendChild(row(t("inbox"), current ? "" : "✓", () => choose(null), "download"));
    const writable = roots.filter((root) => root.write);
    const recent = load("dest_recent", []).filter((item) => validTarget(item)
      && writable.some((root) => root.id === item.root));
    if (recent.length) {
      list.appendChild(el("p", "dest-heading", t("recent")));
      for (const item of recent) {
        const same = current && current.root === item.root && current.path === item.path;
        list.appendChild(row(label(item), same ? "✓" : "", () => choose(item)));
      }
    }
    list.appendChild(el("p", "dest-heading", t("folders")));
    if (!writable.length) {
      list.appendChild(el("p", "files-message", t("noWritable")));
      return;
    }
    for (const root of writable) {
      list.appendChild(row(files.rootName(root.id), "", () => browse(root.id, "")));
    }
  }

  function browse(root, path) {
    picker.waiting = "list";
    picker.root = root;
    picker.path = path;
    showMessage(t("loading"));
    files.request({ type: "fs_list", root, path });
  }

  function renderFolder(listing) {
    const list = $("destList");
    list.replaceChildren();
    const bar = $("destPath");
    bar.classList.remove("hidden");
    bar.replaceChildren();
    const back = el("button", "seg-btn", t("back"));
    back.type = "button";
    back.addEventListener("click", () => {
      if (!listing.path) {
        picker.waiting = "roots";
        showMessage(t("loading"));
        files.request({ type: "fs_roots" });
      } else {
        browse(listing.root, listing.path.split("/").slice(0, -1).join("/"));
      }
    });
    bar.appendChild(back);
    bar.appendChild(el("span", "", label({ root: listing.root, path: listing.path || "" })));
    const folders = (listing.entries || []).filter((entry) => entry.dir);
    if (!folders.length) list.appendChild(el("p", "files-message", t("noSubfolders")));
    for (const entry of folders) {
      const inner = listing.path ? `${listing.path}/${entry.name}` : entry.name;
      list.appendChild(row(entry.name, "", () => browse(listing.root, inner)));
    }
    const actions = $("destActions");
    actions.replaceChildren();
    const make = el("button", "btn-secondary", t("newFolder"));
    make.type = "button";
    make.addEventListener("click", () => {
      const name = (window.prompt(t("newFolderName")) || "").trim();
      if (!name) return;
      picker.waiting = "made";
      files.request({ type: "fs_mkdir", root: listing.root, path: listing.path || "", name });
    });
    const pick = el("button", "btn-primary", t("chooseThis"));
    pick.type = "button";
    pick.addEventListener("click", () => choose({ root: listing.root, path: listing.path || "" }));
    actions.appendChild(make);
    actions.appendChild(pick);
  }

  // Answers to what the picker asked for; anything else goes on to features.js.
  function onFileMessage(msg) {
    if (!picker.open || !picker.waiting) return false;
    if (msg.type === "fs_roots" && picker.waiting === "roots") {
      picker.waiting = null;
      renderStart(msg.roots || []);
      return true;
    }
    if (msg.type === "fs_list" && picker.waiting === "list" && msg.root === picker.root) {
      picker.waiting = null;
      renderFolder(msg);
      return true;
    }
    if (msg.type === "fs_made" && picker.waiting === "made") {
      browse(msg.root, msg.path);
      return true;
    }
    if (msg.type === "fs_error" && ["fs_list", "fs_mkdir", "fs_roots"].includes(msg.op)) {
      picker.waiting = null;
      files.notice(t("failed"));
      if (msg.op !== "fs_mkdir") showMessage(t("failed"));
      return true;
    }
    return false;
  }

  // ----- The progress bar at the top of the screen -----
  function ensurePill() {
    let pill = $("transferPill");
    if (pill) return pill;
    pill = el("button", "transfer-pill hidden");
    pill.id = "transferPill";
    pill.type = "button";
    pill.setAttribute("role", "status");
    pill.setAttribute("aria-live", "polite");
    pill.appendChild(el("span", "transfer-pill-text"));
    const bar = el("span", "transfer-pill-bar");
    bar.appendChild(el("span"));
    pill.appendChild(bar);
    pill.addEventListener("click", () => files.openFiles());
    document.body.appendChild(pill);
    return pill;
  }

  function onProgress(summary, finished) {
    const pill = ensurePill();
    clearTimeout(hideTimer);
    if (!summary.total) {
      pill.classList.add("hidden");
      return;
    }
    const percent = summary.bytes ? Math.floor((summary.sent / summary.bytes) * 100) : 100;
    let text;
    if (!finished) {
      text = summary.total === 1 ? t("sendingOne", { percent })
        : t("sending", { done: summary.done, total: summary.total, percent });
    } else if (!summary.done) {
      text = t("noneSent");
    } else if (summary.failed) {
      text = t("partly", { done: summary.done, failed: summary.failed });
    } else {
      text = summary.done === 1 ? t("sentOne", { folder: summary.folder })
        : t("sent", { count: summary.done, folder: summary.folder });
    }
    pill.children[0].textContent = text;
    pill.children[1].firstChild.style.width = `${finished ? 100 : percent}%`;
    pill.classList.toggle("done", finished && summary.done > 0 && !summary.failed);
    pill.classList.toggle("failed", finished && summary.failed > 0);
    pill.classList.remove("hidden");
    if (finished) hideTimer = setTimeout(() => pill.classList.add("hidden"), 6000);
  }

  function init() {
    files = window.DeskLinkFiles;
    if (!files) return;
    files.onMessage(onFileMessage);
    files.onProgress(onProgress);
    // Redraw the row whenever the files sheet changes what the upload button says.
    const uploadLabel = $("filesUploadLabel");
    if (uploadLabel) new MutationObserver(renderRow).observe(uploadLabel, { childList: true, characterData: true, subtree: true });
    const uploadButton = $("filesUploadBtn");
    if (uploadButton) new MutationObserver(renderRow).observe(uploadButton, { attributes: true, attributeFilter: ["class"] });
    renderRow();
  }

  function applyLanguage() {
    if (!files) return;
    renderRow();
    if (picker.open) openPicker();
  }

  window.DeskLinkSendTo = { applyLanguage, destination, label: (target) => label(target), openPicker, refresh: () => renderRow(), t };
  init();
})();
