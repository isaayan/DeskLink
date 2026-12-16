// DeskLink remote connection: reach the computer from any network.
//
// RemoteSocket behaves like a WebSocket, so the rest of the app does not care
// whether the computer is on the same Wi-Fi or across the world. Underneath,
// the phone and the computer meet through a relay server, prove to each other
// that they share a secret, and then talk over an encrypted WebRTC channel.
(() => {
  const DEFAULT_RELAY = "https://desklink-relay.isaayan.workers.dev";
  const FALLBACK_ICE = [{ urls: ["stun:stun.cloudflare.com:3478", "stun:stun.l.google.com:19302"] }];
  const CHUNK = 60000;
  const STORE_KEY = "desklink_remote_pcs";

  // Close codes the app shows as messages
  const CODES = {
    offline: 4404,
    badKey: 4401,
    revoked: 4003,
    rejected: 4402,
    filesOnly: 4403,
    full: 4409,
    busy: 4429,
    failed: 4500,
    insecure: 4501,
  };

  function relayUrl(raw) {
    const text = String(raw || "").trim().replace(/\/+$/, "");
    if (!text) return DEFAULT_RELAY;
    if (!/^https?:\/\//i.test(text)) return `https://${text}`;
    // Like the computer: plain http only for a relay on this same device.
    const local = /^http:\/\/(localhost|127\.0\.0\.1|\[::1\])(:\d+)?$/i.test(text);
    return /^http:/i.test(text) && !local ? text.replace(/^http:/i, "https:") : text;
  }

  // Link fragment: r=<id>.<key>[.<relay>]
  function parseCode(raw) {
    let text = String(raw || "").trim();
    if (/(^|#)p=/.test(text)) return null; // Another phone's code: phonelink.js reads those.
    const hashAt = text.indexOf("#");
    if (hashAt >= 0) text = text.slice(hashAt + 1);
    const params = new URLSearchParams(text.startsWith("r=") ? text : `r=${text}`);
    const value = (params.get("r") || "").trim();
    const [id, rest = ""] = value.split(/\.(.*)/s);
    const [key, relay = ""] = rest.split(/\.(.*)/s);
    const cleanId = (id || "").replace(/\D/g, "");
    const cleanKey = (key || "").toUpperCase().replace(/[^A-Z2-7]/g, "");
    if (!/^[1-9]\d{8}$/.test(cleanId) || cleanKey.length !== 26) return null;
    return { pc_id: cleanId, key: cleanKey, relay: relayUrl(relay) };
  }

  // ----- Saved computers -----
  function loadComputers() {
    try {
      const list = JSON.parse(localStorage.getItem(STORE_KEY) || "[]");
      return Array.isArray(list) ? list.filter((pc) => pc && /^\d{9}$/.test(pc.pc_id)) : [];
    } catch {
      return [];
    }
  }

  function saveComputers(list) {
    try {
      localStorage.setItem(STORE_KEY, JSON.stringify(list));
    } catch {}
  }

  function updateComputer(pcId, changes) {
    const list = loadComputers();
    const index = list.findIndex((pc) => pc.pc_id === pcId);
    if (index >= 0) list[index] = { ...list[index], ...changes };
    else list.push({ pc_id: pcId, ...changes });
    saveComputers(list);
    return list;
  }

  function removeComputer(pcId) {
    saveComputers(loadComputers().filter((pc) => pc.pc_id !== pcId));
  }

  // ----- Signing -----
  function fingerprints(sdp) {
    const found = new Set();
    for (const line of sdp.split(/\r?\n/)) {
      if (line.toLowerCase().startsWith("a=fingerprint:")) {
        found.add(line.slice(line.indexOf(":") + 1).trim().toLowerCase());
      }
    }
    return [...found].sort().join(",");
  }

  async function sign(key, parts) {
    const encoder = new TextEncoder();
    const cryptoKey = await crypto.subtle.importKey(
      "raw", encoder.encode(key), { name: "HMAC", hash: "SHA-256" }, false, ["sign"],
    );
    const mac = await crypto.subtle.sign("HMAC", cryptoKey, encoder.encode(parts.join("\n")));
    return [...new Uint8Array(mac)].map((b) => b.toString(16).padStart(2, "0")).join("");
  }

  function sameText(a, b) {
    if (typeof a !== "string" || a.length !== b.length) return false;
    let diff = 0;
    for (let i = 0; i < a.length; i += 1) diff |= a.charCodeAt(i) ^ b.charCodeAt(i);
    return diff === 0;
  }

  function nonce() {
    const bytes = crypto.getRandomValues(new Uint8Array(18));
    return btoa(String.fromCharCode(...bytes)).replace(/\+/g, "-").replace(/\//g, "_").replace(/=+$/, "");
  }

  function phoneName() {
    const ua = navigator.userAgent || "";
    const model = ua.match(/Android [\d.]+; ([^;)]+?)(?: Build|\))/);
    if (model && model[1] && model[1] !== "K") return model[1].trim().slice(0, 40);
    if (/iPhone/.test(ua)) return "iPhone";
    if (/iPad/.test(ua)) return "iPad";
    if (/Android/.test(ua)) return "Android";
    return "Browser";
  }

  async function iceServers(relay) {
    try {
      const controller = new AbortController();
      const timer = setTimeout(() => controller.abort(), 5000);
      const response = await fetch(`${relay}/ice`, { signal: controller.signal, cache: "no-store" });
      clearTimeout(timer);
      const data = await response.json();
      if (Array.isArray(data.iceServers) && data.iceServers.length) return data.iceServers;
    } catch {}
    return FALLBACK_ICE;
  }

  // Wait until the phone knows its public address, but not for every slow server.
  function waitForIce(peer, ms) {
    if (peer.iceGatheringState === "complete") return Promise.resolve();
    return new Promise((resolve) => {
      const timer = setTimeout(resolve, ms);
      const done = () => {
        clearTimeout(timer);
        resolve();
      };
      peer.addEventListener("icegatheringstatechange", () => {
        if (peer.iceGatheringState === "complete") done();
      });
      peer.addEventListener("icecandidate", (event) => {
        const text = event.candidate ? event.candidate.candidate : "";
        if (/ typ (srflx|relay) /.test(text)) setTimeout(done, 400);
      });
    });
  }

  // ----- The socket -----
  class RemoteSocket {
    // target: { pc_id, relay, device, secret } or { pc_id, relay, key } to pair.
    // hooks: { mode: "screen" | "files", onPaired(msg), onWaiting(seconds),
    //          peer: true when the other end is a phone (phonelink.js) }
    constructor(target, hooks = {}) {
      this.target = target;
      this.hooks = hooks;
      this.mode = hooks.mode === "files" ? "files" : "screen";
      this.readyState = 0;
      this.binaryType = "blob";
      this.onopen = null;
      this.onmessage = null;
      this.onclose = null;
      this.onerror = null;
      this.parts = [];
      this.received = 0;
      this.closeCode = null;
      this.start().catch(() => this.finish(CODES.failed, "failed"));
    }

    get bufferedAmount() {
      return this.channel ? this.channel.bufferedAmount : 0;
    }

    async start() {
      if (!window.crypto || !crypto.subtle || !window.RTCPeerConnection) {
        this.finish(CODES.insecure, "insecure");
        return;
      }
      const relay = relayUrl(this.target.relay);
      const servers = await iceServers(relay);
      if (this.readyState > 1) return;
      const wsUrl = relay.replace(/^http/i, "ws");
      this.relay = new WebSocket(`${wsUrl}/ws/phone/${this.target.pc_id}`);
      this.relay.onmessage = (event) => this.onRelayMessage(event.data, servers);
      this.relay.onclose = () => {
        if (this.readyState === 0) this.finish(CODES.failed, "relay");
      };
      this.timeout = setTimeout(() => {
        if (this.readyState === 0) this.finish(CODES.failed, "timeout");
      }, 35000);
    }

    async onRelayMessage(raw, servers) {
      let msg;
      try {
        msg = JSON.parse(raw);
      } catch {
        return;
      }
      if (msg.type === "pc_status") {
        if (!msg.online) this.finish(CODES.offline, "offline");
        else if (!this.offered) await this.offer(servers);
      } else if (msg.type === "waiting") {
        // Someone at the computer has to say yes; give them time.
        const seconds = Math.min(Math.max(Number(msg.seconds) || 60, 10), 120);
        clearTimeout(this.timeout);
        this.timeout = setTimeout(() => {
          if (this.readyState === 0) this.finish(CODES.rejected, "timeout");
        }, (seconds + 30) * 1000);
        if (this.hooks.onWaiting) this.hooks.onWaiting(seconds);
      } else if (msg.type === "denied") {
        const code = {
          unknown_device: CODES.revoked, rejected: CODES.rejected, full: CODES.full, busy: CODES.busy,
          files_only: CODES.filesOnly,
        }[msg.reason];
        this.finish(code || CODES.badKey, msg.reason || "key");
      } else if (msg.type === "answer") {
        await this.accept(msg);
      }
    }

    async offer(servers) {
      this.offered = true;
      const peer = new RTCPeerConnection({ iceServers: servers });
      this.peer = peer;
      this.useChannel(peer.createDataChannel("desklink", { ordered: true }));
      peer.onconnectionstatechange = () => {
        if (peer.connectionState === "failed") this.finish(CODES.failed, "ice");
      };
      await peer.setLocalDescription(await peer.createOffer());
      await waitForIce(peer, 4000);
      await this.sendOffer(peer.localDescription.sdp);
    }

    useChannel(channel) {
      channel.binaryType = "arraybuffer";
      channel.bufferedAmountLowThreshold = 1024 * 1024;
      this.channel = channel;
      channel.onopen = () => this.opened();
      channel.onmessage = (event) => this.onChannelMessage(event.data);
      channel.onclose = () => this.finish(this.closeCode || 1006, "closed");
      if (channel.readyState === "open") this.opened();
    }

    async sendOffer(sdp) {
      this.nonce = nonce();
      this.offerPrint = fingerprints(sdp);
      const key = this.target.secret || this.target.key;
      // A files-only request is part of what is signed, so nobody in between can widen it.
      const parts = [this.hooks.peer ? "phone-offer" : "offer", this.target.pc_id, this.nonce, this.offerPrint];
      if (this.mode === "files") parts.push("files");
      const sig = await sign(key, parts);
      this.relay.send(JSON.stringify({
        type: "offer",
        sdp,
        nonce: this.nonce,
        sig,
        device: this.target.device || null,
        name: phoneName(),
        mode: this.mode,
      }));
    }

    async accept(msg) {
      const key = this.target.secret || this.target.key;
      const expected = await sign(key, [
        this.hooks.peer ? "phone-answer" : "answer",
        this.target.pc_id, this.nonce, this.offerPrint, fingerprints(String(msg.sdp || "")),
      ]);
      if (!sameText(msg.sig, expected)) {
        // Not signed with our secret: someone in between, not our computer.
        this.finish(CODES.badKey, "forged");
        return;
      }
      await this.peer.setRemoteDescription({ type: "answer", sdp: msg.sdp });
    }

    opened() {
      if (this.readyState !== 0) return;
      clearTimeout(this.timeout);
      // The relay's job is done; the rest goes directly and encrypted.
      try {
        this.relay.onclose = null;
        this.relay.close();
      } catch {}
      if (this.target.device || this.hooks.peer) this.ready();
      // When pairing, wait for the computer to hand over this phone's secret.
    }

    ready() {
      if (this.readyState !== 0) return;
      this.readyState = 1;
      if (this.onopen) this.onopen({});
    }

    onChannelMessage(data) {
      if (typeof data === "string") {
        this.received += data.length;
        if (data.length < 1000 && /^\{"type": ?"(paired|bye)"/.test(data)) {
          let msg = null;
          try {
            msg = JSON.parse(data);
          } catch {}
          if (msg && msg.type === "paired") {
            this.target = { ...this.target, device: msg.device, secret: msg.secret, key: undefined };
            if (this.hooks.onPaired) this.hooks.onPaired(msg);
            this.ready();
            return;
          }
          if (msg && msg.type === "bye") {
            this.closeCode = msg.code;
            return;
          }
        }
        if (this.onmessage) this.onmessage({ data });
        return;
      }
      const bytes = new Uint8Array(data);
      this.received += bytes.length;
      const flag = bytes[0];
      const body = bytes.subarray(1);
      if (flag === 0) {
        this.deliver(new Blob([body]));
      } else if (flag === 1) {
        this.parts.push(body.slice());
      } else if (flag === 2) {
        this.parts.push(body.slice());
        const whole = new Blob(this.parts);
        this.parts = [];
        this.deliver(whole);
      }
    }

    deliver(blob) {
      if (this.onmessage) this.onmessage({ data: blob });
    }

    send(data) {
      if (this.readyState !== 1) return;
      if (typeof data === "string") {
        this.channel.send(data);
        return;
      }
      const bytes = data instanceof Uint8Array ? data : new Uint8Array(data);
      if (bytes.length <= CHUNK) {
        const packet = new Uint8Array(bytes.length + 1);
        packet.set(bytes, 1);
        this.channel.send(packet);
        return;
      }
      for (let start = 0; start < bytes.length; start += CHUNK) {
        const piece = bytes.subarray(start, start + CHUNK);
        const packet = new Uint8Array(piece.length + 1);
        packet[0] = start + CHUNK >= bytes.length ? 2 : 1;
        packet.set(piece, 1);
        this.channel.send(packet);
      }
    }

    close() {
      this.finish(1000, "closed");
    }

    finish(code, reason) {
      if (this.readyState === 3) return;
      this.readyState = 3;
      clearTimeout(this.timeout);
      try {
        if (this.relay) {
          this.relay.onclose = null;
          this.relay.close();
        }
      } catch {}
      try {
        if (this.channel) this.channel.close();
      } catch {}
      try {
        if (this.peer) this.peer.close();
      } catch {}
      if (this.onclose) this.onclose({ code, reason });
    }
  }

  window.DeskLinkRemote = {
    RemoteSocket,
    CODES,
    DEFAULT_RELAY,
    parseCode,
    loadComputers,
    saveComputers,
    updateComputer,
    removeComputer,
    fingerprints,
    relayUrl,
    phoneName,
    sign,
    sameText,
    iceServers,
    waitForIce,
  };
})();
