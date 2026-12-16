// DeskLink: the phone-to-phone sheet. The connection itself is in phonelink.js.
(() => {
  const link = window.DeskLinkPhoneLink;
  const remote = window.DeskLinkRemote;
  if (!link || !remote) return;

  let app = null;
  let modal = null;
  let body = null;
  let view = "home"; // home, show, ask, join, joining, linked, ended
  let socket = null;
  let exchange = null;
  let target = null; // The code being shown or joined.
  let status = "preparing";
  let peerName = "";
  let ending = "ended";
  let answer = null; // Resolves the question "may this phone connect?"
  let wakeLock = null;
  let drawn = false;

  function t(key, values) {
    const lang = app && app.lang ? app.lang() : "en";
    let text = (link.TEXT[lang] || link.TEXT.en)[key] || link.TEXT.en[key] || key;
    for (const [name, value] of Object.entries(values || {})) text = text.replaceAll(`{${name}}`, value);
    return text;
  }

  function el(tag, className, text) {
    const node = document.createElement(tag);
    if (className) node.className = className;
    if (text !== undefined) node.textContent = text;
    return node;
  }

  function button(className, label, action) {
    const node = el("button", className, label);
    node.type = "button";
    node.addEventListener("click", action);
    return node;
  }

  function saver() {
    const cap = window.Capacitor;
    if (cap && cap.isNativePlatform && cap.isNativePlatform() && cap.registerPlugin) {
      return link.nativeSaver(cap.registerPlugin("DeskLinkNative"), cap.getPlatform());
    }
    return link.memorySaver();
  }

  // ----- The screen stays on while two phones are linked -----
  async function keepAwake(on) {
    try {
      if (on && !wakeLock && navigator.wakeLock) wakeLock = await navigator.wakeLock.request("screen");
      if (!on && wakeLock) {
        await wakeLock.release();
        wakeLock = null;
      }
    } catch {
      wakeLock = null;
    }
  }

  // ----- Connecting -----
  function drop() {
    const old = socket;
    socket = null;
    if (answer) answer(false);
    answer = null;
    if (old) {
      old.onclose = null;
      old.close();
    }
    if (exchange) exchange.stop();
    keepAwake(false);
  }

  function use(next) {
    socket = next;
    next.onopen = () => {
      if (socket !== next) return;
      exchange = new link.Exchange(next, saver(), changed);
      exchange.onName = (name) => {
        if (!peerName) peerName = name;
        render();
      };
      exchange.tell({ type: "p_hello", name: remote.phoneName() });
      show("linked");
    };
    next.onclose = (event) => {
      if (socket !== next) return;
      const wasLinked = Boolean(exchange) && view === "linked";
      ending = wasLinked ? "ended" : {
        [remote.CODES.offline]: "end_offline",
        [remote.CODES.badKey]: "end_key",
        [remote.CODES.rejected]: "end_rejected",
        [remote.CODES.busy]: "end_busy",
        [remote.CODES.insecure]: "end_insecure",
      }[event.code] || "end_failed";
      drop();
      show("ended");
    };
  }

  function host(renew) {
    drop();
    exchange = null;
    const own = link.identity(renew);
    target = { pc_id: own.id, claim: own.claim, key: link.randomKey(), relay: remote.DEFAULT_RELAY };
    status = "preparing";
    const next = new link.HostSocket(target, {
      onOnline: () => setStatus("ready"),
      onOffline: () => setStatus("offline"),
      onLeft: () => {
        if (answer) answer(false);
        answer = null;
        show("show");
      },
      approve: (name) => new Promise((resolve) => {
        peerName = name;
        answer = resolve;
        show("ask");
        if (navigator.vibrate) navigator.vibrate(60);
      }),
    });
    use(next);
    const closed = next.onclose;
    next.onclose = (event) => {
      // Someone else already had this number at the relay: take another one, once.
      if (event.reason === "taken" && !renew && socket === next) host(true);
      else closed(event);
    };
    keepAwake(true);
    show("show");
  }

  function setStatus(next) {
    status = next;
    if (view === "show") render();
  }

  function reply(accepted) {
    const resolve = answer;
    answer = null;
    if (resolve) resolve(accepted);
    show(accepted ? "joining" : "show");
  }

  function join(code) {
    drop();
    exchange = null;
    target = code;
    peerName = "";
    status = "joining";
    use(new remote.RemoteSocket(code, {
      mode: "files",
      peer: true,
      onWaiting: () => {
        status = "waiting";
        if (view === "joining") render();
      },
    }));
    keepAwake(true);
    show("joining");
  }

  // ----- The sheet -----
  function build() {
    if (modal) return;
    modal = el("div", "modal-backdrop sheet-backdrop hidden");
    modal.id = "phonesModal";
    modal.setAttribute("role", "dialog");
    modal.setAttribute("aria-modal", "true");
    modal.setAttribute("aria-labelledby", "phonesTitle");
    const card = el("div", "modal-card sheet-card phones-card");
    card.appendChild(el("div", "sheet-handle"));
    const header = el("div", "modal-header");
    const title = el("h3");
    title.id = "phonesTitle";
    const close = button("icon-btn square-btn", "", closeSheet);
    close.id = "closePhonesModal";
    close.innerHTML = '<svg class="ui-icon"><use href="#icon-close"/></svg>';
    header.append(title, close);
    body = el("div", "phones-body");
    card.append(header, body);
    modal.appendChild(card);
    document.body.appendChild(modal);
    document.addEventListener("keydown", (event) => {
      if (event.key === "Escape" && !modal.classList.contains("hidden")) closeSheet();
    });
  }

  function openSheet() {
    build();
    modal.classList.remove("hidden");
    show("home");
  }

  function closeSheet() {
    if (exchange && exchange.busy && view === "linked" && !window.confirm(t("confirmClose"))) return;
    drop();
    exchange = null;
    view = "home";
    modal.classList.add("hidden");
  }

  function show(next) {
    view = next;
    drawn = false;
    render();
  }

  function render() {
    if (!modal || modal.classList.contains("hidden")) return;
    const titles = { ask: ["ask", { name: peerName }], join: ["joinAsk"] };
    if (view === "linked") titles.linked = peerName ? ["linked", { name: peerName }] : ["title"];
    document.getElementById("phonesTitle").textContent = t(...(titles[view] || ["title"]));
    document.getElementById("closePhonesModal").setAttribute("aria-label", t("close"));
    if (view === "linked") {
      renderLinked();
      return;
    }
    body.replaceChildren(...{
      home: homeView, show: codeView, ask: askView, join: joinView, joining: joiningView, ended: endedView,
    }[view]());
  }

  function help(key) {
    return el("p", "modal-help", t(key));
  }

  function homeView() {
    return [
      help("lead"),
      button("btn-primary", t("show"), () => host(false)),
      button("btn-secondary", t("scan"), () => {
        closeSheet();
        window.DeskLinkScanner.open();
      }),
      el("p", "phones-note", t("noApp")),
    ];
  }

  function codeView() {
    const state = el("p", `phones-status ${status}`, t(status));
    state.setAttribute("role", "status");
    const parts = [help("showHelp"), drawCode(link.linkFor(target)), state];
    parts.push(button("btn-secondary", t("share"), shareLink));
    return parts;
  }

  function drawCode(text) {
    const code = window.qrcode(0, "M");
    code.addData(text);
    code.make();
    const count = code.getModuleCount();
    const canvas = el("canvas", "phones-code");
    const scale = 6;
    const quiet = 4;
    canvas.width = canvas.height = (count + quiet * 2) * scale;
    const ctx = canvas.getContext("2d");
    ctx.fillStyle = "#FFFFFF";
    ctx.fillRect(0, 0, canvas.width, canvas.height);
    ctx.fillStyle = "#0E1233";
    for (let row = 0; row < count; row += 1) {
      for (let col = 0; col < count; col += 1) {
        if (code.isDark(row, col)) ctx.fillRect((col + quiet) * scale, (row + quiet) * scale, scale, scale);
      }
    }
    canvas.setAttribute("role", "img");
    canvas.setAttribute("aria-label", t("show"));
    return canvas;
  }

  async function copy(text) {
    try {
      await navigator.clipboard.writeText(text);
      return true;
    } catch {
      return false;
    }
  }

  async function shareLink() {
    const url = link.linkFor(target);
    if (navigator.share) {
      try {
        await navigator.share({ title: "DeskLink", url });
        return;
      } catch (error) {
        if (error && error.name === "AbortError") return;
      }
    }
    if (await copy(url)) window.DeskLinkFeatures.notice(t("copied"));
    else window.prompt(t("share"), url);
  }

  function askView() {
    const row = el("div", "pair-actions");
    row.append(
      button("seg-btn", t("reject"), () => reply(false)),
      button("btn-primary", t("accept"), () => reply(true)),
    );
    return [help("askHelp"), row];
  }

  function joinView() {
    const parts = [help("joinHelp")];
    if (target.relay !== window.DeskLinkRemote.DEFAULT_RELAY) parts.push(el("p", "phones-note", new URL(target.relay).host));
    return [...parts, button("btn-primary", t("join"), () => join(target))];
  }

  function joiningView() {
    const state = el("p", "phones-status", t(status === "waiting" ? "waiting" : "joining"));
    state.setAttribute("role", "status");
    return [state];
  }

  function endedView() {
    const parts = [help(ending)];
    // What already arrived stays reachable until the sheet is closed.
    if (exchange && exchange.items.length) {
      const list = el("ul", "phones-list");
      list.append(...exchange.items.map(itemRow));
      parts.push(list);
    }
    parts.push(button("btn-primary", t("again"), () => {
      exchange = null;
      show("home");
    }));
    return parts;
  }

  // ----- Linked: send and see what arrived -----
  function changed() {
    if (view === "linked" || view === "ended") requestAnimationFrame(render);
  }

  function renderLinked() {
    if (!drawn) {
      drawn = true; // Drawn once, so typing is never interrupted by a transfer.
      const input = el("input");
      input.type = "file";
      input.multiple = true;
      input.hidden = true;
      input.addEventListener("change", () => {
        exchange.sendFiles([...input.files]);
        input.value = "";
      });
      const row = el("form", "phones-text");
      const text = el("input");
      text.type = "text";
      text.maxLength = 20000;
      text.autocomplete = "off";
      text.placeholder = t("typeText");
      text.setAttribute("aria-label", t("typeText"));
      const send = el("button", "kb-send-btn", t("sendText"));
      send.type = "submit";
      row.append(text, send);
      row.addEventListener("submit", (event) => {
        event.preventDefault();
        exchange.sendText(text.value);
        text.value = "";
      });
      const list = el("ul", "phones-list");
      list.id = "phonesList";
      body.replaceChildren(
        input,
        button("btn-primary", t("send"), () => input.click()),
        row,
        list,
        el("p", "phones-note", t("keepOpen")),
        button("btn-secondary", t("disconnect"), () => {
          if (exchange.busy && !window.confirm(t("confirmClose"))) return;
          drop();
          ending = "ended";
          show("ended");
        }),
      );
    }
    const list = document.getElementById("phonesList");
    if (exchange.items.length) list.replaceChildren(...exchange.items.map(itemRow));
    else list.replaceChildren(el("li", "phones-empty", t("nothing")));
  }

  function itemStatus(item) {
    const percent = item.size ? Math.floor((item.moved / item.size) * 100) : 0;
    if (item.state === "moving") return t(item.direction === "in" ? "incoming" : "outgoing", { percent });
    if (item.state === "done") {
      if (item.direction === "out") return t("sent");
      return item.place ? t("saved", { place: item.place }) : t("received");
    }
    return t({ queued: "queued", too_big: "tooBig", cancelled: "cancelled" }[item.state] || "failed");
  }

  function itemRow(item) {
    const row = el("li", `phones-item ${item.direction} ${item.state}`);
    const main = el("div", "phones-item-main");
    main.appendChild(el("span", "phones-item-name", item.kind === "text" ? item.text : item.name));
    main.appendChild(el("span", "phones-item-state", itemStatus(item)));
    row.appendChild(main);
    if (item.kind === "text" && item.direction === "in") {
      if (/^https?:\/\/\S+$/i.test(item.text.trim())) {
        row.appendChild(anchor(t("openLink"), item.text.trim()));
      }
      row.appendChild(button("phones-item-btn", t("copy"), () => copy(item.text)));
    }
    if (item.url) {
      const save = anchor(t("save"), item.url);
      save.removeAttribute("target");
      save.download = item.name;
      row.appendChild(save);
    }
    if (["queued", "moving"].includes(item.state)) {
      row.appendChild(button("phones-item-btn", t("cancel"), () => exchange.cancel(item)));
    }
    return row;
  }

  function anchor(label, href) {
    const node = el("a", "phones-item-btn", label);
    node.href = href;
    node.target = "_blank";
    node.rel = "noopener noreferrer";
    return node;
  }

  // ----- Coming in from a code or a link -----
  // A code on a poster or a link in a message can come from anyone, so both ask before joining.
  function handleCode(text) {
    return openLink(text);
  }

  function openLink(text) {
    const code = link.parseLink(text);
    if (!code) return false;
    openSheet();
    target = code;
    show("join");
    return true;
  }

  function applyLanguage() {
    const opener = document.getElementById("phonesBtnText");
    if (opener) opener.textContent = t("open");
    drawn = false;
    render();
  }

  function init(api) {
    if (app) return;
    app = api;
    const opener = document.getElementById("phonesBtn");
    // Two phones need an encrypted page; the computer's own http page cannot do this.
    if (opener && window.isSecureContext) {
      opener.classList.remove("hidden");
      opener.addEventListener("click", openSheet);
    }
    document.addEventListener("visibilitychange", () => {
      if (!document.hidden && socket) {
        wakeLock = null; // The browser lets go of it whenever the page is hidden.
        keepAwake(true);
      }
    });
    applyLanguage();
  }

  window.DeskLinkPhones = { init, applyLanguage, handleCode, openLink };
})();
