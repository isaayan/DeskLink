// Plays the phone for test_securelink.py: one JSON request per line on stdin.
const path = require("path");
const readline = require("readline");
const s = require(path.join(__dirname, "..", "..", "mobile-web", "securelink.js"));

let handshake = null;
let channel = null;
const rl = readline.createInterface({ input: process.stdin });
rl.on("line", (line) => {
  const req = JSON.parse(line);
  let out = {};
  if (req.op === "start") {
    handshake = s.startHandshake(req.key ? { key: s.pinKey(req.pin) } : req.pin);
    out = { t: s.hex(handshake.message) };
  } else if (req.op === "key") {
    out = { key: s.pinKey(req.pin) };
  } else if (req.op === "finish") {
    const keys = handshake.finish(s.fromHex(req.s));
    channel = new s.Channel(keys.toPc, keys.toPhone);
    out = { confirm: s.hex(keys.phoneProof), pcOk: s.hex(keys.pcProof) === req.confirm };
  } else if (req.op === "seal") {
    out = { packet: s.hex(channel.seal(req.kind, s.fromHex(req.data))) };
  } else if (req.op === "open") {
    try {
      const [kind, data] = channel.open(s.fromHex(req.packet));
      out = { kind, data: s.hex(data) };
    } catch (error) {
      out = { error: String(error.message) };
    }
  } else if (req.op === "points") {
    out = { M: [s.M[0].toString(16), s.M[1].toString(16)], N: [s.NP[0].toString(16), s.NP[1].toString(16)] };
  }
  process.stdout.write(JSON.stringify(out) + "\n");
});
