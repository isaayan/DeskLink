// DeskLink phone features: files, power, saved computers and waking.
// app.js exposes window.DeskLinkApp; this file plugs into it.
(() => {
  const T = window.DeskLinkFeatureText || { en: { errors: {} } };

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
  // What the computer lets this phone do with files (sent with the folder list).
  let filePerms = { browse: true, upload: true, max_bytes: 4 * 1024 ** 3 };
  const rootWrite = {};
  let uploadTarget = null; // { root, path } when sending into the open folder
  let filesOnly = false;
  const downloads = new Map();
  const uploads = new Map();
  let binaryChain = Promise.resolve();
  let listState = { tab: "recent", root: null, path: "" };
  const rootNames = {};
  // One "batch" is everything sent since the last time nothing was being sent.
  let batch = { total: 0, done: 0, failed: 0, bytes: 0, bytesDone: 0, folder: "" };
  const progressListeners = [];
  const messageListeners = [];

  function batchSummary() {
    let sent = batch.bytesDone;
    for (const item of uploads.values()) sent += item.sent || 0;
    return { ...batch, sent: Math.min(sent, batch.bytes), active: uploads.size };
  }

  function emitProgress(finished) {
    const summary = batchSummary();
    for (const listener of progressListeners) {
      try { listener(summary, Boolean(finished)); } catch {}
    }
    if (finished) batch = { total: 0, done: 0, failed: 0, bytes: 0, bytesDone: 0, folder: "" };
  }

  function uploadSettled(item, ok, folder) {
    if (!item) return;
    if (item.onDone) {
      try { item.onDone(ok); } catch {}
    }
    if (ok) {
      batch.done += 1;
      batch.folder = folder || batch.folder;
    } else {
      batch.failed += 1;
    }
    batch.bytesDone += item.size || 0;
  }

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
    send({ type: "fs_roots" }); // Also tells us what we may do.
    updateUploadUi();
    showTab(listState.tab);
  }

  // A files-only connection: the file browser is the whole page.
  function openFilesOnly() {
    filesOnly = true;
    document.body.classList.add("files-only-mode");
    updateFilesOnlyLabel();
    openFiles();
  }

  function closeFilesOnly() {
    if (!filesOnly) return;
    filesOnly = false;
    document.body.classList.remove("files-only-mode");
    $("filesOnlyLabel").classList.add("hidden");
    $("filesModal").classList.add("hidden");
  }

  function updateFilesOnlyLabel() {
    const label = $("filesOnlyLabel");
    label.textContent = t("filesOnlyTitle", { name: meta.hostname || "" });
    label.classList.toggle("hidden", !filesOnly);
  }

  function closeFilesSheet() {
    if (filesOnly) app.disconnect();
    else $("filesModal").classList.add("hidden");
  }

  function updateUploadUi() {
    const canSend = filePerms.upload !== false;
    $("filesUploadBtn").classList.toggle("hidden", !canSend);
    const folderBtn = $("filesFolderBtn");
    if (folderBtn) folderBtn.classList.toggle("hidden", !canSend);
    const limit = $("filesLimit");
    limit.textContent = canSend ? t("limitText", { size: formatSize(filePerms.max_bytes) }) : "";
    limit.classList.toggle("hidden", !canSend);
    $("filesUploadLabel").dataset.here = uploadTarget ? "1" : "0";
    $("filesUploadLabel").textContent = uploadTarget ? t("uploadHere") : t("upload");
  }

  function showTab(tab) {
    listState.tab = tab;
    uploadTarget = null;
    updateUploadUi();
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
    uploadTarget = null;
    updateUploadUi();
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
    // A folder the computer lets phones write to: uploads go here instead of the inbox.
    uploadTarget = rootWrite[listing.root] ? { root: listing.root, path: listing.path || "" } : null;
    updateUploadUi();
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

  async function startDownload(root, path, name, size) {
    let writer = null;
    if (!native && window.showSaveFilePicker) {
      // Computer browsers: write straight to a file, so size is not limited by memory.
      try {
        const handle = await window.showSaveFilePicker({ suggestedName: name });
        writer = await handle.createWritable();
      } catch (error) {
        if (error && error.name === "AbortError") return; // The user closed the dialog.
        writer = null;
      }
    }
    if (!native && !writer && size > 1024 * 1024 * 1024 && !confirm(t("bigFile", { size: formatSize(size) }))) return;
    const id = nextId++;
    downloads.set(id, { id, name, size, received: 0, parts: [], saveId: null, writer, pending: Promise.resolve() });
    renderTransfers();
    send({ type: "fs_get", id, root, path });
  }

  // Stop a download and throw away what the phone saved of it so far.
  function dropDownload(id) {
    const item = downloads.get(id);
    downloads.delete(id);
    if (item && item.writer) {
      item.pending = item.pending.then(() => item.writer.abort()).catch(() => {});
    } else if (item && native) {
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
    if (item.writer) {
      item.pending = item.pending.then(() => item.writer.write(bytes));
    } else if (native) {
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
      if (item.writer) {
        await item.pending;
        await item.writer.close();
      } else if (native) {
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

  // items: File objects, or { file, dir } where dir is the folder inside a sent folder.
  // target: where on the computer; left out, the open folder or the chosen destination.
  async function sendFiles(items, explicitTarget) {
    let target = explicitTarget;
    if (target === undefined) {
      const chosen = window.DeskLinkSendTo && window.DeskLinkSendTo.destination();
      target = uploadTarget || chosen || null;
    }
    for (const item of items) {
      const file = item instanceof File ? item : item.file;
      const dir = item instanceof File ? "" : item.dir || "";
      const backup = item instanceof File ? null : item.backup || null;
      const onDone = item instanceof File ? null : item.onDone || null;
      if (file.size > filePerms.max_bytes) {
        notice(t("tooBig", { name: file.name, size: formatSize(filePerms.max_bytes) }), null, null, 8000);
        if (onDone) onDone(false);
        continue;
      }
      const id = nextId++;
      uploads.set(id, {
        id, name: file.name, size: file.size, sent: 0, file, dir, target: backup ? null : target, backup, onDone,
        started: false, cancelled: false,
      });
      batch.total += 1;
      batch.bytes += file.size;
    }
    startQueuedUploads();
    emitProgress(false);
  }

  // The computer takes three uploads at a time; the rest wait here.
  const UPLOADS_AT_ONCE = 3;
  function startQueuedUploads() {
    let running = [...uploads.values()].filter((u) => u.started).length;
    for (const item of uploads.values()) {
      if (running >= UPLOADS_AT_ONCE) break;
      if (item.started) continue;
      item.started = true;
      running += 1;
      const put = { type: "fs_put", id: item.id, name: item.name, size: item.size };
      // A backup goes to the computer's backup folder, sorted by phone and month.
      if (item.backup) Object.assign(put, { backup: true, key: item.backup.key, taken: item.backup.taken });
      else if (item.target) Object.assign(put, item.target);
      if (item.dir) put.dir = item.dir;
      send(put);
    }
    renderTransfers();
  }

  // Dropped folders keep their inner folders on the computer.
  async function droppedItems(dataTransfer) {
    const entries = [...(dataTransfer.items || [])]
      .map((item) => (item.webkitGetAsEntry ? item.webkitGetAsEntry() : null))
      .filter(Boolean);
    if (!entries.some((entry) => entry.isDirectory)) return [...dataTransfer.files];
    const found = [];
    const readAll = (reader) => new Promise((resolve) => {
      const all = [];
      const next = () => reader.readEntries((batch) => {
        if (!batch.length) resolve(all);
        else { all.push(...batch); next(); }
      }, () => resolve(all));
      next();
    });
    async function walk(entry, dir) {
      if (found.length >= 5000) return;
      if (entry.isFile) {
        const file = await new Promise((resolve) => entry.file(resolve, () => resolve(null)));
        if (file) found.push({ file, dir });
      } else if (entry.isDirectory) {
        const inner = dir ? `${dir}/${entry.name}` : entry.name;
        for (const child of await readAll(entry.createReader())) await walk(child, inner);
      }
    }
    for (const entry of entries) await walk(entry, "");
    return found;
  }

  function folderPicked(fileList) {
    return [...fileList].map((file) => {
      const path = (file.webkitRelativePath || "").split("/");
      return { file, dir: path.slice(0, -1).join("/") };
    });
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
    if (item) uploadSettled(item, false);
    uploads.delete(id);
    if (item && item.started) send({ type: "fs_put_cancel", id });
    startQueuedUploads();
  }

  function renderTransfers() {
    if (uploads.size) emitProgress(false);
    else if (batch.total) emitProgress(true);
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
      const filesOnlyBtn = el("button", "seg-btn", t("filesBtn"));
      filesOnlyBtn.type = "button";
      filesOnlyBtn.addEventListener("click", () => app.connectRemote(pc, "files"));
      actions.appendChild(filesOnlyBtn);
      const panelOnlyBtn = el("button", "seg-btn", t("panelOnlyBtn"));
      panelOnlyBtn.type = "button";
      panelOnlyBtn.addEventListener("click", () => app.connectRemote(pc, "panel"));
      actions.appendChild(panelOnlyBtn);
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
      // Files-only is enough to send a wake signal, and a helper can trust that without the screen.
      const socket = new DeskLinkRemote.RemoteSocket(helper, { mode: "files" });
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
          updateFilesOnlyLabel();
        }
        return true;
      case "fs_made":
      case "fs_backup_missing":
        messageListeners.some((listener) => listener(msg));
        return true;
      case "fs_roots":
        filePerms = {
          browse: msg.browse !== false,
          upload: msg.upload !== false,
          max_bytes: Number(msg.max_bytes) > 0 ? Number(msg.max_bytes) : 4 * 1024 ** 3,
        };
        for (const root of msg.roots || []) {
          rootWrite[root.id] = Boolean(root.write);
          rootNames[root.id] = rootName(root);
        }
        updateUploadUi();
        if (messageListeners.some((listener) => listener(msg))) return true;
        if (listState.tab === "folders" && !listState.root) renderRoots(msg.roots || []);
        return true;
      case "fs_list":
        if (messageListeners.some((listener) => listener(msg))) return true;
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
        uploadSettled(uploads.get(msg.id), true, msg.folder || "DeskLink");
        uploads.delete(msg.id);
        startQueuedUploads();
        // With the progress bar on screen, one message at the end says it all.
        if (!progressListeners.length) notice(t("savedPc", { name: msg.name, folder: msg.folder || "DeskLink" }));
        // Show the new files once all of them are in the folder that is open.
        if (!uploads.size && listState.tab === "folders" && listState.root && uploadTarget) {
          requestList(listState.root, listState.path);
        }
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
          if (uploads.has(msg.id)) uploadSettled(uploads.get(msg.id), false);
          uploads.delete(msg.id);
          startQueuedUploads();
        }
        if (messageListeners.some((listener) => listener(msg))) return true;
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
    for (const item of uploads.values()) uploadSettled(item, false);
    uploads.clear();
    renderTransfers();
    $("filesModal").classList.add("hidden");
    $("powerModal").classList.add("hidden");
    renderComputers();
  }

  // Computers: drag files onto the file browser to send them.
  function bindDrop() {
    const card = $("filesModal").querySelector(".files-sheet");
    const hint = $("filesDropHint");
    let depth = 0;
    const canDrop = (e) => filePerms.upload !== false && app.isOpen()
      && e.dataTransfer && [...e.dataTransfer.types].includes("Files");
    card.addEventListener("dragenter", (e) => {
      if (!canDrop(e)) return;
      e.preventDefault();
      depth += 1;
      hint.classList.remove("hidden");
    });
    card.addEventListener("dragover", (e) => {
      if (canDrop(e)) e.preventDefault();
    });
    card.addEventListener("dragleave", () => {
      depth = Math.max(0, depth - 1);
      if (!depth) hint.classList.add("hidden");
    });
    card.addEventListener("drop", (e) => {
      depth = 0;
      hint.classList.add("hidden");
      if (!canDrop(e)) return;
      e.preventDefault();
      droppedItems(e.dataTransfer).then(sendFiles);
    });
  }

  function applyLanguage() {
    document.querySelectorAll("[data-f]").forEach((node) => {
      node.textContent = t(node.dataset.f);
    });
    document.querySelectorAll("[data-f-placeholder]").forEach((node) => {
      node.placeholder = t(node.dataset.fPlaceholder);
    });
    renderComputers();
    updateUploadUi();
    updateFilesOnlyLabel();
    renderTransfers();
    renderWakeList();
    // Ask again for what is open, so its folder names and dates follow the language too.
    if (!$("filesModal").classList.contains("hidden") && listState.tab !== "search") showTab(listState.tab);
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
        // The files-only page has nothing behind it, so a tap outside does not close it.
        if (e.target === modal && !(id === "filesModal" && filesOnly)) modal.classList.add("hidden");
      });
    }
    $("closeFilesModal").addEventListener("click", closeFilesSheet);
    $("connectFilesBtn").addEventListener("click", () => app.connectLocal("files"));
    $("connectPanelBtn").addEventListener("click", () => app.connectLocal("panel"));
    $("pairPanelBtn").addEventListener("click", () => {
      const target = pendingPairing;
      closePairing();
      if (target) app.connectRemote(target, "panel");
    });
    $("pairFilesBtn").addEventListener("click", () => {
      const target = pendingPairing;
      closePairing();
      if (target) app.connectRemote(target, "files");
    });
    bindDrop();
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
    // Already in the app: no need to point at the download page.
    if (native && $("getAppLink")) $("getAppLink").remove();
    $("filesUploadBtn").addEventListener("click", () => $("filesUploadInput").click());
    $("filesUploadInput").addEventListener("change", (e) => {
      sendFiles([...e.target.files]);
      e.target.value = "";
    });
    const folderInput = $("filesFolderInput");
    if ("webkitdirectory" in folderInput) {
      $("filesFolderBtn").addEventListener("click", () => folderInput.click());
      folderInput.addEventListener("change", (e) => {
        sendFiles(folderPicked(e.target.files));
        e.target.value = "";
      });
    } else {
      $("filesFolderBtn").remove();
    }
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
    openFilesOnly, closeFilesOnly,
  };
  // For sendto.js and backup.js: send files somewhere, follow progress, read file messages.
  window.DeskLinkFiles = {
    send: (items, target) => sendFiles(items, target),
    request: (msg) => send(msg),
    onProgress: (listener) => progressListeners.push(listener),
    onMessage: (listener) => messageListeners.push(listener),
    rootName: (id) => rootNames[id] || id,
    writableRoots: () => Object.keys(rootWrite).filter((id) => rootWrite[id]),
    canUpload: () => filePerms.upload !== false,
    openFiles: () => openFiles(),
    hostname: () => meta.hostname || "",
    connected: () => Boolean(app && app.isOpen()),
    formatSize,
    notice,
  };
  if (window.DeskLinkApp) init(window.DeskLinkApp);
})();
