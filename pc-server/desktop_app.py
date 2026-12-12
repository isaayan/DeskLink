"""DeskLink - Modern Windows desktop launcher."""

import asyncio
import json
import os
import socket
import sys
import threading
import time
import tkinter as tk
from pathlib import Path
from tkinter import font as tkfont, ttk, messagebox
from typing import Optional
from urllib.request import urlopen

import qrcode
import uvicorn
from PIL import Image, ImageTk

import files
import remote
import security
import server
from desktop_panels import Panels


APP_DIR = (
    Path(sys.executable).resolve().parent
    if getattr(sys, "frozen", False)
    else Path(__file__).resolve().parent
)
RESOURCE_DIR = Path(getattr(sys, "_MEIPASS", Path(__file__).resolve().parent))


def user_data_dir() -> Path:
    if sys.platform == "darwin":
        return Path.home() / "Library" / "Application Support" / "DeskLink"
    if sys.platform == "win32":
        local = os.environ.get("LOCALAPPDATA")
        return Path(local) / "DeskLink" if local else Path.home() / "DeskLink"
    return Path(os.environ.get("XDG_CONFIG_HOME") or Path.home() / ".config") / "DeskLink"


def resolve_config_path() -> Path:
    """Settings hold the PIN and device secrets, so they live in the user's own
    app-data folder, never next to the app, which is often inside Downloads."""
    return user_data_dir() / "config.json"


CONFIG_PATH = resolve_config_path()
LEGACY_CONFIG_PATH = APP_DIR / "config.json"  # Where DeskLink 3.1 and older kept it
files.protect(user_data_dir())
files.protect(LEGACY_CONFIG_PATH)
ICON_PATH = RESOURCE_DIR / "assets" / "desklink-icon.png"
ICON_BITMAP_PATH = RESOURCE_DIR / "assets" / "desklink-icon.ico"

LANGUAGES = {
    "tr": {
        "title": "DeskLink",
        "subtitle": "Bilgisayarını güvenli, hızlı ve sınırsız şekilde kontrol et.",
        "status_online": "SUNUCU ÇALIŞIYOR",
        "status_starting": "SUNUCU BAŞLATILIYOR",
        "status_error": "SUNUCU HATASI",
        "connect": "Telefondan bağlan",
        "pin": "Güvenlik PIN'i",
        "save": "Kaydet",
        "random": "Yeni PIN",
        "quality": "Akış kalitesi",
        "quality_fast": "Hızlı",
        "quality_balanced": "Dengeli",
        "quality_sharp": "Net",
        "copy": "Kopyala",
        "copied": "Adres kopyalandı",
        "pin_saved": "PIN güncellendi",
        "connected": "Bağlı telefon",
        "language": "Dil",
        "close_confirm": "DeskLink'i kapatmak istiyor musun?",
        "close_title": "DeskLink'i kapat",
        "invalid_pin": "PIN en az 6 rakamdan oluşmalıdır.",
        "local_network": "Yerel ağ",
        "settings": "Ayarlar",
        "language_save_error": "Dil bu oturumda kullanılır ancak kaydedilemedi.",
        "clipboard_error": "Adres panoya kopyalanamadı.",
        "pin_save_error": "PIN kaydedilemedi. Klasör izinlerini kontrol edip tekrar deneyin.",
        "settings_save_error": "Akış ayarları kaydedilemedi. Klasör izinlerini kontrol edin.",
        "view_only": "Yalnızca izleme",
        "kick": "Telefonları çıkar",
        "already_running": "DeskLink zaten çalışıyor.",
        "no_port": "Kullanılabilir bağlantı noktası bulunamadı.",
    },
    "en": {
        "title": "DeskLink",
        "subtitle": "Control your computer securely, quickly, and without limits.",
        "status_online": "SERVER ONLINE",
        "status_starting": "STARTING SERVER",
        "status_error": "SERVER ERROR",
        "connect": "Connect from phone",
        "pin": "Security PIN",
        "save": "Save",
        "random": "Random PIN",
        "quality": "Stream quality",
        "quality_fast": "Fast",
        "quality_balanced": "Balanced",
        "quality_sharp": "Sharp",
        "copy": "Copy",
        "copied": "Address copied",
        "pin_saved": "PIN updated",
        "connected": "Connected phones",
        "language": "Language",
        "close_confirm": "Do you want to close DeskLink?",
        "close_title": "Close DeskLink",
        "invalid_pin": "PIN must contain at least 6 digits.",
        "local_network": "Local network",
        "settings": "Settings",
        "language_save_error": "The language will be used for this session but could not be saved.",
        "clipboard_error": "The address could not be copied to the clipboard.",
        "pin_save_error": "The PIN could not be saved. Check folder permissions and try again.",
        "settings_save_error": "Stream settings could not be saved. Check folder permissions.",
        "view_only": "View only",
        "kick": "Disconnect phones",
        "already_running": "DeskLink is already running.",
        "no_port": "No free network port was found.",
    },
    "de": {
        "title": "DeskLink",
        "subtitle": "Steuere deinen Computer sicher, schnell und ohne Limits.",
        "status_online": "SERVER ONLINE",
        "status_starting": "SERVER STARTET",
        "status_error": "SERVERFEHLER",
        "connect": "Mit dem Handy verbinden",
        "pin": "Sicherheits-PIN",
        "save": "Speichern",
        "random": "Zufällige PIN",
        "quality": "Streamqualität",
        "quality_fast": "Schnell",
        "quality_balanced": "Ausgewogen",
        "quality_sharp": "Schärfer",
        "copy": "Kopieren",
        "copied": "Adresse kopiert",
        "pin_saved": "PIN aktualisiert",
        "connected": "Verbundene Telefone",
        "language": "Sprache",
        "close_confirm": "Möchtest du DeskLink schließen?",
        "close_title": "DeskLink schließen",
        "invalid_pin": "Die PIN muss mindestens 6 Ziffern enthalten.",
        "local_network": "Lokales Netzwerk",
        "settings": "Einstellungen",
        "language_save_error": "Die Sprache gilt für diese Sitzung, konnte aber nicht gespeichert werden.",
        "clipboard_error": "Die Adresse konnte nicht in die Zwischenablage kopiert werden.",
        "pin_save_error": "Die PIN konnte nicht gespeichert werden. Prüfe die Ordnerberechtigungen.",
        "settings_save_error": "Stream-Einstellungen konnten nicht gespeichert werden. Prüfe die Ordnerberechtigungen.",
        "view_only": "Nur ansehen",
        "kick": "Telefone trennen",
        "already_running": "DeskLink läuft bereits.",
        "no_port": "Kein freier Netzwerk-Port gefunden.",
    },
}


def load_config() -> dict:
    defaults = {
        "pin": security.generate_pin(),
        "port": 8765,
        "quality": 62,
        "fps": 24,
        "max_width": 1280,
        "language": "tr",
    }
    move_legacy_config(LEGACY_CONFIG_PATH, CONFIG_PATH)
    if CONFIG_PATH.exists():
        try:
            saved = json.loads(CONFIG_PATH.read_text(encoding="utf-8"))
            if isinstance(saved, dict):
                pin = str(saved.get("pin", ""))
                if pin.isascii() and pin.isdigit() and 6 <= len(pin) <= 8:  # Shorter ones get a new PIN
                    defaults["pin"] = pin

                bounds = {
                    "port": (1024, 65535),
                    "quality": (20, 95),
                    "fps": (5, 45),
                    "max_width": (480, 1920),
                }
                for key, (minimum, maximum) in bounds.items():
                    try:
                        value = int(saved.get(key, defaults[key]))
                    except (TypeError, ValueError, OverflowError):
                        continue
                    if minimum <= value <= maximum:
                        defaults[key] = value

                language = saved.get("language")
                if isinstance(language, str) and language.lower() in LANGUAGES:
                    defaults["language"] = language.lower()

                # Checked again by RemoteSettings.from_config and files.clean_roots.
                for key in ("remote", "files"):
                    if isinstance(saved.get(key), dict):
                        defaults[key] = saved[key]
        except (json.JSONDecodeError, OSError):
            pass
    save_config(defaults)
    return defaults


def write_private(path: Path, text: str) -> None:
    """Write a file only this user can read, without leaving half a file on a crash."""
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_name(path.name + ".tmp")
    handle = os.open(temporary, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    with os.fdopen(handle, "w", encoding="utf-8") as file:
        file.write(text)
    os.replace(temporary, path)


def move_legacy_config(old: Path, new: Path) -> None:
    """Older versions kept settings next to the app: move them to the private folder."""
    if old == new or new.exists() or not old.is_file():
        return
    try:
        write_private(new, old.read_text(encoding="utf-8"))
        old.unlink()
    except OSError:
        pass


def save_config(cfg: dict) -> bool:
    try:
        write_private(CONFIG_PATH, json.dumps(cfg, indent=2, ensure_ascii=False))
    except OSError:
        return False
    return True


def port_is_free(port: int) -> bool:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as probe:
        if sys.platform != "win32":
            # Match uvicorn, so a port in TIME_WAIT still counts as free.
            probe.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        try:
            probe.bind(("0.0.0.0", port))
        except OSError:
            return False
    return True


def find_free_port(preferred: int) -> Optional[int]:
    for port in range(preferred, min(preferred + 20, 65536)):
        if port_is_free(port):
            return port
    return None


def desklink_runs_on(port: int) -> bool:
    try:
        with urlopen(f"http://127.0.0.1:{port}/api/info", timeout=1.5) as response:
            payload = json.loads(response.read().decode("utf-8"))
    except (OSError, ValueError):
        return False
    return (
        isinstance(payload, dict)
        and payload.get("name") == socket.gethostname()
        and "draw_server_cursor" in payload
    )


def create_server_config():
    return uvicorn.Config(
        server.app,
        host="0.0.0.0",
        port=server.state.port,
        log_level="warning",
        log_config=None,
        access_log=False,
    )


class DeskLinkGUI:
    def __init__(self, root: tk.Tk, cfg: dict, port: int):
        self.root = root
        self.cfg = cfg
        self.language = str(self.cfg.get("language", "tr")).lower()
        if self.language not in LANGUAGES:
            self.language = "tr"

        root.title("DeskLink")
        root.geometry("560x820")
        root.minsize(520, 740)
        root.configure(bg="#080B14")
        self.font_family = tkfont.nametofont("TkDefaultFont").actual("family")

        self._set_window_icon()
        server.state.pin = str(self.cfg["pin"])
        server.state.port = port
        server.state.quality = int(self.cfg.get("quality", 62))
        server.state.fps = int(self.cfg.get("fps", 24))
        server.state.max_width = int(self.cfg.get("max_width", 1280))
        self._load_feature_settings()
        self.panels = Panels(self)
        server.state.save_settings = lambda: self.root.after(0, self.panels._save)
        server.state.on_event = lambda event, info: self.root.after(0, lambda: self.panels.on_event(event, info))
        server.state.approve_device = lambda request: self.panels.approve(asyncio.get_running_loop(), request)

        self.local_ip = server.get_local_ip()
        self.uvicorn_server = None
        self.server_thread = None
        self.qr_photo = None
        self.closing = False
        self.started_at = time.monotonic()
        self.notice_until = 0.0

        self.colors = {
            "bg": "#080B14",
            "surface": "#101522",
            "elevated": "#171E2D",
            "border": "#283149",
            "text": "#F5F7FF",
            "muted": "#A8B1C4",
            "accent": "#666DF4",
            "accent_hover": "#8187FF",
            "success": "#39C9A0",
            "danger": "#F07078",
        }
        self._build_ui()
        server.state.on_status_change = self._schedule_status_refresh
        self._start_server()
        self.root.protocol("WM_DELETE_WINDOW", self._on_close)
        self.root.after(500, self._poll_status)

    def _load_feature_settings(self):
        server.state.remote_settings = remote.RemoteSettings.from_config(self.cfg.get("remote"))
        server.state.files.apply_config(self.cfg.get("files"))
        self.cfg["remote"] = server.state.remote_settings.to_config()
        self.cfg["files"] = server.state.files.to_config()
        self.save()

    def save(self) -> bool:
        return save_config(self.cfg)

    def refresh_feature_row(self):
        if getattr(self, "remote_status_var", None) is not None:
            self.remote_status_var.set(self._remote_summary())
        status = server.state.agent.status if server.state.agent else "off"
        # A new link (after a phone pairs) also redraws the QR code.
        state = (status, server.state.remote_settings.key, len(server.state.remote_settings.devices))
        if state != getattr(self, "_last_remote_status", None):
            self._last_remote_status = state
            self.panels.refresh_remote()

    def _remote_summary(self) -> str:
        if not server.state.remote_settings.enabled:
            return f"{self.panels.t('remote')}: {self.panels.t('status_off')}"
        return f"{self.panels.t('remote')}: {self.panels.status_text()}"

    def _build_feature_row(self, container):
        card = tk.Frame(
            container, bg=self.colors["surface"], highlightbackground=self.colors["border"],
            highlightthickness=1,
        )
        card.pack(fill="x", padx=28, pady=(0, 12))
        row = tk.Frame(card, bg=self.colors["surface"])
        row.pack(fill="x", padx=16, pady=(14, 8))
        for key, command in (
            ("remote", self.panels.open_remote),
            ("files", self.panels.open_files),
            ("wake", self.panels.open_wake),
            ("other_pc", self.panels.open_web_app),
        ):
            tk.Button(
                row, text=self.panels.t(key), command=command,
                font=(self.font_family, 9, "bold"), fg=self.colors["text"], bg=self.colors["elevated"],
                activebackground="#222B3D", activeforeground="#FFFFFF", relief="flat",
                padx=10, pady=6, cursor="hand2",
            ).pack(side="left", padx=(0, 6), fill="x", expand=True)
        self.remote_status_var = tk.StringVar(value=self._remote_summary())
        tk.Label(
            card, textvariable=self.remote_status_var, font=(self.font_family, 9),
            fg=self.colors["muted"], bg=self.colors["surface"], anchor="w",
        ).pack(fill="x", padx=16, pady=(0, 12))

    def _set_window_icon(self):
        icon = Image.open(ICON_PATH).convert("RGBA").resize((64, 64), Image.Resampling.LANCZOS)
        self.window_icon = ImageTk.PhotoImage(icon)
        self.root.iconphoto(True, self.window_icon)
        if sys.platform == "win32":
            self.root.iconbitmap(str(ICON_BITMAP_PATH))
            self.root.update_idletasks()
            self._set_windows_titlebar_icon()

    def _set_windows_titlebar_icon(self):
        import ctypes

        user32 = ctypes.WinDLL("user32", use_last_error=True)
        user32.LoadImageW.argtypes = (
            ctypes.c_void_p,
            ctypes.c_wchar_p,
            ctypes.c_uint,
            ctypes.c_int,
            ctypes.c_int,
            ctypes.c_uint,
        )
        user32.LoadImageW.restype = ctypes.c_void_p
        user32.SendMessageW.argtypes = (
            ctypes.c_void_p,
            ctypes.c_uint,
            ctypes.c_size_t,
            ctypes.c_void_p,
        )
        user32.SendMessageW.restype = ctypes.c_ssize_t

        image_icon = 1
        load_from_file = 0x0010
        icon_handle = user32.LoadImageW(
            None, str(ICON_BITMAP_PATH), image_icon, 0, 0, load_from_file
        )
        if not icon_handle:
            raise ctypes.WinError(ctypes.get_last_error())

        frame_id = self.root.tk.call("wm", "frame", self.root._w)
        window_handle = int(str(frame_id), 0)
        wm_seticon = 0x0080
        for icon_size in (0, 1):
            user32.SendMessageW(
                window_handle,
                wm_seticon,
                icon_size,
                icon_handle,
            )
        self._native_icon_handle = icon_handle

    def _build_ui(self):
        style = ttk.Style(self.root)
        if "clam" in style.theme_names():
            style.theme_use("clam")
        style.configure(
            "DeskLink.TCombobox",
            fieldbackground=self.colors["elevated"],
            background=self.colors["elevated"],
            foreground=self.colors["text"],
            bordercolor=self.colors["border"],
            lightcolor=self.colors["border"],
            darkcolor=self.colors["border"],
            arrowcolor=self.colors["muted"],
            relief="flat",
            padding=(10, 7),
            font=(self.font_family, 9, "bold"),
        )
        style.map(
            "DeskLink.TCombobox",
            fieldbackground=[("readonly", self.colors["elevated"]), ("focus", self.colors["elevated"])],
            background=[("readonly", self.colors["elevated"]), ("active", self.colors["border"])],
            foreground=[("readonly", self.colors["text"])],
            arrowcolor=[("active", self.colors["text"])],
            bordercolor=[("focus", self.colors["accent"])],
        )
        self.root.option_add("*TCombobox*Listbox.background", self.colors["elevated"])
        self.root.option_add("*TCombobox*Listbox.foreground", self.colors["text"])
        self.root.option_add("*TCombobox*Listbox.selectBackground", self.colors["accent"])
        self.root.option_add("*TCombobox*Listbox.selectForeground", "#FFFFFF")

        container = tk.Frame(self.root, bg=self.colors["bg"])
        container.pack(fill="both", expand=True)

        header = tk.Frame(container, bg=self.colors["bg"])
        header.pack(fill="x", padx=28, pady=(22, 12))

        icon = tk.Canvas(header, width=48, height=48, bg=self.colors["bg"], highlightthickness=0)
        icon.pack(side="left")
        brand_image = Image.open(ICON_PATH)
        self.brand_icon = ImageTk.PhotoImage(brand_image.resize((48, 48), Image.Resampling.LANCZOS))
        icon.create_image(24, 24, image=self.brand_icon)

        title_box = tk.Frame(header, bg=self.colors["bg"])
        title_box.pack(side="left", padx=(12, 0), pady=2)
        self.title_label = tk.Label(
            title_box, text=LANGUAGES[self.language]["title"],
            font=(self.font_family, 23, "bold"), fg=self.colors["text"], bg=self.colors["bg"],
        )
        self.title_label.pack(anchor="w")
        self.status_label = tk.Label(
            title_box, text=f"● {LANGUAGES[self.language]['status_starting']}",
            font=(self.font_family, 9, "bold"), fg="#E9B960", bg=self.colors["bg"],
        )
        self.status_label.pack(anchor="w", pady=(2, 0))

        language_var = tk.StringVar(value=self.language.upper())
        lang_menu = ttk.Combobox(
            header, textvariable=language_var, values=["TR", "EN", "DE"],
            state="readonly", width=5, style="DeskLink.TCombobox",
        )
        lang_menu.pack(side="right")
        lang_menu.bind("<<ComboboxSelected>>", lambda e: self._set_language(language_var.get().lower()))

        self.subtitle_label = tk.Label(
            container, text=LANGUAGES[self.language]["subtitle"],
            font=(self.font_family, 10), fg=self.colors["muted"], bg=self.colors["bg"],
        )
        self.subtitle_label.pack(anchor="w", padx=28, pady=(0, 14))

        qr_card = tk.Frame(
            container, bg=self.colors["surface"], highlightbackground=self.colors["border"],
            highlightthickness=1,
        )
        qr_card.pack(fill="x", padx=28, pady=(0, 12))

        self.connect_label = tk.Label(
            qr_card, text=LANGUAGES[self.language]["connect"],
            font=(self.font_family, 11, "bold"), fg=self.colors["text"], bg=self.colors["surface"],
        )
        self.connect_label.pack(pady=(14, 8))

        self.qr_label = tk.Label(qr_card, bg="#FFFFFF", bd=5, relief="flat")
        self.qr_label.pack(pady=(0, 8))

        url_row = tk.Frame(qr_card, bg=self.colors["surface"])
        url_row.pack(fill="x", padx=16, pady=(4, 14))

        self.url_var = tk.StringVar()
        tk.Label(
            url_row, textvariable=self.url_var, font=("Consolas", 11, "bold"),
            fg="#C1C5FF", bg="#0B101B", padx=12, pady=8,
        ).pack(side="left", fill="x", expand=True)

        self.copy_button = tk.Button(
            url_row, text=LANGUAGES[self.language]["copy"], command=self._copy_url,
            font=(self.font_family, 9, "bold"), fg="#FFFFFF", bg=self.colors["accent"],
            activebackground=self.colors["accent_hover"], activeforeground="#FFFFFF",
            relief="flat", padx=12, pady=7, cursor="hand2",
        )
        self.copy_button.pack(side="right", padx=(8, 0))

        settings_card = tk.Frame(
            container, bg=self.colors["surface"], highlightbackground=self.colors["border"],
            highlightthickness=1,
        )
        settings_card.pack(fill="x", padx=28, pady=(0, 12))

        pin_row = tk.Frame(settings_card, bg=self.colors["surface"])
        pin_row.pack(fill="x", padx=16, pady=(14, 10))

        self.pin_label = tk.Label(
            pin_row, text=LANGUAGES[self.language]["pin"], font=(self.font_family, 10, "bold"),
            fg=self.colors["text"], bg=self.colors["surface"],
        )
        self.pin_label.pack(side="left")
        self.pin_var = tk.StringVar(value=server.state.pin)
        pin_entry = tk.Entry(
            pin_row, textvariable=self.pin_var, font=("Consolas", 13, "bold"),
            width=9, justify="center", bg="#0B101B", fg=self.colors["text"],
            insertbackground=self.colors["text"], relief="flat", bd=0,
        )
        pin_entry.pack(side="left", padx=10, ipady=6)

        self.save_button = tk.Button(
            pin_row, text=LANGUAGES[self.language]["save"], command=self._update_pin,
            font=(self.font_family, 9, "bold"), fg="#FFFFFF", bg=self.colors["accent"],
            activebackground=self.colors["accent_hover"], relief="flat", padx=10, pady=5, cursor="hand2",
        )
        self.save_button.pack(side="left")
        self.random_button = tk.Button(
            pin_row, text=LANGUAGES[self.language]["random"], command=self._random_pin,
            font=(self.font_family, 9), fg=self.colors["muted"], bg=self.colors["elevated"],
            activebackground="#222B3D", relief="flat", padx=8, pady=5, cursor="hand2",
        )
        self.random_button.pack(side="right")

        divider = tk.Frame(settings_card, bg=self.colors["border"], height=1)
        divider.pack(fill="x", padx=16, pady=(2, 8))

        quality_row = tk.Frame(settings_card, bg=self.colors["surface"])
        quality_row.pack(fill="x", padx=16, pady=(2, 14))
        self.quality_label = tk.Label(
            quality_row, text=LANGUAGES[self.language]["quality"],
            font=(self.font_family, 10, "bold"), fg=self.colors["text"], bg=self.colors["surface"],
        )
        self.quality_label.pack(side="left")
        self.preset_buttons = {}
        presets = [
            ("fast", 45, 30, 1024),
            ("balanced", 62, 24, 1280),
            ("sharp", 80, 20, 1600),
        ]
        for key, quality, fps, width in reversed(presets):
            label_key = f"quality_{key}"
            btn = tk.Button(
                quality_row, text=LANGUAGES[self.language][label_key],
                command=lambda q=quality, f=fps, w=width: self._set_preset(q, f, w),
                font=(self.font_family, 9, "bold"), fg=self.colors["text"],
                bg=self.colors["elevated"], activebackground="#222B3D", relief="flat",
                padx=9, pady=5, cursor="hand2",
            )
            btn.pack(side="right", padx=3)
            self.preset_buttons[key] = btn

        control_row = tk.Frame(settings_card, bg=self.colors["surface"])
        control_row.pack(fill="x", padx=16, pady=(0, 14))
        self.view_only_button = tk.Button(
            control_row, command=self._toggle_view_only,
            font=(self.font_family, 9, "bold"), fg="#FFFFFF",
            activebackground="#222B3D", activeforeground="#FFFFFF",
            relief="flat", padx=10, pady=5, cursor="hand2",
        )
        self.view_only_button.pack(side="left")
        self.kick_button = tk.Button(
            control_row, text=LANGUAGES[self.language]["kick"],
            command=server.state.disconnect_all,
            font=(self.font_family, 9), fg=self.colors["muted"], bg=self.colors["elevated"],
            activebackground="#222B3D", relief="flat", padx=10, pady=5, cursor="hand2",
        )
        self.kick_button.pack(side="right")
        self._refresh_view_only()
        self._build_feature_row(container)

        footer = tk.Frame(container, bg=self.colors["bg"])
        footer.pack(fill="x", padx=28, pady=(2, 16))
        self.clients_var = tk.StringVar(value=f"{LANGUAGES[self.language]['connected']}: 0")
        tk.Label(
            footer, textvariable=self.clients_var, font=(self.font_family, 9),
            fg=self.colors["muted"], bg=self.colors["bg"],
        ).pack(side="left")
        self.network_var = tk.StringVar(
            value=self._network_text()
        )
        tk.Label(
            footer, textvariable=self.network_var, font=("Consolas", 9),
            fg="#737F95", bg=self.colors["bg"],
        ).pack(side="right")

        self._refresh_qr()
        self._refresh_status()

    def _set_language(self, language: str):
        if language not in LANGUAGES:
            return
        self.language = language
        self.cfg["language"] = language
        if not save_config(self.cfg):
            messagebox.showwarning(
                LANGUAGES[language]["settings"],
                LANGUAGES[language]["language_save_error"],
            )
        for widget in self.root.winfo_children():
            widget.destroy()
        self._build_ui()

    def _connection_url(self) -> str:
        # After "#" the PIN stays on the phone: browsers never send that part over the network.
        return f"http://{self.local_ip}:{server.state.port}/#pin={server.state.pin}"

    def _refresh_qr(self):
        url = self._connection_url()
        self.url_var.set(f"{self.local_ip}:{server.state.port}")
        qr = qrcode.QRCode(version=1, box_size=5, border=2)
        qr.add_data(url)
        qr.make(fit=True)
        img = qr.make_image(fill_color="#101522", back_color="#FFFFFF").resize((190, 190))
        self.qr_photo = ImageTk.PhotoImage(img)
        self.qr_label.configure(image=self.qr_photo)

    def _network_text(self) -> str:
        label = LANGUAGES[self.language]["local_network"]
        return f"{label}: {self.local_ip}:{server.state.port}"

    def _show_notice(self, key: str):
        self.notice_until = time.monotonic() + 1.8
        self.status_label.configure(
            text=f"✓ {LANGUAGES[self.language][key]}", fg=self.colors["success"]
        )
        self.root.after(1900, self._refresh_status)

    def _toggle_view_only(self):
        server.state.set_view_only(not server.state.view_only)
        self._refresh_view_only()

    def _refresh_view_only(self):
        active = server.state.view_only
        self.view_only_button.configure(
            text=("✓ " if active else "") + LANGUAGES[self.language]["view_only"],
            bg=self.colors["accent"] if active else self.colors["elevated"],
        )

    def _copy_url(self):
        try:
            self.root.clipboard_clear()
            self.root.clipboard_append(self._connection_url())
        except tk.TclError:
            messagebox.showerror(
                LANGUAGES[self.language]["settings"],
                LANGUAGES[self.language]["clipboard_error"],
            )
            return
        self._show_notice("copied")

    def _update_pin(self):
        new_pin = "".join(ch for ch in self.pin_var.get().strip() if ch in "0123456789")
        if len(new_pin) < 6:
            messagebox.showwarning(LANGUAGES[self.language]["pin"], LANGUAGES[self.language]["invalid_pin"])
            return
        new_pin = new_pin[:8]
        self.pin_var.set(new_pin)
        previous_pin = server.state.pin
        previous_config_pin = self.cfg.get("pin")
        server.state.pin = new_pin
        self.cfg["pin"] = new_pin
        if not save_config(self.cfg):
            server.state.pin = previous_pin
            if previous_config_pin is None:
                self.cfg.pop("pin", None)
            else:
                self.cfg["pin"] = previous_config_pin
            messagebox.showerror(
                LANGUAGES[self.language]["settings"],
                LANGUAGES[self.language]["pin_save_error"],
            )
            return
        self._refresh_qr()
        if new_pin != previous_pin:
            # Phones that knew the old PIN must sign in again.
            server.state.disconnect_all(server.CLOSE_BAD_PIN)
        self._show_notice("pin_saved")

    def _random_pin(self):
        self.pin_var.set(security.generate_pin())
        self._update_pin()

    def _set_preset(self, quality: int, fps: int, max_width: int):
        previous = (server.state.quality, server.state.fps, server.state.max_width)
        previous_config = {
            key: self.cfg.get(key)
            for key in ("quality", "fps", "max_width")
        }
        server.state.quality = quality
        server.state.fps = fps
        server.state.max_width = max_width
        self.cfg.update({"quality": quality, "fps": fps, "max_width": max_width})
        if not save_config(self.cfg):
            server.state.quality, server.state.fps, server.state.max_width = previous
            for key, value in previous_config.items():
                if value is None:
                    self.cfg.pop(key, None)
                else:
                    self.cfg[key] = value
            messagebox.showerror(
                LANGUAGES[self.language]["settings"],
                LANGUAGES[self.language]["settings_save_error"],
            )
            return
        self._refresh_status()

    def _highlight_preset(self):
        for key, btn in self.preset_buttons.items():
            active = (
                (key == "fast" and server.state.quality == 45)
                or (key == "balanced" and server.state.quality == 62)
                or (key == "sharp" and server.state.quality == 80)
            )
            btn.configure(
                bg=self.colors["accent"] if active else self.colors["elevated"],
                fg="#FFFFFF",
            )

    def _schedule_status_refresh(self):
        try:
            self.root.after(0, self._refresh_status)
        except (tk.TclError, RuntimeError):
            pass

    def _refresh_status(self):
        count = len(server.state.clients)
        self._highlight_preset()
        self.clients_var.set(f"{LANGUAGES[self.language]['connected']}: {count}")
        self.refresh_feature_row()
        self._check_server_status()

    def _poll_status(self):
        self._check_server_status()
        self.root.after(3000, self._poll_status)

    def _check_server_status(self):
        def probe():
            local_ip = server.get_local_ip()
            try:
                if not self.uvicorn_server or not self.uvicorn_server.started:
                    raise OSError("DeskLink server is not running")
                with urlopen(f"http://127.0.0.1:{server.state.port}/api/health", timeout=0.8) as response:
                    payload = json.loads(response.read().decode("utf-8"))
                    ok = response.status == 200 and payload.get("name") == socket.gethostname()
            except (OSError, ValueError, json.JSONDecodeError):
                ok = False
            try:
                self.root.after(0, lambda: self._set_server_status(ok, local_ip))
            except (tk.TclError, RuntimeError):
                pass  # The window closed while we were checking.
        threading.Thread(target=probe, daemon=True).start()

    def _set_server_status(self, online: bool, local_ip: str):
        if local_ip != self.local_ip:
            # The computer joined another network, so the old QR code is useless.
            self.local_ip = local_ip
            self._refresh_qr()
            self.network_var.set(self._network_text())
        if time.monotonic() < self.notice_until:
            return
        if not online and time.monotonic() - self.started_at < 10:
            return  # Still starting.
        if online:
            self.status_label.configure(
                text=f"● {LANGUAGES[self.language]['status_online']}",
                fg=self.colors["success"],
            )
        else:
            self.status_label.configure(
                text=f"● {LANGUAGES[self.language]['status_error']}",
                fg=self.colors["danger"],
            )

    def _start_server(self):
        self.uvicorn_server = uvicorn.Server(create_server_config())
        self.server_thread = threading.Thread(
            target=self.uvicorn_server.run,
            name="DeskLinkServer",
            daemon=True,
        )
        self.server_thread.start()

    def _on_close(self):
        if self.closing:
            return
        if messagebox.askyesno(
            LANGUAGES[self.language]["close_title"],
            LANGUAGES[self.language]["close_confirm"],
        ):
            self.closing = True
            if self.uvicorn_server:
                self.uvicorn_server.should_exit = True
            self.root.destroy()


def main():
    if sys.platform == "win32":
        import ctypes

        ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID("DeskLink.Desktop")
    elif sys.platform.startswith("linux"):
        environment_error = server.ic.get_environment_error()
        if environment_error:
            error_root = tk.Tk()
            error_root.withdraw()
            messagebox.showerror("DeskLink", environment_error)
            error_root.destroy()
            return
    cfg = load_config()
    text = LANGUAGES[cfg["language"]]
    root = tk.Tk()
    port = cfg["port"]
    if not port_is_free(port):
        root.withdraw()
        if desklink_runs_on(port):
            messagebox.showinfo("DeskLink", text["already_running"])
            return
        port = find_free_port(port)
        if port is None:
            messagebox.showerror("DeskLink", text["no_port"])
            return
        root.deiconify()
    DeskLinkGUI(root, cfg, port)
    root.mainloop()


if __name__ == "__main__":
    main()
