// The setup guide: a pretend download, first launch, firewall question, DeskLink window
// and phone, one step at a time. The visitor clicks the highlighted control to go on.
(() => {
  "use strict";

  const root = document.getElementById("how");
  if (!root) return;
  const lang = document.documentElement.lang === "tr" ? "tr" : "en";

  const T = {
    en: {
      steps: {
        wifi: [
          ["Download DeskLink", "Get the file for your computer from the Releases page. It is free and needs no account."],
          ["Open it", { win: "Windows may warn you because the file is not signed yet. Click More info, then Run anyway.", mac: "Right-click DeskLink and choose Open. macOS asks once because the app is not signed yet.", linux: "Unpack it and run DeskLink. It needs an Xorg session; Wayland is not supported yet." }],
          ["Allow it on your network", { win: "Windows Firewall asks once. Keep Private networks ticked and click Allow.", mac: "macOS asks whether DeskLink may accept incoming connections. Click Allow.", linux: "If your firewall is on, allow port 8765 on your home network." }],
          ["Open Connect, pick Same Wi-Fi", "The DeskLink window shows a QR code and the name of the Wi-Fi your phone must be on."],
          ["Scan it with your phone", "Use your phone's camera, or Scan the QR code in the DeskLink app. DeskLink opens in the browser, with nothing to install."],
          ["You are in", "Your screen is live on your phone. Next time, open the same page and it connects by itself."],
        ],
        anywhere: [
          null, null, null,
          ["Turn on Access from anywhere", "Open Anywhere in the DeskLink window and switch it on. A pairing QR code appears."],
          ["Scan it and pair", "Scan it with your phone's camera or the app. Check the computer ID and tap Pair and connect."],
          ["Say yes on the computer", "The computer asks before a new phone connects. Click Allow. You can let a phone you trust connect without asking."],
        ],
      },
      back: "Back", next: "Next", again: "Start again", of: "of",
      clickHint: "Click the highlighted button to go on.",
      release: "DeskLink 3.4.1", latest: "Latest", assets: "Assets", downloaded: "{file} downloaded",
      ssTitle: "Windows protected your PC",
      ssText: "Microsoft Defender SmartScreen prevented an unrecognized app from starting.",
      moreInfo: "More info", app: "App", publisher: "Publisher", unknown: "Unknown publisher", runAnyway: "Run anyway", dontRun: "Don't run",
      macMenuOpen: "Open", macMenuInfo: "Get Info", macMenuTrash: "Move to Trash",
      macAsk: "macOS cannot verify the developer of “DeskLink”. Are you sure you want to open it?", cancel: "Cancel", open: "Open",
      fwTitle: "Windows Security Alert", fwText: "Windows Defender Firewall has blocked some features of DeskLink.", fwPrivate: "Private networks, such as my home or work network", fwPublic: "Public networks, such as those in airports and cafés", allowAccess: "Allow access",
      macFw: "Do you want the application “DeskLink” to accept incoming network connections?", deny: "Deny", allow: "Allow",
      run: "Run",
      nav: ["Connect", "Anywhere", "Files", "Wake", "Settings"],
      sameWifi: "Same Wi-Fi", anywhere: "Anywhere", wifiName: "Home", address: "Address", pin: "PIN",
      scanThis: "Scan with your phone's camera", accessTitle: "Access from anywhere", accessOff: "Off: only phones on your Wi-Fi", accessOn: "On: pair a phone with this code",
      openLink: "Open in browser", linkHost: "192.168.1.35",
      pairTitle: "Pair with this computer?", pcId: "Computer ID", pairYes: "Pair and connect",
      askTitle: "A phone wants to connect", askText: "“iPhone” wants to connect from anywhere.", connected: "Connected",
      doneTitle: "That's it.", doneText: "Now do the same on your computer.", download: "Download DeskLink", tryDemo: "Try the demo",
    },
    tr: {
      steps: {
        wifi: [
          ["DeskLink'i indir", "Bilgisayarına uygun dosyayı Sürümler sayfasından al. Ücretsiz, hesap gerekmez."],
          ["Aç", { win: "Dosya henüz imzalı olmadığı için Windows uyarı verebilir. Ek bilgi'ye, sonra Yine de çalıştır'a tıkla.", mac: "DeskLink'e sağ tıklayıp Aç'ı seç. Uygulama henüz imzalı olmadığı için macOS bir kez sorar.", linux: "Arşivi aç ve DeskLink'i çalıştır. Xorg oturumu gerekir; Wayland henüz desteklenmiyor." }],
          ["Ağına izin ver", { win: "Windows Güvenlik Duvarı bir kez sorar. Özel ağlar işaretli kalsın, İzin ver'e tıkla.", mac: "macOS, DeskLink'in gelen bağlantıları kabul edip etmeyeceğini sorar. İzin Ver'e tıkla.", linux: "Güvenlik duvarın açıksa ev ağında 8765 numaralı porta izin ver." }],
          ["Bağlan'ı aç, Aynı Wi-Fi'ı seç", "DeskLink penceresi bir QR kod ve telefonunun bağlı olması gereken Wi-Fi'ın adını gösterir."],
          ["Telefonla okut", "Telefonun kamerasıyla ya da DeskLink uygulamasındaki QR kodu tara ile okut. DeskLink tarayıcıda açılır, kurulum gerekmez."],
          ["Bağlandın", "Ekranın telefonunda canlı. Bir dahaki sefere aynı sayfayı açman yeter, kendiliğinden bağlanır."],
        ],
        anywhere: [
          null, null, null,
          ["Her yerden erişimi aç", "DeskLink penceresinde Her yerden'e gir ve aç. Eşleştirme QR kodu belirir."],
          ["Okut ve eşleş", "Telefonun kamerasıyla ya da uygulamayla okut. Bilgisayar kimliğini kontrol et, Eşleş ve bağlan'a dokun."],
          ["Bilgisayarda onayla", "Yeni bir telefon bağlanmadan önce bilgisayar sorar. İzin ver'e tıkla. Güvendiğin bir telefonun sormadan bağlanmasına da izin verebilirsin."],
        ],
      },
      back: "Geri", next: "İleri", again: "Baştan başla", of: "/",
      clickHint: "Devam etmek için vurgulanan düğmeye tıkla.",
      release: "DeskLink 3.4.1", latest: "En son", assets: "Dosyalar", downloaded: "{file} indirildi",
      ssTitle: "Windows bilgisayarınızı korudu",
      ssText: "Microsoft Defender SmartScreen, tanınmayan bir uygulamanın başlatılmasını engelledi.",
      moreInfo: "Ek bilgi", app: "Uygulama", publisher: "Yayımcı", unknown: "Bilinmeyen yayımcı", runAnyway: "Yine de çalıştır", dontRun: "Çalıştırma",
      macMenuOpen: "Aç", macMenuInfo: "Bilgi Al", macMenuTrash: "Çöp Sepeti'ne Taşı",
      macAsk: "macOS, “DeskLink” geliştiricisini doğrulayamıyor. Açmak istediğinden emin misin?", cancel: "Vazgeç", open: "Aç",
      fwTitle: "Windows Güvenlik Uyarısı", fwText: "Windows Defender Güvenlik Duvarı, DeskLink'in bazı özelliklerini engelledi.", fwPrivate: "Ev veya iş ağım gibi özel ağlar", fwPublic: "Havalimanı ve kafe gibi ortak ağlar", allowAccess: "Erişime izin ver",
      macFw: "“DeskLink” uygulamasının gelen ağ bağlantılarını kabul etmesini istiyor musun?", deny: "Reddet", allow: "İzin Ver",
      run: "Çalıştır",
      nav: ["Bağlan", "Her yerden", "Dosyalar", "Uzaktan açma", "Ayarlar"],
      sameWifi: "Aynı Wi-Fi", anywhere: "Her yerden", wifiName: "Ev", address: "Adres", pin: "PIN",
      scanThis: "Telefonunun kamerasıyla okut", accessTitle: "Her yerden erişim", accessOff: "Kapalı: yalnızca aynı Wi-Fi'daki telefonlar", accessOn: "Açık: telefonu bu kodla eşleştir",
      openLink: "Tarayıcıda aç", linkHost: "192.168.1.35",
      pairTitle: "Bu bilgisayarla eşleşilsin mi?", pcId: "Bilgisayar kimliği", pairYes: "Eşleş ve bağlan",
      askTitle: "Bir telefon bağlanmak istiyor", askText: "“iPhone” her yerden bağlanmak istiyor.", connected: "Bağlandı",
      doneTitle: "Hepsi bu kadar.", doneText: "Şimdi aynısını kendi bilgisayarında yap.", download: "DeskLink'i indir", tryDemo: "Demoyu dene",
    },
  }[lang];

  const FILES = { win: "DeskLink-Windows-x64-unsigned.exe", mac: "DeskLink-macOS-arm64-unsigned.zip", linux: "DeskLink-Linux-x64.tar.gz" };
  const ASSETS = ["DeskLink-Android.apk", "DeskLink-Linux-x64.tar.gz", "DeskLink-macOS-arm64-unsigned.zip", "DeskLink-Windows-x64-unsigned.exe", "SHA256SUMS.txt"];

  const state = { step: 0, path: "wifi", os: "win", sub: 0 };
  const screen = root.querySelector(".guide-screen");
  const stepButtons = [...root.querySelectorAll(".guide-steps button")];
  const prev = root.querySelector("[data-guide=prev]");
  const next = root.querySelector("[data-guide=next]");
  const count = root.querySelector("[data-guide=count]");
  let timer = 0;
  // On small screens the step list shrinks to numbers; the current step's words go above the screen.
  const caption = document.createElement("div");
  caption.className = "guide-caption";
  caption.append(document.createElement("strong"), document.createElement("p"));
  screen.before(caption);

  function h(tag, cls, ...kids) {
    const node = document.createElement(tag);
    if (cls) node.className = cls;
    for (const kid of kids) if (kid != null) node.append(kid);
    return node;
  }

  // The one control that moves the guide on.
  function hot(text, run, cls = "") {
    const button = h("button", `g-hot ${cls}`.trim(), text);
    button.type = "button";
    button.addEventListener("click", run);
    return button;
  }

  function go(step, sub = 0) {
    clearTimeout(timer);
    state.step = Math.max(0, Math.min(5, step));
    state.sub = sub;
    render();
  }

  // Show what the click did for a moment, then move on.
  function then(sub, delay = 750) {
    state.sub = sub;
    render();
    timer = setTimeout(() => go(state.step + 1), delay);
  }

  function stepText(i) {
    const own = T.steps[state.path][i] || T.steps.wifi[i];
    const text = typeof own[1] === "string" ? own[1] : own[1][state.os];
    return [own[0], text];
  }

  // A made-up QR code: three corner squares and a scatter, never a real link.
  function qr(size = 120) {
    const ns = "http://www.w3.org/2000/svg";
    const svg = document.createElementNS(ns, "svg");
    svg.setAttribute("viewBox", "0 0 21 21");
    svg.setAttribute("width", size);
    svg.setAttribute("height", size);
    svg.setAttribute("aria-hidden", "true");
    svg.classList.add("g-qr");
    const cell = (x, y) => {
      const r = document.createElementNS(ns, "rect");
      r.setAttribute("x", x); r.setAttribute("y", y); r.setAttribute("width", 1); r.setAttribute("height", 1);
      svg.append(r);
    };
    const finder = (ox, oy) => {
      for (let y = 0; y < 7; y += 1) for (let x = 0; x < 7; x += 1) {
        const ring = x === 0 || y === 0 || x === 6 || y === 6;
        const core = x > 1 && x < 5 && y > 1 && y < 5;
        if (ring || core) cell(ox + x, oy + y);
      }
    };
    finder(0, 0); finder(14, 0); finder(0, 14);
    let seed = 7;
    for (let y = 0; y < 21; y += 1) for (let x = 0; x < 21; x += 1) {
      const inFinder = (x < 8 && y < 8) || (x > 12 && y < 8) || (x < 8 && y > 12);
      seed = (seed * 1103515245 + 12345) & 0x7fffffff;
      if (!inFinder && seed % 5 < 2) cell(x, y);
    }
    return svg;
  }

  function dialog(cls, ...kids) {
    return h("div", `g-dialog ${cls}`, ...kids);
  }

  const screens = [
    // 1. The release page
    () => {
      const want = FILES[state.os];
      const list = h("ul", "g-assets");
      for (const name of ASSETS) {
        const li = h("li", "");
        if (name === want && state.sub === 0) li.append(hot(name, () => then(1), "g-asset"));
        else li.append(h("span", "g-asset", name));
        list.append(li);
      }
      const page = h("div", "g-browser",
        h("div", "g-bar", h("span", "g-dots"), h("span", "g-url", "github.com/isaayan/DeskLink/releases")),
        h("div", "g-page",
          h("div", "g-rel", h("strong", "", T.release), h("span", "g-tag", T.latest)),
          h("p", "g-small", T.assets),
          list));
      if (state.sub === 1) page.append(h("div", "g-toast", T.downloaded.replace("{file}", want)));
      return page;
    },
    // 2. First launch
    () => {
      if (state.os === "win") {
        const box = dialog("g-smart", h("h4", "", T.ssTitle), h("p", "", T.ssText));
        if (state.sub === 0) box.append(hot(T.moreInfo, () => { state.sub = 1; render(); }, "g-link"));
        else {
          box.append(
            h("p", "g-facts", `${T.app}: ${FILES.win}`), h("p", "g-facts", `${T.publisher}: ${T.unknown}`),
            h("div", "g-row", state.sub === 1 ? hot(T.runAnyway, () => then(2), "g-plain") : h("span", "g-plain", T.runAnyway), h("span", "g-plain", T.dontRun)));
        }
        return h("div", "g-desk g-blue", box);
      }
      if (state.os === "mac") {
        if (state.sub === 0) {
          return h("div", "g-desk",
            h("div", "g-file", h("span", "g-app-ico", "D"), h("span", "", "DeskLink")),
            h("div", "g-menu", hot(T.macMenuOpen, () => { state.sub = 1; render(); }, "g-menu-item"), h("span", "g-menu-item", T.macMenuInfo), h("span", "g-menu-item", T.macMenuTrash)));
        }
        return h("div", "g-desk", dialog("g-mac", h("span", "g-app-ico", "D"), h("p", "", T.macAsk),
          h("div", "g-row", h("span", "g-plain", T.cancel), state.sub === 1 ? hot(T.open, () => then(2)) : h("span", "g-plain on", T.open))));
      }
      return h("div", "g-desk", h("pre", "g-term", "$ tar -xzf DeskLink-Linux-x64.tar.gz\n$ ./DeskLink/DeskLink"),
        state.sub === 0 ? hot(T.run, () => then(1)) : h("p", "g-term-ok", "DeskLink 3.4.1"));
    },
    // 3. The firewall question
    () => {
      if (state.os === "win") {
        return h("div", "g-desk", dialog("g-fw",
          h("h4", "", T.fwTitle), h("p", "", T.fwText),
          h("label", "g-check on", h("span", "g-box", "✓"), T.fwPrivate),
          h("label", "g-check", h("span", "g-box", ""), T.fwPublic),
          h("div", "g-row", state.sub === 0 ? hot(T.allowAccess, () => then(1)) : h("span", "g-plain on", T.allowAccess), h("span", "g-plain", T.cancel))));
      }
      if (state.os === "mac") {
        return h("div", "g-desk", dialog("g-mac", h("span", "g-app-ico", "D"), h("p", "", T.macFw),
          h("div", "g-row", h("span", "g-plain", T.deny), state.sub === 0 ? hot(T.allow, () => then(1)) : h("span", "g-plain on", T.allow))));
      }
      return h("div", "g-desk", h("pre", "g-term", "$ sudo ufw allow from 192.168.0.0/16 to any port 8765"),
        state.sub === 0 ? hot(T.run, () => then(1)) : h("p", "g-term-ok", "Rule added"));
    },
    // 4. The DeskLink window
    () => {
      const anywhere = state.path === "anywhere";
      const nav = h("div", "g-side", h("strong", "g-logo", "DeskLink"));
      T.nav.forEach((name, i) => nav.append(h("span", `g-nav${(anywhere ? i === 1 : i === 0) ? " on" : ""}`, name)));
      const main = h("div", "g-main");
      if (!anywhere) {
        const tabs = h("div", "g-tabs",
          state.sub === 0 ? hot(T.sameWifi, () => then(1, 1300), "g-tab") : h("span", "g-tab on", T.sameWifi),
          h("span", "g-tab", T.anywhere));
        main.append(tabs);
        if (state.sub === 1) {
          main.append(h("div", "g-connect", qr(),
            h("dl", "", h("dt", "", "Wi-Fi"), h("dd", "", T.wifiName), h("dt", "", T.address), h("dd", "", "192.168.1.35:8765"), h("dt", "", T.pin), h("dd", "", "482 913"))),
          h("p", "g-small", T.scanThis));
        }
      } else {
        const on = state.sub === 1;
        main.append(h("div", "g-switch-row",
          h("span", "", h("strong", "", T.accessTitle), h("small", "", on ? T.accessOn : T.accessOff)),
          on ? h("span", "g-switch on", "") : hot("", () => then(1, 1300), "g-switch")));
        if (on) main.append(h("div", "g-connect", qr(), h("p", "g-small", T.scanThis)));
        const sw = main.querySelector("button.g-switch");
        if (sw) sw.setAttribute("aria-label", T.accessTitle);
      }
      return h("div", "g-window", nav, main);
    },
    // 5. The phone scans the code
    () => {
      const anywhere = state.path === "anywhere";
      const phone = h("div", "g-phone");
      if (state.sub === 0) {
        phone.append(h("div", "g-cam", qr(96), h("span", "g-cam-frame", "")),
          hot(anywhere ? "isaayan.github.io/DeskLink/app" : `${T.linkHost} · ${T.openLink}`, () => {
            if (anywhere) { state.sub = 1; render(); } else then(1, 600);
          }, "g-banner"));
      } else if (anywhere) {
        phone.append(h("div", "g-sheet",
          h("h4", "", T.pairTitle), h("p", "g-small", T.pcId), h("p", "g-id", "482 913 557"),
          state.sub === 1 ? hot(T.pairYes, () => then(2)) : h("span", "g-plain on", T.pairYes)));
      } else {
        phone.append(h("div", "g-loading", "DeskLink"));
      }
      return h("div", "g-two", h("div", "g-mini-pc", qr(70)), phone);
    },
    // 6. Connected (and, from anywhere, approved on the computer first)
    () => {
      const anywhere = state.path === "anywhere";
      if (anywhere && state.sub === 0) {
        return h("div", "g-desk", dialog("g-ask", h("h4", "", T.askTitle), h("p", "", T.askText),
          h("div", "g-row", h("span", "g-plain", T.deny), hot(T.allow, () => { state.sub = 1; render(); }))));
      }
      const phone = h("div", "g-phone live", h("span", "g-pill", T.connected), h("div", "g-live-screen", h("span", "", ""), h("span", "", ""), h("span", "", "")));
      const done = h("div", "g-done", h("h4", "", T.doneTitle), h("p", "", T.doneText),
        h("div", "g-row",
          Object.assign(h("a", "btn", T.download), { href: "https://github.com/isaayan/DeskLink/releases/latest" }),
          Object.assign(h("a", "btn line", T.tryDemo), { href: "#demo" })));
      return h("div", "g-two", phone, done);
    },
  ];

  function render() {
    screen.replaceChildren(screens[state.step]());
    stepButtons.forEach((button, i) => {
      const [title, text] = stepText(i);
      button.querySelector(".gs-title").textContent = title;
      button.querySelector(".gs-text").textContent = text;
      button.setAttribute("aria-current", i === state.step ? "step" : "false");
      button.classList.toggle("done", i < state.step);
    });
    const [title, text] = stepText(state.step);
    caption.firstChild.textContent = `${state.step + 1}. ${title}`;
    caption.lastChild.textContent = text;
    prev.disabled = state.step === 0;
    next.textContent = state.step === 5 ? T.again : T.next;
    count.textContent = `${state.step + 1} ${T.of} 6`;
  }

  stepButtons.forEach((button, i) => button.addEventListener("click", () => go(i)));
  prev.addEventListener("click", () => go(state.step - 1));
  next.addEventListener("click", () => go(state.step === 5 ? 0 : state.step + 1));
  root.querySelectorAll("[data-path]").forEach((button) => button.addEventListener("click", () => {
    state.path = button.dataset.path;
    root.querySelectorAll("[data-path]").forEach((b) => b.setAttribute("aria-pressed", String(b === button)));
    go(state.step >= 3 ? 3 : state.step);
  }));
  root.querySelectorAll("[data-os]").forEach((button) => button.addEventListener("click", () => {
    state.os = button.dataset.os;
    root.querySelectorAll("[data-os]").forEach((b) => b.setAttribute("aria-pressed", String(b === button)));
    go(state.step === 0 || state.step > 2 ? state.step : state.step);
  }));
  root.classList.add("guide-live");
  render();
})();
