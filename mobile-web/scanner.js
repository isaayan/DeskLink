// Scan the QR code in the DeskLink window, so nobody has to type.
// The camera is read with the browser's own QR reader where there is one, and with
// jsQR (jsqr.js) everywhere else, such as iPhone Safari and desktop browsers.
// Pages without camera access (the computer's own http page) read a photo instead.
(() => {
  "use strict";

  const $ = (id) => document.getElementById(id);
  let app = null;
  let stream = null;
  let timer = 0;
  let busy = false;
  let canvas = null;

  function t(key) {
    return window.DeskLinkFeatures ? window.DeskLinkFeatures.t(key) : key;
  }

  function cameraAllowed() {
    return Boolean(window.isSecureContext && navigator.mediaDevices && navigator.mediaDevices.getUserMedia);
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
    if (window.DeskLinkPhones && window.DeskLinkPhones.handleCode(text)) {
      close();
      return true;
    }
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

  // ----- Reading codes from a picture -----
  function pixels(source, width, height, limit) {
    const scale = Math.min(1, limit / Math.max(width, height));
    const w = Math.max(1, Math.round(width * scale));
    const h = Math.max(1, Math.round(height * scale));
    canvas = canvas || document.createElement("canvas");
    canvas.width = w;
    canvas.height = h;
    const ctx = canvas.getContext("2d", { willReadFrequently: true });
    ctx.drawImage(source, 0, 0, w, h);
    return ctx.getImageData(0, 0, w, h);
  }

  function readWithJsQr(source, width, height, limit) {
    if (typeof window.jsQR !== "function" || !width || !height) return [];
    const image = pixels(source, width, height, limit);
    const found = window.jsQR(image.data, image.width, image.height, { inversionAttempts: "attemptBoth" });
    return found && found.data ? [found.data] : [];
  }

  async function makeReader() {
    if ("BarcodeDetector" in window) {
      try {
        const formats = await window.BarcodeDetector.getSupportedFormats();
        if (formats.includes("qr_code")) {
          const detector = new window.BarcodeDetector({ formats: ["qr_code"] });
          return async (source) => (await detector.detect(source)).map((code) => code.rawValue || "");
        }
      } catch {}
    }
    if (typeof window.jsQR !== "function") return null;
    return async (source) => {
      const width = source.videoWidth || source.naturalWidth || source.width;
      const height = source.videoHeight || source.naturalHeight || source.height;
      return readWithJsQr(source, width, height, 720);
    };
  }

  function useCodes(codes) {
    for (const code of codes) {
      if (handle(code)) return true;
    }
    if (codes.length) setState("scanNotDesklink", true);
    return false;
  }

  async function look(read) {
    if (!stream || busy) return;
    const video = $("scanVideo");
    if (video.readyState < 2) return;
    busy = true;
    try {
      useCodes(await read(video));
    } catch {
      // The frame was not ready; try the next one.
    } finally {
      busy = false;
    }
  }

  async function readPhoto(file) {
    if (!file) return;
    setState("scanReading");
    try {
      const bitmap = window.createImageBitmap ? await createImageBitmap(file) : await loadImage(file);
      const width = bitmap.width || bitmap.naturalWidth;
      const height = bitmap.height || bitmap.naturalHeight;
      // A photo of a screen: try it small first (fast), then larger for small codes.
      let codes = [];
      for (const limit of [900, 1600, 2400]) {
        codes = readWithJsQr(bitmap, width, height, limit);
        if (codes.length) break;
      }
      if (!codes.length) {
        setState("scanPhotoNone", true);
        return;
      }
      if (!useCodes(codes)) return;
    } catch {
      setState("scanPhotoNone", true);
    }
  }

  function loadImage(file) {
    return new Promise((resolve, reject) => {
      const image = new Image();
      const url = URL.createObjectURL(file);
      image.onload = () => {
        URL.revokeObjectURL(url);
        resolve(image);
      };
      image.onerror = () => {
        URL.revokeObjectURL(url);
        reject(new Error("image"));
      };
      image.src = url;
    });
  }

  // ----- The scan window -----
  async function open() {
    $("scanModal").classList.remove("hidden");
    $("scanVideo").classList.add("hidden");
    const view = $("scanModal").querySelector(".scan-view");
    const read = await makeReader();
    if (!cameraAllowed() || !read) {
      // No live camera here (e.g. the computer's own http page): a photo works instead.
      view.classList.add("hidden");
      setState(read || typeof window.jsQR === "function" ? "scanNoCameraHere" : "scanNoScanner");
      return;
    }
    view.classList.remove("hidden");
    setState("scanStarting");
    try {
      stream = await navigator.mediaDevices.getUserMedia({
        video: { facingMode: { ideal: "environment" }, width: { ideal: 1280 }, height: { ideal: 720 } },
        audio: false,
      });
    } catch (err) {
      view.classList.add("hidden");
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
    timer = setInterval(() => look(read), 220);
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
    const photoInput = $("scanPhotoInput");
    if (photoInput) {
      $("scanPhotoBtn").addEventListener("click", () => photoInput.click());
      photoInput.addEventListener("change", (e) => {
        const file = e.target.files && e.target.files[0];
        e.target.value = "";
        readPhoto(file);
      });
    }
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

  window.DeskLinkScanner = { init, open, localTarget, readWithJsQr };
})();
