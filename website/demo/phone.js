// Runs inside the demo phone, before the real client. It replaces the network
// connection with the pretend computer drawn by the page around it (pc.js).
(() => {
  "use strict";
  const lang = new URLSearchParams(location.search).get("lang") === "tr" ? "tr" : "en";

  // Keep the demo's settings in memory so it leaves nothing behind.
  const saved = new Map([["desklink_language", lang], ["desklink_theme", "dark"]]);
  Object.defineProperty(window, "localStorage", {
    value: {
      getItem: (key) => (saved.has(key) ? saved.get(key) : null),
      setItem: (key, value) => saved.set(key, String(value)),
      removeItem: (key) => saved.delete(key),
    },
  });

  // A demo should not keep the visitor's screen on or take it over.
  Object.defineProperty(navigator, "wakeLock", { value: undefined });
  // Two real phones cannot meet inside the demo.
  addEventListener("load", () => document.getElementById("phonesBtn")?.remove());
  Element.prototype.requestFullscreen = () => Promise.reject(new Error("Not in the demo"));
  // Nothing is saved to the visitor's device: a download ends in a preview instead.
  Object.defineProperty(window, "showSaveFilePicker", { value: undefined });
  const realClick = HTMLAnchorElement.prototype.click;
  HTMLAnchorElement.prototype.click = function () {
    if (this.download && this.href.startsWith("blob:")) return;
    realClick.call(this);
  };

  const words = lang === "tr"
    ? { pick: "Örnek bir dosya seç", pickHelp: "Örnekte gerçek dosyaların açılmaz; bunlardan birini gönder.", photo: "Fotoğraf", note: "Not",
        downloaded: "İndirildi", demoNote: "Örnek dosya. Gerçekte telefonunun İndirilenler klasörüne kaydedilir.", close: "Kapat", noPreview: "Bu dosyanın önizlemesi yok." }
    : { pick: "Pick a sample file", pickHelp: "The demo does not open your real files; send one of these.", photo: "Photo", note: "Note",
        downloaded: "Downloaded", demoNote: "A sample file. For real, it is saved to your phone's Downloads.", close: "Close", noPreview: "No preview for this file." };
  const downloads = new Map();
  let link = null;

  function sheet(title) {
    document.getElementById("demoSheet")?.remove();
    const back = document.createElement("div");
    back.id = "demoSheet";
    back.className = "modal-backdrop sheet-backdrop";
    const card = document.createElement("div");
    card.className = "modal-card sheet-card deck-sheet";
    const head = document.createElement("div");
    head.className = "modal-header";
    const h = document.createElement("h3");
    h.textContent = title;
    const close = document.createElement("button");
    close.className = "icon-btn square-btn";
    close.type = "button";
    close.setAttribute("aria-label", words.close);
    close.innerHTML = '<svg class="ui-icon"><use href="#icon-close"/></svg>';
    close.addEventListener("click", () => back.remove());
    back.addEventListener("click", (e) => { if (e.target === back) back.remove(); });
    head.append(h, close);
    card.appendChild(head);
    back.appendChild(card);
    document.body.appendChild(back);
    return card;
  }

  function showPreview(name) {
    const preview = link?.preview(name) || { kind: "file", name };
    const card = sheet(`${words.downloaded}: ${name}`);
    if (preview.kind === "photo") {
      const img = document.createElement("img");
      img.src = preview.src;
      img.alt = name;
      img.className = "demo-preview-photo";
      card.appendChild(img);
    } else {
      const box = document.createElement("pre");
      box.className = "demo-preview-note";
      box.textContent = preview.kind === "note" ? preview.text : words.noPreview;
      card.appendChild(box);
    }
    const note = document.createElement("p");
    note.className = "modal-help";
    note.textContent = words.demoNote;
    card.appendChild(note);
  }

  function pickSample() {
    const card = sheet(words.pick);
    const help = document.createElement("p");
    help.className = "modal-help";
    help.textContent = words.pickHelp;
    card.appendChild(help);
    const grid = document.createElement("div");
    grid.className = "demo-samples";
    for (const sample of link?.samples() || []) {
      const button = document.createElement("button");
      button.type = "button";
      button.className = "demo-sample";
      if (sample.kind === "note") {
        const pre = document.createElement("pre");
        pre.textContent = sample.text;
        button.appendChild(pre);
      } else {
        const img = document.createElement("img");
        img.src = link.preview(sample.name).src;
        img.alt = "";
        button.appendChild(img);
      }
      const label = document.createElement("span");
      label.textContent = `${sample.kind === "note" ? words.note : words.photo}: ${sample.name}`;
      button.appendChild(label);
      button.addEventListener("click", () => {
        document.getElementById("demoSheet")?.remove();
        const input = document.getElementById("filesUploadInput");
        const files = new DataTransfer();
        files.items.add(new File([sample.text || "photo"], sample.name, { type: sample.kind === "note" ? "text/plain" : "image/jpeg" }));
        input.files = files.files;
        input.dispatchEvent(new Event("change", { bubbles: true }));
      });
      grid.appendChild(button);
    }
    card.appendChild(grid);
  }

  // Speech in the demo: a sentence is "heard" word by word, like the real thing.
  class DemoRecognition {
    start() {
      const sentence = (link && link.voiceSample()) || "Hello";
      const parts = sentence.split(" ");
      this.timers = parts.map((_, i) => setTimeout(() => {
        const done = i === parts.length - 1;
        const result = [{ transcript: parts.slice(0, i + 1).join(" ") }];
        result.isFinal = done;
        this.onresult?.({ resultIndex: 0, results: [result] });
        if (done) setTimeout(() => this.onend?.(), 250);
      }, 500 + i * 260));
    }
    abort() {
      (this.timers || []).forEach(clearTimeout);
    }
    stop() {
      this.abort();
      this.onend?.();
    }
  }
  window.SpeechRecognition = DemoRecognition;

  class DemoSocket {
    static CONNECTING = 0;
    static OPEN = 1;
    static CLOSING = 2;
    static CLOSED = 3;

    constructor() {
      this.readyState = DemoSocket.CONNECTING;
      setTimeout(() => {
        if (this.readyState !== DemoSocket.CONNECTING) return;
        let computer = null;
        try { computer = window.parent !== window && window.parent.DeskLinkDemo; } catch {}
        if (!computer) {
          this.close();
          return;
        }
        this.readyState = DemoSocket.OPEN;
        this.onopen?.({});
        this.link = link = computer.connect((data) => {
          if (this.readyState !== DemoSocket.OPEN) return;
          this.onmessage?.({ data });
          if (typeof data === "string" && data.includes('"fs_done"')) {
            const id = JSON.parse(data).id;
            const name = downloads.get(id);
            downloads.delete(id);
            if (name) setTimeout(() => showPreview(name), 150);
          }
        });
      }, 250);
    }

    send(text) {
      // File pieces travel as bytes; the pretend computer only needs the messages around them.
      if (typeof text !== "string") return;
      const message = JSON.parse(text);
      if (message.type === "fs_get") downloads.set(message.id, String(message.path || "").split("/").pop());
      // The client sends its settings from onopen, just before the link exists.
      if (this.link) this.link.receive(JSON.parse(text));
      else setTimeout(() => this.link?.receive(JSON.parse(text)));
    }

    close() {
      if (this.readyState === DemoSocket.CLOSED) return;
      this.readyState = DemoSocket.CLOSED;
      this.link?.close();
      setTimeout(() => this.onclose?.({ code: 1000, reason: "" }));
    }
  }
  window.WebSocket = DemoSocket;
  // The real app encrypts same-network traffic; the demo has no computer to talk to.
  // The real app keeps only a key made from the PIN; any stand-in will do here.
  window.DeskLinkSecure = { SecureSocket: DemoSocket, pinKey: (pin) => `demo-${String(pin).length}` };

  // Connect to the pretend computer; the page calls this again if the visitor disconnected.
  window.DeskLinkDemoConnect = () => {
    if (!document.getElementById("remoteScreen").classList.contains("hidden")) return;
    document.querySelector('[data-connect-tab="local"]')?.click();
    document.getElementById("hostInput").value = "192.168.1.20:8765";
    document.getElementById("pinInput").value = "482917";
    document.getElementById("connectBtn").click();
  };

  window.addEventListener("load", () => {
    const viewport = document.getElementById("viewport");
    window.DeskLinkDemoConnect();

    // Let a mouse do what a finger does: tap, hold and drag.
    let pressed = false;
    const isButton = (target) => Boolean(target.closest?.("button"));
    const touch = (name, e) => {
      const point = { identifier: 1, clientX: e.clientX, clientY: e.clientY };
      const event = new Event(name, { cancelable: true });
      event.changedTouches = [point];
      event.touches = name === "touchend" ? [] : [point];
      viewport.dispatchEvent(event);
    };
    viewport.addEventListener("mousedown", (e) => {
      if (e.button !== 0 || isButton(e.target)) return;
      e.preventDefault();
      document.activeElement?.blur?.();
      pressed = true;
      touch("touchstart", e);
    });
    window.addEventListener("mousemove", (e) => pressed && touch("touchmove", e));
    window.addEventListener("mouseup", (e) => {
      if (!pressed) return;
      pressed = false;
      touch("touchend", e);
    });
    document.addEventListener("click", (e) => {
      // The client also listens for plain clicks; the tap above already counted.
      if (viewport.contains(e.target) && !isButton(e.target)) e.stopPropagation();
    }, true);
    viewport.addEventListener("contextmenu", (e) => e.preventDefault());
    const style = document.createElement("style");
    style.textContent = `
      .demo-preview-photo { display: block; width: 100%; border-radius: 16px; margin: 4px 0 10px; }
      .demo-preview-note, .demo-sample pre { margin: 0; white-space: pre-wrap; font: 15px/1.5 var(--font-sans); background: #fff; color: #141a42; border-radius: 14px; padding: 14px 16px; }
      .demo-preview-note { margin: 4px 0 10px; }
      .demo-samples { display: grid; grid-template-columns: 1fr 1fr; gap: 10px; margin-top: 12px; }
      .demo-sample { display: flex; flex-direction: column; gap: 8px; padding: 10px; border: 0; border-radius: 18px; background: var(--bg-elevated); color: var(--text-primary); font: 600 13px var(--font-sans); text-align: left; }
      .demo-sample img { width: 100%; aspect-ratio: 32 / 22; object-fit: cover; border-radius: 12px; }
      .demo-sample pre { font-size: 11.5px; padding: 8px 10px; aspect-ratio: 32 / 22; overflow: hidden; }`;
    document.head.appendChild(style);
    // Sending picks a sample instead of opening the visitor's own files.
    document.getElementById("filesFolderBtn")?.remove();
    document.addEventListener("click", (e) => {
      if (e.target.closest?.("#backupNow")) {
        // A backup in the demo sends the sample photo, never the visitor's own pictures.
        e.preventDefault();
        e.stopImmediatePropagation();
        const input = document.getElementById("backupPicker");
        const sample = (link?.samples() || []).find((s) => s.kind !== "note");
        if (!input || !sample) return;
        const files = new DataTransfer();
        files.items.add(new File(["photo"], sample.name, { type: "image/jpeg", lastModified: Date.now() }));
        input.files = files.files;
        input.dispatchEvent(new Event("change", { bubbles: true }));
        return;
      }
      if (!e.target.closest?.("#filesUploadBtn")) return;
      e.preventDefault();
      e.stopImmediatePropagation();
      pickSample();
    }, true);
  });
})();
