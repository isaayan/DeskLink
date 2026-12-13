// Scan the QR code in the DeskLink window with the phone's camera, so nobody has to type.
// It uses the browser's own QR reader. Where there is none (iPhone Safari, plain http),
// it says to use the phone's camera app, which opens the same link.
(() => {
  "use strict";

  const $ = (id) => document.getElementById(id);
  let app = null;
  let stream = null;
  let timer = 0;
  let busy = false;

  function t(key) {
    return window.DeskLinkFeatures ? window.DeskLinkFeatures.t(key) : key;
  }

  function canScan() {
    return Boolean(
      window.isSecureContext &&
      navigator.mediaDevices &&
      navigator.mediaDevices.getUserMedia &&
      "BarcodeDetector" in window
    );
  }

  function setState(key, error) {
    const node = $("scanState");
    node.textContent = t(key);
    node.classList.toggle("scan-error", Boolean(error));
  }

  // A computer on this network: a private address or a .local name, a port, and a PIN.
  function localTarget(text) {
    let url;
    try {
      url = new URL(text);
    } catch {
      return null;
    }
    if (url.protocol !== "http:" || !url.port) return null;
    const host = url.hostname;
    const privateIp = /^(10\.\d+|192\.168|172\.(1[6-9]|2\d|3[01])|169\.254)\.\d+\.\d+$/.test(host);
    if (!privateIp && !/^[a-z0-9-]+\.local$/i.test(host)) return null;
    const pin = new URLSearchParams(url.hash.slice(1)).get("pin") || "";
    if (!/^\d{4,8}$/.test(pin)) return null;
    return { host: url.host, pin, url: `http://${url.host}/#pin=${pin}` };
  }

  function handle(text) {
    const features = window.DeskLinkFeatures;
    const pairing = window.DeskLinkRemote && window.DeskLinkRemote.parseCode(text);
    if (pairing && features) {
      close();
      features.setTab("remote");
      features.startPairing(pairing);
      return true;
    }
    const local = localTarget(text);
    if (!local) return false;
    // A code from somewhere else could point at another device on this network,
    // so say where it goes before anything is sent there.
    if (!window.confirm(t("scanConfirm").replace("{host}", local.host))) {
      close();
      return true;
    }
    setState("scanOpening");
    if (app.isHostedApp()) {
      // A secure page cannot open an unencrypted connection itself;
      // the computer's own page can, and the PIN stays after "#".
      location.href = local.url;
      return true;
    }
    close();
    if (features) features.setTab("local");
    $("hostInput").value = local.host;
    $("pinInput").value = local.pin;
    app.connectLocal();
    return true;
  }

  async function look(detector) {
    if (!stream || busy) return;
    busy = true;
    try {
      const codes = await detector.detect($("scanVideo"));
      for (const code of codes) {
        if (handle(code.rawValue || "")) return;
        setState("scanNotDesklink", true);
      }
    } catch {
      // The video was not ready yet; try the next frame.
    } finally {
      busy = false;
    }
  }

  async function open() {
    $("scanModal").classList.remove("hidden");
    $("scanVideo").classList.add("hidden");
    // With no reader, an empty camera frame would only confuse; show the words alone.
    const view = $("scanModal").querySelector(".scan-view");
    view.classList.toggle("hidden", !canScan());
    if (!canScan()) {
      setState("scanNoScanner");
      return;
    }
    let detector;
    try {
      const formats = await window.BarcodeDetector.getSupportedFormats();
      if (!formats.includes("qr_code")) throw new Error("no qr");
      detector = new window.BarcodeDetector({ formats: ["qr_code"] });
    } catch {
      view.classList.add("hidden");
      setState("scanNoScanner");
      return;
    }
    setState("scanStarting");
    try {
      stream = await navigator.mediaDevices.getUserMedia({
        video: { facingMode: { ideal: "environment" } },
        audio: false,
      });
    } catch (err) {
      setState(err && err.name === "NotAllowedError" ? "scanDenied" : "scanNoCamera", true);
      return;
    }
    if ($("scanModal").classList.contains("hidden")) {
      stop();
      return;
    }
    const video = $("scanVideo");
    video.srcObject = stream;
    video.classList.remove("hidden");
    try {
      await video.play();
    } catch {}
    setState("scanAim");
    timer = setInterval(() => look(detector), 250);
  }

  function stop() {
    clearInterval(timer);
    timer = 0;
    if (stream) stream.getTracks().forEach((track) => track.stop());
    stream = null;
    const video = $("scanVideo");
    if (video) video.srcObject = null;
  }

  function close() {
    stop();
    $("scanModal").classList.add("hidden");
  }

  function init(api) {
    if (app || !$("scanQrBtn")) return;
    app = api;
    $("scanQrBtn").addEventListener("click", open);
    $("closeScanModal").addEventListener("click", close);
    $("scanModal").addEventListener("click", (e) => {
      if (e.target === $("scanModal")) close();
    });
    document.addEventListener("keydown", (e) => {
      if (e.key === "Escape" && !$("scanModal").classList.contains("hidden")) close();
    });
    document.addEventListener("visibilitychange", () => {
      if (document.hidden && stream) close();
    });
  }

  window.DeskLinkScanner = { init, localTarget };
})();
