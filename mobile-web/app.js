(() => {
  // ===== DOM Elements =====
  const connectScreen = document.getElementById("connectScreen");
  const remoteScreen = document.getElementById("remoteScreen");
  const hostInput = document.getElementById("hostInput");
  const pinInput = document.getElementById("pinInput");
  const connectBtn = document.getElementById("connectBtn");
  const connectLabel = connectBtn.querySelector("[data-i18n='connect']");
  const connectError = document.getElementById("connectError");

  const connectThemeBtn = document.getElementById("connectThemeBtn");
  const connectThemeIcon = document.getElementById("connectThemeIcon");
  const connectThemeSun = document.getElementById("connectThemeSun");
  const connectThemeMoon = document.getElementById("connectThemeMoon");
  const connectThemeLabel = document.getElementById("connectThemeLabel");
  const themeColorMeta = document.querySelector('meta[name="theme-color"]');
  const languageSelect = document.getElementById("languageSelect");
  const settingsLanguageSelect = document.getElementById("settingsLanguageSelect");
  const pinToggleBtn = document.getElementById("pinToggleBtn");
  const pinRevealIcon = document.getElementById("pinRevealIcon");
  const pinHideIcon = document.getElementById("pinHideIcon");
  const modeLabel = document.querySelector("#modeBtn .mode-label");

  const statusDot = document.getElementById("statusDot");
  const statusText = document.getElementById("statusText");
  const modeBtn = document.getElementById("modeBtn");
  const zoomBtn = document.getElementById("zoomBtn");
  const fullscreenBtn = document.getElementById("fullscreenBtn");
  const hudHideBtn = document.getElementById("hudHideBtn");
  const hudShowBtn = document.getElementById("hudShowBtn");
  const settingsBtn = document.getElementById("settingsBtn");
  const disconnectBtn = document.getElementById("disconnectBtn");

  const viewport = document.getElementById("viewport");
  const screenCanvas = document.getElementById("screenCanvas");
  const ctx = screenCanvas.getContext("2d", { alpha: false, desynchronized: true });
  const cursorOverlay = document.getElementById("cursorOverlay");

  const touchpadStrip = document.getElementById("touchpadStrip");
  const tpLeftBtn = document.getElementById("tpLeftBtn");
  const tpDblBtn = document.getElementById("tpDblBtn");
  const tpRightBtn = document.getElementById("tpRightBtn");

  const bottomDock = document.getElementById("bottomDock");
  const dockCloseBtn = document.getElementById("dockCloseBtn");
  const dockOpenBtn = document.getElementById("dockOpenBtn");
  const dockMoreBtn = document.getElementById("dockMoreBtn");
  const dockMoreTools = document.getElementById("dockMoreTools");
  const dockMoreLabel = document.getElementById("dockMoreLabel");

  const kbToggleBtn = document.getElementById("kbToggleBtn");
  const keyboardDrawer = document.getElementById("keyboardDrawer");
  const kbInput = document.getElementById("kbInput");
  const kbSendBtn = document.getElementById("kbSendBtn");
  const kbEnterBtn = document.getElementById("kbEnterBtn");

  const urlModalBtn = document.getElementById("urlModalBtn");
  const urlModal = document.getElementById("urlModal");
  const closeUrlModal = document.getElementById("closeUrlModal");
  const urlInput = document.getElementById("urlInput");
  const openUrlSubmit = document.getElementById("openUrlSubmit");

  const settingsModal = document.getElementById("settingsModal");
  const closeSettingsModal = document.getElementById("closeSettingsModal");
  const tpSensSlider = document.getElementById("tpSensSlider");
  const tpSensValue = document.getElementById("tpSensValue");
  const cursorToggleBtn = document.getElementById("cursorToggleBtn");
  const monitorGroup = document.getElementById("monitorGroup");
  const monitorButtons = document.getElementById("monitorButtons");
  const displayBtn = document.getElementById("displayBtn");
  const displayBtnLabel = document.getElementById("displayBtnLabel");
  const displayModal = document.getElementById("displayModal");
  const displayMap = document.getElementById("displayMap");
  const displayAllBtn = document.getElementById("displayAllBtn");

  const viewOnlyBadge = document.getElementById("viewOnlyBadge");
  const clipboardBtn = document.getElementById("clipboardBtn");
  const clipboardModal = document.getElementById("clipboardModal");
  const closeClipboardModal = document.getElementById("closeClipboardModal");
  const clipboardText = document.getElementById("clipboardText");
  const clipboardStatus = document.getElementById("clipboardStatus");
  const clipboardGetBtn = document.getElementById("clipboardGetBtn");
  const clipboardSendBtn = document.getElementById("clipboardSendBtn");
  const clipboardCopyBtn = document.getElementById("clipboardCopyBtn");
  const presenterBtn = document.getElementById("presenterBtn");
  const presenterScreen = document.getElementById("presenterScreen");
  const presenterTimer = document.getElementById("presenterTimer");
  const closePresenter = document.getElementById("closePresenter");

  // ===== Persisted Preferences =====
  function readStorage(key, fallback) {
    try {
      const val = localStorage.getItem(key);
      return val === null ? fallback : val;
    } catch {
      return fallback;
    }
  }

  function writeStorage(key, value) {
    try {
      localStorage.setItem(key, String(value));
    } catch {}
  }

  // ===== State =====
  let ws = null;
  let intentionalClose = false;
  let reconnectTimer = null;
  let pingTimer = null;
  let currentHost = "";
  let currentPin = "";
  let currentRemote = null; // saved computer when connecting from anywhere
  let currentMode = "screen"; // "files" connects for file transfer only, without the screen
  let pcName = "";
  let lastPingMs = null;

  // Low-latency frame decoding queue (drops stale frames, sends ACK on paint)
  let decodingFrame = false;
  let pendingBlob = null;

  let interactionMode = "touch"; // "touch" | "trackpad"
  const MAX_ZOOM = 5;
  let zoomLevel = 1;
  let panX = 0;
  let panY = 0;

  // Theme, Dock, Touchpad & Cursor state
  let currentTheme = readStorage("desklink_theme", "dark") === "light" ? "light" : "dark";
  let dockOpen = readStorage("desklink_dock_open", "true") !== "false";
  let quickToolsOpen = readStorage("desklink_more_tools_open", "false") === "true";
  let pinVisible = false;
  let pinSaved = false;
  let touchpadSensitivity = Math.min(3.5, Math.max(0.8, parseFloat(readStorage("desklink_tp_sens", "1.9")) || 1.9));
  let cursorEnabled = readStorage("desklink_cursor_visible", "true") !== "false";
  let cursorSize = ["sm", "md", "lg"].includes(readStorage("desklink_cursor_size", "md"))
    ? readStorage("desklink_cursor_size", "md")
    : "md";
  let activePreset = readStorage("desklink_preset", "balanced");
  const savedLanguage = readStorage("desklink_language", "");
  const browserLanguage = (navigator.language || "en").slice(0, 2).toLowerCase();
  let currentLanguage = ["tr", "en", "de"].includes(savedLanguage)
    ? savedLanguage
    : (["tr", "en", "de"].includes(browserLanguage) ? browserLanguage : "en");

  const translations = {
    tr: {
      appTitle: "DeskLink — Uzaktan Kontrol",
      brandBadge: "Bilgisayarın cebinde",
      subtitle: "Bilgisayarda DeskLink'i aç. Bağlan sayfasındaki QR kodu aşağıdaki düğmeyle ya da telefonun kamerasıyla okut; istersen bilgileri elle yaz.",
      hostLabel: "Bilgisayar Adresi (IP:Port)",
      hostPlaceholder: "Örn: 192.168.1.35:8765",
      pinLabel: "Güvenlik PIN'i",
      pinPlaceholder: "Bilgisayarda görünen PIN",
      connect: "Bilgisayara Bağlan",
      connecting: "Bağlanıyor...",
      tip: "İpucu:",
      tipText: "Adres ve PIN, DeskLink penceresinde Aynı Wi-Fi bölümünde yazar. Bir kez girince bu telefon hatırlar.",
      touch: "Dokunmatik",
      trackpad: "Touchpad",
      connected: "Bağlı",
      reconnecting: "Yeniden bağlanıyor...",
      invalidPin: "PIN kodu yanlış! Bilgisayardaki PIN'i kontrol et.",
      outdatedPage: "Bu sayfa eski. Sayfayı yenile ya da uygulamayı güncelle.",
      unreachable: "Bilgisayara aynı Wi-Fi üzerinden ulaşılamadı. Bu bağlantı yalnızca telefon bilgisayarla aynı Wi-Fi'dayken çalışır. Mobil verideysen ya da başka bir ağdaysan, bilgisayardaki DeskLink'te Bağlan > Uzaktan kodunu okut.",
      accessibilityRequired: "Mac'te Sistem Ayarları > Gizlilik ve Güvenlik > Erişilebilirlik bölümünden DeskLink'e izin verip uygulamayı yeniden başlat.",
      inputUnavailable: "Masaüstü kontrol edilemiyor. Linux kullanıyorsan Xorg/X11 oturumunda çalıştır; Wayland şu an desteklenmiyor.",
      hostRequired: "Lütfen bilgisayarın IP adresini gir (ör: 192.168.1.35:8765).",
      keyboard: "Klavye",
      openSite: "Site Aç",
      back: "Geri",
      refresh: "Yenile",
      settings: "Ayarlar & Medya",
      appearance: "Görünüm",
      dark: "Koyu Mod",
      light: "Açık Mod",
      monitor: "Ekran Seçimi",
      language: "Dil",
      menu: "Menü",
      tools: "Araçlar",
      quickControls: "Hızlı kontroller",
      moreTools: "Diğer",
      lessTools: "Daha az",
      allDisplays: "Tüm Ekranlar",
      allShort: "Hepsi",
      display: "Ekran",
      toggleTheme: "Tema Değiştir",
      toggleThemeToLight: "Açık Mod",
      toggleThemeToDark: "Koyu Mod",
      zoom: "Yakınlaştır",
      fullscreen: "Tam Ekran",
      hideHud: "Sadece ekranı göster",
      showHud: "Menüyü Göster",
      homeScreenHint: "Safari tam ekran açamıyor. Tam ekran için Paylaş düğmesi > Ana Ekrana Ekle'ye dokun ve DeskLink'i oradan aç.",
      settingsTitle: "Ayarlar",
      disconnect: "Bağlantıyı Kes",
      showPin: "PIN'i göster",
      hidePin: "PIN'i gizle",
      leftClick: "Sol Tık",
      doubleClick: "Çift Tık",
      rightClick: "Sağ Tık",
      typeText: "Yazı yaz (Türkçe karakter destekli)...",
      send: "Gönder",
      enter: "Enter",
      delete: "Sil",
      selectAll: "Tümünü Seç",
      copy: "Kopyala",
      paste: "Yapıştır",
      undo: "Geri Al",
      windowsKey: "Windows",
      newTab: "Yeni Sekme",
      closeTab: "Sekmeyi Kapat",
      previousTab: "Önceki Sekme",
      nextTab: "Sonraki Sekme",
      switchWindow: "Pencere Değiştir",
      addressBar: "Adres Çubuğu",
      closeDock: "Alt Çubuğu Kapat",
      openUrlTitle: "Yeni Sekmede Site Aç",
      close: "Kapat",
      urlPlaceholder: "Adres veya arama...",
      openOnComputer: "Bilgisayarda Aç",
      touchCursor: "Dokunmatik & İmleç",
      slow: "Yavaş",
      fast: "Hızlı",
      balanced: "Dengeli",
      cursorOverlay: "Touchpad İmleç Katmanı",
      cursorOverlayHelp: "Touchpad modunda keskin SVG imleç göster",
      cursorLayer: "İmleç Katmanı",
      cursorSize: "İmleç Boyutu",
      small: "Küçük",
      medium: "Orta",
      large: "Büyük",
      imageQuality: "Görüntü Kalitesi / Gecikme",
      ultraFast: "Ultra Hızlı",
      sharp: "Net",
      displaySelect: "Ekran Seçimi",
      mediaControls: "Ses & Medya Kontrolü",
      volumeDown: "Ses Azalt",
      mute: "Sessiz",
      volumeUp: "Ses Artır",
      previous: "Önceki",
      playPause: "Oynat / Duraklat",
      next: "Sonraki",
      clipboard: "Pano",
      clipboardHelp: "Telefon ile bilgisayar arasında metin taşı.",
      clipboardPlaceholder: "Metni buraya yaz veya yapıştır...",
      getFromPc: "Bilgisayardan al",
      sendToPc: "Bilgisayara gönder",
      copyOnPhone: "Telefona kopyala",
      done: "Tamamlandı",
      clipboardUnavailable: "Bilgisayarın panosuna erişilemedi.",
      copyFailed: "Kopyalanamadı. Metni seçip elle kopyala.",
      presenter: "Sunum",
      presenterStart: "Başlat",
      presenterBlank: "Ekranı karart",
      presenterEnd: "Bitir",
      slidePrevious: "Önceki",
      slideNext: "Sonraki",
      viewOnly: "Yalnızca izleme",
      kicked: "Bilgisayar bağlantıyı kesti.",
      locked: "Çok fazla yanlış PIN. {s} saniye sonra tekrar dene.",
    },
    en: {
      appTitle: "DeskLink — Remote Control",
      brandBadge: "Your computer, in your pocket",
      subtitle: "Open DeskLink on your computer. Scan the QR code on its Connect page with the button below or your phone's camera, or type the details.",
      hostLabel: "Computer Address (IP:Port)",
      hostPlaceholder: "e.g. 192.168.1.35:8765",
      pinLabel: "Security PIN",
      pinPlaceholder: "PIN shown on the computer",
      connect: "Connect to Computer",
      connecting: "Connecting...",
      tip: "Tip:",
      tipText: "The address and PIN are under Same Wi-Fi in the DeskLink window. Enter them once and this phone remembers.",
      touch: "Touch",
      trackpad: "Trackpad",
      connected: "Connected",
      reconnecting: "Reconnecting...",
      invalidPin: "Incorrect PIN. Check the PIN shown on the computer.",
      outdatedPage: "This page is out of date. Reload it or update the app.",
      unreachable: "Could not reach the computer over the same Wi-Fi. This link works only while the phone is on the computer's Wi-Fi. On mobile data or another network, scan the code under Connect > Remote in DeskLink on the computer.",
      accessibilityRequired: "On the Mac, allow DeskLink under System Settings > Privacy & Security > Accessibility, then restart DeskLink.",
      inputUnavailable: "Desktop input is unavailable. On Linux, run DeskLink in an Xorg/X11 session; Wayland is not currently supported.",
      hostRequired: "Enter the computer IP address (e.g. 192.168.1.35:8765).",
      keyboard: "Keyboard",
      openSite: "Open site",
      back: "Back",
      refresh: "Refresh",
      settings: "Settings & Media",
      appearance: "Appearance",
      dark: "Dark",
      light: "Light",
      monitor: "Display",
      menu: "Menu",
      tools: "Tools",
      quickControls: "Quick controls",
      moreTools: "More",
      lessTools: "Less",
      allDisplays: "All displays",
      allShort: "All",
      display: "Display",
      language: "Language",
      toggleTheme: "Toggle theme",
      toggleThemeToLight: "Light mode",
      toggleThemeToDark: "Dark mode",
      zoom: "Zoom",
      fullscreen: "Fullscreen",
      hideHud: "Show only the screen",
      showHud: "Show menu",
      homeScreenHint: "Safari cannot go full screen. For full screen, tap Share > Add to Home Screen and open DeskLink from there.",
      settingsTitle: "Settings",
      disconnect: "Disconnect",
      showPin: "Show PIN",
      hidePin: "Hide PIN",
      leftClick: "Left click",
      doubleClick: "Double click",
      rightClick: "Right click",
      typeText: "Type text (Unicode supported)...",
      send: "Send",
      enter: "Enter",
      delete: "Delete",
      selectAll: "Select all",
      copy: "Copy",
      paste: "Paste",
      undo: "Undo",
      windowsKey: "Windows",
      newTab: "New tab",
      closeTab: "Close tab",
      previousTab: "Previous tab",
      nextTab: "Next tab",
      switchWindow: "Switch window",
      addressBar: "Address bar",
      closeDock: "Close toolbar",
      openUrlTitle: "Open site in new tab",
      close: "Close",
      urlPlaceholder: "Address or search...",
      openOnComputer: "Open on computer",
      touchCursor: "Touch & cursor",
      slow: "Slow",
      fast: "Fast",
      balanced: "Balanced",
      cursorOverlay: "Touchpad cursor overlay",
      cursorOverlayHelp: "Show a crisp SVG pointer in trackpad mode",
      cursorLayer: "Cursor overlay",
      cursorSize: "Cursor size",
      small: "Small",
      medium: "Medium",
      large: "Large",
      imageQuality: "Image quality / latency",
      ultraFast: "Ultra fast",
      sharp: "Sharp",
      displaySelect: "Display selection",
      mediaControls: "Volume & media controls",
      volumeDown: "Volume down",
      mute: "Mute",
      volumeUp: "Volume up",
      previous: "Previous",
      playPause: "Play / pause",
      next: "Next",
      clipboard: "Clipboard",
      clipboardHelp: "Move text between your phone and computer.",
      clipboardPlaceholder: "Type or paste text here...",
      getFromPc: "Get from computer",
      sendToPc: "Send to computer",
      copyOnPhone: "Copy on phone",
      done: "Done",
      clipboardUnavailable: "The computer's clipboard is not available.",
      copyFailed: "Could not copy. Select the text and copy it yourself.",
      presenter: "Present",
      presenterStart: "Start",
      presenterBlank: "Black screen",
      presenterEnd: "End",
      slidePrevious: "Previous",
      slideNext: "Next",
      viewOnly: "View only",
      kicked: "The computer ended the connection.",
      locked: "Too many wrong PINs. Try again in {s} seconds.",
    },
    de: {
      appTitle: "DeskLink — Fernsteuerung",
      brandBadge: "Dein Computer in der Tasche",
      subtitle: "Öffne DeskLink auf dem Computer. Scanne den QR-Code auf der Seite „Verbinden“ mit dem Knopf unten oder der Kamera-App, oder gib die Daten ein.",
      hostLabel: "Computer-Adresse (IP:Port)",
      hostPlaceholder: "z. B. 192.168.1.35:8765",
      pinLabel: "Sicherheits-PIN",
      pinPlaceholder: "PIN auf dem Computer",
      connect: "Mit Computer verbinden",
      connecting: "Verbindung...",
      tip: "Tipp:",
      tipText: "Adresse und PIN stehen im DeskLink-Fenster unter „Gleiches WLAN“. Einmal eingeben, das Handy merkt sie sich.",
      touch: "Direkt",
      trackpad: "Touchpad",
      connected: "Verbunden",
      reconnecting: "Erneut verbinden...",
      invalidPin: "Falsche PIN. Prüfe die auf dem Computer angezeigte PIN.",
      outdatedPage: "Diese Seite ist veraltet. Lade sie neu oder aktualisiere die App.",
      unreachable: "Computer über das gleiche WLAN nicht erreichbar. Diese Verbindung klappt nur, wenn das Handy im WLAN des Computers ist. Bei mobilen Daten oder in einem anderen Netz scanne in DeskLink am Computer den Code unter Verbinden > Fernzugriff.",
      accessibilityRequired: "Erlaube DeskLink auf dem Mac unter Systemeinstellungen > Datenschutz & Sicherheit > Bedienungshilfen und starte DeskLink neu.",
      inputUnavailable: "Die Desktop-Steuerung ist nicht verfügbar. Verwende DeskLink unter Linux in einer Xorg/X11-Sitzung; Wayland wird derzeit nicht unterstützt.",
      hostRequired: "Bitte die Computer-IP eingeben (z. B. 192.168.1.35:8765).",
      keyboard: "Tastatur",
      openSite: "Seite öffnen",
      back: "Zurück",
      refresh: "Neu laden",
      settings: "Einstellungen & Medien",
      appearance: "Darstellung",
      dark: "Dunkel",
      light: "Hell",
      monitor: "Bildschirm",
      menu: "Menü",
      tools: "Werkzeuge",
      quickControls: "Schnellzugriff",
      moreTools: "Mehr",
      lessTools: "Weniger",
      allDisplays: "Alle Monitore",
      allShort: "Alle",
      display: "Monitor",
      language: "Sprache",
      toggleTheme: "Design wechseln",
      toggleThemeToLight: "Helles Design",
      toggleThemeToDark: "Dunkles Design",
      zoom: "Zoom",
      fullscreen: "Vollbild",
      hideHud: "Nur den Bildschirm zeigen",
      showHud: "Menü anzeigen",
      homeScreenHint: "Safari kann keinen Vollbildmodus. Tippe dafür auf Teilen > Zum Home-Bildschirm und öffne DeskLink von dort.",
      settingsTitle: "Einstellungen",
      disconnect: "Verbindung trennen",
      showPin: "PIN anzeigen",
      hidePin: "PIN ausblenden",
      leftClick: "Linksklick",
      doubleClick: "Doppelklick",
      rightClick: "Rechtsklick",
      typeText: "Text eingeben (Unicode unterstützt)...",
      send: "Senden",
      enter: "Enter",
      delete: "Löschen",
      selectAll: "Alles auswählen",
      copy: "Kopieren",
      paste: "Einfügen",
      undo: "Rückgängig",
      windowsKey: "Windows",
      newTab: "Neuer Tab",
      closeTab: "Tab schließen",
      previousTab: "Vorheriger Tab",
      nextTab: "Nächster Tab",
      switchWindow: "Fenster wechseln",
      addressBar: "Adressleiste",
      closeDock: "Werkzeugleiste schließen",
      openUrlTitle: "Seite in neuem Tab öffnen",
      close: "Schließen",
      urlPlaceholder: "Adresse oder Suche...",
      openOnComputer: "Am Computer öffnen",
      touchCursor: "Touch & Mauszeiger",
      slow: "Langsam",
      fast: "Schnell",
      balanced: "Ausgewogen",
      cursorOverlay: "Touchpad-Zeiger",
      cursorOverlayHelp: "Scharfen SVG-Zeiger im Touchpad-Modus anzeigen",
      cursorLayer: "Zeiger-Ebene",
      cursorSize: "Zeigergröße",
      small: "Klein",
      medium: "Mittel",
      large: "Groß",
      imageQuality: "Bildqualität / Latenz",
      ultraFast: "Ultraschnell",
      sharp: "Scharf",
      displaySelect: "Monitor wählen",
      mediaControls: "Lautstärke & Mediensteuerung",
      volumeDown: "Leiser",
      mute: "Stumm",
      volumeUp: "Lauter",
      previous: "Zurück",
      playPause: "Wiedergabe / Pause",
      next: "Weiter",
      clipboard: "Ablage",
      clipboardHelp: "Text zwischen Handy und Computer übertragen.",
      clipboardPlaceholder: "Text hier eingeben oder einfügen...",
      getFromPc: "Vom Computer holen",
      sendToPc: "An Computer senden",
      copyOnPhone: "Aufs Handy kopieren",
      done: "Fertig",
      clipboardUnavailable: "Die Zwischenablage des Computers ist nicht verfügbar.",
      copyFailed: "Kopieren fehlgeschlagen. Markiere den Text und kopiere ihn selbst.",
      presenter: "Präsentieren",
      presenterStart: "Start",
      presenterBlank: "Schwarz",
      presenterEnd: "Beenden",
      slidePrevious: "Zurück",
      slideNext: "Weiter",
      viewOnly: "Nur ansehen",
      kicked: "Der Computer hat die Verbindung beendet.",
      locked: "Zu viele falsche PINs. Versuche es in {s} Sekunden erneut.",
    },
  };

  // Normalized cursor position [0..1, 0..1]
  let cursorNormX = 0.5;
  let cursorNormY = 0.5;
  let activeMonitorWidth = 0;
  let activeMonitorHeight = 0;
  let displays = [];
  let activeDisplay = 1;

  const presets = {
    ultra: { quality: 40, fps: 35, max_width: 896 },
    fast: { quality: 50, fps: 30, max_width: 1024 },
    balanced: { quality: 60, fps: 28, max_width: 1200 },
    sharp: { quality: 78, fps: 20, max_width: 1500 },
  };

  // ===== Helpers =====
  function clamp01(v) {
    if (typeof v !== "number" || Number.isNaN(v)) return 0.5;
    return Math.max(0, Math.min(1, v));
  }

  function showError(msg) {
    connectError.textContent = msg;
    connectError.classList.remove("hidden");
  }

  function clearError() {
    connectError.classList.add("hidden");
    connectError.textContent = "";
  }

  function updatePinVisibility() {
    if (!pinInput || !pinToggleBtn) return;
    const t = translations[currentLanguage];
    pinInput.type = pinVisible ? "text" : "password";
    pinRevealIcon.classList.toggle("hidden", pinVisible);
    pinHideIcon.classList.toggle("hidden", !pinVisible);
    const label = pinVisible ? t.hidePin : t.showPin;
    pinToggleBtn.title = label;
    pinToggleBtn.setAttribute("aria-label", label);
  }

  function updateQuickToolsButton() {
    if (!dockMoreBtn || !dockMoreTools || !dockMoreLabel) return;
    const t = translations[currentLanguage];
    dockMoreTools.classList.toggle("hidden", !quickToolsOpen);
    dockMoreBtn.setAttribute("aria-expanded", String(quickToolsOpen));
    dockMoreLabel.textContent = quickToolsOpen ? t.lessTools : t.moreTools;
  }

  function normalizeHost(raw) {
    const input = (raw || "").trim();
    if (!input) return "";
    try {
      const candidate = /^[a-z][a-z\d+.-]*:\/\//i.test(input) ? input : `http://${input}`;
      const parsed = new URL(candidate);
      if (!["http:", "https:", "ws:", "wss:"].includes(parsed.protocol)) return "";
      if (!parsed.hostname || parsed.username || parsed.password) return "";
      if (parsed.pathname !== "/" || parsed.search || parsed.hash) return "";
      return parsed.port ? parsed.host : `${parsed.host}:8765`;
    } catch {
      return "";
    }
  }

  function sendCmd(obj) {
    if (ws && ws.readyState === WebSocket.OPEN) {
      ws.send(JSON.stringify(obj));
    }
  }

  function sendBinary(bytes) {
    if (ws && ws.readyState === WebSocket.OPEN) ws.send(bytes);
  }

  function features() {
    return window.DeskLinkFeatures || null;
  }

  // An iPhone browser has no full screen; a DeskLink added to the Home Screen opens without bars.
  const inBrowserOnIphone = /iPhone|iPod/.test(navigator.userAgent)
    && !navigator.standalone
    && !(window.matchMedia && window.matchMedia("(display-mode: standalone), (display-mode: fullscreen)").matches)
    && !(window.Capacitor && window.Capacitor.isNativePlatform && window.Capacitor.isNativePlatform());

  function suggestHomeScreen(always) {
    if (!inBrowserOnIphone || !features()) return;
    if (!always) {
      try {
        if (localStorage.getItem("desklink_home_hint")) return;
        localStorage.setItem("desklink_home_hint", "1");
      } catch {}
    }
    features().notice(translations[currentLanguage].homeScreenHint, null, null, 10000);
  }

  function updateStatusLabel() {
    const msPart = lastPingMs !== null ? ` • ${lastPingMs}ms` : "";
    const name = pcName || translations[currentLanguage].connected;
    statusText.textContent = `${name}${msPart}`;
  }

  function applyLanguage(language) {
    if (!translations[language]) language = "tr";
    currentLanguage = language;
    writeStorage("desklink_language", language);
    if (languageSelect) languageSelect.value = language;
    if (settingsLanguageSelect) settingsLanguageSelect.value = language;
    document.documentElement.lang = language;

    const t = translations[language];
    document.title = t.appTitle;
    document.querySelectorAll("[data-i18n]").forEach((element) => {
      const key = element.dataset.i18n;
      if (t[key]) element.textContent = t[key];
    });
    document.querySelectorAll("[data-i18n-title]").forEach((element) => {
      const key = element.dataset.i18nTitle;
      if (t[key]) element.title = t[key];
    });
    document.querySelectorAll("[data-i18n-placeholder]").forEach((element) => {
      const key = element.dataset.i18nPlaceholder;
      if (t[key]) element.placeholder = t[key];
    });
    document.querySelectorAll("[data-i18n-aria-label]").forEach((element) => {
      const key = element.dataset.i18nAriaLabel;
      if (t[key]) element.setAttribute("aria-label", t[key]);
    });

    if (!remoteScreen.classList.contains("hidden")) {
      modeLabel.textContent = interactionMode === "trackpad" ? t.trackpad : t.touch;
      modeBtn.title = `${t.touch} / ${t.trackpad}`;
      hudShowBtn.title = t.showHud;
      dockOpenBtn.title = t.tools;
    }
    updatePinVisibility();
    updateQuickToolsButton();
    labelMonitors();
    if (pinSaved) pinInput.placeholder = "••••••";
    connectError.classList.add("hidden"); // It was written in the other language.
    if (connectThemeLabel) {
      connectThemeLabel.textContent = currentTheme === "dark" ? t.toggleThemeToLight : t.toggleThemeToDark;
    }
    if (connectThemeBtn) connectThemeBtn.title = t.toggleTheme;
    if (settingsBtn) settingsBtn.title = t.settingsTitle;
    if (zoomBtn) zoomBtn.title = t.zoom;
    if (fullscreenBtn) fullscreenBtn.title = t.fullscreen;
    if (hudHideBtn) hudHideBtn.title = t.hideHud;
    if (disconnectBtn) disconnectBtn.title = t.disconnect;
    if (features()) features().applyLanguage();
    if (window.DeskLinkPanel) window.DeskLinkPanel.applyLanguage();
    if (window.DeskLinkSendTo) window.DeskLinkSendTo.applyLanguage();
    if (window.DeskLinkBackup) window.DeskLinkBackup.applyLanguage();
    if (window.DeskLinkPhones) window.DeskLinkPhones.applyLanguage();
    if (window.DeskLinkUpdate) window.DeskLinkUpdate.applyLanguage();
    if (statusText && statusDot.classList.contains("reconnecting")) {
      statusText.textContent = t.reconnecting;
    } else if (statusText && !remoteScreen.classList.contains("hidden")) {
      updateStatusLabel();
    }
  }

  // ===== Theme Management =====
  function applyTheme(theme) {
    currentTheme = theme === "light" ? "light" : "dark";
    document.documentElement.setAttribute("data-theme", currentTheme);
    writeStorage("desklink_theme", currentTheme);

    if (themeColorMeta) {
      themeColorMeta.setAttribute("content", currentTheme === "light" ? "#F3F6FB" : "#080B14");
    }

    if (connectThemeIcon && connectThemeLabel) {
      const t = translations[currentLanguage];
      connectThemeSun.classList.toggle("hidden", currentTheme !== "dark");
      connectThemeMoon.classList.toggle("hidden", currentTheme === "dark");
      connectThemeLabel.textContent = currentTheme === "dark" ? t.toggleThemeToLight : t.toggleThemeToDark;
    }

    document.querySelectorAll("[data-theme-choice]").forEach((btn) => {
      btn.classList.toggle("active", btn.dataset.themeChoice === currentTheme);
    });
  }

  // ===== Bottom Dock Toggle (Aç/Kapa) =====
  function applyDockState(open, shouldRefit = true) {
    dockOpen = Boolean(open);
    writeStorage("desklink_dock_open", dockOpen ? "true" : "false");
    bottomDock.classList.toggle("collapsed", !dockOpen);
    dockOpenBtn.classList.toggle("hidden", dockOpen);
    if (shouldRefit) {
      requestAnimationFrame(() => {
        fitCanvasToViewport();
        updateTransform();
      });
    }
  }

  // ===== Cursor Overlay Engine =====
  function syncServerCursorConfig() {
    // Disable server-side JPEG cursor drawing when client SVG overlay is active in Touchpad mode
    const drawServer = !(interactionMode === "trackpad" && cursorEnabled);
    sendCmd({ type: "config", draw_server_cursor: drawServer });
  }

  function applyCursorPreferences() {
    cursorOverlay.classList.remove("size-sm", "size-md", "size-lg");
    cursorOverlay.classList.add(`size-${cursorSize}`);

    const showOverlay = interactionMode === "trackpad" && cursorEnabled;
    cursorOverlay.classList.toggle("hidden", !showOverlay);

    if (cursorToggleBtn) {
      cursorToggleBtn.classList.toggle("active", cursorEnabled);
      cursorToggleBtn.setAttribute("aria-checked", cursorEnabled ? "true" : "false");
    }

    document.querySelectorAll("[data-cursor-size]").forEach((btn) => {
      btn.classList.toggle("active", btn.dataset.cursorSize === cursorSize);
    });

    if (showOverlay) {
      updateCursorPosition();
    }
  }

  function getCursorViewportPoint() {
    const vpRect = viewport.getBoundingClientRect();
    const canvasRect = screenCanvas.getBoundingClientRect();
    if (!canvasRect.width || !canvasRect.height) return null;
    return {
      x: (canvasRect.left - vpRect.left) + cursorNormX * canvasRect.width,
      y: (canvasRect.top - vpRect.top) + cursorNormY * canvasRect.height,
    };
  }

  function updateCursorPosition() {
    if (interactionMode !== "trackpad" || !cursorEnabled) return;
    const pt = getCursorViewportPoint();
    if (!pt) return;
    cursorOverlay.style.transform = `translate3d(${pt.x.toFixed(1)}px, ${pt.y.toFixed(1)}px, 0)`;
  }

  function showCursorClickRing(isRight = false) {
    if (interactionMode !== "trackpad" || !cursorEnabled) return;
    const pt = getCursorViewportPoint();
    if (!pt) return;
    const ring = document.createElement("div");
    ring.className = "cursor-click-ring" + (isRight ? " right" : "");
    ring.style.left = `${pt.x.toFixed(1)}px`;
    ring.style.top = `${pt.y.toFixed(1)}px`;
    viewport.appendChild(ring);
    setTimeout(() => ring.remove(), 220);
  }

  // ===== Viewport & Canvas Transform =====
  function updateTransform() {
    // Keep the picture from being dragged out of view
    const limitX = Math.max(0, (screenCanvas.clientWidth * (zoomLevel - 1)) / 2);
    const limitY = Math.max(0, (screenCanvas.clientHeight * (zoomLevel - 1)) / 2);
    panX = Math.max(-limitX, Math.min(limitX, panX));
    panY = Math.max(-limitY, Math.min(limitY, panY));
    screenCanvas.style.transform = `translate(${panX}px, ${panY}px) scale(${zoomLevel})`;
    zoomBtn.textContent = `${Number(zoomLevel.toFixed(2))}x`;
    zoomBtn.classList.toggle("active", zoomLevel > 1);
    updateCursorPosition();
    scheduleDetail();
  }

  // Zoom around where the pinch began, and move the picture with the fingers
  function pinchTo(newZoom, midX, midY) {
    const next = Math.max(1, Math.min(MAX_ZOOM, newZoom));
    const ratio = next / pinchStartZoom;
    const focusX = pinchMidX - pinchBaseX;
    const focusY = pinchMidY - pinchBaseY;
    panX = focusX - (focusX - pinchStartPanX) * ratio + (midX - pinchMidX);
    panY = focusY - (focusY - pinchStartPanY) * ratio + (midY - pinchMidY);
    zoomLevel = next;
    updateTransform();
  }

  // Touchpad mode: when zoomed in, the picture follows the pointer near the edges
  function keepCursorInView() {
    if (zoomLevel <= 1) return;
    const pt = getCursorViewportPoint();
    if (!pt) return;
    const margin = Math.min(48, viewport.clientWidth / 6);
    const w = viewport.clientWidth;
    const h = viewport.clientHeight;
    const shiftX = pt.x < margin ? margin - pt.x : pt.x > w - margin ? w - margin - pt.x : 0;
    const shiftY = pt.y < margin ? margin - pt.y : pt.y > h - margin ? h - margin - pt.y : 0;
    if (!shiftX && !shiftY) return;
    panX += shiftX;
    panY += shiftY;
    updateTransform();
  }

  // Tell the computer how many pixels the phone can show, so a still screen is sent sharp
  let lastDetail = 0;
  let detailTimer = null;
  function scheduleDetail() {
    clearTimeout(detailTimer);
    detailTimer = setTimeout(() => {
      const width = screenCanvas.clientWidth;
      if (!width) return;
      const detail = Math.round(width * (window.devicePixelRatio || 1) * zoomLevel);
      if (Math.abs(detail - lastDetail) < 64) return;
      lastDetail = detail;
      sendCmd({ type: "config", detail });
    }, 250);
  }

  function fitCanvasToViewport() {
    if (!screenCanvas.width || !screenCanvas.height) return;
    const vw = viewport.clientWidth;
    const vh = viewport.clientHeight;
    if (!vw || !vh) return;
    const aspect = screenCanvas.width / screenCanvas.height;
    let drawW = vw;
    let drawH = vw / aspect;
    if (drawH > vh) {
      drawH = vh;
      drawW = vh * aspect;
    }
    screenCanvas.style.width = `${Math.floor(drawW)}px`;
    screenCanvas.style.height = `${Math.floor(drawH)}px`;
    updateCursorPosition();
  }

  function showRipple(clientX, clientY, isRight = false) {
    const rect = viewport.getBoundingClientRect();
    const el = document.createElement("div");
    el.className = "touch-ripple" + (isRight ? " right" : "");
    el.style.left = `${clientX - rect.left}px`;
    el.style.top = `${clientY - rect.top}px`;
    viewport.appendChild(el);
    setTimeout(() => el.remove(), 380);
  }

  function clientToNormalized(clientX, clientY) {
    const rect = screenCanvas.getBoundingClientRect();
    if (!rect.width || !rect.height) return null;
    const nx = (clientX - rect.left) / rect.width;
    const ny = (clientY - rect.top) / rect.height;
    return {
      x: clamp01(nx),
      y: clamp01(ny),
    };
  }

  async function processNextFrame() {
    if (decodingFrame || !pendingBlob) return;
    decodingFrame = true;
    const blob = pendingBlob;
    pendingBlob = null;

    try {
      if (typeof createImageBitmap === "function") {
        const bitmap = await createImageBitmap(blob);
        if (screenCanvas.width !== bitmap.width || screenCanvas.height !== bitmap.height) {
          screenCanvas.width = bitmap.width;
          screenCanvas.height = bitmap.height;
          fitCanvasToViewport();
        }
        ctx.drawImage(bitmap, 0, 0);
        bitmap.close();
      } else {
        const url = URL.createObjectURL(blob);
        await new Promise((resolve) => {
          const img = new Image();
          img.onload = () => {
            if (screenCanvas.width !== img.naturalWidth || screenCanvas.height !== img.naturalHeight) {
              screenCanvas.width = img.naturalWidth;
              screenCanvas.height = img.naturalHeight;
              fitCanvasToViewport();
            }
            ctx.drawImage(img, 0, 0);
            URL.revokeObjectURL(url);
            resolve();
          };
          img.onerror = () => {
            URL.revokeObjectURL(url);
            resolve();
          };
          img.src = url;
        });
      }
      // Immediately ACK so server sends next fresh frame with zero queue lag
      sendCmd({ type: "ack" });
    } catch {
      sendCmd({ type: "ack" });
    } finally {
      decodingFrame = false;
      if (pendingBlob) {
        processNextFrame();
      }
    }
  }

  // ===== Connection & Unlimited Auto-Reconnect =====
  const MODES = ["screen", "files", "panel"];
  function connect(host, pin, mode = "screen") {
    clearError();
    currentMode = MODES.includes(mode) ? mode : "screen";
    const cleanHost = normalizeHost(host);
    if (!cleanHost) {
      showError(translations[currentLanguage].hostRequired);
      return;
    }

    currentHost = cleanHost;
    currentRemote = null;
    // Only a key made from the PIN is kept on the phone, never the PIN itself.
    const typed = (pin || "").trim();
    const key = typed ? window.DeskLinkSecure.pinKey(typed) : readStorage("desklink_pin_key", "");
    currentPin = { key };
    writeStorage("desklink_host", currentHost);
    writeStorage("desklink_pin_key", key);

    intentionalClose = false;
    connectBtn.disabled = true;
    connectLabel.textContent = translations[currentLanguage].connecting;
    openSocket(true);
  }

  function connectRemote(target, mode = "screen") {
    clearError();
    if (!window.DeskLinkRemote) return;
    currentRemote = target;
    currentMode = MODES.includes(mode) ? mode : "screen";
    intentionalClose = false;
    openSocket(true);
  }

  function remotePaired(msg) {
    const target = currentRemote || {};
    window.DeskLinkRemote.updateComputer(msg.pc_id, {
      device: msg.device, secret: msg.secret, relay: target.relay,
    });
    currentRemote = { ...target, device: msg.device, secret: msg.secret, key: undefined };
    if (features()) features().notice(features().t("paired"));
  }

  function openSocket(isInitial = false) {
    if (reconnectTimer) {
      clearTimeout(reconnectTimer);
      reconnectTimer = null;
    }
    if (ws) {
      try { ws.close(); } catch {}
      ws = null;
    }

    const proto =
      location.protocol === "https:" && location.hostname !== "localhost"
        ? "wss:"
        : "ws:";
    // The PIN is never sent: SecureSocket proves it and encrypts everything (securelink.js).
    const url = `${proto}//${currentHost}/ws${currentMode === "files" ? "?mode=files" : ""}`;
    let socket;
    try {
      socket = currentRemote
        ? new window.DeskLinkRemote.RemoteSocket(currentRemote, {
          onPaired: remotePaired,
          mode: currentMode === "files" ? "files" : "screen", // Panel only is a screen link with no picture.
          onWaiting: (seconds) => features() && features().notice(features().t("waitingApproval", { s: seconds }), null, null, seconds * 1000),
        })
        : new window.DeskLinkSecure.SecureSocket(url, currentPin);
    } catch {
      connectBtn.disabled = false;
      connectLabel.textContent = translations[currentLanguage].connect;
      showError(translations[currentLanguage].unreachable);
      return;
    }
    socket.binaryType = "blob";
    ws = socket;
    let socketOpened = false;
    let waitedForApproval = false;
    // A wrong address can otherwise stay "connecting" for minutes
    const connectTimeout = setTimeout(() => {
      if (socket.readyState === WebSocket.CONNECTING) socket.close();
    }, currentRemote ? 130000 : 8000);

    socket.onopen = () => {
      clearTimeout(connectTimeout);
      if (ws !== socket) {
        socket.close();
        return;
      }
      socketOpened = true;
      connectBtn.disabled = false;
      connectLabel.textContent = translations[currentLanguage].connect;
      if (currentMode === "files") {
        // Files only: no screen, just the file browser on its own page.
        connectScreen.classList.add("hidden");
        keepPhoneAwake();
        if (features()) features().openFilesOnly();
        if (pingTimer) clearInterval(pingTimer);
        pingTimer = setInterval(() => {
          if (ws && ws.readyState === WebSocket.OPEN) sendCmd({ type: "ping", t: Date.now() });
        }, 5000);
        return;
      }
      connectScreen.classList.add("hidden");
      remoteScreen.classList.remove("hidden");
      // Panel only: ask for no picture before the first one is made.
      if (currentMode === "panel") sendCmd({ type: "video", on: false });
      applyLanguage(currentLanguage);
      statusDot.classList.remove("reconnecting");
      updateStatusLabel();

      // Sync saved preset & cursor preference on connect
      if (presets[activePreset]) {
        sendCmd({ type: "config", ...presets[activePreset] });
      }
      syncServerCursorConfig();
      keepPhoneAwake();

      requestAnimationFrame(() => {
        fitCanvasToViewport();
        updateTransform();
      });

      if (pingTimer) clearInterval(pingTimer);
      sendCmd({ type: "ping", t: Date.now() });
      pingTimer = setInterval(() => {
        if (ws && ws.readyState === WebSocket.OPEN) {
          sendCmd({ type: "ping", t: Date.now() });
        }
      }, 2000);
    };

    socket.onmessage = (event) => {
      if (ws !== socket) return;
      if (typeof event.data === "string") {
        try {
          const msg = JSON.parse(event.data);
          if (msg.type === "clipboard") {
            clipboardText.value = msg.text;
            showClipboardStatus("done");
            return;
          }
          if (msg.type === "clipboard_saved") {
            showClipboardStatus("done");
            return;
          }
          if (msg.type === "error" && msg.code === "clipboard_unavailable") {
            showClipboardStatus("clipboardUnavailable");
            return;
          }
          if (msg.type === "error" && (
            msg.code === "input_permission_required" || msg.code === "input_unavailable"
          )) {
            intentionalClose = true;
            showError(
              msg.code === "input_permission_required"
                ? translations[currentLanguage].accessibilityRequired
                : translations[currentLanguage].inputUnavailable,
            );
            return;
          }
          if (msg.type === "cursor") {
            if (typeof msg.x === "number" && typeof msg.y === "number") {
              cursorNormX = clamp01(msg.x);
              cursorNormY = clamp01(msg.y);
              updateCursorPosition();
            }
            return;
          }
          if (msg.type === "pong" && typeof msg.t === "number") {
            lastPingMs = Math.max(1, Date.now() - msg.t);
            updateStatusLabel();
            return;
          }
          if (msg.type === "waiting" && features()) {
            waitedForApproval = true;
            // Same network, with asking switched on: someone at the computer has to say yes.
            const seconds = Math.min(Math.max(Number(msg.seconds) || 60, 10), 120);
            features().notice(features().t("waitingApproval", { s: seconds }), null, null, seconds * 1000);
            return;
          }
          if (window.DeskLinkPanel && window.DeskLinkPanel.onMessage(msg)) return;
          if (features() && msg.type !== "meta" && features().onMessage(msg)) return;
          if (msg.type === "meta") {
            if (features()) features().onMessage(msg);
            if (Array.isArray(msg.monitors)) {
              lastDetail = 0; // A new session: say again how sharp the picture can be.
              scheduleDetail();
            }
            if (waitedForApproval && Array.isArray(msg.monitors)) {
              // Settings sent while the computer was still asking were not read.
              waitedForApproval = false;
              if (presets[activePreset]) sendCmd({ type: "config", ...presets[activePreset] });
              syncServerCursorConfig();
            }
            if (typeof msg.view_only === "boolean") {
              viewOnlyBadge.classList.toggle("hidden", !msg.view_only);
            }
            if (msg.hostname) {
              pcName = msg.hostname;
              updateStatusLabel();
            }
            if (Array.isArray(msg.monitors)) {
              const activeMon = msg.monitors.find((m) => m.index === msg.active_monitor);
              if (activeMon && activeMon.width && activeMon.height) {
                activeMonitorWidth = activeMon.width;
                activeMonitorHeight = activeMon.height;
              }
              renderMonitors(msg.monitors, msg.active_monitor);
            } else if (Number.isInteger(msg.active_monitor)) {
              markDisplay(msg.active_monitor); // Another phone or the computer switched it.
            }
          }
        } catch {}
        return;
      }

      // Binary JPEG frame -> always keep only the freshest frame
      const showFrame = (blob) => {
        if (ws !== socket) return;
        pendingBlob = blob;
        processNextFrame();
      };
      if (features()) features().onBinary(event.data, showFrame);
      else showFrame(event.data);
    };

    socket.onclose = (ev) => {
      clearTimeout(connectTimeout);
      if (ws !== socket) return;
      if (pingTimer) {
        clearInterval(pingTimer);
        pingTimer = null;
      }
      connectBtn.disabled = false;
      connectLabel.textContent = translations[currentLanguage].connect;
      resetTouches(); // The computer lets go of the button itself when the link ends.
      closeDisplays();

      if (features()) features().onDisconnected();
      if (window.DeskLinkPanel) window.DeskLinkPanel.onDisconnected();
      const refusal = { 4001: "invalidPin", 4002: "kicked", 4029: "locked", 4426: "outdatedPage" }[ev.code];
      if (refusal) {
        intentionalClose = true;
        showConnectScreen();
        showError(translations[currentLanguage][refusal].replace("{s}", ev.reason));
        return;
      }
      const remoteRefusal = {
        4404: "offline", 4401: "badKey", 4003: "revoked", 4402: "rejected", 4403: "filesOnlyDevice", 4409: "full",
        4429: "busy", 4500: "failed", 4501: "insecurePage",
      }[ev.code];
      const refusedHere = currentRemote ? remoteRefusal && (isInitial || ev.code !== 4500)
        : [4402, 4403, 4429].includes(ev.code);
      if (refusedHere && features()) {
        intentionalClose = true;
        showConnectScreen();
        showError(features().t(remoteRefusal));
        return;
      }

      if (intentionalClose) {
        showConnectScreen();
        return;
      }

      if (isInitial && !socketOpened) {
        showError(translations[currentLanguage].unreachable);
        return;
      }

      // Auto-reconnect indefinitely (never drops permanently)
      statusDot.classList.add("reconnecting");
      statusText.textContent = translations[currentLanguage].reconnecting;
      reconnectTimer = setTimeout(() => openSocket(false), 1800);
    };

    socket.onerror = () => {
      // onclose handles reconnect / error display
    };
  }

  function showConnectScreen() {
    if (features()) features().closeFilesOnly();
    remoteScreen.classList.add("hidden");
    connectScreen.classList.remove("hidden");
    urlModal.classList.add("hidden");
    settingsModal.classList.add("hidden");
    clipboardModal.classList.add("hidden");
    stopPresenter();
    if (wakeLock) {
      wakeLock.release().catch(() => {});
      wakeLock = null;
    }
  }

  // ===== Keep the phone screen on while connected =====
  let wakeLock = null;
  async function keepPhoneAwake() {
    // Browsers only offer this in the app or over HTTPS
    if (!navigator.wakeLock || document.hidden) return;
    try {
      wakeLock = await navigator.wakeLock.request("screen");
    } catch {}
  }

  document.addEventListener("visibilitychange", () => {
    if (document.hidden || !ws || intentionalClose) return;
    if (ws.readyState === WebSocket.OPEN) {
      keepPhoneAwake();
    } else if (reconnectTimer) {
      openSocket(false); // Do not make the user wait after unlocking the phone
    }
  });

  // ===== Switching screens =====
  // A button in the dock shows which screen is on view. With two screens it goes straight
  // to the other one; with more it opens a small map laid out like the real desk.
  function renderMonitors(monitors, activeIdx) {
    displays = Array.isArray(monitors) ? monitors : [];
    const several = displays.length > 2; // The first entry is all screens together.
    monitorGroup.classList.toggle("hidden", !several);
    displayBtn.classList.toggle("hidden", !several);
    // The row holds five buttons: the website button steps back when this one appears.
    if (several) dockMoreTools.prepend(urlModalBtn);
    else dockMoreBtn.before(urlModalBtn);
    urlModalBtn.classList.toggle("primary-tool", !several);
    monitorButtons.innerHTML = "";
    if (!several) {
      closeDisplays();
      return;
    }
    displays.forEach((m) => {
      const btn = document.createElement("button");
      btn.type = "button";
      btn.className = "seg-btn";
      btn.dataset.monitor = m.index;
      btn.addEventListener("click", () => switchDisplay(m.index));
      monitorButtons.appendChild(btn);
    });
    renderDisplayMap();
    markDisplay(activeIdx);
  }

  function renderDisplayMap() {
    displayMap.innerHTML = "";
    const single = displays.filter((m) => m.index !== 0 && m.width > 0 && m.height > 0);
    if (!single.length) return;
    const placed = single.every((m) => Number.isFinite(m.left) && Number.isFinite(m.top));
    let next = 0; // Older computers do not say where each screen is: put them side by side.
    const boxes = single.map((m) => {
      const box = { index: m.index, w: m.width, h: m.height, x: placed ? m.left : next, y: placed ? m.top : 0 };
      next += m.width;
      return box;
    });
    const minX = Math.min(...boxes.map((b) => b.x));
    const minY = Math.min(...boxes.map((b) => b.y));
    const width = Math.max(...boxes.map((b) => b.x + b.w)) - minX;
    const height = Math.max(...boxes.map((b) => b.y + b.h)) - minY;
    displayMap.style.setProperty("--map-ratio", String(width / height));
    boxes.forEach((b) => {
      const btn = document.createElement("button");
      btn.type = "button";
      btn.className = "display-tile";
      btn.dataset.monitor = b.index;
      btn.style.left = `${((b.x - minX) / width) * 100}%`;
      btn.style.top = `${((b.y - minY) / height) * 100}%`;
      btn.style.width = `${(b.w / width) * 100}%`;
      btn.style.height = `${(b.h / height) * 100}%`;
      const face = document.createElement("span");
      face.textContent = b.index;
      btn.appendChild(face);
      btn.addEventListener("click", () => switchDisplay(b.index));
      displayMap.appendChild(btn);
    });
  }

  function switchDisplay(index) {
    closeDisplays();
    if (index === activeDisplay) return;
    resetTouches();
    sendCmd({ type: "config", monitor: index });
    // The new screen starts whole, not zoomed into where the old one was.
    zoomLevel = 1;
    panX = 0;
    panY = 0;
    updateTransform();
    markDisplay(index);
  }

  function markDisplay(index) {
    activeDisplay = index;
    const active = displays.find((m) => m.index === index);
    if (active && active.width && active.height) {
      activeMonitorWidth = active.width;
      activeMonitorHeight = active.height;
    }
    labelMonitors();
  }

  function labelMonitors() {
    const t = translations[currentLanguage];
    const name = (index) => (index === 0 ? t.allDisplays : `${t.display} ${index}`);
    monitorButtons.querySelectorAll(".seg-btn").forEach((btn) => {
      const index = Number(btn.dataset.monitor);
      btn.textContent = name(index);
      btn.classList.toggle("active", index === activeDisplay);
    });
    displayMap.querySelectorAll(".display-tile").forEach((btn) => {
      const index = Number(btn.dataset.monitor);
      btn.setAttribute("aria-label", name(index));
      btn.setAttribute("aria-pressed", String(index === activeDisplay));
    });
    displayAllBtn.setAttribute("aria-pressed", String(activeDisplay === 0));
    displayBtnLabel.textContent = activeDisplay === 0 ? t.allShort : `${t.display} ${activeDisplay}`;
    displayBtn.title = t.displaySelect;
    displayBtn.setAttribute("aria-label", `${t.displaySelect}: ${name(activeDisplay)}`);
  }

  function closeDisplays() {
    displayModal.classList.add("hidden");
  }

  displayBtn.addEventListener("click", () => {
    const single = displays.filter((m) => m.index !== 0);
    if (single.length === 2 && activeDisplay !== 0) {
      switchDisplay(single.find((m) => m.index !== activeDisplay).index);
    } else {
      displayModal.classList.remove("hidden");
    }
  });
  displayAllBtn.addEventListener("click", () => switchDisplay(0));
  document.getElementById("closeDisplayModal").addEventListener("click", closeDisplays);
  displayModal.addEventListener("click", (e) => {
    if (e.target === displayModal) closeDisplays();
  });

  // ===== Touch & Gesture Engine =====
  let activeTouches = new Map();
  let startX = 0;
  let startY = 0;
  let lastX = 0;
  let lastY = 0;
  let moved = false;
  let draggingMouse = false;
  let longPressTimer = null;
  let longPressFired = false;
  let lastTapTime = 0;
  let twoFingerStartY = 0;
  let twoFingerStartX = 0;
  let twoFingerMoved = false;
  let twoFingerGesture = false;
  let twoFingerKind = ""; // "" | "scroll" | "pinch"
  let twoFingerStartTime = 0;
  let pinchStartDist = 0;
  let pinchStartZoom = 1;
  // Where the pinch began, so the picture follows the fingers while zooming
  let pinchStartPanX = 0;
  let pinchStartPanY = 0;
  let pinchMidX = 0;
  let pinchMidY = 0;
  let pinchBaseX = 0;
  let pinchBaseY = 0;
  let lastTapPoint = null;

  function releaseDrag() {
    if (!draggingMouse) return;
    sendCmd({ type: "mouse_up", button: "left" });
    draggingMouse = false;
  }

  // A call, a notification or another app can swallow the moment a finger lifts.
  // Whatever happens, the computer's mouse button must not stay pressed.
  function resetTouches() {
    clearTimeout(longPressTimer);
    longPressTimer = null;
    releaseDrag();
    activeTouches.clear();
    twoFingerGesture = false;
    twoFingerMoved = false;
    moved = true;
    longPressFired = true;
  }

  // Forget fingers that left without telling us, so the next touch starts clean.
  function dropLostTouches(e) {
    const live = new Set(Array.from(e.touches, (t) => t.identifier));
    for (const id of Array.from(activeTouches.keys())) {
      if (!live.has(id)) activeTouches.delete(id);
    }
    if (activeTouches.size === 0) {
      releaseDrag();
      twoFingerGesture = false;
    }
  }

  // Only the fingers on the picture: one resting on a button does not count.
  function viewportTouches(e) {
    return Array.from(e.touches).filter((t) => activeTouches.has(t.identifier));
  }

  viewport.addEventListener("touchstart", (e) => {
    e.preventDefault();
    dropLostTouches(e);
    for (const t of e.changedTouches) {
      activeTouches.set(t.identifier, { x: t.clientX, y: t.clientY });
    }
    if (activeTouches.size > 1) releaseDrag();

    if (activeTouches.size === 1) {
      const t = viewportTouches(e)[0];
      startX = lastX = t.clientX;
      startY = lastY = t.clientY;
      moved = false;
      draggingMouse = false;
      longPressFired = false;

      if (interactionMode === "touch") {
        longPressTimer = setTimeout(() => {
          if (!moved && activeTouches.size === 1) {
            longPressFired = true;
            const norm = clientToNormalized(startX, startY);
            if (norm) {
              showRipple(startX, startY, true);
              sendCmd({ type: "click", button: "right", count: 1, x: norm.x, y: norm.y });
            }
          }
        }, 460);
      }
    } else if (activeTouches.size === 2) {
      twoFingerGesture = true;
      if (longPressTimer) {
        clearTimeout(longPressTimer);
        longPressTimer = null;
      }
      const pts = viewportTouches(e);
      twoFingerStartX = (pts[0].clientX + pts[1].clientX) / 2;
      twoFingerStartY = (pts[0].clientY + pts[1].clientY) / 2;
      twoFingerMoved = false;
      twoFingerKind = "";
      twoFingerStartTime = Date.now();
      pinchStartDist = Math.hypot(pts[0].clientX - pts[1].clientX, pts[0].clientY - pts[1].clientY);
      pinchStartZoom = zoomLevel;
      pinchStartPanX = panX;
      pinchStartPanY = panY;
      pinchMidX = twoFingerStartX;
      pinchMidY = twoFingerStartY;
      const rect = screenCanvas.getBoundingClientRect();
      pinchBaseX = rect.left + rect.width / 2 - panX;
      pinchBaseY = rect.top + rect.height / 2 - panY;
    }
  }, { passive: false });

  viewport.addEventListener("touchmove", (e) => {
    e.preventDefault();
    const fingers = viewportTouches(e);
    // After a two-finger gesture the last finger must not start a drag
    if (fingers.length === 1 && twoFingerGesture) return;
    if (fingers.length === 1) {
      const t = fingers[0];
      const dx = t.clientX - lastX;
      const dy = t.clientY - lastY;
      const totalDist = Math.hypot(t.clientX - startX, t.clientY - startY);

      if (totalDist > 7) {
        moved = true;
        if (longPressTimer) {
          clearTimeout(longPressTimer);
          longPressTimer = null;
        }
      }

      if (interactionMode === "trackpad") {
        if (moved) {
          const relDx = dx * touchpadSensitivity;
          const relDy = dy * touchpadSensitivity;
          sendCmd({ type: "move_rel", dx: relDx, dy: relDy });

          // Optimistic 0ms local cursor update (snaps cleanly to authoritative server cursor packets)
          const refW = activeMonitorWidth || Math.max(screenCanvas.width * 1.4, 1280);
          const refH = activeMonitorHeight || Math.max(screenCanvas.height * 1.4, 720);
          cursorNormX = clamp01(cursorNormX + relDx / refW);
          cursorNormY = clamp01(cursorNormY + relDy / refH);
          updateCursorPosition();
          keepCursorInView();
        }
      } else {
        // Direct touch mode
        if (zoomLevel > 1) {
          if (moved) {
            panX += dx;
            panY += dy;
            updateTransform();
          }
        } else if (moved && !longPressFired) {
          const norm = clientToNormalized(t.clientX, t.clientY);
          if (norm) {
            if (!draggingMouse) {
              const startNorm = clientToNormalized(startX, startY);
              if (startNorm) {
                sendCmd({ type: "mouse_down", button: "left", x: startNorm.x, y: startNorm.y });
                draggingMouse = true;
              }
            }
            sendCmd({ type: "move_abs", x: norm.x, y: norm.y });
          }
        }
      }

      lastX = t.clientX;
      lastY = t.clientY;
    } else if (fingers.length === 2) {
      const pts = fingers;
      const midX = (pts[0].clientX + pts[1].clientX) / 2;
      const midY = (pts[0].clientY + pts[1].clientY) / 2;
      const dy = midY - twoFingerStartY;
      const dx = midX - twoFingerStartX;

      const dist = Math.hypot(pts[0].clientX - pts[1].clientX, pts[0].clientY - pts[1].clientY);

      if (!twoFingerKind) {
        const spread = Math.abs(dist - pinchStartDist);
        const travel = Math.hypot(dx, dy);
        if (spread > 22 && spread > travel) {
          twoFingerKind = "pinch";
        } else if (travel > 8) {
          twoFingerKind = "scroll";
          const norm = interactionMode === "touch" && clientToNormalized(midX, midY);
          if (norm) sendCmd({ type: "move_abs", x: norm.x, y: norm.y });
        }
        twoFingerMoved = Boolean(twoFingerKind);
      }

      if (twoFingerKind === "pinch") {
        pinchTo(pinchStartZoom * (dist / Math.max(1, pinchStartDist)), midX, midY);
      } else if (twoFingerKind === "scroll" && (Math.abs(dy) > 6 || Math.abs(dx) > 6)) {
        // Content follows the fingers, so horizontal scrolling is inverted
        sendCmd({ type: "scroll", dy: Math.round(dy * 2.4), dx: Math.round(-dx * 1.8) });
        twoFingerStartX = midX;
        twoFingerStartY = midY;
      }
    }
  }, { passive: false });

  viewport.addEventListener("touchend", (e) => {
    e.preventDefault();
    const prevCount = activeTouches.size;
    for (const t of e.changedTouches) {
      activeTouches.delete(t.identifier);
    }

    if (longPressTimer) {
      clearTimeout(longPressTimer);
      longPressTimer = null;
    }

    if (draggingMouse && activeTouches.size === 0) {
      releaseDrag();
      return;
    }

    if (twoFingerGesture) {
      if (activeTouches.size > 0) return;
      twoFingerGesture = false;
      // Two-finger tap -> Right click
      if (!twoFingerMoved && Date.now() - twoFingerStartTime < 500) {
        const norm = interactionMode === "touch" && clientToNormalized(twoFingerStartX, twoFingerStartY);
        if (norm) {
          showRipple(twoFingerStartX, twoFingerStartY, true);
          sendCmd({ type: "click", button: "right", count: 1, x: norm.x, y: norm.y });
        } else {
          showCursorClickRing(true);
          sendCmd({ type: "click", button: "right", count: 1 });
        }
      }
      return;
    }

    if (activeTouches.size === 0 && !moved && !longPressFired && prevCount === 1) {
      const now = Date.now();
      // The computer turns two quick single clicks into a double click, so each
      // tap sends one. The second reuses the first position to count as a pair.
      const isDouble =
        lastTapPoint !== null &&
        now - lastTapTime < 350 &&
        Math.hypot(startX - lastTapPoint.x, startY - lastTapPoint.y) < 40;
      const tap = isDouble ? lastTapPoint : { x: startX, y: startY };
      lastTapTime = now;
      lastTapPoint = tap;

      if (interactionMode === "trackpad") {
        showCursorClickRing(false);
        sendCmd({ type: "click", button: "left", count: 1 });
      } else {
        const norm = clientToNormalized(tap.x, tap.y);
        if (norm) {
          showRipple(startX, startY, false);
          sendCmd({ type: "click", button: "left", count: 1, x: norm.x, y: norm.y });
        }
      }
    }
  }, { passive: false });

  viewport.addEventListener("touchcancel", resetTouches, { passive: false });
  window.addEventListener("pagehide", resetTouches);
  window.addEventListener("blur", resetTouches);
  document.addEventListener("visibilitychange", () => {
    if (document.hidden) resetTouches();
  });

  // Desktop mouse clicks fallback
  viewport.addEventListener("click", (e) => {
    if ("ontouchstart" in window && navigator.maxTouchPoints > 0) return;
    const norm = clientToNormalized(e.clientX, e.clientY);
    if (norm) {
      showRipple(e.clientX, e.clientY, false);
      sendCmd({ type: "click", button: "left", count: 1, x: norm.x, y: norm.y });
    }
  });

  // ===== Toolbar & Controls =====
  connectBtn.addEventListener("click", () => connect(hostInput.value, pinInput.value));
  pinInput.addEventListener("keydown", (e) => {
    if (e.key === "Enter") connect(hostInput.value, pinInput.value);
  });

  connectThemeBtn.addEventListener("click", () => {
    applyTheme(currentTheme === "dark" ? "light" : "dark");
  });

  pinToggleBtn.addEventListener("click", () => {
    pinVisible = !pinVisible;
    updatePinVisibility();
  });

  disconnectBtn.addEventListener("click", () => {
    intentionalClose = true;
    if (ws) ws.close();
  });

  modeBtn.addEventListener("click", () => {
    resetTouches();
    interactionMode = interactionMode === "touch" ? "trackpad" : "touch";
    const isTrackpad = interactionMode === "trackpad";
    modeLabel.textContent = isTrackpad
      ? translations[currentLanguage].trackpad
      : translations[currentLanguage].touch;
    modeBtn.classList.toggle("active", isTrackpad);
    touchpadStrip.classList.toggle("hidden", !isTrackpad);
    applyCursorPreferences();
    syncServerCursorConfig();
    requestAnimationFrame(() => {
      fitCanvasToViewport();
      updateTransform();
    });
  });

  zoomBtn.addEventListener("click", () => {
    zoomLevel = zoomLevel < 1.75 ? 1.75 : zoomLevel < 2.5 ? 2.5 : 1;
    updateTransform();
  });

  // Fullscreen + Landscape orientation support
  async function toggleFullscreen() {
    try {
      if (!document.fullscreenElement) {
        await document.documentElement.requestFullscreen();
        fullscreenBtn.classList.add("active");
        if (screen.orientation && screen.orientation.unlock) {
          try { screen.orientation.unlock(); } catch {}
        }
      } else {
        await document.exitFullscreen();
        fullscreenBtn.classList.remove("active");
      }
    } catch {
      remoteScreen.classList.toggle("hud-hidden");
      hudShowBtn.classList.toggle("hidden", !remoteScreen.classList.contains("hud-hidden"));
      if (remoteScreen.classList.contains("hud-hidden")) suggestHomeScreen(true);
    }
    setTimeout(() => {
      fitCanvasToViewport();
      updateTransform();
    }, 120);
  }

  fullscreenBtn.addEventListener("click", toggleFullscreen);

  hudHideBtn.addEventListener("click", () => {
    remoteScreen.classList.add("hud-hidden");
    hudShowBtn.classList.remove("hidden");
    setTimeout(() => {
      fitCanvasToViewport();
      updateTransform();
    }, 60);
  });

  hudShowBtn.addEventListener("click", () => {
    remoteScreen.classList.remove("hud-hidden");
    hudShowBtn.classList.add("hidden");
    setTimeout(() => {
      fitCanvasToViewport();
      updateTransform();
    }, 60);
  });

  // Independently toggleable bottom dock
  dockCloseBtn.addEventListener("click", () => applyDockState(false, true));
  dockOpenBtn.addEventListener("click", () => applyDockState(true, true));
  dockMoreBtn.addEventListener("click", () => {
    quickToolsOpen = !quickToolsOpen;
    writeStorage("desklink_more_tools_open", quickToolsOpen ? "true" : "false");
    updateQuickToolsButton();
    requestAnimationFrame(() => {
      fitCanvasToViewport();
      updateTransform();
    });
  });

  // Refit canvas & cursor whenever phone rotates or resizes
  function handleViewportResize() {
    panX = 0;
    panY = 0;
    fitCanvasToViewport();
    updateTransform();
  }
  window.addEventListener("resize", handleViewportResize);
  window.addEventListener("orientationchange", () => setTimeout(handleViewportResize, 150));
  // The first time the phone is turned while connected, say how to get rid of Safari's bars.
  window.addEventListener("resize", () => {
    if (innerWidth > innerHeight && ws && ws.readyState === WebSocket.OPEN) suggestHomeScreen(false);
  });
  document.addEventListener("fullscreenchange", () => {
    fullscreenBtn.classList.toggle("active", Boolean(document.fullscreenElement));
    setTimeout(handleViewportResize, 120);
  });

  tpLeftBtn.addEventListener("click", () => {
    showCursorClickRing(false);
    sendCmd({ type: "click", button: "left", count: 1 });
  });
  tpDblBtn.addEventListener("click", () => {
    showCursorClickRing(false);
    sendCmd({ type: "click", button: "left", count: 2 });
  });
  tpRightBtn.addEventListener("click", () => {
    showCursorClickRing(true);
    sendCmd({ type: "click", button: "right", count: 1 });
  });

  // Keyboard drawer
  kbToggleBtn.addEventListener("click", () => {
    const isHidden = keyboardDrawer.classList.toggle("hidden");
    if (!isHidden) {
      kbInput.focus();
    } else {
      kbInput.blur();
    }
    requestAnimationFrame(() => {
      fitCanvasToViewport();
      updateTransform();
    });
  });

  function sendKeyboardText(pressEnter = false) {
    const val = kbInput.value;
    if (val) {
      sendCmd({ type: "type", text: val });
      kbInput.value = "";
    }
    if (pressEnter) {
      sendCmd({ type: "key", key: "enter" });
    }
  }

  kbSendBtn.addEventListener("click", () => sendKeyboardText(false));
  kbEnterBtn.addEventListener("click", () => sendKeyboardText(true));
  kbInput.addEventListener("keydown", (e) => {
    if (e.key === "Enter") {
      e.preventDefault();
      sendKeyboardText(true);
    } else if (e.key === "Backspace" && kbInput.value === "") {
      sendCmd({ type: "key", key: "backspace" });
    }
  });

  // Generic data-key and data-hotkey buttons
  document.querySelectorAll("[data-key]").forEach((btn) => {
    btn.addEventListener("click", () => {
      sendCmd({ type: "key", key: btn.dataset.key });
    });
  });

  document.querySelectorAll("[data-hotkey]").forEach((btn) => {
    btn.addEventListener("click", () => {
      const keys = btn.dataset.hotkey.split(",").map((k) => k.trim());
      sendCmd({ type: "hotkey", keys });
    });
  });

  // Open URL modal
  urlModalBtn.addEventListener("click", () => {
    urlModal.classList.remove("hidden");
    urlInput.focus();
  });
  closeUrlModal.addEventListener("click", () => urlModal.classList.add("hidden"));
  urlModal.addEventListener("click", (e) => {
    if (e.target === urlModal) urlModal.classList.add("hidden");
  });

  document.querySelectorAll("[data-url]").forEach((btn) => {
    btn.addEventListener("click", () => {
      sendCmd({ type: "open_url", url: btn.dataset.url });
      urlModal.classList.add("hidden");
    });
  });

  function addressOrSearch(input) {
    const looksLikeAddress =
      /^https?:\/\//i.test(input) || /^(localhost|[^\s/]+\.[^\s/]{2,}|\d+(\.\d+){3})(:\d+)?([/?#]\S*)?$/i.test(input);
    return looksLikeAddress ? input : `https://www.google.com/search?q=${encodeURIComponent(input)}`;
  }

  function submitUrl() {
    const u = urlInput.value.trim();
    if (u) {
      sendCmd({ type: "open_url", url: addressOrSearch(u) });
      urlInput.value = "";
      urlModal.classList.add("hidden");
    }
  }

  openUrlSubmit.addEventListener("click", submitUrl);
  urlInput.addEventListener("keydown", (e) => {
    if (e.key === "Enter") submitUrl();
  });

  // ===== Shared Clipboard =====
  function showClipboardStatus(key) {
    clipboardStatus.textContent = key ? translations[currentLanguage][key] : "";
  }

  clipboardBtn.addEventListener("click", () => {
    showClipboardStatus("");
    clipboardModal.classList.remove("hidden");
  });
  closeClipboardModal.addEventListener("click", () => clipboardModal.classList.add("hidden"));
  clipboardModal.addEventListener("click", (e) => {
    if (e.target === clipboardModal) clipboardModal.classList.add("hidden");
  });
  clipboardGetBtn.addEventListener("click", () => sendCmd({ type: "clipboard_get" }));
  clipboardSendBtn.addEventListener("click", () => {
    if (clipboardText.value) sendCmd({ type: "clipboard_set", text: clipboardText.value });
  });
  clipboardCopyBtn.addEventListener("click", async () => {
    let copied = false;
    try {
      await navigator.clipboard.writeText(clipboardText.value);
      copied = true;
    } catch {
      // Plain HTTP pages have no clipboard API, so fall back to the old command
      clipboardText.select();
      try { copied = document.execCommand("copy"); } catch {}
    }
    showClipboardStatus(copied ? "done" : "copyFailed");
  });

  // ===== Presentation Remote =====
  let presenterInterval = null;
  let presenterStartedAt = 0;

  function updatePresenterTimer() {
    const total = Math.floor((Date.now() - presenterStartedAt) / 1000);
    const pad = (n) => String(n).padStart(2, "0");
    presenterTimer.textContent = `${pad(Math.floor(total / 60))}:${pad(total % 60)}`;
  }

  function stopPresenter() {
    clearInterval(presenterInterval);
    presenterScreen.classList.add("hidden");
  }

  presenterBtn.addEventListener("click", () => {
    presenterScreen.classList.remove("hidden");
    presenterStartedAt = Date.now();
    updatePresenterTimer();
    clearInterval(presenterInterval);
    presenterInterval = setInterval(updatePresenterTimer, 1000);
  });
  closePresenter.addEventListener("click", stopPresenter);

  // ===== Settings Sheet / Drawer =====
  settingsBtn.addEventListener("click", () => settingsModal.classList.remove("hidden"));
  closeSettingsModal.addEventListener("click", () => settingsModal.classList.add("hidden"));
  settingsModal.addEventListener("click", (e) => {
    if (e.target === settingsModal) settingsModal.classList.add("hidden");
  });

  document.querySelectorAll("[data-theme-choice]").forEach((btn) => {
    btn.addEventListener("click", () => {
      applyTheme(btn.dataset.themeChoice);
    });
  });

  tpSensSlider.value = touchpadSensitivity.toFixed(1);
  tpSensValue.textContent = `${touchpadSensitivity.toFixed(1)}x`;
  tpSensSlider.addEventListener("input", () => {
    touchpadSensitivity = Math.min(3.5, Math.max(0.8, parseFloat(tpSensSlider.value) || 1.9));
    tpSensValue.textContent = `${touchpadSensitivity.toFixed(1)}x`;
    writeStorage("desklink_tp_sens", touchpadSensitivity.toFixed(1));
  });

  cursorToggleBtn.addEventListener("click", () => {
    cursorEnabled = !cursorEnabled;
    writeStorage("desklink_cursor_visible", cursorEnabled ? "true" : "false");
    applyCursorPreferences();
    syncServerCursorConfig();
  });

  document.querySelectorAll("[data-cursor-size]").forEach((btn) => {
    btn.addEventListener("click", () => {
      cursorSize = btn.dataset.cursorSize;
      writeStorage("desklink_cursor_size", cursorSize);
      applyCursorPreferences();
    });
  });

  document.querySelectorAll("[data-preset]").forEach((btn) => {
    btn.classList.toggle("active", btn.dataset.preset === activePreset);
    btn.addEventListener("click", () => {
      const p = presets[btn.dataset.preset];
      if (!p) return;
      activePreset = btn.dataset.preset;
      writeStorage("desklink_preset", activePreset);
      sendCmd({ type: "config", ...p });
      document.querySelectorAll("[data-preset]").forEach((b) => b.classList.remove("active"));
      btn.classList.add("active");
    });
  });

  if (languageSelect) {
    languageSelect.addEventListener("change", () => applyLanguage(languageSelect.value));
  }
  if (settingsLanguageSelect) {
    settingsLanguageSelect.addEventListener("change", () => applyLanguage(settingsLanguageSelect.value));
  }

  // ===== Boot / Init Preferences / Auto-Fill / QR Auto-Connect =====
  applyLanguage(["tr", "en", "de"].includes(currentLanguage) ? currentLanguage : "en");
  applyTheme(currentTheme);
  applyDockState(dockOpen, false);
  applyCursorPreferences();

  const params = new URLSearchParams(location.search);
  // The QR code puts the PIN after "#", which the browser never sends over the network.
  const queryPin = new URLSearchParams(location.hash.slice(1)).get("pin") || params.get("pin");
  if (queryPin) {
    // Keep the PIN out of the address bar, browser history, and screenshots
    history.replaceState(null, "", location.pathname);
  }
  // The web app on GitHub Pages can only connect remotely.
  const isHostedApp = location.hostname.endsWith("github.io") && location.pathname.includes("/app");
  const isServedFromServer =
    location.protocol.startsWith("http") &&
    location.hostname &&
    !isHostedApp &&
    location.hostname !== "localhost" &&
    location.hostname !== "127.0.0.1";

  window.DeskLinkApp = {
    send: sendCmd,
    sendBinary,
    bufferedAmount: () => (ws && ws.bufferedAmount) || 0,
    isOpen: () => Boolean(ws && ws.readyState === WebSocket.OPEN),
    lang: () => currentLanguage,
    showError,
    connectRemote,
    connectLocal: (mode) => connect(hostInput.value, pinInput.value, mode),
    disconnect: () => {
      intentionalClose = true;
      if (ws) ws.close();
    },
    mode: () => currentMode,
    isHostedApp: () => isHostedApp,
    isAnywhere: () => Boolean(currentRemote),
  };
  if (window.DeskLinkFeatures) window.DeskLinkFeatures.init(window.DeskLinkApp);
  if (window.DeskLinkPanel) window.DeskLinkPanel.init(window.DeskLinkApp);
  if (window.DeskLinkScanner) window.DeskLinkScanner.init(window.DeskLinkApp);
  if (window.DeskLinkPhones) window.DeskLinkPhones.init(window.DeskLinkApp);
  if (window.DeskLinkUpdate) window.DeskLinkUpdate.init(window.DeskLinkApp);

  // Opened from a pairing link: the secret is after "#", so no server saw it.
  const pairing = window.DeskLinkRemote ? window.DeskLinkRemote.parseCode(location.hash) : null;
  if (window.DeskLinkPhones) window.DeskLinkPhones.openLink(location.hash);
  if (/^#[rp]=/.test(location.hash)) history.replaceState(null, "", location.pathname + location.search);

  const savedHost = readStorage("desklink_host", "");
  // Older versions kept the PIN itself; keep only its key from now on.
  const oldPin = readStorage("desklink_pin", "");
  if (oldPin && window.DeskLinkSecure) {
    writeStorage("desklink_pin_key", window.DeskLinkSecure.pinKey(oldPin));
    try { localStorage.removeItem("desklink_pin"); } catch {}
  }
  const savedKey = readStorage("desklink_pin_key", "");

  if (isServedFromServer) {
    hostInput.value = location.host;
  } else if (savedHost) {
    hostInput.value = savedHost;
  }

  if (queryPin) {
    pinInput.value = queryPin;
  } else if (savedKey) {
    pinSaved = true;  // Leave it empty to use it
    pinInput.placeholder = "••••••";
  }

  // If opened from QR code (served by PC server with ?pin=XXXX), auto-connect immediately!
  if (isServedFromServer && queryPin) {
    connect(location.host, queryPin);
  } else if (pairing && window.DeskLinkFeatures) {
    // Known computers connect at once; a new one is shown first so the user can check it.
    window.DeskLinkFeatures.startPairing(pairing);
  }
})();
