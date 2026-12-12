# DeskLink relay

The meeting point that lets a phone find a computer from anywhere. It only passes the short WebRTC handshake between them. The screen, keys and files go over a direct encrypted link and never reach the relay. See [docs/REMOTE_ACCESS.md](../docs/REMOTE_ACCESS.md) for the whole picture.

There are two versions of the same protocol:

| | Where | Files |
| --- | --- | --- |
| Cloudflare Worker (recommended) | Cloudflare's free plan | `src/index.js`, `wrangler.toml` |
| Python server | Any machine with Python | `selfhost.py` |

## Cloudflare (free)

You need a free Cloudflare account and Node.js 18 or newer.

```bash
cd relay
npm install
npx wrangler login     # opens the browser to sign in to Cloudflare
npx wrangler deploy
```

`deploy` prints the address, for example `https://desklink-relay.<your-subdomain>.workers.dev`. The first time, Cloudflare asks you to choose the `<your-subdomain>` part.

Check it works:

```bash
curl https://desklink-relay.<your-subdomain>.workers.dev/
# {"ok":true,"service":"DeskLink relay"}
```

Then either:

- type the address into **Access from anywhere → Relay server** on each computer, or
- make it the default for everyone by changing `DEFAULT_RELAY` in `pc-server/remote.py` and `mobile-web/transport.js`.

### Free plan

DeskLink needs only a few Worker requests and relay messages per connection, and Durable Objects on the free plan must store data in SQLite, which `wrangler.toml` already sets. A computer stays connected all the time, but an idle WebSocket costs nothing while its Durable Object hibernates. Check Cloudflare's current limits if many people use your relay.

### Optional: TURN for strict networks

A few networks block direct links. Cloudflare Realtime TURN can forward the encrypted data for them.

1. In the Cloudflare dashboard, open **Realtime → TURN Server** and create a key.
2. Store its id and API token as secrets. Wrangler asks for each value, so the token never appears in a file or your shell history:

   ```bash
   npx wrangler secret put TURN_KEY_ID
   npx wrangler secret put TURN_KEY_API_TOKEN
   ```

`GET /ice` then returns short-lived TURN credentials as well as STUN. TURN traffic can cost money beyond Cloudflare's free allowance, so check the current Realtime pricing before turning it on.

### Try it locally

```bash
npx wrangler dev --port 8788
```

## Python server

```bash
pip install fastapi "uvicorn[standard]"
DESKLINK_CLAIMS_FILE=claims.json uvicorn selfhost:app --host 127.0.0.1 --port 8787
```

Put HTTPS in front of it (for example [Caddy](https://caddyserver.com/) with `reverse_proxy 127.0.0.1:8787`). DeskLink uses plain `http://` only for a relay on the same machine (`localhost`); any other address is reached over `https://`.

Environment variables:

| Name | Meaning |
| --- | --- |
| `DESKLINK_CLAIMS_FILE` | Where to remember which computer owns which id (default `claims.json`) |
| `DESKLINK_TURN_URLS` | Optional comma-separated `turn:` URLs |
| `DESKLINK_TURN_USERNAME`, `DESKLINK_TURN_CREDENTIAL` | Credentials for those TURN servers |
| `DESKLINK_TRUST_PROXY` | Set to `1` only behind your own proxy, to read visitor addresses from `X-Forwarded-For` |

## Protocol

| Endpoint | Who | Messages |
| --- | --- | --- |
| `GET /` | anyone | `{"ok":true}` |
| `GET /ice` | phone, computer | `{"iceServers":[…]}` |
| `GET /ip` | computer | `{"ip":"…"}`, the address the relay sees. The computer asks over IPv4 when it reached the relay over IPv6, so it can show the address used for waking it from the internet. |
| `WS /ws/pc/<id>` | computer | first sends `register {claim}`; gets `registered {ip}` or `error taken` (close 4003) |
| `WS /ws/phone/<id>` | phone | gets `pc_status {online}` |

After that the relay forwards JSON messages. A phone may only send an `offer`; other message types and extra fields are dropped, and the offer reaches the computer with `from` added. The computer's messages go to the phone named in `to`. The relay tells the computer `peer_left` when a phone goes.

Limits: 64 KB per message, 16 phones per computer and 4 from one IP address, 120 messages a minute per socket. On Cloudflare, `/ice` and `/ip` also allow 30 requests a minute per IP address, and one TURN login is shared for an hour and expires after four.

The first computer to register an id owns it. The relay stores only a SHA-256 hash of the computer's claim secret.
