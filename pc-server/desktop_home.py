"""The side bar, the Connect page and the Settings page of the desktop window.

Every page opens inside the one window; nothing here opens a second window.
"""

import sys
import threading
import tkinter as tk
import webbrowser
from typing import Dict

import remote
import server
from desktop_ui import COLORS, button, qr_image, wifi_name

TEXT: Dict[str, Dict[str, str]] = {
    "tr": {
        "nav_connect": "Bağlan",
        "nav_remote": "Uzaktan erişim",
        "nav_files": "Dosyalar",
        "nav_wake": "Uzaktan açma",
        "nav_settings": "Ayarlar",
        "connect_title": "Telefonundan bağlan",
        "connect_lead": "Telefonun kamerasıyla kodu okut. Önce telefonun nerede olduğunu seç.",
        "way_anywhere": "Uzaktan",
        "way_anywhere_hint": "Mobil veri, başka Wi-Fi ya da evde",
        "way_wifi": "Aynı Wi-Fi",
        "way_wifi_hint": "Telefon bu Wi-Fi'dayken",
        "anywhere_works": "Telefon nerede olursa olsun çalışır: mobil veride, başka bir Wi-Fi'da ya da evde. Aynı Wi-Fi'dayken de bağlantı doğrudan ve hızlı kurulur.",
        "anywhere_once": "Her kod tek bir telefonu eşleştirir. Telefon eşleşince burada yeni bir kod çıkar; eşleşen telefon bir daha kod okutmadan bağlanır.",
        "anywhere_off": "Uzaktan erişim kapalı",
        "anywhere_off_text": "Açınca telefonun mobil veride ya da başka bir Wi-Fi'dayken de bu bilgisayara bağlanır. Her şey uçtan uca şifreli gider.",
        "anywhere_turn_on": "Uzaktan erişimi aç",
        "anywhere_wait": "Sunucuya bağlanılıyor. Kod birkaç saniye içinde hazır olur.",
        "copy_link": "Linki kopyala",
        "wifi_works": "Yalnızca telefon bu bilgisayarla aynı Wi-Fi'dayken çalışır.",
        "wifi_named": "Telefonun \"{name}\" ağına bağlı olmalı.",
        "wifi_not_data": "Mobil veride ya da başka bir ağda bu kod açılmaz. Telefon dışarıdaysa Uzaktan'ı seç.",
        "address": "Adres",
        "copy": "Kopyala",
        "copied": "Kopyalandı",
        "devices_now": "Şu an bağlı: {count}",
        "view_only": "Yalnızca izleme",
        "kick": "Hepsini çıkar",
        "settings_title": "Ayarlar",
        "background": "Arka planda çalışma",
        "background_help": "Pencereyi kapatınca DeskLink saatin yanındaki simgede çalışmaya devam eder, telefon yine bağlanır. Tamamen kapatmak için aşağıdaki düğmeyi ya da simgedeki Kapat'ı kullan.",
        "background_help_mac": "Pencereyi kapatınca DeskLink Dock'ta çalışmaya devam eder, telefon yine bağlanır. Tamamen kapatmak için aşağıdaki düğmeyi kullan.",
        "autostart": "Bilgisayar açılınca DeskLink'i arka planda başlat",
        "autostart_source": "Kaynaktan çalışırken açılışta başlatma kullanılamaz.",
        "quit_app": "DeskLink'i tamamen kapat",
        "pin": "Güvenlik PIN'i",
        "pin_help": "Aynı Wi-Fi'dan bağlanan telefonlar bu PIN'i sorar. PIN değişince bağlı telefonlar yeniden girer.",
        "save": "Kaydet",
        "random": "Yeni PIN",
        "quality": "Görüntü",
        "quality_help": "Hareket varken bu ayar kullanılır; ekran durunca her zaman net görüntü gelir.",
        "quality_fast": "Hızlı",
        "quality_balanced": "Dengeli",
        "quality_sharp": "Net",
        "language": "Dil",
        "other_pc": "Başka bir bilgisayara bağlan",
        "other_pc_help": "Bu bilgisayardan başka bir DeskLink bilgisayarını kontrol et ya da dosya alışverişi yap. Web uygulaması tarayıcında açılır.",
        "open_web_app": "Web uygulamasını aç",
        "second": "Telefonu ikinci ekran yap",
        "second_help_win": "Windows'a sanal bir ekran ekle: ücretsiz, açık kaynak ve imzalı Virtual Display Driver bunu yapar. Kurunca telefonda ekran düğmesine dokun ve yeni ekranı seç; telefon o ekranı gösterir, dokunarak kullanırsın.",
        "second_help_mac": "Mac'e sanal bir ekran ekle: ücretsiz BetterDisplay uygulamasında yeni bir sanal ekran oluştur. Sonra telefonda ekran düğmesine dokun ve yeni ekranı seç.",
        "second_help_linux": "Linux'ta sanal ekran ekleme yolu masaüstüne göre değişir. Rehberdeki adımları izle, sonra telefonda ekran düğmesinden yeni ekranı seç.",
        "second_count": "Şu an {count} ekran görünüyor.",
        "second_get": "Sürücüyü indir",
        "second_get_mac": "BetterDisplay'i aç",
        "second_copy": "Kurulum komutunu kopyala",
        "second_guide": "Rehberi aç",
        "status_online": "Çalışıyor",
        "status_starting": "Başlıyor",
        "status_error": "Sunucu hatası",
    },
    "en": {
        "nav_connect": "Connect",
        "nav_remote": "Remote access",
        "nav_files": "Files",
        "nav_wake": "Power on",
        "nav_settings": "Settings",
        "connect_title": "Connect from your phone",
        "connect_lead": "Scan the code with your phone camera. First pick where your phone is.",
        "way_anywhere": "Remote",
        "way_anywhere_hint": "Mobile data, another Wi-Fi or at home",
        "way_wifi": "Same Wi-Fi",
        "way_wifi_hint": "While the phone is on this Wi-Fi",
        "anywhere_works": "Works wherever the phone is: on mobile data, another Wi-Fi or at home. On the same Wi-Fi it still connects directly and fast.",
        "anywhere_once": "Each code pairs one phone. Once it pairs, a new code appears here; the paired phone connects again without a code.",
        "anywhere_off": "Remote access is off",
        "anywhere_off_text": "Turn it on and your phone reaches this computer from mobile data or another Wi-Fi too. Everything is encrypted end to end.",
        "anywhere_turn_on": "Turn on remote access",
        "anywhere_wait": "Reaching the server. The code is ready in a few seconds.",
        "copy_link": "Copy link",
        "wifi_works": "Works only while the phone is on the same Wi-Fi as this computer.",
        "wifi_named": "Your phone must be on the \"{name}\" network.",
        "wifi_not_data": "On mobile data or another network this code does not open. If your phone is out, pick Remote.",
        "address": "Address",
        "copy": "Copy",
        "copied": "Copied",
        "devices_now": "Connected now: {count}",
        "view_only": "View only",
        "kick": "Disconnect all",
        "settings_title": "Settings",
        "background": "Running in the background",
        "background_help": "Closing the window keeps DeskLink running in the icon next to the clock, so the phone can still connect. To quit completely, use the button below or Quit on the icon.",
        "background_help_mac": "Closing the window keeps DeskLink running in the Dock, so the phone can still connect. To quit completely, use the button below.",
        "autostart": "Start DeskLink in the background when the computer starts",
        "autostart_source": "Starting with the computer is not available when running from source.",
        "quit_app": "Quit DeskLink completely",
        "pin": "Security PIN",
        "pin_help": "Phones on the same Wi-Fi ask for this PIN. When it changes, connected phones sign in again.",
        "save": "Save",
        "random": "New PIN",
        "quality": "Picture",
        "quality_help": "Used while things move; once the screen is still, a sharp picture always follows.",
        "quality_fast": "Fast",
        "quality_balanced": "Balanced",
        "quality_sharp": "Sharp",
        "language": "Language",
        "other_pc": "Connect to another computer",
        "other_pc_help": "Control another DeskLink computer from this one, or swap files with it. The web app opens in your browser.",
        "open_web_app": "Open the web app",
        "second": "Use your phone as a second screen",
        "second_help_win": "Add a virtual screen to Windows: the free, open-source and signed Virtual Display Driver does it. Once it is in, tap the screen button on your phone and pick the new screen; the phone shows it and you use it by touch.",
        "second_help_mac": "Add a virtual screen to your Mac: create one in the free BetterDisplay app. Then tap the screen button on your phone and pick the new screen.",
        "second_help_linux": "On Linux the way to add a virtual screen depends on the desktop. Follow the guide, then pick the new screen with the screen button on your phone.",
        "second_count": "{count} screens are visible now.",
        "second_get": "Get the driver",
        "second_get_mac": "Open BetterDisplay",
        "second_copy": "Copy the install command",
        "second_guide": "Open the guide",
        "status_online": "Running",
        "status_starting": "Starting",
        "status_error": "Server error",
    },
}
VDD_URL = "https://github.com/VirtualDrivers/Virtual-Display-Driver/releases/latest"
VDD_WINGET = "winget install --id=VirtualDrivers.Virtual-Display-Driver -e"
BETTERDISPLAY_URL = "https://github.com/waydabber/BetterDisplay/releases/latest"
SECOND_SCREEN_GUIDE = "https://github.com/isaayan/DeskLink/blob/main/docs/SECOND_SCREEN.md"

TEXT["de"] = {
    "nav_connect": "Verbinden",
    "nav_remote": "Fernzugriff",
    "nav_files": "Dateien",
    "nav_wake": "Einschalten",
    "nav_settings": "Einstellungen",
    "connect_title": "Mit dem Handy verbinden",
    "connect_lead": "Scanne den Code mit der Kamera deines Handys. Wähle zuerst, wo dein Handy ist.",
    "way_anywhere": "Fernzugriff",
    "way_anywhere_hint": "Mobile Daten, anderes WLAN oder zu Hause",
    "way_wifi": "Gleiches WLAN",
    "way_wifi_hint": "Solange das Handy in diesem WLAN ist",
    "anywhere_works": "Funktioniert, egal wo das Handy ist: mit mobilen Daten, in einem anderen WLAN oder zu Hause. Im gleichen WLAN läuft die Verbindung weiterhin direkt und schnell.",
    "anywhere_once": "Jeder Code koppelt ein Handy. Danach erscheint hier ein neuer Code; das gekoppelte Handy verbindet sich künftig ohne Code.",
    "anywhere_off": "Fernzugriff ist aus",
    "anywhere_off_text": "Schalte ihn ein, dann erreicht dein Handy diesen Computer auch über mobile Daten oder ein anderes WLAN. Alles ist Ende-zu-Ende verschlüsselt.",
    "anywhere_turn_on": "Fernzugriff einschalten",
    "anywhere_wait": "Server wird kontaktiert. Der Code ist in ein paar Sekunden bereit.",
    "copy_link": "Link kopieren",
    "wifi_works": "Funktioniert nur, solange das Handy im gleichen WLAN wie dieser Computer ist.",
    "wifi_named": "Dein Handy muss im Netzwerk „{name}“ sein.",
    "wifi_not_data": "Über mobile Daten oder ein anderes Netzwerk öffnet sich dieser Code nicht. Ist dein Handy unterwegs, wähle Fernzugriff.",
    "address": "Adresse",
    "copy": "Kopieren",
    "copied": "Kopiert",
    "devices_now": "Jetzt verbunden: {count}",
    "view_only": "Nur ansehen",
    "kick": "Alle trennen",
    "settings_title": "Einstellungen",
    "background": "Im Hintergrund laufen",
    "background_help": "Wenn du das Fenster schließt, läuft DeskLink im Symbol neben der Uhr weiter und das Handy kann sich verbinden. Zum vollständigen Beenden nimm den Knopf unten oder Beenden am Symbol.",
    "background_help_mac": "Wenn du das Fenster schließt, läuft DeskLink im Dock weiter und das Handy kann sich verbinden. Zum vollständigen Beenden nimm den Knopf unten.",
    "autostart": "DeskLink beim Start des Computers im Hintergrund starten",
    "autostart_source": "Der automatische Start ist nicht verfügbar, wenn DeskLink aus dem Quellcode läuft.",
    "quit_app": "DeskLink vollständig beenden",
    "pin": "Sicherheits-PIN",
    "pin_help": "Handys im gleichen WLAN fragen nach dieser PIN. Ändert sie sich, melden sich verbundene Handys neu an.",
    "save": "Speichern",
    "random": "Neue PIN",
    "quality": "Bild",
    "quality_help": "Gilt, solange sich etwas bewegt; steht das Bild still, folgt immer ein scharfes Bild.",
    "quality_fast": "Schnell",
    "quality_balanced": "Ausgewogen",
    "quality_sharp": "Scharf",
    "language": "Sprache",
    "other_pc": "Mit einem anderen Computer verbinden",
    "other_pc_help": "Steuere von hier aus einen anderen DeskLink-Computer oder tausche Dateien mit ihm. Die Web-App öffnet sich im Browser.",
    "open_web_app": "Web-App öffnen",
    "second": "Handy als zweiten Bildschirm nutzen",
    "second_help_win": "Füge Windows einen virtuellen Bildschirm hinzu: Das erledigt der kostenlose, quelloffene und signierte Virtual Display Driver. Tippe danach auf dem Handy auf die Monitor-Taste und wähle den neuen Bildschirm; das Handy zeigt ihn und du bedienst ihn per Berührung.",
    "second_help_mac": "Füge deinem Mac einen virtuellen Bildschirm hinzu: Lege ihn in der kostenlosen App BetterDisplay an. Tippe danach auf dem Handy auf die Monitor-Taste und wähle den neuen Bildschirm.",
    "second_help_linux": "Unter Linux hängt der Weg zu einem virtuellen Bildschirm von der Oberfläche ab. Folge der Anleitung und wähle den neuen Bildschirm dann mit der Monitor-Taste auf dem Handy.",
    "second_count": "Zurzeit sind {count} Bildschirme sichtbar.",
    "second_get": "Treiber holen",
    "second_get_mac": "BetterDisplay öffnen",
    "second_copy": "Installationsbefehl kopieren",
    "second_guide": "Anleitung öffnen",
    "status_online": "Läuft",
    "status_starting": "Startet",
    "status_error": "Serverfehler",
}

PAGES = ("connect", "remote", "files", "wake", "settings")
PRESETS = (("fast", 45, 30, 1024), ("balanced", 62, 24, 1280), ("sharp", 80, 20, 1600))


class Home:
    """Builds the side bar and the pages that belong to the main window itself."""

    def __init__(self, gui):
        self.gui = gui
        self.way = None  # "anywhere" or "wifi", picked on the Connect page
        self.wifi = None
        threading.Thread(target=self._read_wifi, daemon=True).start()

    def t(self, key: str, **values) -> str:
        text = TEXT.get(self.gui.language, TEXT["en"]).get(key) or TEXT["en"][key]
        return text.format(**values) if values else text

    @property
    def fonts(self):
        return self.gui.fonts

    def _read_wifi(self) -> None:
        name = wifi_name()
        if name:
            self.wifi = name
            try:
                self.gui.root.after(0, lambda: self.gui.current_page == "connect" and self.gui.show_page("connect"))
            except (tk.TclError, RuntimeError):
                pass

    # ----- Side bar -----
    def build_sidebar(self, parent) -> None:
        gui = self.gui
        bar = tk.Frame(parent, bg=COLORS["sea"], width=224)
        bar.pack(side="left", fill="y")
        bar.pack_propagate(False)
        brand = tk.Frame(bar, bg=COLORS["sea"])
        brand.pack(fill="x", padx=22, pady=(26, 28))
        tk.Label(brand, image=gui.brand_icon, bg=COLORS["sea"]).pack(side="left")
        tk.Label(brand, text="DeskLink", font=(self.fonts["display"], 20, "bold"), fg=COLORS["navy"],
                 bg=COLORS["sea"]).pack(side="left", padx=(10, 0))

        gui.nav_buttons = {}
        for key in PAGES:
            item = tk.Label(
                bar, text=self.t(f"nav_{key}"), font=(self.fonts["text"], 11, "bold"), anchor="w",
                fg=COLORS["navy"], bg=COLORS["sea"], padx=16, pady=9, cursor="hand2",
            )
            item.pack(fill="x", padx=12, pady=1)
            item.bind("<Button-1>", lambda e, k=key: gui.show_page(k))
            item.bind("<Enter>", lambda e, w=item, k=key: gui.current_page != k and w.configure(bg=COLORS["sea_deep"]))
            item.bind("<Leave>", lambda e, w=item, k=key: gui.current_page != k and w.configure(bg=COLORS["sea"]))
            gui.nav_buttons[key] = item

        foot = tk.Frame(bar, bg=COLORS["sea"])
        foot.pack(side="bottom", fill="x", padx=22, pady=(0, 20))
        gui.status_label = tk.Label(foot, text="● " + self.t("status_starting"), font=(self.fonts["text"], 10, "bold"),
                                    fg="#8A6A00", bg=COLORS["sea"], anchor="w")
        gui.status_label.pack(fill="x")
        gui.clients_var = tk.StringVar(value=self.t("devices_now", count=len(server.state.clients)))
        tk.Label(foot, textvariable=gui.clients_var, font=(self.fonts["text"], 9), fg=COLORS["navy"],
                 bg=COLORS["sea"], anchor="w").pack(fill="x", pady=(2, 10))
        languages = tk.Frame(foot, bg=COLORS["sea"])
        languages.pack(fill="x")
        for code in ("tr", "en", "de"):
            active = code == gui.language
            item = tk.Label(
                languages, text=code.upper(), font=(self.fonts["text"], 9, "bold"), padx=8, pady=3,
                fg=COLORS["sea"] if active else COLORS["navy"], bg=COLORS["navy"] if active else COLORS["sea"],
                cursor="hand2",
            )
            item.pack(side="left", padx=(0, 4))
            item.bind("<Button-1>", lambda e, c=code: gui._set_language(c))

    def mark_nav(self, current: str) -> None:
        for key, item in self.gui.nav_buttons.items():
            active = key == current
            item.configure(bg=COLORS["navy"] if active else COLORS["sea"],
                           fg=COLORS["sea"] if active else COLORS["navy"])

    # ----- Shared pieces -----
    def heading(self, body, title: str, lead: str = "") -> None:
        tk.Label(body, text=title, font=(self.fonts["display"], 24, "bold"), fg=COLORS["text"],
                 bg=COLORS["bg"], anchor="w").pack(fill="x", padx=36, pady=(32, 6))
        if lead:
            tk.Label(body, text=lead, font=(self.fonts["text"], 11), fg=COLORS["muted"], bg=COLORS["bg"],
                     anchor="w", justify="left", wraplength=600).pack(fill="x", padx=36, pady=(0, 18))

    def text(self, parent, value: str, size=10, color="muted", bold=False, wrap=560, **pack):
        label = tk.Label(parent, text=value, font=(self.fonts["text"], size, "bold" if bold else "normal"),
                         fg=COLORS[color], bg=parent["bg"], anchor="w", justify="left", wraplength=wrap)
        label.pack(fill="x", **({"padx": 22, "pady": (0, 6)} | pack))
        return label

    def card(self, parent, **pack) -> tk.Frame:
        frame = tk.Frame(parent, bg=COLORS["surface"], highlightbackground=COLORS["border"], highlightthickness=1)
        frame.pack(fill="x", **({"padx": 36, "pady": (0, 14)} | pack))
        return frame

    # ----- Connect -----
    def build_connect(self, body) -> None:
        gui, settings = self.gui, server.state.remote_settings
        if self.way is None:
            self.way = "anywhere" if settings.enabled else "wifi"
        self.heading(body, self.t("connect_title"), self.t("connect_lead"))

        ways = tk.Frame(body, bg=COLORS["bg"])
        ways.pack(fill="x", padx=36, pady=(0, 14))
        for key in ("anywhere", "wifi"):
            active = key == self.way
            tile = tk.Frame(ways, bg=COLORS["accent"] if active else COLORS["surface"], cursor="hand2",
                            highlightbackground=COLORS["accent"] if active else COLORS["border"], highlightthickness=1)
            tile.pack(side="left", fill="x", expand=True, padx=(0, 10) if key == "anywhere" else 0)
            title = tk.Label(tile, text=self.t(f"way_{key}"), font=(self.fonts["display"], 15, "bold"),
                             fg="#FFFFFF" if active else COLORS["text"], bg=tile["bg"], anchor="w")
            title.pack(fill="x", padx=18, pady=(14, 0))
            hint = tk.Label(tile, text=self.t(f"way_{key}_hint"), font=(self.fonts["text"], 10),
                            fg="#E4E6FF" if active else COLORS["muted"], bg=tile["bg"], anchor="w")
            hint.pack(fill="x", padx=18, pady=(2, 14))
            for widget in (tile, title, hint):
                widget.bind("<Button-1>", lambda e, k=key: self._pick_way(k))

        if self.way == "anywhere":
            self._anywhere(body, settings)
        else:
            self._wifi(body)

        row = tk.Frame(body, bg=COLORS["bg"])
        row.pack(fill="x", padx=36, pady=(4, 30))
        tk.Label(row, text=self.t("devices_now", count=len(server.state.clients)),
                 font=(self.fonts["text"], 11, "bold"), fg=COLORS["text"], bg=COLORS["bg"]).pack(side="left")
        button(row, self.t("kick"), server.state.disconnect_all, self.fonts, "danger").pack(side="right")
        gui.view_only_button = button(row, "", gui._toggle_view_only, self.fonts)
        gui.view_only_button.pack(side="right", padx=(0, 8))
        gui._refresh_view_only()

    def _pick_way(self, key: str) -> None:
        self.way = key
        self.gui.show_page("connect")

    def _code_card(self, body, image, lines, actions) -> None:
        card = self.card(body)
        inner = tk.Frame(card, bg=COLORS["surface"])
        inner.pack(fill="x", padx=22, pady=22)
        tk.Label(inner, image=image, bg="#FFFFFF", bd=6).pack(side="left", anchor="n")
        side = tk.Frame(inner, bg=COLORS["surface"])
        side.pack(side="left", fill="both", expand=True, padx=(22, 0))
        for value, color, bold in lines:
            self.text(side, value, 11 if bold else 10, color, bold, wrap=330, padx=0, pady=(0, 10))
        row = tk.Frame(side, bg=COLORS["surface"])
        row.pack(fill="x", pady=(6, 0))
        for text, command, kind in actions:
            button(row, text, command, self.fonts, kind).pack(side="left", padx=(0, 8))

    def _anywhere(self, body, settings) -> None:
        gui = self.gui
        if not settings.enabled:
            card = self.card(body)
            self.text(card, self.t("anywhere_off"), 13, "text", True, pady=(20, 6))
            self.text(card, self.t("anywhere_off_text"), 10, pady=(0, 14))
            row = tk.Frame(card, bg=COLORS["surface"])
            row.pack(fill="x", padx=22, pady=(0, 20))
            button(row, self.t("anywhere_turn_on"), gui.panels._toggle_remote, self.fonts, "primary").pack(side="left")
            return
        agent = server.state.agent
        if not agent or agent.status != "online":
            self.text(body, "● " + self.t("anywhere_wait"), 10, "sun", padx=36, pady=(0, 12))
        gui.remote_qr = qr_image(settings.link(), 210)
        self._code_card(body, gui.remote_qr, [
            (self.t("anywhere_works"), "text", True),
            (self.t("anywhere_once"), "muted", False),
        ], [(self.t("copy_link"), gui.panels._copy_link, "primary")])

    def _wifi(self, body) -> None:
        gui = self.gui
        gui.local_qr = qr_image(gui._connection_url(), 210)
        lines = [(self.t("wifi_works"), "text", True)]
        if self.wifi:
            lines.append((self.t("wifi_named", name=self.wifi), "sea", True))
        lines.append((self.t("wifi_not_data"), "muted", False))
        lines.append((f"{self.t('address')}: {gui.local_ip}:{server.state.port}", "link", False))
        self._code_card(body, gui.local_qr, lines, [(self.t("copy"), gui._copy_url, "secondary")])

    # ----- Settings -----
    def build_settings(self, body) -> None:
        gui = self.gui
        self.heading(body, self.t("settings_title"))

        card = self.card(body)
        self.text(card, self.t("pin"), 12, "text", True, pady=(18, 4))
        self.text(card, self.t("pin_help"), 10, pady=(0, 12))
        row = tk.Frame(card, bg=COLORS["surface"])
        row.pack(fill="x", padx=22, pady=(0, 20))
        gui.pin_var = tk.StringVar(value=server.state.pin)
        tk.Entry(row, textvariable=gui.pin_var, font=(self.fonts["mono"], 16, "bold"), width=10, justify="center",
                 bg=COLORS["field"], fg=COLORS["text"], insertbackground=COLORS["text"], relief="flat", bd=0,
                 highlightthickness=1, highlightbackground=COLORS["border"], highlightcolor=COLORS["accent"],
                 ).pack(side="left", ipady=7)
        button(row, self.t("save"), gui._update_pin, self.fonts, "primary").pack(side="left", padx=(10, 6))
        button(row, self.t("random"), gui._random_pin, self.fonts).pack(side="left")

        card = self.card(body)
        self.text(card, self.t("quality"), 12, "text", True, pady=(18, 4))
        self.text(card, self.t("quality_help"), 10, pady=(0, 12))
        row = tk.Frame(card, bg=COLORS["surface"])
        row.pack(fill="x", padx=22, pady=(0, 20))
        gui.preset_buttons = {}
        for key, quality, fps, width in PRESETS:
            item = button(row, self.t(f"quality_{key}"),
                          lambda q=quality, f=fps, w=width: gui._set_preset(q, f, w), self.fonts)
            item.pack(side="left", padx=(0, 8))
            gui.preset_buttons[key] = item
        gui._highlight_preset()

        card = self.card(body)
        self.text(card, self.t("other_pc"), 12, "text", True, pady=(18, 4))
        self.text(card, self.t("other_pc_help"), 10, pady=(0, 12))
        row = tk.Frame(card, bg=COLORS["surface"])
        row.pack(fill="x", padx=22, pady=(0, 20))
        button(row, self.t("open_web_app"), lambda: webbrowser.open(remote.APP_URL), self.fonts).pack(side="left")
        self._second_screen(body)
        self._background(body)
        gui.updates.build_card(self, body)
        tk.Frame(body, bg=COLORS["bg"], height=18).pack()

    def _background(self, body) -> None:
        import desktop_background

        gui = self.gui
        card = self.card(body)
        self.text(card, self.t("background"), 12, "text", True, pady=(18, 4))
        help_key = "background_help_mac" if sys.platform == "darwin" else "background_help"
        self.text(card, self.t(help_key), 10, pady=(0, 10))
        if desktop_background.autostart_supported():
            var = tk.BooleanVar(value=desktop_background.autostart_enabled())
            tk.Checkbutton(
                card, text=self.t("autostart"), variable=var, command=lambda: gui.set_autostart(var.get()),
                font=(self.fonts["text"], 10), fg=COLORS["text"], bg=COLORS["surface"],
                selectcolor=COLORS["field"], activebackground=COLORS["surface"], activeforeground=COLORS["text"],
                anchor="w",
            ).pack(fill="x", padx=22, pady=(0, 10))
            self._autostart_var = var
        else:
            self.text(card, self.t("autostart_source"), 10, pady=(0, 10))
        row = tk.Frame(card, bg=COLORS["surface"])
        row.pack(fill="x", padx=22, pady=(0, 20))
        button(row, self.t("quit_app"), gui.quit_app, self.fonts).pack(side="left")

    def _second_screen(self, body) -> None:
        """How to give the phone a screen of its own; DeskLink then shows it like any other."""
        card = self.card(body)
        self.text(card, self.t("second"), 12, "text", True, pady=(18, 4))
        platform = "win" if sys.platform == "win32" else "mac" if sys.platform == "darwin" else "linux"
        self.text(card, self.t(f"second_help_{platform}"), 10, pady=(0, 6))
        try:
            count = max(1, len(server.state.get_monitors()) - 1)  # The first entry is "all screens".
        except Exception:
            count = 1
        self.text(card, self.t("second_count", count=count), 10, pady=(0, 12))
        row = tk.Frame(card, bg=COLORS["surface"])
        row.pack(fill="x", padx=22, pady=(0, 20))
        if platform == "win":
            button(row, self.t("second_get"), lambda: webbrowser.open(VDD_URL), self.fonts, "primary").pack(side="left")
            button(row, self.t("second_copy"), self._copy_second_command, self.fonts).pack(side="left", padx=(8, 0))
        elif platform == "mac":
            button(row, self.t("second_get_mac"), lambda: webbrowser.open(BETTERDISPLAY_URL), self.fonts, "primary").pack(side="left")
        button(row, self.t("second_guide"), lambda: webbrowser.open(SECOND_SCREEN_GUIDE), self.fonts).pack(side="left", padx=(8, 0))

    def _copy_second_command(self) -> None:
        try:
            self.gui.root.clipboard_clear()
            self.gui.root.clipboard_append(VDD_WINGET)
        except tk.TclError:
            pass
