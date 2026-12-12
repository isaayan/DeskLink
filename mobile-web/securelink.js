// End-to-end encryption for connections to a computer on the same network.
//
// The PIN never crosses the network: phone and computer run SPAKE2 on P-256 with it
// and get the same fresh key only if both know the PIN. Everything after that is
// encrypted with ChaCha20 and sealed with HMAC-SHA256, numbered so nothing can be
// replayed, dropped or reordered unnoticed.
//
// Pages served by the computer over http have no crypto.subtle, so everything here is
// plain JavaScript. pc-server/securelink.py is the computer's half: keep them in step.
(function () {
  "use strict";

  // ----- SHA-256, HMAC, HKDF -----
  const K256 = new Uint32Array([
    0x428a2f98, 0x71374491, 0xb5c0fbcf, 0xe9b5dba5, 0x3956c25b, 0x59f111f1, 0x923f82a4, 0xab1c5ed5,
    0xd807aa98, 0x12835b01, 0x243185be, 0x550c7dc3, 0x72be5d74, 0x80deb1fe, 0x9bdc06a7, 0xc19bf174,
    0xe49b69c1, 0xefbe4786, 0x0fc19dc6, 0x240ca1cc, 0x2de92c6f, 0x4a7484aa, 0x5cb0a9dc, 0x76f988da,
    0x983e5152, 0xa831c66d, 0xb00327c8, 0xbf597fc7, 0xc6e00bf3, 0xd5a79147, 0x06ca6351, 0x14292967,
    0x27b70a85, 0x2e1b2138, 0x4d2c6dfc, 0x53380d13, 0x650a7354, 0x766a0abb, 0x81c2c92e, 0x92722c85,
    0xa2bfe8a1, 0xa81a664b, 0xc24b8b70, 0xc76c51a3, 0xd192e819, 0xd6990624, 0xf40e3585, 0x106aa070,
    0x19a4c116, 0x1e376c08, 0x2748774c, 0x34b0bcb5, 0x391c0cb3, 0x4ed8aa4a, 0x5b9cca4f, 0x682e6ff3,
    0x748f82ee, 0x78a5636f, 0x84c87814, 0x8cc70208, 0x90befffa, 0xa4506ceb, 0xbef9a3f7, 0xc67178f2,
  ]);

  function concat(...parts) {
    let length = 0;
    for (const part of parts) length += part.length;
    const out = new Uint8Array(length);
    let at = 0;
    for (const part of parts) {
      out.set(part, at);
      at += part.length;
    }
    return out;
  }

  function sha256(data) {
    const bitLength = data.length * 8;
    const padded = new Uint8Array(((data.length + 9 + 63) >> 6) << 6);
    padded.set(data);
    padded[data.length] = 0x80;
    const view = new DataView(padded.buffer);
    view.setUint32(padded.length - 8, Math.floor(bitLength / 0x100000000));
    view.setUint32(padded.length - 4, bitLength >>> 0);
    const h = new Uint32Array([
      0x6a09e667, 0xbb67ae85, 0x3c6ef372, 0xa54ff53a, 0x510e527f, 0x9b05688c, 0x1f83d9ab, 0x5be0cd19,
    ]);
    const w = new Uint32Array(64);
    for (let offset = 0; offset < padded.length; offset += 64) {
      for (let i = 0; i < 16; i++) w[i] = view.getUint32(offset + i * 4);
      for (let i = 16; i < 64; i++) {
        const a = w[i - 15], b = w[i - 2];
        const s0 = ((a >>> 7) | (a << 25)) ^ ((a >>> 18) | (a << 14)) ^ (a >>> 3);
        const s1 = ((b >>> 17) | (b << 15)) ^ ((b >>> 19) | (b << 13)) ^ (b >>> 10);
        w[i] = (w[i - 16] + s0 + w[i - 7] + s1) | 0;
      }
      let a = h[0], b = h[1], c = h[2], d = h[3], e = h[4], f = h[5], g = h[6], k = h[7];
      for (let i = 0; i < 64; i++) {
        const S1 = ((e >>> 6) | (e << 26)) ^ ((e >>> 11) | (e << 21)) ^ ((e >>> 25) | (e << 7));
        const t1 = (k + S1 + ((e & f) ^ (~e & g)) + K256[i] + w[i]) | 0;
        const S0 = ((a >>> 2) | (a << 30)) ^ ((a >>> 13) | (a << 19)) ^ ((a >>> 22) | (a << 10));
        const t2 = (S0 + ((a & b) ^ (a & c) ^ (b & c))) | 0;
        k = g; g = f; f = e; e = (d + t1) | 0;
        d = c; c = b; b = a; a = (t1 + t2) | 0;
      }
      h[0] += a; h[1] += b; h[2] += c; h[3] += d; h[4] += e; h[5] += f; h[6] += g; h[7] += k;
    }
    const out = new Uint8Array(32);
    const outView = new DataView(out.buffer);
    for (let i = 0; i < 8; i++) outView.setUint32(i * 4, h[i]);
    return out;
  }

  function hmac(key, ...parts) {
    const block = new Uint8Array(64);
    block.set(key.length > 64 ? sha256(key) : key);
    const inner = block.map((x) => x ^ 0x36);
    const outer = block.map((x) => x ^ 0x5c);
    return sha256(concat(outer, sha256(concat(inner, ...parts))));
  }

  function hkdf(material, info, length) {
    const prk = hmac(new Uint8Array(32), material);
    const out = new Uint8Array(length);
    let block = new Uint8Array(0);
    for (let at = 0, counter = 1; at < length; at += 32, counter++) {
      block = hmac(prk, block, info, new Uint8Array([counter]));
      out.set(block.subarray(0, Math.min(32, length - at)), at);
    }
    return out;
  }

  function sameBytes(a, b) {
    if (a.length !== b.length) return false;
    let diff = 0;
    for (let i = 0; i < a.length; i++) diff |= a[i] ^ b[i];
    return diff === 0;
  }

  // ----- ChaCha20 (RFC 8439, block counter from 0) -----
  const LITTLE_ENDIAN = new Uint8Array(new Uint32Array([1]).buffer)[0] === 1;

  function chacha20(key, nonce, data) {
    const kv = new DataView(key.buffer, key.byteOffset, 32);
    const nv = new DataView(nonce.buffer, nonce.byteOffset, 12);
    const k0 = (kv.getUint32(0, true) | 0), k1 = (kv.getUint32(4, true) | 0), k2 = (kv.getUint32(8, true) | 0);
    const k3 = (kv.getUint32(12, true) | 0), k4 = (kv.getUint32(16, true) | 0), k5 = (kv.getUint32(20, true) | 0);
    const k6 = (kv.getUint32(24, true) | 0), k7 = (kv.getUint32(28, true) | 0);
    const n0 = (nv.getUint32(0, true) | 0), n1 = (nv.getUint32(4, true) | 0), n2 = (nv.getUint32(8, true) | 0);
    const blocks = Math.ceil(data.length / 64);
    const out = new Uint8Array(blocks * 64);
    out.set(data);
    const words = new Uint32Array(out.buffer);
    const block = new Uint32Array(16);
    for (let n = 0; n < blocks; n++) {
      let x0 = 0x61707865, x1 = 0x3320646e, x2 = 0x79622d32, x3 = 0x6b206574;
      let x4 = k0, x5 = k1, x6 = k2, x7 = k3, x8 = k4, x9 = k5, x10 = k6, x11 = k7;
      let x12 = n, x13 = n0, x14 = n1, x15 = n2;
      for (let round = 0; round < 10; round++) {
        x0 = (x0 + x4) | 0; x12 ^= x0; x12 = (x12 << 16) | (x12 >>> 16);
        x8 = (x8 + x12) | 0; x4 ^= x8; x4 = (x4 << 12) | (x4 >>> 20);
        x0 = (x0 + x4) | 0; x12 ^= x0; x12 = (x12 << 8) | (x12 >>> 24);
        x8 = (x8 + x12) | 0; x4 ^= x8; x4 = (x4 << 7) | (x4 >>> 25);
        x1 = (x1 + x5) | 0; x13 ^= x1; x13 = (x13 << 16) | (x13 >>> 16);
        x9 = (x9 + x13) | 0; x5 ^= x9; x5 = (x5 << 12) | (x5 >>> 20);
        x1 = (x1 + x5) | 0; x13 ^= x1; x13 = (x13 << 8) | (x13 >>> 24);
        x9 = (x9 + x13) | 0; x5 ^= x9; x5 = (x5 << 7) | (x5 >>> 25);
        x2 = (x2 + x6) | 0; x14 ^= x2; x14 = (x14 << 16) | (x14 >>> 16);
        x10 = (x10 + x14) | 0; x6 ^= x10; x6 = (x6 << 12) | (x6 >>> 20);
        x2 = (x2 + x6) | 0; x14 ^= x2; x14 = (x14 << 8) | (x14 >>> 24);
        x10 = (x10 + x14) | 0; x6 ^= x10; x6 = (x6 << 7) | (x6 >>> 25);
        x3 = (x3 + x7) | 0; x15 ^= x3; x15 = (x15 << 16) | (x15 >>> 16);
        x11 = (x11 + x15) | 0; x7 ^= x11; x7 = (x7 << 12) | (x7 >>> 20);
        x3 = (x3 + x7) | 0; x15 ^= x3; x15 = (x15 << 8) | (x15 >>> 24);
        x11 = (x11 + x15) | 0; x7 ^= x11; x7 = (x7 << 7) | (x7 >>> 25);
        x0 = (x0 + x5) | 0; x15 ^= x0; x15 = (x15 << 16) | (x15 >>> 16);
        x10 = (x10 + x15) | 0; x5 ^= x10; x5 = (x5 << 12) | (x5 >>> 20);
        x0 = (x0 + x5) | 0; x15 ^= x0; x15 = (x15 << 8) | (x15 >>> 24);
        x10 = (x10 + x15) | 0; x5 ^= x10; x5 = (x5 << 7) | (x5 >>> 25);
        x1 = (x1 + x6) | 0; x12 ^= x1; x12 = (x12 << 16) | (x12 >>> 16);
        x11 = (x11 + x12) | 0; x6 ^= x11; x6 = (x6 << 12) | (x6 >>> 20);
        x1 = (x1 + x6) | 0; x12 ^= x1; x12 = (x12 << 8) | (x12 >>> 24);
        x11 = (x11 + x12) | 0; x6 ^= x11; x6 = (x6 << 7) | (x6 >>> 25);
        x2 = (x2 + x7) | 0; x13 ^= x2; x13 = (x13 << 16) | (x13 >>> 16);
        x8 = (x8 + x13) | 0; x7 ^= x8; x7 = (x7 << 12) | (x7 >>> 20);
        x2 = (x2 + x7) | 0; x13 ^= x2; x13 = (x13 << 8) | (x13 >>> 24);
        x8 = (x8 + x13) | 0; x7 ^= x8; x7 = (x7 << 7) | (x7 >>> 25);
        x3 = (x3 + x4) | 0; x14 ^= x3; x14 = (x14 << 16) | (x14 >>> 16);
        x9 = (x9 + x14) | 0; x4 ^= x9; x4 = (x4 << 12) | (x4 >>> 20);
        x3 = (x3 + x4) | 0; x14 ^= x3; x14 = (x14 << 8) | (x14 >>> 24);
        x9 = (x9 + x14) | 0; x4 ^= x9; x4 = (x4 << 7) | (x4 >>> 25);
      }
      block[0] = (x0 + 0x61707865) | 0; block[1] = (x1 + 0x3320646e) | 0; block[2] = (x2 + 0x79622d32) | 0;
      block[3] = (x3 + 0x6b206574) | 0; block[4] = (x4 + k0) | 0; block[5] = (x5 + k1) | 0; block[6] = (x6 + k2) | 0;
      block[7] = (x7 + k3) | 0; block[8] = (x8 + k4) | 0; block[9] = (x9 + k5) | 0; block[10] = (x10 + k6) | 0;
      block[11] = (x11 + k7) | 0; block[12] = (x12 + n) | 0; block[13] = (x13 + n0) | 0; block[14] = (x14 + n1) | 0;
      block[15] = (x15 + n2) | 0;
      const at = n * 16;
      if (LITTLE_ENDIAN) {
        for (let i = 0; i < 16; i++) words[at + i] ^= block[i];
      } else {
        for (let i = 0; i < 16; i++) {
          const v = block[i];
          for (let j = 0; j < 4; j++) out[(at + i) * 4 + j] ^= (v >>> (8 * j)) & 0xff;
        }
      }
    }
    return out.subarray(0, data.length);
  }

  // ----- P-256 -----
  const P = BigInt("0xffffffff00000001000000000000000000000000ffffffffffffffffffffffff");
  const N = BigInt("0xffffffff00000000ffffffffffffffffbce6faada7179e84f3b9cac2fc632551");
  const B = BigInt("0x5ac635d8aa3a93e7b3ebbd55769886bc651d06b0cc53b0f63bce3c3e27d2604b");
  const G = [
    BigInt("0x6b17d1f2e12c4247f8bce6e563a440f277037d812deb33a0f4a13945d898c296"),
    BigInt("0x4fe342e2fe1a7f9b8ee7eb4a7c0f9e162bce33576b315ececbb6406837bf51f5"),
  ];
  const INFINITY = [1n, 1n, 0n];
  const mod = (a, m = P) => {
    const r = a % m;
    return r < 0n ? r + m : r;
  };

  function powMod(base, exp, m) {
    let result = 1n;
    base = mod(base, m);
    while (exp > 0n) {
      if (exp & 1n) result = (result * base) % m;
      base = (base * base) % m;
      exp >>= 1n;
    }
    return result;
  }

  function onCurve([x, y]) {
    return x >= 0n && x < P && y >= 0n && y < P && mod(y * y - (x * x * x - 3n * x + B)) === 0n;
  }

  function jDouble([x, y, z]) {
    if (z === 0n || y === 0n) return INFINITY;
    const yy = (y * y) % P;
    const s = (4n * x * yy) % P;
    const zz = (z * z) % P;
    const m = mod(3n * (x - zz) * (x + zz));
    const x3 = mod(m * m - 2n * s);
    const y3 = mod(m * (s - x3) - 8n * yy * yy);
    return [x3, y3, (2n * y * z) % P];
  }

  function jAdd(p1, p2) {
    if (p1[2] === 0n) return p2;
    if (p2[2] === 0n) return p1;
    const [x1, y1, z1] = p1;
    const [x2, y2, z2] = p2;
    const z1z1 = (z1 * z1) % P, z2z2 = (z2 * z2) % P;
    const u1 = (x1 * z2z2) % P, u2 = (x2 * z1z1) % P;
    const s1 = (y1 * z2 * z2z2) % P, s2 = (y2 * z1 * z1z1) % P;
    const h = mod(u2 - u1), r = mod(s2 - s1);
    if (h === 0n) return r === 0n ? jDouble(p1) : INFINITY;
    const hh = (h * h) % P;
    const hhh = (h * hh) % P;
    const v = (u1 * hh) % P;
    const x3 = mod(r * r - hhh - 2n * v);
    const y3 = mod(r * (v - x3) - s1 * hhh);
    return [x3, y3, (z1 * z2 * h) % P];
  }

  function affine([x, y, z]) {
    if (z === 0n) return null;
    const zi = powMod(z, P - 2n, P);
    const zi2 = (zi * zi) % P;
    return [(x * zi2) % P, (((y * zi2) % P) * zi) % P];
  }

  function multiply(k, point) {
    let result = INFINITY;
    const base = [point[0], point[1], 1n];
    for (const bit of mod(k, N).toString(2)) {
      result = jDouble(result);
      if (bit === "1") result = jAdd(result, base);
    }
    return affine(result);
  }

  const add = (a, b) => affine(jAdd([a[0], a[1], 1n], [b[0], b[1], 1n]));
  const negate = ([x, y]) => [x, mod(-y)];

  function toBytes(n, length = 32) {
    const out = new Uint8Array(length);
    for (let i = length - 1; i >= 0; i--) {
      out[i] = Number(n & 0xffn);
      n >>= 8n;
    }
    return out;
  }

  function toBigInt(bytes) {
    let n = 0n;
    for (const b of bytes) n = (n << 8n) | BigInt(b);
    return n;
  }

  const text = (s) => new TextEncoder().encode(s);

  function pointFromLabel(label) {
    for (let i = 0; i < 256; i++) {
      const x = mod(toBigInt(sha256(concat(text(label), new Uint8Array([i])))));
      const rhs = mod(x * x * x - 3n * x + B);
      const y = powMod(rhs, (P + 1n) / 4n, P);
      if ((y * y) % P === rhs) return [x, y % 2n === 0n ? y : P - y];
    }
    throw new Error("no point found");
  }

  const M = pointFromLabel("DeskLink SPAKE2 M");
  const NP = pointFromLabel("DeskLink SPAKE2 N");

  const encode = ([x, y]) => concat(new Uint8Array([4]), toBytes(x), toBytes(y));

  function decode(bytes) {
    if (bytes.length !== 65 || bytes[0] !== 4) throw new Error("bad point");
    const point = [toBigInt(bytes.subarray(1, 33)), toBigInt(bytes.subarray(33))];
    if (!onCurve(point)) throw new Error("bad point");
    return point;
  }

  function randomScalar() {
    for (;;) {
      const bytes = new Uint8Array(32);
      globalThis.crypto.getRandomValues(bytes);
      const k = toBigInt(bytes);
      if (k > 0n && k < N) return k;
    }
  }

  function framed(...parts) {
    const pieces = [];
    for (const part of parts) {
      const length = new Uint8Array(4);
      new DataView(length.buffer).setUint32(0, part.length);
      pieces.push(length, part);
    }
    return concat(...pieces);
  }

  // What the phone keeps instead of the PIN: the number the handshake needs.
  function pinKey(pin) {
    return hex(toBytes(mod(toBigInt(sha256(concat(text("DeskLink PIN v1\0"), text(pin)))), N)));
  }

  // The phone's side of the handshake: pin is the PIN or { key } from pinKey.
  // secret is only passed in by tests.
  function startHandshake(pin, secret) {
    const key = typeof pin === "object" && pin ? String(pin.key || "") : pinKey(String(pin || ""));
    const w = mod(toBigInt(fromHex(key)), N);
    const x = secret || randomScalar();
    const message = encode(add(multiply(x, G), multiply(w, M)));
    return {
      message,
      finish(theirs) {
        const unmasked = add(decode(theirs), negate(multiply(w, NP)));
        const shared = unmasked && multiply(x, unmasked);
        if (!shared) throw new Error("bad point");
        const transcript = framed(text("DeskLink SPAKE2 v1"), message, theirs, encode(shared), toBytes(w));
        const material = hkdf(sha256(transcript), text("DeskLink keys v1"), 192);
        const part = (i) => material.slice(i * 32, i * 32 + 32);
        return {
          toPc: [part(0), part(1)],
          toPhone: [part(2), part(3)],
          phoneProof: hmac(part(4), text("phone")),
          pcProof: hmac(part(5), text("computer")),
        };
      },
    };
  }

  class Channel {
    constructor(send, receive) {
      this.sendKeys = send;
      this.receiveKeys = receive;
      this.sent = 0;
      this.received = 0;
    }

    static nonce(count) {
      const nonce = new Uint8Array(12);
      const view = new DataView(nonce.buffer);
      view.setUint32(4, Math.floor(count / 0x100000000));
      view.setUint32(8, count >>> 0);
      return nonce;
    }

    seal(kind, payload) {
      const nonce = Channel.nonce(this.sent++);
      const plain = new Uint8Array(payload.length + 1);
      plain[0] = kind;
      plain.set(payload, 1);
      const sealed = chacha20(this.sendKeys[0], nonce, plain);
      return concat(sealed, hmac(this.sendKeys[1], nonce, sealed).subarray(0, 16));
    }

    open(packet) {
      if (packet.length < 17) throw new Error("short packet");
      const nonce = Channel.nonce(this.received);
      const sealed = packet.subarray(0, packet.length - 16);
      const tag = packet.subarray(packet.length - 16);
      if (!sameBytes(tag, hmac(this.receiveKeys[1], nonce, sealed).subarray(0, 16))) {
        throw new Error("bad packet");
      }
      this.received++;
      const plain = chacha20(this.receiveKeys[0], nonce, sealed);
      if (plain[0] > 1) throw new Error("bad packet");
      return [plain[0], plain.subarray(1)];
    }
  }

  const hex = (bytes) => Array.from(bytes, (b) => b.toString(16).padStart(2, "0")).join("");
  function fromHex(value) {
    if (typeof value !== "string" || !/^([0-9a-f]{2})*$/i.test(value)) throw new Error("bad hex");
    return Uint8Array.from(value.match(/../g) || [], (pair) => parseInt(pair, 16));
  }

  // A WebSocket look-alike: it opens once the PIN is proven, and encrypts all traffic.
  class SecureSocket {
    constructor(url, pin) {
      this.readyState = 0;
      this.binaryType = "blob";
      this.onopen = null;
      this.onmessage = null;
      this.onclose = null;
      this.onerror = null;
      this.closed = false;
      this.socket = new WebSocket(url);
      this.socket.binaryType = "arraybuffer";
      this.socket.onmessage = (event) => this.received(event.data, pin);
      this.socket.onclose = (event) => this.finish(event.code, event.reason);
      this.socket.onerror = () => this.onerror && this.onerror();
      this.socket.onopen = () => {
        // Let the page paint "connecting" before the curve math runs.
        setTimeout(() => {
          try {
            this.handshake = startHandshake(pin);
            this.socket.send(JSON.stringify({ type: "spake", t: hex(this.handshake.message) }));
          } catch {
            this.close();
          }
        }, 0);
      };
    }

    get bufferedAmount() {
      return this.socket.bufferedAmount;
    }

    received(data) {
      if (this.closed) return;
      try {
        if (this.readyState === 0) {
          this.answer(JSON.parse(data));
          return;
        }
        const [kind, payload] = this.channel.open(new Uint8Array(data));
        const message = kind === 0
          ? new TextDecoder().decode(payload)
          : this.binaryType === "blob" ? new Blob([payload]) : payload.slice().buffer;
        if (this.onmessage) this.onmessage({ data: message });
      } catch {
        // Anything that does not decrypt was not sent by the computer.
        this.socket.close(1008);
        this.finish(1008, "bad packet");
      }
    }

    answer(msg) {
      if (!this.handshake || msg.type !== "spake") throw new Error("unexpected");
      const keys = this.handshake.finish(fromHex(msg.s));
      if (!sameBytes(fromHex(msg.confirm), keys.pcProof)) {
        // Wrong PIN, or something pretending to be the computer: tell it nothing, and
        // stop as for a wrong PIN, so the app does not retry on its own.
        this.socket.close();
        this.finish(4001, "Invalid PIN");
        return;
      }
      this.socket.send(JSON.stringify({ type: "confirm", confirm: hex(keys.phoneProof) }));
      this.channel = new Channel(keys.toPc, keys.toPhone);
      this.readyState = 1;
      if (this.onopen) this.onopen();
    }

    send(data) {
      if (this.readyState !== 1) return;
      const packet = typeof data === "string"
        ? this.channel.seal(0, text(data))
        : this.channel.seal(1, data instanceof Uint8Array ? data : new Uint8Array(data));
      this.socket.send(packet);
    }

    close() {
      try { this.socket.close(); } catch {}
      this.finish(1000, "closed");
    }

    finish(code, reason) {
      if (this.readyState === 3) return;
      this.closed = true;
      this.readyState = 3;
      if (this.onclose) this.onclose({ code, reason });
    }
  }

  const api = { SecureSocket, startHandshake, pinKey, Channel, sha256, hmac, hkdf, chacha20, multiply, G, M, NP, hex, fromHex };
  if (typeof module !== "undefined" && module.exports) module.exports = api;
  else if (!window.DeskLinkSecure) window.DeskLinkSecure = api; // The site demo brings its own.
})();
