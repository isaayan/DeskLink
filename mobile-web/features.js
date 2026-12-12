// DeskLink phone features: files, power, saved computers and waking.
// app.js exposes window.DeskLinkApp; this file plugs into it.
(() => {
  const T = {
    tr: {
      tabLocal: "Aynı ağ",
      tabRemote: "Her yerden",
      myComputers: "Bilgisayarlarım",
      noComputers: "Henüz kayıtlı bilgisayar yok. Bilgisayardaki DeskLink'te Her yerden erişim'i aç, sonra QR kodu okut ya da linki aç.",
      addCode: "Bağlantı linki veya kodu",
      addCodePlaceholder: "Linki buraya yapıştır",
      addConnect: "Eşleş ve bağlan",
      badCode: "Bu link ya da kod geçersiz. Bilgisayardaki Her yerden erişim penceresinden linki yeniden kopyala.",
      connectBtn: "Bağlan",
      pairTitle: "Bu bilgisayarla eşleşilsin mi?",
      pairPcId: "Bilgisayar kimliği",
      pairRelay: "Sunucu",
      pairCheck: "Bu kimlik, kendi bilgisayarındaki DeskLink'in Her yerden erişim penceresindekiyle aynı mı? Linki başka birinden aldıysan eşleşme: yazdıkların ve gönderdiğin dosyalar o kişinin bilgisayarına gider.",
      pairOtherRelay: "Bu link DeskLink'in kendi sunucusunu değil başka bir sunucuyu kullanıyor. Kendin kurmadıysan eşleşme.",
      pairYes: "Eşleş ve bağlan",
      pairNo: "Vazgeç",
      wakeBtn: "Uyandır",
      removeBtn: "Kaldır",
      removeConfirm: "{name} bu telefondan kaldırılsın mı?",
      online: "çevrimiçi",
      offlineState: "kapalı",
      remoteHint: "Bağlantı uçtan uca şifrelidir. Aradaki sunucu ekranı, tuşları ve dosyaları göremez.",
      insecurePage: "Her yerden bağlantı için uygulamayı ya da isaayan.github.io/DeskLink/app adresini kullan.",
      offline: "Bilgisayar şu an çevrimiçi değil. Açık mı ve DeskLink çalışıyor mu?",
      badKey: "Bağlantı anahtarı uymadı. Bilgisayardan yeni bir link al.",
      revoked: "Bu telefon bilgisayardan kaldırılmış. Yeniden eşleşmek için yeni link kullan.",
      rejected: "Bilgisayardaki kişi bağlantıyı onaylamadı.",
      full: "Bu bilgisayarda en fazla 20 telefon eşleşebilir. Bilgisayardan kullanmadığın bir telefonu kaldır.",
      busy: "Çok fazla deneme oldu. Bir dakika sonra tekrar dene.",
      failed: "Bağlantı kurulamadı. İnternetini kontrol edip tekrar dene.",
      paired: "Eşleşti. Bu bilgisayar artık listende.",
      files: "Dosyalar",
      power: "Güç",
      recent: "Son dosyalar",
      folders: "Klasörler",
      search: "Ara",
      searchPlaceholder: "Dosya adı ara",
      upload: "Bilgisayara gönder",
      loading: "Yükleniyor…",
      empty: "Burada dosya yok.",
      noResults: "Sonuç bulunamadı.",
      back: "Geri",
      desktop: "Masaüstü",
      documents: "Belgeler",
      downloads: "İndirilenler",
      downloading: "İndiriliyor",
      uploading: "Gönderiliyor",
      saved: "Kaydedildi: {name}",
      savedPc: "Bilgisayara kaydedildi: İndirilenler\\DeskLink\\{name}",
      cancel: "İptal",
      bigFile: "Bu dosya {size}. Telefonun belleği yetmeyebilir. Yine de indirilsin mi?",
      offer: "Bilgisayar bir dosya gönderdi: {name} ({size})",
      download: "İndir",
      lock: "Kilitle",
      sleep: "Uyut",
      hibernate: "Hazırda beklet",
      restart: "Yeniden başlat",
      shutdown: "Kapat",
      confirmPower: "Bilgisayar için \"{action}\" yapılsın mı? Kaydedilmemiş işler kaybolabilir.",
      powerDone: "Tamam: {action}",
      scheduled: "Bilgisayar {s} saniye içinde {action}. Vazgeçmek için İptal'e dokun.",
      cancelled: "İptal edildi.",
      wakeOthers: "Başka bir bilgisayarı uyandır",
      wakeOthersHelp: "Bu bilgisayar, aynı evdeki kapalı bilgisayarına uyanma sinyali gönderir.",
      wakeSent: "Uyanma sinyali gönderildi. Bilgisayarın açılması bir dakika sürebilir.",
      wakeNoInfo: "Bu bilgisayarın ağ kartı adresi henüz bilinmiyor. Bir kez açıkken bağlan.",
      wakeHow: "Kapalı bilgisayarı uyandırmak için:",
      wakeLan: "Aynı Wi-Fi'dan doğrudan (Android uygulaması)",
      wakeInternet: "İnternetten doğrudan (Android uygulaması, modemde yönlendirme gerekir)",
      wakeHelper: "Evde açık olan başka bir DeskLink bilgisayarıyla",
      wakeNoHelper: "Uyandıracak açık bir bilgisayar yok. Bilgisayardaki Uzaktan açma penceresinde seçenekleri görebilirsin.",
      wakeVia: "{name} üzerinden",
      close: "Kapat",
      errors: {
        files_off: "Bilgisayarda dosya erişimi kapalı.",
        not_shared: "Bu klasör paylaşılmıyor.",
        not_found: "Dosya bulunamadı.",
        bad_path: "Bu konuma erişilemez.",
        denied: "Bu klasöre erişim izni yok.",
        too_large: "Dosya çok büyük (en fazla 4 GB).",
        disk_full: "Bilgisayarda yeterli boş yer yok.",
        view_only: "Bilgisayar yalnızca izleme modunda.",
        busy: "Aynı anda en fazla 3 aktarım yapılabilir.",
        io: "Dosya okunamadı ya da yazılamadı.",
        failed: "Bilgisayar bu işlemi yapamadı.",
        unsupported: "Bu bilgisayar bu işlemi desteklemiyor.",
        bad_mac: "Ağ kartı adresi geçersiz.",
        send_failed: "Uyanma sinyali gönderilemedi.",
      },
    },
    en: {
      tabLocal: "Same network",
      tabRemote: "Anywhere",
      myComputers: "My computers",
      noComputers: "No saved computers yet. Turn on Access from anywhere in DeskLink on your computer, then scan the QR code or open the link.",
      addCode: "Connection link or code",
      addCodePlaceholder: "Paste the link here",
      addConnect: "Pair and connect",
      badCode: "This link or code is not valid. Copy the link again from Access from anywhere on your computer.",
      connectBtn: "Connect",
      pairTitle: "Pair with this computer?",
      pairPcId: "Computer id",
      pairRelay: "Server",
      pairCheck: "Is this the same id shown in Access from anywhere in DeskLink on your own computer? If someone else gave you the link, don't pair: what you type and the files you send would go to their computer.",
      pairOtherRelay: "This link uses a server other than DeskLink's own. Don't pair unless you set it up yourself.",
      pairYes: "Pair and connect",
      pairNo: "Cancel",
      wakeBtn: "Wake",
      removeBtn: "Remove",
      removeConfirm: "Remove {name} from this phone?",
      online: "online",
      offlineState: "off",
      remoteHint: "The connection is encrypted end to end. The server in between cannot see the screen, keys or files.",
      insecurePage: "To connect from anywhere, use the app or isaayan.github.io/DeskLink/app.",
      offline: "The computer is not online right now. Is it on, with DeskLink running?",
      badKey: "The connection key did not match. Get a new link from the computer.",
      revoked: "This phone was removed on the computer. Use a new link to pair again.",
      rejected: "The person at the computer did not allow the connection.",
      full: "This computer already has 20 paired phones. Remove one you no longer use on the computer.",
      busy: "Too many attempts. Try again in a minute.",
      failed: "Could not connect. Check your internet and try again.",
      paired: "Paired. This computer is now in your list.",
      files: "Files",
      power: "Power",
      recent: "Recent",
      folders: "Folders",
      search: "Search",
      searchPlaceholder: "Search by file name",
      upload: "Send to computer",
      loading: "Loading…",
      empty: "No files here.",
      noResults: "No results.",
      back: "Back",
      desktop: "Desktop",
      documents: "Documents",
      downloads: "Downloads",
      downloading: "Downloading",
      uploading: "Sending",
      saved: "Saved: {name}",
      savedPc: "Saved on the computer: Downloads\\DeskLink\\{name}",
      cancel: "Cancel",
      bigFile: "This file is {size}. Your phone may run out of memory. Download anyway?",
      offer: "The computer sent a file: {name} ({size})",
      download: "Download",
      lock: "Lock",
      sleep: "Sleep",
      hibernate: "Hibernate",
      restart: "Restart",
      shutdown: "Shut down",
      confirmPower: "\"{action}\" the computer? Unsaved work may be lost.",
      powerDone: "Done: {action}",
      scheduled: "The computer will {action} in {s} seconds. Tap Cancel to stop it.",
      cancelled: "Cancelled.",
      wakeOthers: "Wake another computer",
      wakeOthersHelp: "This computer sends a wake signal to your other computer at the same place.",
      wakeSent: "Wake signal sent. The computer may take a minute to start.",
      wakeNoInfo: "This computer's network card address is not known yet. Connect once while it is on.",
      wakeHow: "To wake a computer that is off:",
      wakeLan: "Directly from the same Wi-Fi (Android app)",
      wakeInternet: "Directly over the internet (Android app, needs router forwarding)",
      wakeHelper: "Through another DeskLink computer that is on at home",
      wakeNoHelper: "No computer that is on can wake it. See the options in Remote power on, on the computer.",
      wakeVia: "via {name}",
      close: "Close",
      errors: {
        files_off: "File access is off on the computer.",
        not_shared: "This folder is not shared.",
        not_found: "File not found.",
        bad_path: "This location cannot be opened.",
        denied: "No permission for this folder.",
        too_large: "The file is too large (4 GB at most).",
        disk_full: "Not enough free space on the computer.",
        view_only: "The computer is in view-only mode.",
        busy: "At most 3 transfers can run at once.",
        io: "The file could not be read or written.",
        failed: "The computer could not do this.",
        unsupported: "This computer does not support this.",
        bad_mac: "The network card address is not valid.",
        send_failed: "The wake signal could not be sent.",
      },
    },
  };
  T.de = {
    ...T.en,
    tabLocal: "Gleiches Netz",
    tabRemote: "Überall",
    myComputers: "Meine Computer",
    connectBtn: "Verbinden",
    wakeBtn: "Aufwecken",
    removeBtn: "Entfernen",
    files: "Dateien",
    power: "Energie",
    recent: "Zuletzt",
    folders: "Ordner",
    search: "Suchen",
    upload: "An Computer senden",
    download: "Herunterladen",
    lock: "Sperren",
    sleep: "Energie sparen",
    hibernate: "Ruhezustand",
    restart: "Neu starten",
    shutdown: "Herunterfahren",
    cancel: "Abbrechen",
    close: "Schließen",
    back: "Zurück",
    desktop: "Desktop",
    documents: "Dokumente",
    downloads: "Downloads",
  };

  const native = (() => {
    try {
      const cap = window.Capacitor;
      if (cap && cap.isNativePlatform && cap.isNativePlatform() && cap.registerPlugin) {
        return cap.registerPlugin("DeskLinkNative");
      }
    } catch {}
    return null;
  })();

  let app = null;
  let meta = {};
  let nextId = 1;
  const downloads = new Map();
  const uploads = new Map();
  let binaryChain = Promise.resolve();
  let listState = { tab: "recent", root: null, path: "" };
  const rootNames = {};

  const $ = (id) => document.getElementById(id);

  function t(key, values) {
    const table = T[app ? app.lang() : "en"] || T.en;
    let text = table[key] !== undefined ? table[key] : T.en[key];
    if (values && typeof text === "string") {
      for (const [name, value] of Object.entries(values)) text = text.replaceAll(`{${name}}`, value);
    }
    return text;
  }

  function errorText(code) {
    const table = (T[app ? app.lang() : "en"] || T.en).errors || T.en.errors;
    return table[code] || T.en.errors[code] || t("failed");
  }

  function formatSize(bytes) {
    const units = ["B", "KB", "MB", "GB"];
    let value = Number(bytes) || 0;
    let unit = 0;
    while (value >= 1024 && unit < units.length - 1) {
      value /= 1024;
      unit += 1;
    }
    return `${value >= 10 || unit === 0 ? Math.round(value) : value.toFixed(1)} ${units[unit]}`;
  }

  function formatDate(seconds) {
    try {
      return new Date(seconds * 1000).toLocaleString(app ? app.lang() : undefined, {
        day: "numeric", month: "short", hour: "2-digit", minute: "2-digit",
      });
    } catch {
      return "";
    }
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
    const use = document.createElementNS("http://www.w3.org/2000/svg", "use");
    use.setAttribute("href", `#icon-${name}`);
    svg.appendChild(use);
    return svg;
  }

  // ----- Small notices -----
  function notice(message, actionText, action, keepMs = 6000) {
    const box = $("dlNotice");
    if (!box) return;
    box.replaceChildren();
    box.appendChild(el("span", "dl-notice-text", message));
    if (actionText && action) {
      const button = el("button", "dl-notice-btn", actionText);
      button.type = "button";
      button.addEventListener("click", () => {
        box.classList.add("hidden");
        action();
      });
      box.appendChild(button);
    }
    const closeBtn = el("button", "dl-notice-close", "×");
    closeBtn.type = "button";
    closeBtn.setAttribute("aria-label", t("close"));
    closeBtn.addEventListener("click", () => box.classList.add("hidden"));
    box.appendChild(closeBtn);
    box.classList.remove("hidden");
    clearTimeout(notice.timer);
    if (keepMs) notice.timer = setTimeout(() => box.classList.add("hidden"), keepMs);
  }

  function send(obj) {
    if (app) app.send(obj);
  }

  // ----- Files -----
  function rootName(root) {
    return ["desktop", "documents", "downloads"].includes(root.id) ? t(root.id) : root.name;
  }

  function openFiles() {
    $("filesModal").classList.remove("hidden");
    showTab(listState.tab);
  }

  function showTab(tab) {
    listState.tab = tab;
    document.querySelectorAll("[data-files-tab]").forEach((button) => {
      button.classList.toggle("active", button.dataset.filesTab === tab);
    });
    $("filesSearchRow").classList.toggle("hidden", tab !== "search");
    $("filesPath").classList.add("hidden");
    if (tab === "recent") {
      setListMessage(t("loading"));
      send({ type: "fs_recent" });
    } else if (tab === "folders") {
      if (listState.root) {
        requestList(listState.root, listState.path);
      } else {
        setListMessage(t("loading"));
        send({ type: "fs_roots" });
      }
    } else {
      setListMessage("");
      $("filesSearchInput").focus();
    }
  }

  function requestList(root, path) {
    listState.root = root;
    listState.path = path;
    setListMessage(t("loading"));
    send({ type: "fs_list", root, path });
  }

  function setListMessage(text) {
    const list = $("filesList");
    list.replaceChildren();
    if (text) list.appendChild(el("p", "files-message", text));
  }

  function fileRow(entry, onOpen, subtitle) {
    const row = el("button", "file-row");
    row.type = "button";
    row.appendChild(icon(entry.dir ? "folder" : "file"));
    const text = el("span", "file-text");
    text.appendChild(el("span", "file-name", entry.name));
    text.appendChild(el("span", "file-sub", subtitle));
    row.appendChild(text);
    if (!entry.dir) row.appendChild(icon("download"));
    row.addEventListener("click", onOpen);
    return row;
  }

  function renderRoots(roots) {
    const list = $("filesList");
    list.replaceChildren();
    $("filesPath").classList.add("hidden");
    if (!roots.length) {
      setListMessage(errorText("files_off"));
      return;
    }
    for (const root of roots) {
      rootNames[root.id] = rootName(root);
      list.appendChild(fileRow({ name: rootName(root), dir: true }, () => requestList(root.id, ""), ""));
    }
  }

  function renderListing(listing) {
    if (listState.tab !== "folders") return;
    const list = $("filesList");
    list.replaceChildren();
    const pathBar = $("filesPath");
    pathBar.classList.remove("hidden");
    $("filesPathText").textContent = listing.path ? listing.path.split("/").pop() : rootNames[listing.root] || "";
    $("filesBackBtn").onclick = () => {
      if (!listing.path) {
        listState.root = null;
        listState.path = "";
        send({ type: "fs_roots" });
        setListMessage(t("loading"));
      } else {
        requestList(listing.root, listing.path.split("/").slice(0, -1).join("/"));
      }
    };
    if (!listing.entries.length) {
      setListMessage(t("empty"));
      return;
    }
    for (const entry of listing.entries) {
      const path = listing.path ? `${listing.path}/${entry.name}` : entry.name;
      const sub = entry.dir ? formatDate(entry.mtime) : `${formatSize(entry.size)} · ${formatDate(entry.mtime)}`;
      list.appendChild(fileRow(entry, () => {
        if (entry.dir) requestList(listing.root, path);
        else startDownload(listing.root, path, entry.name, entry.size);
      }, sub));
    }
  }

  function renderFound(entries, emptyText) {
    const list = $("filesList");
    list.replaceChildren();
    if (!entries.length) {
      setListMessage(emptyText);
      return;
    }
    for (const entry of entries) {
      const folder = entry.folder ? ` · ${entry.folder}` : "";
      const sub = `${formatSize(entry.size)} · ${formatDate(entry.mtime)}${folder}`;
      list.appendChild(fileRow(entry, () => startDownload(entry.root, entry.path, entry.name, entry.size), sub));
    }
  }

  function startDownload(root, path, name, size) {
    if (!native && size > 1024 * 1024 * 1024 && !confirm(t("bigFile", { size: formatSize(size) }))) return;
    const id = nextId++;
    downloads.set(id, { id, name, size, received: 0, parts: [], saveId: null, pending: Promise.resolve() });
    renderTransfers();
    send({ type: "fs_get", id, root, path });
  }

  // Stop a download and throw away what the phone saved of it so far.
  function dropDownload(id) {
    const item = downloads.get(id);
    downloads.delete(id);
    if (item && native) {
      item.pending = item.pending
        .then(() => item.saveId && native.saveAbort({ id: item.saveId }))
        .catch(() => {});
    }
  }

  function cancelDownload(id) {
    send({ type: "fs_cancel", id });
    dropDownload(id);
    renderTransfers();
  }

  function base64(bytes) {
    let binary = "";
    for (let i = 0; i < bytes.length; i += 0x8000) {
      binary += String.fromCharCode.apply(null, bytes.subarray(i, i + 0x8000));
    }
    return btoa(binary);
  }

  async function onDownloadChunk(id, bytes) {
    const item = downloads.get(id);
    if (!item) return;
    item.received += bytes.length;
    if (native) {
      // Stream straight into the phone's Downloads folder.
      item.pending = item.pending.then(async () => {
        if (!item.saveId) item.saveId = (await native.saveStart({ name: item.name, size: item.size })).id;
        await native.saveChunk({ id: item.saveId, data: base64(bytes) });
      });
    } else {
      item.parts.push(bytes);
    }
    renderTransfers();
  }

  async function finishDownload(id) {
    const item = downloads.get(id);
    if (!item) return;
    downloads.delete(id);
    renderTransfers();
    try {
      if (native) {
        await item.pending;
        if (!item.saveId) item.saveId = (await native.saveStart({ name: item.name, size: item.size })).id;
        await native.saveEnd({ id: item.saveId });
      } else {
        const url = URL.createObjectURL(new Blob(item.parts));
        const link = document.createElement("a");
        link.href = url;
        link.download = item.name;
        document.body.appendChild(link);
        link.click();
        link.remove();
        setTimeout(() => URL.revokeObjectURL(url), 60000);
      }
      notice(t("saved", { name: item.name }));
    } catch {
      notice(errorText("io"));
    }
  }

  async function sendFiles(fileList) {
    for (const file of fileList) {
      const id = nextId++;
      uploads.set(id, { id, name: file.name, size: file.size, sent: 0, file, cancelled: false });
      renderTransfers();
      send({ type: "fs_put", id, name: file.name, size: file.size });
    }
  }

  async function pumpUpload(id) {
    const item = uploads.get(id);
    if (!item) return;
    const chunk = 60 * 1024;
    const header = new Uint8Array(8);
    header.set([0x44, 0x4c, 0x55, 0x31]); // "DLU1"
    new DataView(header.buffer).setUint32(4, id);
    let offset = 0;
    while (offset < item.size) {
      if (item.cancelled || !uploads.has(id)) return;
      while (app.bufferedAmount() > 4 * 1024 * 1024) {
        await new Promise((resolve) => setTimeout(resolve, 30));
        if (!app.isOpen()) return;
      }
      const piece = new Uint8Array(await item.file.slice(offset, offset + chunk).arrayBuffer());
      const packet = new Uint8Array(8 + piece.length);
      packet.set(header);
      packet.set(piece, 8);
      app.sendBinary(packet);
      offset += piece.length;
      item.sent = offset;
      renderTransfers();
    }
    send({ type: "fs_put_end", id });
  }

  function cancelUpload(id) {
    const item = uploads.get(id);
    if (item) item.cancelled = true;
    uploads.delete(id);
    send({ type: "fs_put_cancel", id });
    renderTransfers();
  }

  function renderTransfers() {
    const box = $("filesTransfers");
    if (!box) return;
    box.replaceChildren();
    const items = [
      ...[...downloads.values()].map((d) => ({ ...d, done: d.received, label: t("downloading"), cancel: () => cancelDownload(d.id) })),
      ...[...uploads.values()].map((u) => ({ ...u, done: u.sent, label: t("uploading"), cancel: () => cancelUpload(u.id) })),
    ];
    box.classList.toggle("hidden", !items.length);
    for (const item of items) {
      const row = el("div", "transfer-row");
      const top = el("div", "transfer-top");
      top.appendChild(el("span", "transfer-name", `${item.label}: ${item.name}`));
      const cancel = el("button", "transfer-cancel", t("cancel"));
      cancel.type = "button";
      cancel.addEventListener("click", item.cancel);
      top.appendChild(cancel);
      row.appendChild(top);
      const bar = el("div", "transfer-bar");
      const fill = el("span");
      fill.style.width = `${item.size ? Math.min(100, (item.done / item.size) * 100) : 100}%`;
      bar.appendChild(fill);
      row.appendChild(bar);
      box.appendChild(row);
    }
  }

  // ----- Power -----
  function openPower() {
    $("powerModal").classList.remove("hidden");
    renderWakeList();
  }

  function powerAction(action) {
    if (["restart", "shutdown", "sleep", "hibernate"].includes(action)) {
      if (!confirm(t("confirmPower", { action: t(action) }))) return;
    }
    send({ type: "power", action });
  }

  function renderWakeList() {
    const box = $("wakeList");
    box.replaceChildren();
    const others = DeskLinkRemote.loadComputers().filter(
      (pc) => pc.pc_id !== meta.pc_id && pc.wake && pc.wake.mac,
    );
    $("wakeSection").classList.toggle("hidden", !others.length);
    for (const pc of others) {
      const button = el("button", "seg-btn", `${t("wakeBtn")}: ${pc.name || pc.pc_id}`);
      button.type = "button";
      button.addEventListener("click", () => send({ type: "wake", mac: pc.wake.mac, broadcast: pc.wake.broadcast }));
      box.appendChild(button);
    }
  }

  // ----- Saved computers on the connect screen -----
  function renderComputers() {
    const list = $("computerList");
    if (!list) return;
    list.replaceChildren();
    const computers = DeskLinkRemote.loadComputers();
    if (!computers.length) {
      list.appendChild(el("p", "files-message", t("noComputers")));
      return;
    }
    for (const pc of computers) {
      const card = el("div", "computer-card");
      const text = el("div", "computer-text");
      text.appendChild(el("strong", "", pc.name || pc.pc_id));
      text.appendChild(el("span", "", pc.pc_id.replace(/(\d{3})(?=\d)/g, "$1 ")));
      card.appendChild(text);
      const actions = el("div", "computer-actions");
      const connect = el("button", "btn-primary small-btn", t("connectBtn"));
      connect.type = "button";
      connect.addEventListener("click", () => app.connectRemote(pc));
      actions.appendChild(connect);
      if (pc.wake && pc.wake.mac) {
        const wake = el("button", "seg-btn", t("wakeBtn"));
        wake.type = "button";
        wake.addEventListener("click", () => wakeComputer(pc));
        actions.appendChild(wake);
      }
      const remove = el("button", "seg-btn", t("removeBtn"));
      remove.type = "button";
      remove.addEventListener("click", () => {
        if (confirm(t("removeConfirm", { name: pc.name || pc.pc_id }))) {
          DeskLinkRemote.removeComputer(pc.pc_id);
          renderComputers();
        }
      });
      actions.appendChild(remove);
      card.appendChild(actions);
      list.appendChild(card);
    }
  }

  const IPV4 = /^(25[0-5]|2[0-4]\d|1?\d?\d)(\.(25[0-5]|2[0-4]\d|1?\d?\d)){3}$/;
  const ipv4 = (value) => (typeof value === "string" && IPV4.test(value) ? value : "");

  async function wakeComputer(pc) {
    const tried = [];
    if (native) {
      // Same network: broadcast. Away: the home address, if the router forwards it.
      try {
        await native.wake({ mac: pc.wake.mac, host: ipv4(pc.wake.broadcast) || "255.255.255.255" });
        tried.push("lan");
        if (ipv4(pc.public_ip)) {
          await native.wake({ mac: pc.wake.mac, host: pc.public_ip });
          tried.push("internet");
        }
      } catch {}
    }
    const helpers = DeskLinkRemote.loadComputers().filter((other) => other.pc_id !== pc.pc_id && other.device);
    if (tried.length) {
      notice(t("wakeSent"));
    } else if (!helpers.length) {
      notice(t("wakeNoHelper"), null, null, 10000);
      return;
    }
    if (helpers.length) {
      // Ask a computer that is on to send the signal; the first that answers does it.
      for (const helper of helpers) {
        if (await wakeThrough(helper, pc)) {
          notice(t("wakeSent"));
          return;
        }
      }
      if (!tried.length) notice(t("wakeNoHelper"), null, null, 10000);
    }
  }

  function rememberComputer(msg) {
    if (!msg.pc_id || !DeskLinkRemote.loadComputers().some((pc) => pc.pc_id === msg.pc_id)) return;
    const changes = { name: msg.hostname || undefined };
    if (msg.wake && msg.wake.mac) changes.wake = { mac: String(msg.wake.mac).slice(0, 20), broadcast: ipv4(msg.wake.broadcast) };
    if (ipv4(msg.public_ip)) changes.public_ip = msg.public_ip;
    DeskLinkRemote.updateComputer(msg.pc_id, changes);
  }

  // Connect briefly to a computer that is on and ask it to wake another one.
  function wakeThrough(helper, target) {
    return new Promise((resolve) => {
      let done = false;
      const socket = new DeskLinkRemote.RemoteSocket(helper);
      const finish = (ok) => {
        if (done) return;
        done = true;
        clearTimeout(timer);
        socket.onclose = null;
        socket.close();
        resolve(ok);
      };
      const timer = setTimeout(() => finish(false), 40000);
      socket.onopen = () => socket.send(JSON.stringify({
        type: "wake", mac: target.wake.mac, broadcast: target.wake.broadcast,
      }));
      socket.onmessage = (event) => {
        if (typeof event.data !== "string") return;
        try {
          const msg = JSON.parse(event.data);
          if (msg.type === "wake_sent") finish(true);
          if (msg.type === "fs_error" || msg.type === "power_error") finish(false);
        } catch {}
      };
      socket.onclose = () => finish(false);
    });
  }

  function setTab(tab) {
    document.querySelectorAll("[data-connect-tab]").forEach((button) => {
      const active = button.dataset.connectTab === tab;
      button.classList.toggle("active", active);
      button.setAttribute("aria-selected", String(active));
    });
    $("localPanel").classList.toggle("hidden", tab !== "local");
    $("remotePanel").classList.toggle("hidden", tab !== "remote");
    try {
      localStorage.setItem("desklink_connect_tab", tab);
    } catch {}
    if (tab === "remote") renderComputers();
  }

  // ----- Messages from the computer -----
  function onMessage(msg) {
    switch (msg.type) {
      case "meta":
        if (Array.isArray(msg.features)) {
          meta = msg;
          const hasFiles = msg.features.includes("files");
          $("filesBtn").classList.toggle("hidden", !hasFiles);
          $("powerBtn").classList.toggle("hidden", !msg.features.includes("power"));
          rememberComputer(msg);
        }
        return true;
      case "fs_roots":
        if (listState.tab === "folders") renderRoots(msg.roots || []);
        return true;
      case "fs_list":
        renderListing(msg);
        return true;
      case "fs_recent":
        if (listState.tab === "recent") renderFound(msg.entries || [], t("empty"));
        return true;
      case "fs_search":
        if (listState.tab === "search") renderFound(msg.entries || [], t("noResults"));
        return true;
      case "fs_file": {
        const item = downloads.get(msg.id);
        if (item) item.size = msg.size;
        renderTransfers();
        return true;
      }
      case "fs_done":
        binaryChain = binaryChain.then(() => finishDownload(msg.id));
        return true;
      case "fs_put_ready":
        pumpUpload(msg.id);
        return true;
      case "fs_saved": {
        uploads.delete(msg.id);
        renderTransfers();
        notice(t("savedPc", { name: msg.name }));
        return true;
      }
      case "fs_offer": {
        const file = msg.file || {};
        notice(t("offer", { name: file.name, size: formatSize(file.size) }), t("download"),
          () => startDownload("outbox", file.token, file.name, file.size), 0);
        return true;
      }
      case "fs_error": {
        if (msg.id) {
          dropDownload(msg.id);
          uploads.delete(msg.id);
          renderTransfers();
        }
        if (["fs_list", "fs_recent", "fs_search", "fs_roots"].includes(msg.op) && !$("filesModal").classList.contains("hidden")) {
          setListMessage(errorText(msg.code));
        } else {
          notice(errorText(msg.code));
        }
        return true;
      }
      case "power_done":
        if (msg.delay) {
          notice(t("scheduled", { s: msg.delay, action: t(msg.action).toLowerCase() }), t("cancel"),
            () => send({ type: "power", action: "cancel" }), msg.delay * 1000);
        } else {
          notice(msg.action === "cancel" ? t("cancelled") : t("powerDone", { action: t(msg.action) }));
        }
        $("powerModal").classList.add("hidden");
        return true;
      case "power_error":
        notice(errorText(msg.code));
        return true;
      case "wake_sent":
        notice(t("wakeSent"));
        return true;
      default:
        return false;
    }
  }

  // File data arrives as binary messages tagged "DLF1"; screen frames are JPEGs.
  function onBinary(blob, showFrame) {
    if (!downloads.size || blob.size < 8) {
      showFrame(blob);
      return;
    }
    binaryChain = binaryChain.then(async () => {
      const head = new Uint8Array(await blob.slice(0, 8).arrayBuffer());
      if (head[0] === 0x44 && head[1] === 0x4c && head[2] === 0x46 && head[3] === 0x31) {
        const id = new DataView(head.buffer).getUint32(4);
        await onDownloadChunk(id, new Uint8Array(await blob.slice(8).arrayBuffer()));
      } else {
        showFrame(blob);
      }
    });
  }

  function onDisconnected() {
    for (const id of [...downloads.keys()]) dropDownload(id);
    uploads.clear();
    renderTransfers();
    $("filesModal").classList.add("hidden");
    $("powerModal").classList.add("hidden");
    renderComputers();
  }

  function applyLanguage() {
    document.querySelectorAll("[data-f]").forEach((node) => {
      node.textContent = t(node.dataset.f);
    });
    document.querySelectorAll("[data-f-placeholder]").forEach((node) => {
      node.placeholder = t(node.dataset.fPlaceholder);
    });
    renderComputers();
  }

  function bind() {
    document.querySelectorAll("[data-connect-tab]").forEach((button) => {
      button.addEventListener("click", () => setTab(button.dataset.connectTab));
    });
    $("addCodeBtn").addEventListener("click", () => {
      const parsed = DeskLinkRemote.parseCode($("codeInput").value);
      if (!parsed) {
        app.showError(t("badCode"));
        return;
      }
      $("codeInput").value = "";
      startPairing(parsed);
    });
    $("pairNoBtn").addEventListener("click", closePairing);
    $("pairYesBtn").addEventListener("click", () => {
      const target = pendingPairing;
      closePairing();
      if (target) app.connectRemote(target);
    });
    $("pairModal").addEventListener("click", (e) => {
      if (e.target === $("pairModal")) closePairing();
    });
    document.addEventListener("keydown", (e) => {
      if (e.key === "Escape" && pendingPairing) closePairing();
    });
    $("filesBtn").addEventListener("click", openFiles);
    $("powerBtn").addEventListener("click", openPower);
    for (const id of ["filesModal", "powerModal"]) {
      const modal = $(id);
      modal.addEventListener("click", (e) => {
        if (e.target === modal) modal.classList.add("hidden");
      });
    }
    $("closeFilesModal").addEventListener("click", () => $("filesModal").classList.add("hidden"));
    $("closePowerModal").addEventListener("click", () => $("powerModal").classList.add("hidden"));
    document.querySelectorAll("[data-files-tab]").forEach((button) => {
      button.addEventListener("click", () => showTab(button.dataset.filesTab));
    });
    const search = () => {
      const query = $("filesSearchInput").value.trim();
      if (!query) return;
      setListMessage(t("loading"));
      send({ type: "fs_search", query });
    };
    $("filesSearchBtn").addEventListener("click", search);
    $("filesSearchInput").addEventListener("keydown", (e) => {
      if (e.key === "Enter") search();
    });
    $("filesUploadBtn").addEventListener("click", () => $("filesUploadInput").click());
    $("filesUploadInput").addEventListener("change", (e) => {
      sendFiles([...e.target.files]);
      e.target.value = "";
    });
    document.querySelectorAll("[data-power]").forEach((button) => {
      button.addEventListener("click", () => powerAction(button.dataset.power));
    });
    let tab = "local";
    try {
      tab = localStorage.getItem("desklink_connect_tab") || tab;
    } catch {}
    if (app.isHostedApp() || DeskLinkRemote.parseCode(location.hash)) tab = "remote";
    setTab(tab);
  }

  // ----- Pairing confirmation -----
  // A link can come from anyone. Before pairing with a computer this phone does not
  // know yet, show which computer and server it leads to and let the user decide.
  let pendingPairing = null;

  function knownComputer(target) {
    return DeskLinkRemote.loadComputers().find((pc) => pc.pc_id === target.pc_id && pc.device);
  }

  function startPairing(target) {
    const known = knownComputer(target);
    if (known) {
      app.connectRemote({ ...known, relay: target.relay });
      return;
    }
    pendingPairing = target;
    $("pairPcIdValue").textContent = target.pc_id.replace(/(\d{3})(?=\d)/g, "$1 ");
    let host = target.relay;
    try {
      host = new URL(target.relay).host;
    } catch {}
    $("pairRelayValue").textContent = host;
    const ownRelay = target.relay === DeskLinkRemote.DEFAULT_RELAY;
    $("pairOtherRelay").classList.toggle("hidden", ownRelay);
    $("pairModal").classList.remove("hidden");
    $("pairYesBtn").focus();
  }

  function closePairing() {
    pendingPairing = null;
    $("pairModal").classList.add("hidden");
  }

  function init(api) {
    if (app) return;
    app = api;
    bind();
    applyLanguage();
  }

  window.DeskLinkFeatures = {
    init, onMessage, onBinary, onDisconnected, applyLanguage, notice, t, setTab, startPairing,
  };
  if (window.DeskLinkApp) init(window.DeskLinkApp);
})();
