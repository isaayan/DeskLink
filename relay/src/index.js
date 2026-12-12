// DeskLink relay on Cloudflare Workers.
//
// Computers and phones meet here, swap a few connection messages, then talk
// directly over an encrypted WebRTC channel. Both ends sign what they send
// with a secret this relay never sees, so it cannot read or take over a
// session. Each computer id gets its own Durable Object ("room").
//
// Optional secrets (wrangler secret put ...), for networks where a direct
// connection is impossible:
//   TURN_KEY_ID, TURN_KEY_API_TOKEN   Cloudflare Realtime TURN key
//   TURN_ACCOUNT_ID, TURN_USAGE_TOKEN The account, and a token with only
//                                     "Account Analytics: Read", so TURN stops
//                                     before the free monthly allowance runs out.
// Without the last two no TURN is handed out at all: nothing can cost money.

import { DurableObject } from "cloudflare:workers";

const MAX_MESSAGE = 64 * 1024;
const MAX_PHONES = 16;
const MAX_PHONES_PER_IP = 4;
const MAX_WAITING_PCS = 3;
const PC_REGISTER_MS = 10 * 1000; // a computer registers at once; idle sockets are dropped
const PHONE_STALE_MS = 3 * 60 * 1000; // a phone leaves once connected; older ones make room
const ICE_REQUESTS_PER_MINUTE = 30;
const TURN_TTL = 3600; // seconds a TURN login stays valid
const TURN_REUSE = 15 * 60 * 1000; // hand the same login out for 15 minutes
const TURN_MONTHLY_LIMIT = 900 * 1e9; // bytes; Cloudflare includes 1,000 GB a month
const TURN_USAGE_CHECK = 10 * 60 * 1000; // look at this month's usage this often
const MESSAGES_PER_MINUTE = 120;
const ID_PATTERN = /^[1-9]\d{8}$/;
const STUN = ["stun:stun.cloudflare.com:3478", "stun:stun.l.google.com:19302"];
const CORS = { "Access-Control-Allow-Origin": "*", "Access-Control-Allow-Methods": "GET" };

function json(data, status = 200) {
  return new Response(JSON.stringify(data), {
    status,
    headers: { "Content-Type": "application/json", "Cache-Control": "no-store", ...CORS },
  });
}

// TURN logins cost money to create, so one is shared for a while instead of
// minting a new one for every request.
let turnCache = { at: 0, servers: [] };
const iceRequests = new Map();

function iceAllowed(ip) {
  const now = Date.now();
  if (iceRequests.size > 5000) iceRequests.clear();
  const times = (iceRequests.get(ip) || []).filter((t) => now - t < 60000);
  times.push(now);
  iceRequests.set(ip, times);
  return times.length <= ICE_REQUESTS_PER_MINUTE;
}

// This month's TURN traffic, in and out, from Cloudflare's analytics.
let usageCache = { at: 0, allowed: false };

async function turnAllowed(env) {
  if (!env.TURN_ACCOUNT_ID || !env.TURN_USAGE_TOKEN || !/^[0-9a-f]{32}$/.test(env.TURN_ACCOUNT_ID)) {
    return false; // Without a way to watch the usage, never risk paying for it.
  }
  if (Date.now() - usageCache.at < TURN_USAGE_CHECK) return usageCache.allowed;
  const today = new Date().toISOString().slice(0, 10);
  const query = `{ viewer { accounts(filter: { accountTag: "${env.TURN_ACCOUNT_ID}" }) {
    callsTurnUsageAdaptiveGroups(limit: 1, filter: { date_geq: "${today.slice(0, 8)}01", date_leq: "${today}" }) {
      sum { egressBytes ingressBytes } } } } }`;
  let allowed = false;
  try {
    const response = await fetch("https://api.cloudflare.com/client/v4/graphql", {
      method: "POST",
      headers: { Authorization: `Bearer ${env.TURN_USAGE_TOKEN}`, "Content-Type": "application/json" },
      body: JSON.stringify({ query }),
    });
    const data = await response.json();
    const account = data?.data?.viewer?.accounts?.[0];
    if (!response.ok || data.errors?.length || !account) {
      console.log("TURN usage check failed; TURN stays off", response.status, JSON.stringify(data.errors || []).slice(0, 300));
    } else {
      const sum = account.callsTurnUsageAdaptiveGroups?.[0]?.sum || {};
      const used = (sum.egressBytes || 0) + (sum.ingressBytes || 0);
      allowed = used < TURN_MONTHLY_LIMIT;
      if (!allowed) console.log("TURN monthly limit reached; TURN stays off until next month", used);
    }
  } catch (error) {
    console.log("TURN usage check failed; TURN stays off", String(error).slice(0, 200));
  }
  usageCache = { at: Date.now(), allowed };
  return allowed;
}

async function iceServers(env) {
  const servers = [{ urls: STUN }];
  if (!env.TURN_KEY_ID || !env.TURN_KEY_API_TOKEN) return servers;
  if (!(await turnAllowed(env))) return servers;
  if (Date.now() - turnCache.at < TURN_REUSE) return [...servers, ...turnCache.servers];
  try {
    const response = await fetch(
      `https://rtc.live.cloudflare.com/v1/turn/keys/${env.TURN_KEY_ID}/credentials/generate-ice-servers`,
      {
        method: "POST",
        headers: {
          Authorization: `Bearer ${env.TURN_KEY_API_TOKEN}`,
          "Content-Type": "application/json",
        },
        body: JSON.stringify({ ttl: TURN_TTL }),
      },
    );
    if (!response.ok) {
      console.log("TURN login request refused", response.status, (await response.text()).slice(0, 200));
      return servers;
    }
    const data = await response.json();
    const found = Array.isArray(data.iceServers) ? data.iceServers : [data.iceServers];
    const turn = found.filter((server) => server && server.urls && server.username);
    turnCache = { at: Date.now(), servers: turn };
    servers.push(...turn);
  } catch (error) {
    console.log("TURN login request failed", String(error).slice(0, 200));
  }
  return servers;
}

async function sha256(text) {
  const digest = await crypto.subtle.digest("SHA-256", new TextEncoder().encode(text));
  return [...new Uint8Array(digest)].map((b) => b.toString(16).padStart(2, "0")).join("");
}

function sameText(a, b) {
  if (a.length !== b.length) return false;
  let diff = 0;
  for (let i = 0; i < a.length; i += 1) diff |= a.charCodeAt(i) ^ b.charCodeAt(i);
  return diff === 0;
}

function phoneOffer(message) {
  const text = (value, max) => typeof value === "string" && value.length <= max;
  if (message.type !== "offer" || !text(message.sdp, 60000) || !text(message.nonce, 64) || !text(message.sig, 128)) {
    return null;
  }
  const device = message.device === null || message.device === undefined ? null : message.device;
  if (device !== null && !text(device, 64)) return null;
  const name = text(message.name, 80) ? message.name : "";
  // "files" asks for a files-only connection; the phone signs it, so it cannot be changed here.
  const mode = message.mode === "files" ? "files" : "screen";
  return { type: "offer", sdp: message.sdp, nonce: message.nonce, sig: message.sig, device, name, mode };
}

// Cloudflare's rate limiter (wrangler.toml) caps requests per address before any room
// is woken, so a flood of fake requests costs almost nothing and reaches no computer.
async function overLimit(env, ip) {
  if (!env.LIMITER || !ip) return false;
  // One IPv6 home or phone gets a whole /64, so count the block, not each address.
  const key = ip.includes(":") ? ip.split(":").slice(0, 4).join(":") : ip;
  try {
    const { success } = await env.LIMITER.limit({ key });
    return !success;
  } catch {
    return false;
  }
}

export default {
  async fetch(request, env) {
    const url = new URL(request.url);
    if (request.method === "OPTIONS") return new Response(null, { headers: CORS });
    if (url.pathname !== "/" && (await overLimit(env, request.headers.get("CF-Connecting-IP") || ""))) {
      return json({ error: "busy" }, 429);
    }
    if (url.pathname === "/ice") {
      const ip = request.headers.get("CF-Connecting-IP") || "";
      if (!iceAllowed(ip)) return json({ error: "busy" }, 429);
      return json({ iceServers: await iceServers(env) });
    }
    if (url.pathname === "/ip") {
      // Lets a computer that reached us over IPv6 learn its IPv4 address too.
      const ip = request.headers.get("CF-Connecting-IP") || "";
      if (!iceAllowed(ip)) return json({ error: "busy" }, 429);
      return json({ ip });
    }
    if (url.pathname === "/") return json({ ok: true, service: "DeskLink relay" });

    const match = url.pathname.match(/^\/ws\/(pc|phone)\/(\d+)$/);
    if (!match || !ID_PATTERN.test(match[2])) return json({ error: "not_found" }, 404);
    if (request.headers.get("Upgrade") !== "websocket") return json({ error: "websocket_only" }, 426);
    const room = env.ROOMS.get(env.ROOMS.idFromName(match[2]));
    return room.fetch(request);
  },
};

export class Room extends DurableObject {
  constructor(ctx, env) {
    super(ctx, env);
    this.rates = new Map();
    this.dropped = new WeakSet();
  }

  async fetch(request) {
    const role = new URL(request.url).pathname.split("/")[2];
    const ip = request.headers.get("CF-Connecting-IP") || "";
    if (role === "phone") {
      // Sockets someone opened and left idle must not keep real phones out.
      if (this.sockets("phone").length >= MAX_PHONES) this.dropOldest("phone", PHONE_STALE_MS);
      const phones = this.sockets("phone");
      const fromHere = phones.filter((ws) => ws.deserializeAttachment()?.ip === ip).length;
      if (phones.length >= MAX_PHONES || fromHere >= MAX_PHONES_PER_IP) {
        return new Response("busy", { status: 429 });
      }
    } else {
      // A real computer registers at once. Idle sockets that never do are dropped,
      // and a newcomer always gets its turn, so nobody can keep the computer offline.
      const now = Date.now();
      for (const ws of this.waitingPcs()) {
        if (now - (ws.deserializeAttachment()?.at || 0) > PC_REGISTER_MS) this.drop(ws);
      }
      if (this.waitingPcs().length >= MAX_WAITING_PCS) this.dropOldest("pc", 0);
      if (this.waitingPcs().length >= MAX_WAITING_PCS) return new Response("busy", { status: 429 });
    }
    const pair = new WebSocketPair();
    const [client, server] = Object.values(pair);
    const sid = role === "phone" ? crypto.randomUUID().replaceAll("-", "").slice(0, 12) : "";
    // Tags survive hibernation, so the room still knows who is who.
    this.ctx.acceptWebSocket(server, role === "phone" ? ["phone", `sid:${sid}`] : ["pc"]);
    server.serializeAttachment({ role, sid, ip, at: Date.now() });
    if (role === "phone") {
      server.send(JSON.stringify({ type: "pc_status", online: this.pc() !== null }));
    }
    return new Response(null, { status: 101, webSocket: client });
  }

  sockets(tag) {
    // Sockets this room has closed stay listed until the other end answers: skip them.
    return this.ctx.getWebSockets(tag).filter((ws) => !this.dropped.has(ws));
  }

  waitingPcs() {
    return this.sockets("pc").filter((ws) => !ws.deserializeAttachment()?.registered);
  }

  drop(ws) {
    this.dropped.add(ws);
    try {
      ws.close(1008, "idle");
    } catch {}
  }

  // Close the oldest socket of this kind that is older than minAge and not a registered computer.
  dropOldest(tag, minAge) {
    const now = Date.now();
    const candidates = (tag === "pc" ? this.waitingPcs() : this.sockets(tag))
      .map((ws) => ({ ws, at: ws.deserializeAttachment()?.at || 0 }))
      .filter((c) => now - c.at > minAge)
      .sort((a, b) => a.at - b.at);
    if (candidates.length) this.drop(candidates[0].ws);
  }

  pc() {
    return this.sockets("pc").find((ws) => ws.deserializeAttachment()?.registered) || null;
  }

  allowed(ws) {
    const key = ws.deserializeAttachment()?.sid || "pc";
    const now = Date.now();
    const times = (this.rates.get(key) || []).filter((t) => now - t < 60000);
    times.push(now);
    this.rates.set(key, times);
    return times.length <= MESSAGES_PER_MINUTE;
  }

  send(ws, message) {
    try {
      ws.send(JSON.stringify(message));
    } catch {}
  }

  async webSocketMessage(ws, raw) {
    if (this.dropped.has(ws)) return;
    if (typeof raw !== "string" || raw.length > MAX_MESSAGE || !this.allowed(ws)) return;
    let message;
    try {
      message = JSON.parse(raw);
    } catch {
      return;
    }
    if (!message || typeof message !== "object" || Array.isArray(message)) return;
    const info = ws.deserializeAttachment() || {};

    if (info.role === "pc" && !info.registered) {
      await this.register(ws, info, message);
      return;
    }
    if (info.role === "pc") {
      const target = this.sockets(`sid:${message.to}`)[0];
      delete message.to;
      if (target) this.send(target, message);
      return;
    }
    // Phones may only send an offer, so they cannot pose as the relay.
    const offer = phoneOffer(message);
    if (!offer) return;
    offer.from = info.sid;
    const pc = this.pc();
    if (pc) this.send(pc, offer);
    else this.send(ws, { type: "pc_status", online: false });
  }

  async register(ws, info, message) {
    const claim = String(message.claim || "");
    if (message.type !== "register" || claim.length < 20) {
      ws.close(1008, "register first");
      return;
    }
    const digest = await sha256(claim);
    const owner = await this.ctx.storage.get("owner");
    if (owner && !sameText(owner, digest)) {
      this.send(ws, { type: "error", code: "taken" });
      ws.close(4003, "taken");
      return;
    }
    if (!owner) await this.ctx.storage.put("owner", digest);

    const previous = this.pc();
    if (previous && previous !== ws) {
      this.send(previous, { type: "error", code: "replaced" });
      try {
        previous.close(4000, "replaced");
      } catch {}
    }
    ws.serializeAttachment({ ...info, registered: true });
    this.send(ws, { type: "registered", ip: info.ip });
    for (const phone of this.sockets("phone")) this.send(phone, { type: "pc_status", online: true });
  }

  async webSocketClose(ws, code, reason) {
    // Answer the close so the other side does not wait for its timeout.
    try {
      ws.close(code >= 1000 && code < 5000 && code !== 1005 && code !== 1006 ? code : 1000, reason);
    } catch {
      // Already closed.
    }
    await this.left(ws);
  }

  async webSocketError(ws) {
    await this.left(ws);
  }

  async left(ws) {
    const info = ws.deserializeAttachment() || {};
    this.rates.delete(info.sid || "pc");
    if (info.role === "phone") {
      const pc = this.pc();
      if (pc) this.send(pc, { type: "peer_left", from: info.sid });
    } else if (info.registered) {
      const stillThere = this.sockets("pc").some(
        (other) => other !== ws && other.deserializeAttachment()?.registered,
      );
      if (!stillThere) {
        for (const phone of this.sockets("phone")) this.send(phone, { type: "pc_status", online: false });
      }
    }
  }
}
