// The pretend computer on the page. It draws a small desktop, streams it to the
// demo phone and obeys the same commands the real DeskLink computer does.
(() => {
  "use strict";
  const stage = document.getElementById("pc");
  if (!stage) return;

  const TR = document.documentElement.lang === "tr";
  const T = TR
    ? {
        slides: "Sunum", paint: "Çizim", notes: "Notlar", music: "Müzik", web: "Tarayıcı",
        deck: [
          ["Uzay tatili", "Bavulunu hazırla, yola çıkıyoruz"],
          ["Yol sadece üç gün", "Pencere kenarı herkese yeter"],
          ["Manzara bedava", "Dönüş biletini unutma"],
        ],
        paintHint: "Buraya çiz",
        notesHint: "Telefondan bir şey yaz…",
        song: "Pazar Sabahı", artist: "Örnek Orkestra",
        offline: ["Bu örnek bilgisayar internete bağlı değil.", "Seninki bu adresi tarayıcıda açardı."],
        wallpaper: "Duvar kâğıdını değiştir", closeAll: "Pencereleri kapat",
        openFile: "Aç", setWallpaper: "Masaüstü arka planı yap", closeWindow: "Pencereyi kapat",
        opened: "{name} açıldı. Penceredeki × ile kapatabilirsin.", wallpaperSet: "{name} artık masaüstü arka planı.",
        volume: "Ses", muted: "Sessiz",
        poke: "Burası bilgisayar. Onu telefondan kontrol et.",
        documents: "Belgeler", desktop: "Masaüstü", trip: "Tatil", backup: "Resimler › DeskLink Backup", saved: "Kaydedildi, açılmadı",
        files: ["tatil-plani.txt", "butce.xlsx", "bilet.pdf", "kumsal.jpg"],
        notes2: { "tatil-plani.txt": "Tatil planı\n1. gün: kumsal\n2. gün: tekne turu\n3. gün: dönüş", "alisveris-listesi.txt": "Alışveriş\nSüt, ekmek\nÇilek\nMangal kömürü" },
        samples: [["tatil-foto.jpg", "sunset"], ["alisveris-listesi.txt", "note"]],
        locked: "Kilitli", lockedHint: "Açmak için dokun",
        downloaded: "Dosya telefona indi. Telefonda içini görebilirsin; örnekte gerçekten bir şey indirilmez.",
        voiceSample: "Claude, bu haftaki toplantı notlarını kısaca özetle",
        start: {
          slides: "Telefonda sunum kumandası açıldı. Sonraki slayt için büyük düğmeye dokun.",
          paint: "Telefondaki ekranın üstünde sürükleyerek çiz.",
          notes: "Telefonda Klavye’ye dokun, yaz ve Gönder’e bas.",
          music: "Telefondaki ekranda oynat düğmesine dokun.",
          pad: "Telefon dokunmatik yüzey oldu. Parmağını kaydır, imleç bilgisayarda gezsin; dokunmak tıklar.",
          clip: "Pano telefonda açıldı. Bir şey yaz ve Bilgisayara gönder’e bas ya da Bilgisayardan al.",
          files: "Telefonda Dosyalar açıldı. Bir dosyaya dokunup indir ya da Gönder ile örnek bir fotoğraf veya not yolla.",
          voice: "Telefonda mikrofona dokun ve konuş. Örnekte bir cümle senin yerine söylenir.",
          panel: "Telefonda Panel açıldı: canlı işlemci, bellek ve ekran kartı bilgileri. Bir butona bas, mesela Masaüstü ya da Oynat.",
        },
        done: {
          slides: "Slayt değişti. Odanın öbür ucundan da çalışır.",
          paint: "Güzel çizim. Dokunuşların fare gibi çalıştı.",
          notes: "Yazdığın bilgisayara ulaştı.",
          music: "Çalıyor. Ses de telefondan ayarlanır.",
          files: "Dosya masaüstüne geldi; bilgisayar onu yalnızca kaydetti, açmadı. Açmak için çift dokun; fotoğrafa sağ tıklayıp arka plan yapabilirsin.",
          voice: "Söylediklerin bilgisayara yazıldı. Gerçekte imlecin olduğu yere yazar: Claude, not, arama kutusu.",
          panel: "Buton bilgisayarda çalıştı. Panel'e kendi butonlarını da ekleyebilirsin.",
        },
      }
    : {
        slides: "Slides", paint: "Paint", notes: "Notes", music: "Music", web: "Browser",
        deck: [
          ["Holiday in space", "Pack your bags, we leave soon"],
          ["Only three days away", "Everyone gets a window seat"],
          ["The view is free", "Remember your return ticket"],
        ],
        paintHint: "Draw here",
        notesHint: "Type something on the phone…",
        song: "Sunday Morning", artist: "The Example Band",
        offline: ["This demo computer is not online.", "Yours would open this address."],
        wallpaper: "Change wallpaper", closeAll: "Close windows",
        openFile: "Open", setWallpaper: "Set as desktop background", closeWindow: "Close window",
        opened: "{name} is open. Close it with the × on its window.", wallpaperSet: "{name} is now the desktop background.",
        volume: "Volume", muted: "Muted",
        poke: "This is the computer. Use the phone to control it.",
        documents: "Documents", desktop: "Desktop", trip: "Trip", backup: "Pictures › DeskLink Backup", saved: "Saved, not opened",
        files: ["trip-plan.txt", "budget.xlsx", "ticket.pdf", "beach.jpg"],
        notes2: { "trip-plan.txt": "Trip plan\nDay 1: the beach\nDay 2: boat tour\nDay 3: home", "shopping-list.txt": "Shopping\nMilk, bread\nStrawberries\nCharcoal" },
        samples: [["holiday-photo.jpg", "sunset"], ["shopping-list.txt", "note"]],
        locked: "Locked", lockedHint: "Tap to unlock",
        downloaded: "The file reached the phone. You can see what is inside; the demo does not really download anything.",
        voiceSample: "Claude, give me a short summary of this week's meeting notes",
        start: {
          slides: "The presentation remote is open on the phone. Tap the big button for the next slide.",
          paint: "Drag across the screen on the phone to draw.",
          notes: "Tap Keyboard on the phone, type, then press Send.",
          music: "Tap the play button on the phone’s screen.",
          pad: "The phone is a touchpad now. Slide your finger to move the pointer; tap to click.",
          clip: "The clipboard is open on the phone. Type something and send it to the computer, or get it from the computer.",
          files: "Files is open on the phone. Tap a file to download it, or tap Send to send a sample photo or note.",
          voice: "Tap the microphone on the phone and talk. In the demo, a sentence is spoken for you.",
          panel: "The panel is open on the phone: live processor, memory and graphics numbers. Press a button, like Desktop or Play.",
        },
        done: {
          slides: "The slide changed. It works from across the room too.",
          paint: "Nice drawing. Your finger worked like a mouse.",
          notes: "Your words reached the computer.",
          files: "The file landed on the desktop; the computer only saved it, it did not open it. Double-tap to open it, or right-click a photo to make it the background.",
          voice: "Your words were typed on the computer. For real, they go where the cursor is: Claude, a note, a search box.",
          panel: "The button worked on the computer. You can add your own buttons to the panel too.",
          music: "Playing. You can change the volume from the phone too.",
        },
      };

  const W = 960;
  const H = 540;
  const BAR = 60; // taskbar height
  const TITLE = 40; // window title height
  const SCALE = stage.width / W;
  const FONT = '"Instrument Sans", "Segoe UI", sans-serif';
  const COLORS = { slides: "#4b53e0", paint: "#e2557b", notes: "#e8a317", music: "#1f9d8f", web: "#3c7fd6" };
  const WALLPAPERS = [["#20285e", "#62d5d0"], ["#5b2a5e", "#ffb37a"], ["#12493f", "#c8e26b"]];
  const PENS = ["#e2557b", "#4b53e0", "#1f9d8f"];
  const ICONS = ["slides", "paint", "notes", "music"];

  const clamp = (value, low, high) => Math.max(low, Math.min(high, value));
  const inside = (p, r) => p.x >= r.x && p.x <= r.x + r.w && p.y >= r.y && p.y <= r.y + r.h;

  const pc = {
    x: W * 0.55, y: H * 0.5, wallpaper: 0, menu: null, start: false,
    windows: [], slide: 0, show: false, black: false,
    strokes: [], pen: 0, text: "", selected: false, undo: [], clipboard: "",
    playing: false, played: 24, volume: 60, muted: false, volumeUntil: 0,
    url: "", ring: null, drag: null, received: [], lockedUntil: 0, busy: 0,
  };
  let link = null; // the connected phone
  let ackPending = false;
  let dirty = true;

  // ----- Drawing -----
  const paintSurface = document.createElement("canvas");
  paintSurface.width = stage.width;
  paintSurface.height = stage.height;
  const g = paintSurface.getContext("2d");
  const out = stage.getContext("2d");

  function box(x, y, w, h, r, fill) {
    g.beginPath();
    g.roundRect(x, y, w, h, r);
    g.fillStyle = fill;
    g.fill();
  }

  function label(text, x, y, size, color, { weight = 500, align = "left", width } = {}) {
    g.font = `${weight} ${size}px ${FONT}`;
    g.textAlign = align;
    g.textBaseline = "middle";
    g.fillStyle = color;
    g.fillText(text, x, y, width);
  }

  function icon(id, x, y, size) {
    box(x, y, size, size, size * 0.24, COLORS[id]);
    g.save();
    g.translate(x + size / 2, y + size / 2);
    g.scale(size / 64, size / 64);
    g.strokeStyle = g.fillStyle = "#fff";
    g.lineWidth = 5;
    g.lineCap = g.lineJoin = "round";
    g.beginPath();
    if (id === "slides") {
      g.roundRect(-19, -15, 38, 25, 4);
      g.moveTo(0, 10);
      g.lineTo(0, 19);
    } else if (id === "paint") {
      g.moveTo(-17, 12);
      g.bezierCurveTo(-12, -28, 2, 32, 17, -12);
    } else if (id === "notes") {
      for (const [row, len] of [[-11, 17], [1, 17], [13, 4]]) {
        g.moveTo(-17, row);
        g.lineTo(len, row);
      }
    } else if (id === "music") {
      g.moveTo(-7, 13);
      g.lineTo(-7, -15);
      g.lineTo(13, -18);
      g.lineTo(13, 9);
      g.moveTo(-7, 13);
      g.arc(-12, 13, 5, 0, 7);
      g.moveTo(13, 9);
      g.arc(8, 9, 5, 0, 7);
    } else {
      g.arc(0, 0, 18, 0, 7);
      g.moveTo(-18, 0);
      g.lineTo(18, 0);
      g.ellipse(0, 0, 8, 18, 0, 0, 7);
    }
    g.stroke();
    g.restore();
  }

  // A small made-up photo: a beach, or a sunset over hills.
  function drawPhoto(ctx, scene, x, y, w, h) {
    ctx.save();
    ctx.beginPath();
    ctx.rect(x, y, w, h);
    ctx.clip();
    ctx.translate(x, y);
    ctx.scale(w / 320, h / 220);
    const sky = ctx.createLinearGradient(0, 0, 0, 150);
    if (scene === "sunset") {
      sky.addColorStop(0, "#5b2a5e");
      sky.addColorStop(1, "#ff9e7a");
    } else {
      sky.addColorStop(0, "#62b6f0");
      sky.addColorStop(1, "#bfeee9");
    }
    ctx.fillStyle = sky;
    ctx.fillRect(0, 0, 320, 220);
    ctx.fillStyle = "#ffd45e";
    ctx.beginPath();
    ctx.arc(scene === "sunset" ? 160 : 250, scene === "sunset" ? 128 : 52, scene === "sunset" ? 42 : 26, 0, 7);
    ctx.fill();
    if (scene === "sunset") {
      ctx.fillStyle = "#20285e";
      ctx.beginPath();
      ctx.moveTo(0, 220); ctx.lineTo(0, 150); ctx.lineTo(70, 98); ctx.lineTo(130, 150); ctx.lineTo(205, 92); ctx.lineTo(320, 160); ctx.lineTo(320, 220);
      ctx.fill();
      ctx.fillStyle = "#141a42";
      ctx.fillRect(0, 178, 320, 42);
    } else {
      ctx.fillStyle = "#4b53e0";
      ctx.fillRect(0, 120, 320, 46);
      ctx.fillStyle = "#7be0d8";
      for (let i = 0; i < 6; i += 1) ctx.fillRect(18 + i * 52, 132 + (i % 2) * 14, 26, 4);
      ctx.fillStyle = "#f3d9a4";
      ctx.beginPath();
      ctx.moveTo(0, 220); ctx.lineTo(0, 166); ctx.quadraticCurveTo(160, 150, 320, 172); ctx.lineTo(320, 220);
      ctx.fill();
      ctx.fillStyle = "#e2557b";
      ctx.beginPath();
      ctx.moveTo(84, 190); ctx.lineTo(84, 120); ctx.lineTo(126, 186);
      ctx.fill();
    }
    ctx.restore();
  }

  function sampleKind(name) {
    if (/\.jpe?g$/i.test(name)) return /foto|photo/i.test(name) ? "sunset" : "beach";
    return T.notes2[name] ? "note" : "file";
  }

  function drawThumb(name, x, y) {
    const kind = sampleKind(name);
    if (kind === "beach" || kind === "sunset") {
      box(x - 2, y - 2, 76, 58, 8, "#ffffff");
      drawPhoto(g, kind, x + 2, y + 2, 68, 50);
      return;
    }
    box(x + 12, y, 48, 62, 8, "#ffffff");
    if (kind === "note") {
      T.notes2[name].split("\n").slice(0, 4).forEach((row, i) =>
        label(row, x + 16, y + 10 + i * 13, 9, i ? "#3b4166" : "#1a1f45", { weight: i ? 500 : 700, width: 40 }));
    } else {
      box(x + 20, y + 16, 32, 5, 2, "#c9cdf0");
      box(x + 20, y + 28, 32, 5, 2, "#c9cdf0");
      box(x + 20, y + 40, 22, 5, 2, "#c9cdf0");
    }
  }

  function drawSlide(x, y, w, h) {
    g.save();
    g.beginPath();
    g.rect(x, y, w, h);
    g.clip();
    g.translate(x, y);
    g.scale(w / 640, h / 360);
    const [title, sub] = T.deck[pc.slide];
    const sky = ["#1b1f52", "#14363f", "#42204f"][pc.slide];
    const glow = ["#ffb37a", "#62d5d0", "#ffd45e"][pc.slide];
    g.fillStyle = sky;
    g.fillRect(0, 0, 640, 360);
    g.fillStyle = "#ffffffb0";
    for (let i = 0; i < 40; i += 1) {
      const sx = (i * 137) % 640;
      const sy = (i * 83) % 250;
      if (sy < 58 || sy > 180 || sx > 520) g.fillRect(sx, sy, 2.5, 2.5);
    }
    g.fillStyle = glow;
    g.beginPath();
    g.arc([490, 430, 320][pc.slide], [250, 330, 480][pc.slide], [90, 150, 230][pc.slide], 0, 7);
    g.fill();
    if (pc.slide === 0) {
      g.strokeStyle = "#fff";
      g.lineWidth = 9;
      g.beginPath();
      g.ellipse(490, 250, 136, 28, -0.3, -0.5, 3.6);
      g.stroke();
    }
    label(title, 44, 92, 50, "#fff", { weight: 700, width: 560 });
    label(sub, 46, 146, 26, "#e6e8ff", { width: 540 });
    g.restore();
  }

  function drawNotes(w, h) {
    const size = 30;
    const line = 42;
    g.font = `500 ${size}px ${FONT}`;
    const rows = [];
    for (const paragraph of pc.text.split("\n")) {
      let row = "";
      for (const char of paragraph) {
        if (g.measureText(row + char).width > w - 48) {
          const cut = row.lastIndexOf(" ") + 1 || row.length;
          rows.push(row.slice(0, cut));
          row = row.slice(cut);
        }
        row += char;
      }
      rows.push(row);
    }
    const seen = rows.slice(-Math.floor((h - 24) / line));
    seen.forEach((row, i) => {
      const y = 36 + i * line;
      const width = g.measureText(row).width;
      if (pc.selected && row) box(22, y - 20, width + 4, 40, 4, "#b9c8ff");
      label(row, 24, y, size, "#1a1f45");
      if (i === seen.length - 1 && !pc.selected) {
        g.fillStyle = "#4b53e0";
        g.fillRect(26 + width, y - 17, 3, 34);
      }
    });
    if (!pc.text) label(T.notesHint, 34, 36, size, "#6b7196", { width: w - 60 });
  }

  const body = {
    viewer: (w, h, win) => {
      const kind = sampleKind(win.file);
      if (kind === "beach" || kind === "sunset") {
        drawPhoto(g, kind, 0, 0, w, h);
        return;
      }
      const text = kind === "note" ? T.notes2[win.file] : win.file;
      text.split("\n").forEach((row, i) =>
        label(row, 28, 44 + i * 38, i ? 24 : 28, i ? "#3b4166" : "#1a1f45", { weight: i ? 500 : 750, width: w - 56 }));
    },
    slides: (w, h) => {
      drawSlide(0, 0, w, h - 44);
      for (let i = 0; i < 3; i += 1) box(w / 2 - 62 + i * 46, h - 26, 32, 9, 4, i === pc.slide ? COLORS.slides : "#c9cde6");
    },
    paint: (w, h) => {
      if (!pc.strokes.length) label(T.paintHint, w / 2, h / 2 + 20, 32, "#8086a8", { align: "center" });
      g.save();
      g.beginPath();
      g.rect(0, 0, w, h);
      g.clip();
      g.lineCap = g.lineJoin = "round";
      g.lineWidth = 9;
      for (const stroke of pc.strokes) {
        g.strokeStyle = PENS[stroke.pen];
        g.beginPath();
        stroke.points.forEach((p, i) => (i ? g.lineTo(p.x, p.y) : g.moveTo(p.x, p.y)));
        if (stroke.points.length === 1) g.lineTo(stroke.points[0].x + 0.1, stroke.points[0].y);
        g.stroke();
      }
      g.restore();
      PENS.forEach((color, i) => {
        box(16 + i * 62, 12, 48, 48, 24, color);
        if (i === pc.pen) box(32 + i * 62, 28, 16, 16, 8, "#fff");
      });
    },
    notes: drawNotes,
    music: (w, h) => {
      box(28, 28, h - 110, h - 110, 16, COLORS.music);
      g.fillStyle = "#ffffff2e";
      for (let i = 0; i < 5; i += 1) {
        const tall = 40 + 60 * Math.abs(Math.sin(i * 1.7 + (pc.playing ? pc.played * 2.4 : 1)));
        g.fillRect(58 + i * 34, h - 112 - tall, 22, tall);
      }
      const x = h - 50;
      label(T.song, x, 70, 34, "#1a1f45", { weight: 700, width: w - x - 20 });
      label(T.artist, x, 112, 24, "#565c82", { width: w - x - 20 });
      const p = musicButton();
      g.beginPath();
      g.arc(p.x + p.w / 2, p.y + p.h / 2, p.w / 2, 0, 7);
      g.fillStyle = "#1a1f45";
      g.fill();
      g.fillStyle = "#fff";
      g.beginPath();
      const cx = p.x + p.w / 2;
      const cy = p.y + p.h / 2;
      if (pc.playing) {
        g.rect(cx - 13, cy - 15, 9, 30);
        g.rect(cx + 4, cy - 15, 9, 30);
      } else {
        g.moveTo(cx - 10, cy - 17);
        g.lineTo(cx + 18, cy);
        g.lineTo(cx - 10, cy + 17);
      }
      g.fill();
      box(28, h - 46, w - 56, 10, 5, "#d7daee");
      box(28, h - 46, ((w - 56) * (pc.played % 100)) / 100, 10, 5, COLORS.music);
    },
    web: (w, h) => {
      box(16, 12, w - 32, 46, 23, "#e9ebf7");
      label(pc.url, 38, 35, 24, "#3b4166", { width: w - 76 });
      icon("web", w / 2 - 34, h / 2 - 50, 68);
      T.offline.forEach((line, i) =>
        label(line, w / 2, h / 2 + 58 + i * 36, 26, "#3b4166", { align: "center", weight: i ? 500 : 650, width: w - 40 }));
    },
  };

  const musicButton = () => {
    const w = find("music");
    return { x: w ? w.h - TITLE - 50 : 0, y: 148, w: 76, h: 76 };
  };
  const dockSlot = (i) => ({ x: W / 2 - 138 + i * 58, y: H - BAR + 7, w: 46, h: 46 });
  const deskSlot = (i) => ({ x: 26, y: 18 + i * 114, w: 72, h: 72 });
  const isPhoto = (name) => ["beach", "sunset"].includes(sampleKind(name));
  const fileSlot = (i) => ({ x: 130, y: 14 + i * 114, w: 92, h: 104 });
  const shownFiles = () => pc.received.slice(-4);
  const fileAt = (p) => shownFiles().find((_, i) => inside(p, fileSlot(i)));
  const say = (text, name) => { hint.textContent = text.replace("{name}", name); };

  // What a right-click offers depends on what is under the pointer, like on a real desktop.
  function menuRows() {
    const target = pc.menu && pc.menu.target;
    if (target && target.file) {
      const rows = [{ text: T.openFile, run: () => openFile(target.file) }];
      if (isPhoto(target.file)) rows.push({ text: T.setWallpaper, run: () => setWallpaper(target.file) });
      return rows;
    }
    if (target && target.win) return [{ text: T.closeWindow, run: () => { pc.windows = pc.windows.filter((w) => w !== target.win); } }];
    const rows = [{ text: T.wallpaper, run: () => { pc.wallpaper = typeof pc.wallpaper === "number" ? (pc.wallpaper + 1) % 3 : 0; } }];
    if (pc.windows.length) rows.push({ text: T.closeAll, run: () => { pc.windows = []; } });
    return rows;
  }

  function openFile(name) {
    const existing = pc.windows.find((w) => w.file === name);
    if (existing) raise(existing);
    else {
      const photo = isPhoto(name);
      const [w, h] = photo ? [560, 420] : [460, 330];
      const step = (pc.windows.length % 3) * 30;
      pc.windows.push({ id: "viewer", file: name, w, h, x: 250 + step, y: clamp(20 + step, 0, H - BAR - h - 4) });
    }
    say(T.opened, name);
  }

  function setWallpaper(name) {
    pc.wallpaper = { photo: sampleKind(name) };
    say(T.wallpaperSet, name);
  }
  const startRows = () => ICONS.map((id) => ({ id, text: T[id], run: () => open(id) }));

  function drawWindow(win, front) {
    g.shadowColor = "#0b102e70";
    g.shadowBlur = front ? 30 : 12;
    g.shadowOffsetY = 8;
    box(win.x, win.y, win.w, win.h, 14, "#fff");
    g.shadowColor = "transparent";
    g.save();
    g.beginPath();
    g.roundRect(win.x, win.y, win.w, win.h, 14);
    g.clip();
    g.fillStyle = front ? "#e6e9fb" : "#d3d7ec";
    g.fillRect(win.x, win.y, win.w, TITLE);
    icon(win.file ? (isPhoto(win.file) ? "paint" : "notes") : win.id, win.x + 12, win.y + 8, 24);
    label(win.file || T[win.id], win.x + 46, win.y + 21, 21, "#1a1f45", { weight: 650, width: win.w - 110 });
    g.strokeStyle = "#1a1f45";
    g.lineWidth = 3;
    g.beginPath();
    const cx = win.x + win.w - 24;
    const cy = win.y + 20;
    g.moveTo(cx - 7, cy - 7);
    g.lineTo(cx + 7, cy + 7);
    g.moveTo(cx + 7, cy - 7);
    g.lineTo(cx - 7, cy + 7);
    g.stroke();
    g.translate(win.x, win.y + TITLE);
    body[win.id](win.w, win.h - TITLE, win);
    g.restore();
  }

  function drawPopup(popup, rows) {
    g.shadowColor = "#0b102e70";
    g.shadowBlur = 24;
    box(popup.x, popup.y, popup.w, popup.h, 14, "#fff");
    g.shadowColor = "transparent";
    rows.forEach((row, i) => {
      const y = popup.y + 8 + i * 56 + 28;
      if (inside(pc, { x: popup.x, y: y - 28, w: popup.w, h: 56 })) box(popup.x + 8, y - 25, popup.w - 16, 50, 9, "#e6e9fb");
      if (row.id) icon(row.id, popup.x + 18, y - 18, 36);
      label(row.text, popup.x + (row.id ? 68 : 22), y, 24, "#1a1f45", { width: popup.w - (row.id ? 84 : 40) });
    });
  }

  function popupRect() {
    if (pc.start) return { x: W / 2 - 200, y: H - BAR - 248, w: 260, h: 240, rows: startRows() };
    if (pc.menu) {
      const rows = menuRows();
      const h = 16 + rows.length * 56;
      return { x: clamp(pc.menu.x, 0, W - 360), y: clamp(pc.menu.y, 0, H - BAR - h), w: 350, h, rows };
    }
    return null;
  }

  function drawDesktop() {
    g.setTransform(SCALE, 0, 0, SCALE, 0, 0);
    if (pc.show) {
      if (pc.black) {
        g.fillStyle = "#000";
        g.fillRect(0, 0, W, H);
      } else {
        drawSlide(0, 0, W, H);
      }
    } else {
      if (typeof pc.wallpaper === "object") {
        drawPhoto(g, pc.wallpaper.photo, 0, 0, W, H);
        g.fillStyle = "#0b102e33";
        g.fillRect(0, 0, W, H);
      } else {
        const [back, hill] = WALLPAPERS[pc.wallpaper];
        g.fillStyle = back;
        g.fillRect(0, 0, W, H);
        g.fillStyle = hill;
        g.beginPath();
        g.arc(W * 0.8, H * 1.15, 330, 0, 7);
        g.fill();
        g.fillStyle = "#ffffff1f";
        g.beginPath();
        g.arc(W * 0.42, H * 1.35, 400, 0, 7);
        g.fill();
      }
      ICONS.forEach((id, i) => {
        const slot = deskSlot(i);
        icon(id, slot.x, slot.y, slot.w);
        label(T[id], slot.x + 36, slot.y + 90, 19, "#fff", { align: "center", weight: 600, width: 100 });
      });
      shownFiles().forEach((name, i) => {
        const x = 140, y = 18 + i * 114;
        if (pc.pick === name) box(fileSlot(i).x, fileSlot(i).y, fileSlot(i).w, fileSlot(i).h, 12, "#ffffff33");
        drawThumb(name, x, y);
        label(name, x + 36, y + 80, 15, "#fff", { align: "center", weight: 600, width: 150 });
        label(T.saved, x + 36, y + 99, 13, "#d6f7f3", { align: "center", width: 150 });
      });
      pc.windows.forEach((win, i) => drawWindow(win, i === pc.windows.length - 1));
      g.fillStyle = "#10163bf0";
      g.fillRect(0, H - BAR, W, BAR);
      const home = dockSlot(0);
      for (const [dx, dy] of [[0, 0], [19, 0], [0, 19], [19, 19]]) box(home.x + 5 + dx, home.y + 5 + dy, 16, 16, 4, "#62d5d0");
      ICONS.forEach((id, i) => {
        const slot = dockSlot(i + 1);
        icon(id, slot.x, slot.y, slot.w);
        if (find(id)) box(slot.x + 12, H - 5, 22, 4, 2, "#62d5d0");
      });
      const popup = popupRect();
      if (popup) drawPopup(popup, popup.rows);
    }
    if (pc.lockedUntil > Date.now()) {
      g.fillStyle = "#141a42";
      g.fillRect(0, 0, W, H);
      const time = new Date().toLocaleTimeString(TR ? "tr-TR" : "en-GB", { hour: "2-digit", minute: "2-digit" });
      label(time, W / 2, H / 2 - 40, 110, "#7be0d8", { align: "center", weight: 800 });
      label(T.locked, W / 2, H / 2 + 50, 30, "#fff", { align: "center", weight: 650 });
      label(T.lockedHint, W / 2, H / 2 + 92, 22, "#b9c1ec", { align: "center" });
    }
    if (pc.volumeUntil > Date.now()) {
      box(W / 2 - 170, 26, 340, 64, 18, "#10163bf2");
      label(pc.muted ? T.muted : T.volume, W / 2 - 146, 59, 24, "#fff", { weight: 600 });
      box(W / 2 - 30, 52, 176, 12, 6, "#ffffff40");
      box(W / 2 - 30, 52, pc.muted ? 0 : 1.76 * pc.volume, 12, 6, "#62d5d0");
    }
  }

  function drawPointer(ctx) {
    ctx.setTransform(SCALE, 0, 0, SCALE, 0, 0);
    if (pc.ring) {
      const age = (Date.now() - pc.ring.at) / 450;
      ctx.beginPath();
      ctx.arc(pc.ring.x, pc.ring.y, 12 + 34 * age, 0, 7);
      ctx.lineWidth = 6;
      ctx.strokeStyle = `rgba(98,213,208,${Math.max(0, 1 - age)})`;
      ctx.stroke();
    }
    ctx.translate(pc.x, pc.y);
    ctx.scale(1.7, 1.7);
    ctx.beginPath();
    for (const [x, y] of [[0, 0], [0, 17], [4.4, 13.2], [7.4, 20], [10.4, 18.6], [7.4, 12], [13, 11.6]]) ctx.lineTo(x, y);
    ctx.closePath();
    ctx.lineWidth = 1.6;
    ctx.lineJoin = "round";
    ctx.fillStyle = "#fff";
    ctx.strokeStyle = "#0b102e";
    ctx.fill();
    ctx.stroke();
  }

  let nextBeat = 0;
  let framePending = false;
  function frame() {
    const now = Date.now();
    if (pc.ring) {
      dirty = true;
      if (now - pc.ring.at > 450) pc.ring = null;
    }
    if (pc.lockedUntil && pc.lockedUntil < now) {
      pc.lockedUntil = 0;
      dirty = true;
    }
    if (pc.volumeUntil && pc.volumeUntil < now) {
      pc.volumeUntil = 0;
      dirty = true;
    }
    if (pc.playing && now > nextBeat) {
      nextBeat = now + 150;
      pc.played += 0.15;
      dirty = find("music") ? true : dirty;
    }
    if (dirty) {
      dirty = false;
      drawDesktop();
      out.setTransform(1, 0, 0, 1, 0, 0);
      out.drawImage(paintSurface, 0, 0);
      drawPointer(out);
      framePending = true;
    }
    if (framePending && link && !ackPending) sendFrame();
    requestAnimationFrame(frame);
  }

  function sendFrame() {
    const target = link;
    framePending = false;
    ackPending = true;
    // With the phone's own pointer on, the picture must not show a second one.
    const picture = target.drawPointer ? stage : paintSurface;
    picture.toBlob((blob) => {
      if (link === target && blob) target.send(blob);
      else ackPending = false;
    }, "image/jpeg", 0.82);
  }

  // ----- Apps and windows -----
  const find = (id) => pc.windows.find((win) => win.id === id);
  const top = () => pc.windows[pc.windows.length - 1];

  function open(id) {
    const existing = find(id);
    if (existing) {
      raise(existing);
      return;
    }
    const size = { slides: [620, 433], paint: [640, 430], notes: [600, 380], music: [590, 350], web: [660, 380] }[id];
    const step = (pc.windows.length % 3) * 34;
    pc.windows.push({ id, w: size[0], h: size[1], x: 180 + step, y: clamp(14 + step, 0, H - BAR - size[1] - 4) });
  }

  function raise(win) {
    pc.windows = [...pc.windows.filter((other) => other !== win), win];
  }

  function closeTop() {
    pc.windows = pc.windows.slice(0, -1);
  }

  function turn(step) {
    const next = clamp(pc.slide + step, 0, T.deck.length - 1);
    if (next === pc.slide && step > 0) pc.slide = 0;
    else pc.slide = next;
    pc.black = false;
    finish("slides");
  }

  function edit(next) {
    pc.undo = [...pc.undo.slice(-30), pc.text];
    pc.text = next.slice(-600);
    pc.selected = false;
  }

  function write(text) {
    open("notes");
    edit((pc.selected ? "" : pc.text) + text);
    if (text.trim()) finish("notes");
  }

  function press() {
    pc.ring = { x: pc.x, y: pc.y, at: Date.now() };
    if (pc.show) {
      turn(1);
      return;
    }
    const popup = popupRect();
    pc.start = false;
    pc.menu = null;
    if (popup) {
      const row = popup.rows[Math.floor((pc.y - popup.y - 8) / 56)];
      if (inside(pc, popup) && row) row.run();
      return;
    }
    if (pc.y > H - BAR) {
      if (inside(pc, dockSlot(0))) pc.start = true;
      ICONS.forEach((id, i) => inside(pc, dockSlot(i + 1)) && open(id));
      return;
    }
    const win = [...pc.windows].reverse().find((w) => inside(pc, w));
    const file = !win && fileAt(pc);
    if (file) {
      const again = pc.pick === file && Date.now() - pc.pickAt < 600;
      pc.pick = file;
      pc.pickAt = Date.now();
      if (again) openFile(file);
      return;
    }
    pc.pick = null;
    if (!win) {
      ICONS.forEach((id, i) => {
        const slot = deskSlot(i);
        if (inside(pc, { ...slot, h: slot.h + 34 })) open(id);
      });
      return;
    }
    raise(win);
    const p = { x: pc.x - win.x, y: pc.y - win.y - TITLE };
    if (p.y < 0) {
      if (p.x > win.w - 54) closeTop();
      else pc.drag = { win, dx: p.x, dy: p.y };
    } else if (win.id === "slides") {
      turn(1);
    } else if (win.id === "notes") {
      pc.selected = false;
    } else if (win.id === "music" && inside(p, musicButton())) {
      togglePlay();
    } else if (win.id === "paint") {
      const pen = PENS.findIndex((_, i) => inside(p, { x: 10 + i * 62, y: 6, w: 60, h: 60 }));
      if (pen >= 0) {
        pc.pen = pen;
      } else {
        const stroke = { pen: pc.pen, points: [p] };
        pc.strokes = [...pc.strokes.slice(-60), stroke];
        pc.drag = { win, stroke };
      }
    }
  }

  function moved() {
    const drag = pc.drag;
    if (!drag) return;
    if (drag.stroke) {
      drag.stroke.points.push({ x: pc.x - drag.win.x, y: pc.y - drag.win.y - TITLE });
      if (drag.stroke.points.length > 12) finish("paint");
    } else {
      drag.win.x = clamp(pc.x - drag.dx, -drag.win.w + 120, W - 120);
      drag.win.y = clamp(pc.y - drag.dy - TITLE, 0, H - BAR - TITLE);
    }
  }

  function togglePlay() {
    pc.playing = !pc.playing;
    if (pc.playing) finish("music");
  }

  function setVolume(change) {
    pc.muted = change === 0 ? !pc.muted : false;
    pc.volume = clamp(pc.volume + change, 0, 100);
    pc.volumeUntil = Date.now() + 1400;
  }

  function key(name) {
    const app = top()?.id;
    const slides = pc.show || app === "slides";
    if (name === "win") {
      pc.start = !pc.start;
      pc.menu = null;
    } else if (name === "volume_up") setVolume(10);
    else if (name === "volume_down") setVolume(-10);
    else if (name === "volume_mute") setVolume(0);
    else if (name.startsWith("media_")) {
      open("music");
      if (name === "media_play_pause") togglePlay();
      else pc.played = 0;
    } else if (name === "f5") {
      open("slides");
      pc.show = true;
      pc.black = false;
    } else if (name === "escape") {
      pc.show = pc.start = false;
      pc.menu = null;
    } else if (name === "b" && pc.show) pc.black = !pc.black;
    else if (slides && ["pagedown", "right", "down"].includes(name)) turn(1);
    else if (slides && ["pageup", "left", "up"].includes(name)) turn(-1);
    else if (name === "pagedown" || name === "pageup") {
      open("slides");
      turn(name === "pagedown" ? 1 : -1);
    } else if (name === "backspace" && app === "notes") {
      edit(pc.selected ? "" : [...pc.text].slice(0, -1).join(""));
    } else if (name === "enter" && app === "notes") write("\n");
  }

  function hotkey(keys) {
    const combo = keys.join("+");
    if (combo === "alt+tab" || combo === "ctrl+tab" || combo === "ctrl+shift+tab") {
      if (pc.windows.length) raise(pc.windows[0]);
    } else if (combo === "ctrl+w" || combo === "alt+f4") closeTop();
    else if (combo === "win+d") pc.windows = [];
    else if (combo === "win+shift+s") pc.ring = { x: W / 2, y: H / 2, at: Date.now() };
    else if (combo === "ctrl+t" || combo === "ctrl+l") browse("new-tab");
    else if (combo === "ctrl+a") pc.selected = Boolean(pc.text);
    else if (combo === "ctrl+c" && pc.selected) pc.clipboard = pc.text;
    else if (combo === "ctrl+v" && pc.clipboard) write(pc.clipboard);
    else if (combo === "ctrl+z") {
      if (top()?.id === "paint") pc.strokes = pc.strokes.slice(0, -1);
      else if (pc.undo.length) pc.text = pc.undo.pop();
    }
  }

  function browse(url) {
    pc.url = url.replace(/^https?:\/\//i, "");
    open("web");
  }

  // ----- Phone connection -----
  const moveTo = (x, y) => {
    pc.x = clamp(x, 0, W);
    pc.y = clamp(y, 0, H);
    moved();
  };

  const now = Math.floor(Date.now() / 1000);
  const fileEntry = (name, size, days = 1) => ({ name, dir: false, size, mtime: now - days * 86400 });
  function folder(root, path) {
    if (root === "desktop") return pc.received.map((name) => fileEntry(name, 48000, 0));
    if (path === T.trip) return [fileEntry(T.files[3], 2300000, 3), fileEntry(T.files[2], 240000, 3)];
    return [{ name: T.trip, dir: true, size: 0, mtime: now - 3 * 86400 }, fileEntry(T.files[0], 2100), fileEntry(T.files[1], 18400, 5)];
  }

  function files(msg, phone) {
    const reply = (obj) => phone.send(JSON.stringify(obj));
    const found = () => [
      ...folder("documents", "").filter((e) => !e.dir).map((e) => ({ ...e, root: "documents", path: e.name, folder: T.documents })),
      ...folder("documents", T.trip).map((e) => ({ ...e, root: "documents", path: `${T.trip}/${e.name}`, folder: T.trip })),
    ];
    if (msg.type === "fs_roots") {
      reply({ type: "fs_roots", enabled: true, browse: true, upload: true, max_bytes: 4 * 1024 ** 3,
        roots: [{ id: "documents", name: T.documents, write: true }, { id: "desktop", name: T.desktop, write: true }] });
    } else if (msg.type === "fs_list") {
      reply({ type: "fs_list", root: msg.root, path: msg.path || "", entries: folder(msg.root, msg.path || "") });
    } else if (msg.type === "fs_recent") {
      reply({ type: "fs_recent", entries: found().sort((a, b) => b.mtime - a.mtime) });
    } else if (msg.type === "fs_search") {
      const query = String(msg.query || "").toLowerCase();
      reply({ type: "fs_search", query: msg.query, entries: found().filter((e) => e.name.toLowerCase().includes(query)) });
    } else if (msg.type === "fs_get") {
      // Nothing really travels: the phone shows a preview instead of saving a file.
      reply({ type: "fs_file", id: msg.id, size: 0, name: String(msg.path || "").split("/").pop() });
      setTimeout(() => reply({ type: "fs_done", id: msg.id, size: 0 }), 500);
      setTimeout(() => {
        hint.textContent = T.downloaded;
        const button = tries.find((b) => b.dataset.try === "files");
        button?.classList.add("done");
      }, 700);
    } else if (msg.type === "fs_backup_check") {
      // The pretend computer has none of them yet.
      reply({ type: "fs_backup_missing", keys: (Array.isArray(msg.items) ? msg.items : []).map((i) => i.key) });
    } else if (msg.type === "fs_put") {
      pending.set(msg.id, String(msg.name || "").split(/[\\/]/).pop() || "file");
      if (msg.backup) backups.add(msg.id);
      reply({ type: "fs_put_ready", id: msg.id });
    } else if (msg.type === "fs_put_end") {
      const name = pending.get(msg.id) || "file";
      pending.delete(msg.id);
      pc.received = [...pc.received.filter((n) => n !== name), name];
      reply({ type: "fs_saved", id: msg.id, name, folder: backups.delete(msg.id) ? T.backup : T.desktop });
      finish("files");
      hint.textContent = T.done.files;
      dirty = true;
    } else if (msg.type === "fs_put_cancel") pending.delete(msg.id);
    else return false;
    return true;
  }
  const pending = new Map();
  const backups = new Set();

  // Made-up but lively numbers: busier while music plays or the pointer moves.
  function stats() {
    const t = Date.now() / 1000;
    const busy = Math.max(0, pc.busy - Date.now()) / 1000;
    const cpu = Math.min(96, 14 + 6 * Math.sin(t / 2.3) + (pc.playing ? 9 : 0) + busy * 18);
    const gpuLoad = Math.min(97, 6 + 4 * Math.sin(t / 3.1) + (pc.playing ? 4 : 0) + busy * 22);
    return {
      type: "stats", os: "windows", cpu: Math.round(cpu * 10) / 10, cores: 8, cpu_temp: Math.round(44 + cpu * 0.35),
      ram: { used: Math.round((6.2 + 0.3 * Math.sin(t / 7)) * 1024 ** 3), total: 16 * 1024 ** 3 },
      disk: { used: 312 * 1024 ** 3, total: 512 * 1024 ** 3 },
      net: { down: Math.round(180000 + 90000 * Math.sin(t)), up: Math.round(24000 + 9000 * Math.cos(t)) },
      gpu: [{ name: "Demo GPU", load: Math.round(gpuLoad), temp: Math.round(41 + gpuLoad * 0.3), mem_used: 1.4 * 1024 ** 3, mem_total: 8 * 1024 ** 3 }],
      uptime: 3 * 3600 + 1260 + Math.floor(t % 600),
    };
  }

  function receive(msg, phone) {
    if (files(msg, phone)) return;
    if (msg.type === "stats") {
      phone.send(JSON.stringify(stats()));
      return;
    }
    if (msg.type === "power") {
      if (msg.action === "lock") {
        pc.lockedUntil = Date.now() + 4000;
        finish("panel");
      }
      phone.send(JSON.stringify({ type: "power_done", action: msg.action, delay: 0 }));
      dirty = true;
      return;
    }
    if (pc.lockedUntil && (msg.type === "click" || msg.type === "mouse_down")) pc.lockedUntil = 0;
    if (["key", "hotkey", "type", "click", "move_rel", "move_abs"].includes(msg.type)) pc.busy = Math.max(pc.busy, Date.now()) + 400;
    if (current === "panel" && (msg.type === "key" || msg.type === "hotkey")) finish("panel");
    if (current === "voice" && msg.type === "type") finish("voice");
    if (msg.type === "ack") {
      ackPending = false;
      return;
    }
    if (msg.type === "ping") {
      phone.send(JSON.stringify({ type: "pong", t: msg.t }));
      return;
    }
    if (msg.type === "config") {
      if (typeof msg.draw_server_cursor === "boolean") phone.drawPointer = msg.draw_server_cursor;
      dirty = true;
      return;
    }
    if (typeof msg.x === "number" && typeof msg.y === "number") moveTo(msg.x * W, msg.y * H);
    if (msg.type === "move_rel") moveTo(pc.x + msg.dx * (W / 1920), pc.y + msg.dy * (H / 1080));
    else if (msg.type === "mouse_down") press();
    else if (msg.type === "mouse_up") pc.drag = null;
    else if (msg.type === "click" && msg.button === "right") {
      pc.start = false;
      const win = [...pc.windows].reverse().find((w) => inside(pc, w));
      const file = !win && fileAt(pc);
      pc.menu = pc.show ? null : { x: pc.x, y: pc.y, target: file ? { file } : win ? { win } : null };
    } else if (msg.type === "click") {
      // The trackpad's double-click button sends one click with count 2.
      const win = [...pc.windows].reverse().find((w) => inside(pc, w));
      const file = msg.count === 2 && !win && fileAt(pc);
      if (file) {
        pc.menu = null;
        pc.pick = file;
        openFile(file);
      } else press();
      pc.drag = null;
    } else if (msg.type === "scroll" && top()?.id === "slides" && Math.abs(msg.dy) > 30) turn(msg.dy < 0 ? 1 : -1);
    else if (msg.type === "type") write(msg.text);
    else if (msg.type === "key") key(msg.key);
    else if (msg.type === "hotkey") hotkey(msg.keys);
    else if (msg.type === "open_url") browse(msg.url);
    else if (msg.type === "clipboard_get") phone.send(JSON.stringify({ type: "clipboard", text: pc.clipboard || pc.text }));
    else if (msg.type === "clipboard_set") {
      pc.clipboard = msg.text;
      phone.send(JSON.stringify({ type: "clipboard_saved" }));
    }
    phone.send(JSON.stringify({ type: "cursor", x: pc.x / W, y: pc.y / H }));
    dirty = true;
  }

  function previewOf(name) {
    const kind = sampleKind(name);
    if (kind === "note") return { kind, name, text: T.notes2[name] };
    if (kind === "beach" || kind === "sunset") {
      const canvas = document.createElement("canvas");
      canvas.width = 640;
      canvas.height = 440;
      drawPhoto(canvas.getContext("2d"), kind, 0, 0, 640, 440);
      return { kind: "photo", name, src: canvas.toDataURL("image/jpeg", 0.85) };
    }
    return { kind: "file", name };
  }

  window.DeskLinkDemo = {
    connect(send) {
      const phone = { send, drawPointer: true };
      link = phone;
      ackPending = false;
      dirty = true;
      const monitors = [{ index: 0, width: 1920, height: 1080 }];
      send(JSON.stringify({ type: "meta", view_only: false, hostname: TR ? "Örnek PC" : "Demo PC", monitors, active_monitor: 0 }));
      // Like the real computer, say what else it offers once the phone has settled in.
      setTimeout(() => link === phone && send(JSON.stringify({ type: "meta", features: ["files", "stats"], hostname: TR ? "Örnek PC" : "Demo PC" })), 400);
      return {
        samples: () => T.samples.map(([name, kind]) => ({ name, kind, text: T.notes2[name] || "" })),
        preview: (name) => previewOf(name),
        voiceSample: () => T.voiceSample,
        receive: (msg) => link === phone && receive(msg, phone),
        close: () => {
          if (link === phone) link = null;
        },
      };
    },
  };

  // ----- Things to try -----
  const hint = document.getElementById("hint");
  const tries = [...document.querySelectorAll("[data-try]")];
  let current = "";

  function finish(id) {
    const button = tries.find((b) => b.dataset.try === id);
    if (!button || button.classList.contains("done")) return;
    button.classList.add("done");
    if (!current || current === id) hint.textContent = T.done[id];
  }

  tries.forEach((button) => {
    button.addEventListener("click", () => {
      current = button.dataset.try;
      document.querySelectorAll(".tries button").forEach((b) => b.setAttribute("aria-pressed", String(b.dataset.try === current)));
      pc.show = pc.start = false;
      pc.menu = null;
      pc.lockedUntil = 0;
      if (ICONS.includes(current)) open(current);
      else if (current === "files") pc.windows = []; // Leave the desktop clear for the file.
      else if (current === "voice") open("notes");
      hint.textContent = T.start[current];
      dirty = true;
      drivePhone(current);
    });
  });

  // Take the demo phone to the screen the visitor asked about.
  function drivePhone(id, tries = 0) {
    let doc = null;
    let win = null;
    try {
      win = document.querySelector(".demo-phone iframe").contentWindow;
      doc = win.document;
    } catch {}
    if (!doc || !doc.getElementById("remoteScreen")) return;
    if (doc.getElementById("remoteScreen").classList.contains("hidden")) {
      // The visitor disconnected the demo phone: connect it again, then carry on.
      if (tries > 8) return;
      if (tries === 0) win.DeskLinkDemoConnect?.();
      setTimeout(() => drivePhone(id, tries + 1), 250);
      return;
    }
    doc.querySelectorAll(".modal-backdrop:not(.hidden)").forEach((sheet) => sheet.classList.add("hidden"));
    if (!doc.getElementById("presenterScreen").classList.contains("hidden")) doc.getElementById("closePresenter").click();
    const trackpad = !doc.getElementById("touchpadStrip").classList.contains("hidden");
    if ((id === "pad") !== trackpad && (id === "pad" || trackpad)) doc.getElementById("modeBtn").click();
    const target = { files: "filesBtn", panel: "panelBtn", voice: "voiceBtn", clip: "clipboardBtn", slides: "presenterBtn" }[id];
    if (target) doc.getElementById(target).click();
  }

  // Received files also open from the computer itself, as they would at a desk.
  const stagePoint = (e) => {
    const r = stage.getBoundingClientRect();
    return { x: ((e.clientX - r.left) / r.width) * W, y: ((e.clientY - r.top) / r.height) * H };
  };
  const stageFile = (p) => !pc.windows.some((w) => inside(p, w)) && fileAt(p);
  stage.addEventListener("dblclick", (e) => {
    const file = stageFile(stagePoint(e));
    if (!file) return;
    pc.menu = null;
    pc.pick = file;
    openFile(file);
    dirty = true;
  });
  stage.addEventListener("contextmenu", (e) => {
    const p = stagePoint(e);
    const file = stageFile(p);
    if (!file) return;
    e.preventDefault();
    moveTo(p.x, p.y);
    pc.menu = { x: p.x, y: p.y, target: { file } };
    dirty = true;
  });

  // People will click the computer first, so point them to the phone.
  stage.addEventListener("click", (e) => {
    const p = stagePoint(e);
    const popup = pc.menu && popupRect();
    if (popup && inside(p, popup)) {
      moveTo(p.x, p.y);
      press();
      dirty = true;
      return;
    }
    if (stageFile(p)) {
      pc.menu = null;
      pc.pick = stageFile(p);
      dirty = true;
      return;
    }
    hint.textContent = T.poke;
    const phone = document.querySelector(".demo-phone");
    phone.classList.remove("look");
    void phone.offsetWidth;
    phone.classList.add("look");
  });

  open("slides");
  frame();
  document.fonts?.ready.then(() => { dirty = true; });
})();
