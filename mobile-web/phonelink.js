// DeskLink: connect two phones and send files, text and links both ways.
//
// One phone shows a code and the other scans it. They meet through the same relay as a
// computer does, prove with the code's secret that they are the right two phones, and then
// talk over an encrypted WebRTC channel. Each code works for one connection.
(() => {
  const TEXT = {
    tr: {
      open: "Başka bir telefona bağlan",
      title: "Telefondan telefona",
      lead: "İki telefon arasında dosya, yazı ve link gönder. Aynı ağda olmaları gerekmez, gönderilenler uçtan uca şifrelidir.",
      show: "Kodu göster",
      scan: "Diğer telefondaki kodu tara",
      noApp: "Diğer telefonda DeskLink yoksa kodu kamerasıyla okutsun; web uygulaması açılır.",
      showHelp: "Diğer telefonla bu kodu tara. Kod tek bağlantı içindir ve bu ekran açıkken çalışır.",
      preparing: "Kod hazırlanıyor…",
      ready: "Diğer telefon bekleniyor",
      offline: "Sunucuya ulaşılamıyor, yeniden deneniyor…",
      share: "Linki paylaş",
      copied: "Link kopyalandı",
      ask: "\"{name}\" bağlanmak istiyor",
      askHelp: "Kabul edersen birbirinize dosya ve yazı gönderebilirsiniz. Ekranlar görünmez.",
      accept: "Kabul et",
      reject: "Reddet",
      joinAsk: "Diğer telefona bağlanılsın mı?",
      joinHelp: "Bu kod başka bir telefondaki DeskLink'e ait. Yalnızca tanıdığın birininse bağlan; bağlanınca sana dosya gönderebilir.",
      join: "Bağlan",
      joining: "Diğer telefona bağlanılıyor…",
      waiting: "Diğer telefonda Kabul et'e dokunulması bekleniyor…",
      linked: "Bağlı: {name}",
      send: "Dosya ya da fotoğraf gönder",
      typeText: "Yazı ya da link",
      sendText: "Gönder",
      nothing: "Henüz bir şey gönderilmedi.",
      keepOpen: "Aktarım bitene kadar iki telefonda da bu ekranı açık tut.",
      incoming: "Geliyor: %{percent}",
      outgoing: "Gidiyor: %{percent}",
      queued: "Sırada",
      sent: "Gönderildi",
      saved: "Kaydedildi: {place}",
      received: "Geldi",
      save: "Kaydet",
      copy: "Kopyala",
      openLink: "Aç",
      failed: "Gönderilemedi",
      tooBig: "Dosya diğer telefon için çok büyük",
      cancel: "İptal",
      cancelled: "İptal edildi",
      close: "Kapat",
      disconnect: "Bağlantıyı kes",
      confirmClose: "Aktarım sürüyor. Bağlantı kesilsin mi?",
      again: "Baştan başla",
      ended: "Bağlantı kapandı.",
      end_offline: "Diğer telefon hazır değil. Kod ekranı o telefonda açık olmalı.",
      end_key: "Bu kod artık geçerli değil. Diğer telefonda yeni bir kod göster.",
      end_rejected: "Diğer telefonda bağlantı kabul edilmedi.",
      end_busy: "Diğer telefon şu an başka bir telefona bağlı.",
      end_failed: "Telefonlar birbirine ulaşamadı. İkisini de aynı Wi-Fi'a bağlayıp yeniden dene.",
      end_insecure: "Bu sayfada çalışmaz. DeskLink uygulamasını ya da web uygulamasını kullan.",
    },
    en: {
      open: "Connect to another phone",
      title: "Phone to phone",
      lead: "Send files, text and links between two phones. They need not be on the same network, and everything is end-to-end encrypted.",
      show: "Show a code",
      scan: "Scan the other phone's code",
      noApp: "If the other phone has no DeskLink, scan the code with its camera; the web app opens.",
      showHelp: "Scan this code with the other phone. A code is for one connection and works while this screen is open.",
      preparing: "Preparing the code…",
      ready: "Waiting for the other phone",
      offline: "The server cannot be reached, trying again…",
      share: "Share the link",
      copied: "Link copied",
      ask: "\"{name}\" wants to connect",
      askHelp: "If you accept, you can send each other files and text. Neither screen is shown.",
      accept: "Accept",
      reject: "Reject",
      joinAsk: "Connect to the other phone?",
      joinHelp: "This code belongs to DeskLink on another phone. Connect only if it is from someone you know; they can then send you files.",
      join: "Connect",
      joining: "Connecting to the other phone…",
      waiting: "Waiting for someone to tap Accept on the other phone…",
      linked: "Connected to {name}",
      send: "Send files or photos",
      typeText: "Text or link",
      sendText: "Send",
      nothing: "Nothing has been sent yet.",
      keepOpen: "Keep this screen open on both phones until the transfer is done.",
      incoming: "Receiving: {percent}%",
      outgoing: "Sending: {percent}%",
      queued: "Waiting",
      sent: "Sent",
      saved: "Saved to {place}",
      received: "Received",
      save: "Save",
      copy: "Copy",
      openLink: "Open",
      failed: "Could not be sent",
      tooBig: "Too large for the other phone",
      cancel: "Cancel",
      cancelled: "Cancelled",
      close: "Close",
      disconnect: "Disconnect",
      confirmClose: "A transfer is running. Disconnect?",
      again: "Start again",
      ended: "The connection was closed.",
      end_offline: "The other phone is not ready. Its code screen has to be open.",
      end_key: "This code no longer works. Show a new one on the other phone.",
      end_rejected: "The other phone did not accept the connection.",
      end_busy: "The other phone is connected to someone else right now.",
      end_failed: "The phones could not reach each other. Connect both to the same Wi-Fi and try again.",
      end_insecure: "This does not work on this page. Use the DeskLink app or the web app.",
    },
    de: {
      open: "Mit einem anderen Handy verbinden",
      title: "Von Handy zu Handy",
      lead: "Sende Dateien, Text und Links zwischen zwei Handys. Sie müssen nicht im selben Netz sein, alles ist Ende-zu-Ende verschlüsselt.",
      show: "Code anzeigen",
      scan: "Code des anderen Handys scannen",
      noApp: "Hat das andere Handy kein DeskLink, scannt es den Code mit der Kamera; die Web-App öffnet sich.",
      showHelp: "Scanne diesen Code mit dem anderen Handy. Ein Code gilt für eine Verbindung und nur, solange dieser Bildschirm offen ist.",
      preparing: "Code wird vorbereitet…",
      ready: "Warte auf das andere Handy",
      offline: "Der Server ist nicht erreichbar, neuer Versuch…",
      share: "Link teilen",
      copied: "Link kopiert",
      ask: "\"{name}\" möchte sich verbinden",
      askHelp: "Wenn du annimmst, könnt ihr euch Dateien und Text senden. Kein Bildschirm wird gezeigt.",
      accept: "Annehmen",
      reject: "Ablehnen",
      joinAsk: "Mit dem anderen Handy verbinden?",
      joinHelp: "Dieser Code gehört zu DeskLink auf einem anderen Handy. Verbinde dich nur, wenn er von jemandem kommt, den du kennst. Danach kann diese Person dir Dateien senden.",
      join: "Verbinden",
      joining: "Verbindung zum anderen Handy…",
      waiting: "Auf dem anderen Handy muss noch auf Annehmen getippt werden…",
      linked: "Verbunden mit {name}",
      send: "Dateien oder Fotos senden",
      typeText: "Text oder Link",
      sendText: "Senden",
      nothing: "Noch wurde nichts gesendet.",
      keepOpen: "Lass diesen Bildschirm auf beiden Handys offen, bis alles übertragen ist.",
      incoming: "Wird empfangen: {percent} %",
      outgoing: "Wird gesendet: {percent} %",
      queued: "Wartet",
      sent: "Gesendet",
      saved: "Gespeichert: {place}",
      received: "Empfangen",
      save: "Speichern",
      copy: "Kopieren",
      openLink: "Öffnen",
      failed: "Konnte nicht gesendet werden",
      tooBig: "Zu groß für das andere Handy",
      cancel: "Abbrechen",
      cancelled: "Abgebrochen",
      close: "Schließen",
      disconnect: "Trennen",
      confirmClose: "Eine Übertragung läuft noch. Verbindung trennen?",
      again: "Neu beginnen",
      ended: "Die Verbindung wurde beendet.",
      end_offline: "Das andere Handy ist nicht bereit. Dort muss der Code zu sehen sein.",
      end_key: "Dieser Code gilt nicht mehr. Zeige auf dem anderen Handy einen neuen an.",
      end_rejected: "Das andere Handy hat die Verbindung nicht angenommen.",
      end_busy: "Das andere Handy ist gerade mit jemand anderem verbunden.",
      end_failed: "Die Handys konnten sich nicht erreichen. Verbinde beide mit demselben WLAN und versuche es erneut.",
      end_insecure: "Auf dieser Seite geht das nicht. Nutze die DeskLink-App oder die Web-App.",
    },
  };

  const remote = window.DeskLinkRemote;
  if (!remote) return;

  const APP_URL = "https://isaayan.github.io/DeskLink/app/";
  const ID_KEY = "desklink_phone_id";
  const BASE32 = "ABCDEFGHIJKLMNOPQRSTUVWXYZ234567";
  const PIECE = 48 * 1024;
  const WINDOW = 4 * 1024 * 1024; // Sent but not yet written by the other phone.
  const REPORT = 512 * 1024;
  const MAX_FILE = 4 * 1024 ** 3;
  const MAX_IN_MEMORY = 1024 ** 3; // A browser keeps the whole file in memory until it is saved.
  const MAX_TEXT = 20000;
  const MAX_TEXTS = 200;
  const MAX_FILES = 2000;

  // ----- Codes -----
  function randomDigits() {
    const value = crypto.getRandomValues(new Uint32Array(1))[0];
    return String(100000000 + (value % 900000000));
  }

  function randomKey() {
    return [...crypto.getRandomValues(new Uint8Array(26))].map((b) => BASE32[b % 32]).join("");
  }

  // The relay remembers who owns an id, so this phone keeps one instead of taking a new one each time.
  function identity(renew) {
    let saved = null;
    try {
      saved = JSON.parse(localStorage.getItem(ID_KEY) || "null");
    } catch {}
    if (!renew && saved && /^[1-9]\d{8}$/.test(saved.id) && /^[A-Z2-7]{26}$/.test(saved.claim)) return saved;
    const made = { id: randomDigits(), claim: randomKey() };
    try {
      localStorage.setItem(ID_KEY, JSON.stringify(made));
    } catch {}
    return made;
  }

  function linkFor(target) {
    const relay = target.relay === remote.DEFAULT_RELAY ? "" : `.${target.relay}`;
    return `${APP_URL}#p=${target.pc_id}.${target.key}${relay}`;
  }

  function parseLink(raw) {
    const text = String(raw || "").trim();
    const part = text.includes("#") ? text.slice(text.indexOf("#") + 1) : text;
    return part.startsWith("p=") ? remote.parseCode(`r=${part.slice(2)}`) : null;
  }

  // ----- The phone that shows the code -----
  // hooks: { onOnline(), onOffline(), approve(name) -> Promise<boolean>, onLeft() }
  class HostSocket extends remote.RemoteSocket {
    async start() {
      if (!window.crypto || !crypto.subtle || !window.RTCPeerConnection) {
        this.finish(remote.CODES.insecure, "insecure");
        return;
      }
      this.hooks = { ...this.hooks, peer: true };
      this.seen = new Set();
      this.guest = null;
      this.servers = await remote.iceServers(this.target.relay);
      if (this.readyState === 0) this.register();
    }

    register() {
      const address = this.target.relay.replace(/^http/i, "ws");
      const relay = new WebSocket(`${address}/ws/pc/${this.target.pc_id}`);
      this.relay = relay;
      relay.onopen = () => relay.send(JSON.stringify({ type: "register", claim: this.target.claim }));
      relay.onmessage = (event) => this.onHostMessage(event.data).catch(() => this.drop());
      relay.onclose = () => {
        if (this.readyState !== 0 || this.peer) return;
        // Sharing the link puts this page in the background and can cut the line: take it up again.
        this.hooks.onOffline();
        setTimeout(() => {
          if (this.readyState === 0 && !this.peer && this.relay === relay) this.register();
        }, 2000);
      };
    }

    tell(message) {
      try {
        this.relay.send(JSON.stringify(message));
      } catch {}
    }

    async onHostMessage(raw) {
      let msg;
      try {
        msg = JSON.parse(raw);
      } catch {
        return;
      }
      if (msg.type === "registered") this.hooks.onOnline();
      else if (msg.type === "error") this.finish(remote.CODES.busy, msg.code === "taken" ? "taken" : "replaced");
      else if (msg.type === "offer") await this.onOffer(msg);
      else if (msg.type === "peer_left" && this.guest === msg.from && !this.peer) {
        this.guest = null;
        this.hooks.onLeft();
      }
    }

    async onOffer(msg) {
      const from = String(msg.from || "");
      const deny = (reason) => this.tell({ to: from, type: "denied", reason });
      const { pc_id: id, key } = this.target;
      const nonce = String(msg.nonce || "");
      const sdp = String(msg.sdp || "");
      const print = remote.fingerprints(sdp);
      const expected = await remote.sign(key, ["phone-offer", id, nonce, print, "files"]);
      if (!print || nonce.length < 16 || this.seen.has(nonce) || !remote.sameText(msg.sig, expected)) {
        deny("key"); // The key cannot be guessed, and ending here would let a stranger close the screen.
        return;
      }
      this.seen.add(nonce);
      if (this.guest) {
        deny("busy");
        return;
      }
      this.guest = from;
      this.tell({ to: from, type: "waiting", seconds: 60 });
      this.guestName = String(msg.name || "").slice(0, 40) || "?";
      const accepted = await this.hooks.approve(this.guestName);
      if (this.readyState !== 0 || this.guest !== from) return; // Closed or gone meanwhile.
      if (!accepted) {
        this.guest = null;
        deny("rejected");
        return;
      }
      await this.answer(from, nonce, print, sdp);
    }

    async answer(from, nonce, print, sdp) {
      const peer = new RTCPeerConnection({ iceServers: this.servers });
      this.peer = peer;
      this.timeout = setTimeout(() => {
        if (this.readyState === 0) this.drop();
      }, 35000);
      peer.ondatachannel = (event) => this.useChannel(event.channel);
      peer.onconnectionstatechange = () => {
        if (peer.connectionState === "failed") this.drop();
      };
      await peer.setRemoteDescription({ type: "offer", sdp });
      await peer.setLocalDescription(await peer.createAnswer());
      await remote.waitForIce(peer, 4000);
      const answer = peer.localDescription.sdp;
      const sig = await remote.sign(
        this.target.key, ["phone-answer", this.target.pc_id, nonce, print, remote.fingerprints(answer)]);
      this.tell({ to: from, type: "answer", sdp: answer, sig });
    }

    drop() {
      this.finish(remote.CODES.failed, "failed");
    }
  }

  // ----- Moving things over an open link -----
  // Both sides are equal. Files go one after another; text goes at once.
  class Exchange {
    // socket: an open RemoteSocket. saver: where received files go. changed(): draw the list again.
    constructor(socket, saver, changed) {
      this.socket = socket;
      this.saver = saver;
      this.changed = changed;
      this.items = [];
      this.nextId = 1;
      this.sending = false;
      this.chain = Promise.resolve();
      socket.onmessage = (event) => {
        // Data and the messages around it are handled in the order they came.
        this.chain = this.chain.then(() => this.receive(event.data)).catch(() => {});
      };
    }

    get busy() {
      return this.items.some((item) => ["queued", "moving"].includes(item.state));
    }

    find(direction, id) {
      return this.items.find((item) => item.direction === direction && item.id === id);
    }

    tell(message) {
      this.socket.send(JSON.stringify(message));
    }

    update(item, state) {
      item.state = state;
      this.changed();
    }

    // ----- Sending -----
    sendText(text) {
      const value = String(text).slice(0, MAX_TEXT);
      if (!value.trim()) return;
      this.tell({ type: "p_text", text: value });
      this.items.unshift({ kind: "text", direction: "out", text: value, state: "done" });
      this.changed();
    }

    sendFiles(files) {
      for (const file of files) {
        const item = {
          kind: "file", direction: "out", id: this.nextId, name: file.name, size: file.size, file, moved: 0,
          state: file.size > MAX_FILE ? "too_big" : "queued",
        };
        this.nextId += 1;
        this.items.unshift(item);
      }
      this.changed();
      this.pump();
    }

    async pump() {
      if (this.sending) return;
      this.sending = true;
      try {
        for (;;) {
          const next = [...this.items].reverse().find((item) => item.direction === "out" && item.state === "queued");
          if (!next || this.socket.readyState !== 1) break;
          await this.sendOne(next).catch(() => {
            // The file can no longer be read, for example because it was removed.
            if (next.state === "moving") {
              this.tell({ type: "p_cancel", id: next.id });
              this.update(next, "failed");
            }
          });
        }
      } finally {
        this.sending = false;
      }
    }

    async sendOne(item) {
      this.update(item, "moving");
      this.tell({ type: "p_file", id: item.id, name: item.name, size: item.size });
      const header = new Uint8Array(8);
      header.set([0x44, 0x4c, 0x50, 0x31]); // "DLP1"
      new DataView(header.buffer).setUint32(4, item.id);
      let offset = 0;
      while (offset < item.size) {
        const data = new Uint8Array(await item.file.slice(offset, offset + PIECE).arrayBuffer());
        if (!data.length) throw new Error("gone");
        while (offset - item.moved > WINDOW || this.socket.bufferedAmount > WINDOW) {
          await new Promise((resolve) => setTimeout(resolve, 25));
          if (item.state !== "moving" || this.socket.readyState !== 1) return;
        }
        if (item.state !== "moving" || this.socket.readyState !== 1) return;
        const packet = new Uint8Array(8 + data.length);
        packet.set(header);
        packet.set(data, 8);
        this.socket.send(packet);
        offset += data.length;
      }
      this.tell({ type: "p_end", id: item.id });
      // The next file starts once this one is safely written over there.
      while (item.state === "moving" && this.socket.readyState === 1) {
        await new Promise((resolve) => setTimeout(resolve, 25));
      }
    }

    cancel(item) {
      if (!["queued", "moving"].includes(item.state)) return;
      if (item.state === "moving") this.tell({ type: item.direction === "out" ? "p_cancel" : "p_refuse", id: item.id });
      if (item.direction === "in") this.saver.abort(item);
      this.update(item, "cancelled");
    }

    // ----- Receiving -----
    async receive(data) {
      if (typeof data !== "string") {
        await this.receiveData(new Uint8Array(await data.arrayBuffer()));
        return;
      }
      let msg;
      try {
        msg = JSON.parse(data);
      } catch {
        return;
      }
      if (!msg || typeof msg !== "object") return;
      const mine = this.find("out", msg.id);
      const theirs = this.find("in", msg.id);
      if (msg.type === "p_hello" && typeof msg.name === "string") {
        if (this.onName) this.onName(msg.name.slice(0, 40));
      } else if (msg.type === "p_text" && typeof msg.text === "string" && msg.text.trim()) {
        this.items.unshift({ kind: "text", direction: "in", text: msg.text.slice(0, MAX_TEXT), state: "done" });
        const texts = this.items.filter((item) => item.kind === "text");
        if (texts.length > MAX_TEXTS) this.items.splice(this.items.indexOf(texts.pop()), 1);
        this.changed();
      } else if (msg.type === "p_file") {
        if (!theirs) await this.startFile(msg);
      } else if (msg.type === "p_end" && theirs && theirs.state === "moving") {
        await this.endFile(theirs);
      } else if (msg.type === "p_cancel" && theirs && theirs.state === "moving") {
        this.saver.abort(theirs);
        this.update(theirs, "cancelled");
      } else if (msg.type === "p_got" && mine && mine.state === "moving") {
        mine.moved = Math.min(mine.size, Math.max(mine.moved, Number(msg.bytes) || 0));
        this.changed();
      } else if (msg.type === "p_saved" && mine && mine.state === "moving") {
        mine.moved = mine.size;
        mine.file = null;
        this.update(mine, "done");
      } else if (msg.type === "p_refuse" && mine && mine.state === "moving") {
        const state = { too_big: "too_big", io: "failed" }[msg.reason] || "cancelled";
        this.update(mine, state);
      }
    }

    async startFile(msg) {
      const size = Number(msg.size);
      if (!Number.isInteger(msg.id) || msg.id < 1 || !Number.isSafeInteger(size) || size < 0) return;
      const item = {
        kind: "file", direction: "in", id: msg.id, name: String(msg.name || "file").slice(0, 180), size,
        moved: 0, reported: 0, state: "moving",
      };
      if (size > this.saver.limit - (this.saver.held || 0)) {
        this.tell({ type: "p_refuse", id: item.id, reason: "too_big" });
        return;
      }
      // DeskLink sends one file after the other; anything else is not DeskLink.
      const arrived = this.items.filter((other) => other.kind === "file" && other.direction === "in");
      if (arrived.length >= MAX_FILES || arrived.some((other) => other.state === "moving")) {
        this.tell({ type: "p_refuse", id: item.id, reason: "io" });
        return;
      }
      this.items.unshift(item);
      this.changed();
      try {
        await this.saver.start(item);
      } catch {
        this.refuse(item);
      }
    }

    refuse(item) {
      this.tell({ type: "p_refuse", id: item.id, reason: "io" });
      this.saver.abort(item);
      this.update(item, "failed");
    }

    async receiveData(bytes) {
      if (bytes.length < 8 || String.fromCharCode(...bytes.subarray(0, 4)) !== "DLP1") return;
      const id = new DataView(bytes.buffer, bytes.byteOffset).getUint32(4);
      const item = this.find("in", id);
      if (!item || item.state !== "moving") return;
      const data = bytes.subarray(8);
      if (item.moved + data.length > item.size) {
        this.refuse(item); // More than was announced.
        return;
      }
      try {
        await this.saver.write(item, data);
      } catch {
        this.refuse(item);
        return;
      }
      item.moved += data.length;
      if (item.moved - item.reported >= REPORT) {
        item.reported = item.moved;
        this.tell({ type: "p_got", id, bytes: item.moved });
      }
      this.changed();
    }

    async endFile(item) {
      try {
        if (item.moved !== item.size) throw new Error("short");
        await this.saver.end(item);
      } catch {
        this.refuse(item);
        return;
      }
      this.tell({ type: "p_saved", id: item.id });
      this.update(item, "done");
    }

    // The link is gone: nothing that was on its way will arrive.
    stop() {
      for (const item of this.items) {
        if (!["queued", "moving"].includes(item.state)) continue;
        if (item.direction === "in") this.saver.abort(item);
        item.state = "failed";
      }
      this.changed();
    }
  }

  // ----- Where received files go -----
  function base64(bytes) {
    let binary = "";
    for (let i = 0; i < bytes.length; i += 0x8000) {
      binary += String.fromCharCode.apply(null, bytes.subarray(i, i + 0x8000));
    }
    return btoa(binary);
  }

  // In the app: straight into the phone's Downloads.
  function nativeSaver(native, platform) {
    return {
      limit: MAX_FILE,
      async start(item) {
        item.save = (await native.saveStart({ name: item.name, size: item.size })).id;
      },
      write: (item, data) => native.saveChunk({ id: item.save, data: base64(data) }),
      async end(item) {
        await native.saveEnd({ id: item.save });
        item.place = platform === "ios" ? "DeskLink › Downloads" : "Downloads › DeskLink";
      },
      abort(item) {
        if (item.save) native.saveAbort({ id: item.save }).catch(() => {});
      },
    };
  }

  // In a browser: kept until the person taps Save.
  function memorySaver() {
    return {
      limit: MAX_IN_MEMORY,
      held: 0, // Together, all files waiting to be saved fit in the limit.
      async start(item) {
        item.parts = [];
      },
      async write(item, data) {
        item.parts.push(data.slice());
      },
      async end(item) {
        item.url = URL.createObjectURL(new Blob(item.parts));
        this.held += item.size;
        item.parts = null;
      },
      abort(item) {
        item.parts = null;
      },
    };
  }

  window.DeskLinkPhoneLink = {
    TEXT, HostSocket, Exchange, identity, randomKey, linkFor, parseLink, nativeSaver, memorySaver,
  };
})();
