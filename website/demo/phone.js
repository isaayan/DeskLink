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
  Element.prototype.requestFullscreen = () => Promise.reject(new Error("Not in the demo"));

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
        this.link = computer.connect((data) => {
          if (this.readyState === DemoSocket.OPEN) this.onmessage?.({ data });
        });
      }, 250);
    }

    send(text) {
      // File pieces travel as bytes; the pretend computer only needs the messages around them.
      if (typeof text !== "string") return;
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

  window.addEventListener("load", () => {
    const viewport = document.getElementById("viewport");
    document.getElementById("hostInput").value = "192.168.1.20:8765";
    document.getElementById("pinInput").value = "482917";
    document.getElementById("connectBtn").click();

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
  });
})();
