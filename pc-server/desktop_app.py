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
from tkinter import messagebox
from typing import Optional
from urllib.request import Request, urlopen

import uvicorn
from PIL import Image, ImageTk

import files
import remote
import security
import server
import tls_roots
import desktop_background
import desktop_ui
from desktop_home import Home
from desktop_panels import Panels
from desktop_updates import Updates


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
        "tray_open": "DeskLink'i aç",
        "tray_quit": "Kapat",
        "hidden_notice": "DeskLink arka planda çalışıyor; telefon bağlanmaya devam edebilir.",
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
        "tray_open": "Open DeskLink",
        "tray_quit": "Quit",
        "hidden_notice": "DeskLink keeps running in the background; your phone can still connect.",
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
        "connected": "Verbundene Handys",
        "language": "Sprache",
        "tray_open": "DeskLink öffnen",
        "tray_quit": "Beenden",
        "hidden_notice": "DeskLink läuft im Hintergrund weiter; dein Handy kann sich weiter verbinden.",
        "invalid_pin": "Die PIN muss mindestens 6 Ziffern enthalten.",
        "local_network": "Lokales Netzwerk",
        "settings": "Einstellungen",
        "language_save_error": "Die Sprache gilt für diese Sitzung, konnte aber nicht gespeichert werden.",
        "clipboard_error": "Die Adresse konnte nicht in die Zwischenablage kopiert werden.",
        "pin_save_error": "Die PIN konnte nicht gespeichert werden. Prüfe die Ordnerberechtigungen.",
        "settings_save_error": "Stream-Einstellungen konnten nicht gespeichert werden. Prüfe die Ordnerberechtigungen.",
        "view_only": "Nur ansehen",
        "kick": "Handys trennen",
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
        "autostart": True,
        "auto_update": True,
        "hidden_notice_shown": False,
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

                for key in ("autostart", "auto_update", "hidden_notice_shown"):
                    if isinstance(saved.get(key), bool):
                        defaults[key] = saved[key]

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


def show_running_window(port: int) -> bool:
    request = Request(f"http://127.0.0.1:{port}/api/local/show", data=b"", method="POST")
    try:
        with urlopen(request, timeout=1.5) as response:
            return response.status == 204
    except OSError:
        return False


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
        root.geometry("960x700")
        root.minsize(860, 600)
        root.configure(bg=desktop_ui.COLORS["bg"])
        desktop_ui.load_fonts(RESOURCE_DIR / "assets" / "fonts")
        self.fonts = desktop_ui.pick_families(root)
        self.font_family = self.fonts["text"]
        self.colors = desktop_ui.COLORS

        self._set_window_icon()
        server.state.pin = str(self.cfg["pin"])
        server.state.port = port
        server.state.quality = int(self.cfg.get("quality", 62))
        server.state.fps = int(self.cfg.get("fps", 24))
        server.state.max_width = int(self.cfg.get("max_width", 1280))
        self._load_feature_settings()
        self.panels = Panels(self)
        self.home = Home(self)
        self.updates = Updates(self, user_data_dir() / "updates")
        server.state.save_settings = lambda: self.root.after(0, self.panels._save)
        server.state.on_event = lambda event, info: self.root.after(0, lambda: self.panels.on_event(event, info))
        server.state.approve_device = lambda request: self.panels.approve(asyncio.get_running_loop(), request)

        self.local_ip = server.get_local_ip()
        self.uvicorn_server = None
        self.server_thread = None
        self.closing = False
        self.started_at = time.monotonic()
        self.notice_until = 0.0
        self.current_page = "connect"
        self.page = None
        self.view_only_button = None
        self.preset_buttons = {}
        self._last_count = len(server.state.clients)

        self._build_ui()
        server.state.on_status_change = self._schedule_status_refresh
        self._start_server()
        self.root.protocol("WM_DELETE_WINDOW", self._on_close)
        self._setup_background()
        self.root.bind_all("<MouseWheel>", lambda e: self.page and self.page.scroll(e))
        self.root.after(500, self._poll_status)
        self.updates.start()

    def _load_feature_settings(self):
        server.state.remote_settings = remote.RemoteSettings.from_config(self.cfg.get("remote"))
        server.state.files.apply_config(self.cfg.get("files"))
        server.state.files.load_history(user_data_dir() / "received.json")
        self.cfg["remote"] = server.state.remote_settings.to_config()
        self.cfg["files"] = server.state.files.to_config()
        self.save()

    def save(self) -> bool:
        return save_config(self.cfg)

    def refresh_feature_row(self):
        status = server.state.agent.status if server.state.agent else "off"
        # A new link (after a phone pairs) also redraws the code on the Connect page.
        state = (status, server.state.remote_settings.enabled, server.state.remote_settings.key,
                 len(server.state.remote_settings.devices))
        if state != getattr(self, "_last_remote_status", None):
            self._last_remote_status = state
            self.panels.refresh_remote()
            if self.current_page == "connect":
                self.show_page("connect")

    def _set_window_icon(self):
        icon = Image.open(ICON_PATH).convert("RGBA")
        self.window_icon = ImageTk.PhotoImage(icon.resize((64, 64), Image.Resampling.LANCZOS))
        self.brand_icon = ImageTk.PhotoImage(icon.resize((34, 34), Image.Resampling.LANCZOS))
        self.root.iconphoto(True, self.window_icon)
        if sys.platform == "win32":
            self.root.iconbitmap(str(ICON_BITMAP_PATH))
            self.root.update_idletasks()
            self._set_windows_titlebar_icon()

    def _set_windows_titlebar_icon(self):
        import ctypes

        user32 = ctypes.WinDLL("user32", use_last_error=True)
        user32.LoadImageW.argtypes = (
            ctypes.c_void_p, ctypes.c_wchar_p, ctypes.c_uint, ctypes.c_int, ctypes.c_int, ctypes.c_uint,
        )
        user32.LoadImageW.restype = ctypes.c_void_p
        user32.SendMessageW.argtypes = (ctypes.c_void_p, ctypes.c_uint, ctypes.c_size_t, ctypes.c_void_p)
        user32.SendMessageW.restype = ctypes.c_ssize_t
        image_icon, load_from_file = 1, 0x0010
        icon_handle = user32.LoadImageW(None, str(ICON_BITMAP_PATH), image_icon, 0, 0, load_from_file)
        if not icon_handle:
            raise ctypes.WinError(ctypes.get_last_error())
        frame_id = self.root.tk.call("wm", "frame", self.root._w)
        window_handle = int(str(frame_id), 0)
        wm_seticon = 0x0080
        for icon_size in (0, 1):
            user32.SendMessageW(window_handle, wm_seticon, icon_size, icon_handle)
        self._native_icon_handle = icon_handle
        self._dark_title_bar(window_handle)

    def _dark_title_bar(self, window_handle: int):
        import ctypes

        try:
            value = ctypes.c_int(1)
            ctypes.windll.dwmapi.DwmSetWindowAttribute(window_handle, 20, ctypes.byref(value), ctypes.sizeof(value))
        except OSError:
            pass  # Older Windows keeps its light title bar.

    def _build_ui(self):
        shell = tk.Frame(self.root, bg=self.colors["bg"])
        shell.pack(fill="both", expand=True)
        self.home.build_sidebar(shell)
        self.page_host = tk.Frame(shell, bg=self.colors["bg"])
        self.page_host.pack(side="left", fill="both", expand=True)
        self.show_page(self.current_page)
        self._refresh_status()

    def show_page(self, key: str):
        """Show one page inside the window; returns it so its body can be filled."""
        self.current_page = key
        for child in self.page_host.winfo_children():
            child.destroy()
        self.view_only_button = None
        self.preset_buttons = {}
        self._last_count = len(server.state.clients)
        self.page = desktop_ui.ScrollPage(self.page_host, key)
        self.home.mark_nav(key)
        builders = {
            "connect": self.home.build_connect,
            "settings": self.home.build_settings,
            "remote": self.panels.fill_remote,
            "files": self.panels.files_window.fill,
            "wake": self.panels.fill_wake,
        }
        builders[key](self.page.body)
        return self.page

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
            # Someone may be waiting for an answer in an approval window: leave those open.
            if not isinstance(widget, tk.Toplevel):
                widget.destroy()
        self._build_ui()
        if self.tray:
            self.tray.set_labels(self._tray_labels())

    def _connection_url(self) -> str:
        # After "#" the PIN stays on the phone: browsers never send that part over the network.
        return f"http://{self.local_ip}:{server.state.port}/#pin={server.state.pin}"

    def _show_notice(self, key: str):
        self.notice_until = time.monotonic() + 1.8
        self.status_label.configure(text=f"✓ {LANGUAGES[self.language][key]}", fg=self.colors["navy"])
        self.root.after(1900, self._refresh_status)

    def _toggle_view_only(self):
        server.state.set_view_only(not server.state.view_only)
        self._refresh_view_only()

    def _refresh_view_only(self):
        if self.view_only_button is None or not self.view_only_button.winfo_exists():
            return
        active = server.state.view_only
        self.view_only_button.configure(
            text=("✓ " if active else "") + self.home.t("view_only"),
            bg=self.colors["accent"] if active else self.colors["elevated"],
        )
        desktop_ui.hover(self.view_only_button, self.view_only_button["bg"], self.colors["hover"])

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
        if new_pin != previous_pin:
            # Phones that knew the old PIN must sign in again.
            server.state.disconnect_all(server.CLOSE_BAD_PIN)
        self._show_notice("pin_saved")

    def _random_pin(self):
        self.pin_var.set(security.generate_pin())
        self._update_pin()

    def _set_preset(self, quality: int, fps: int, max_width: int):
        previous = (server.state.quality, server.state.fps, server.state.max_width)
        previous_config = {key: self.cfg.get(key) for key in ("quality", "fps", "max_width")}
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
        qualities = {"fast": 45, "balanced": 62, "sharp": 80}
        for key, btn in self.preset_buttons.items():
            if not btn.winfo_exists():
                continue
            active = server.state.quality == qualities[key]
            normal = self.colors["accent"] if active else self.colors["elevated"]
            btn.configure(bg=normal, fg="#FFFFFF")
            desktop_ui.hover(btn, normal, self.colors["accent_hover"] if active else self.colors["hover"])

    def _schedule_status_refresh(self):
        try:
            self.root.after(0, self._refresh_status)
        except (tk.TclError, RuntimeError):
            pass

    def _refresh_status(self):
        count = len(server.state.clients)
        self._highlight_preset()
        self.clients_var.set(self.home.t("devices_now", count=count))
        if self.current_page == "connect" and count != getattr(self, "_last_count", None):
            self._last_count = count
            self.show_page("connect")
        self._last_count = count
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
            # The computer joined another network, so the old code is useless.
            self.local_ip = local_ip
            if self.current_page == "connect":
                self.show_page("connect")
        if time.monotonic() < self.notice_until:
            return
        if not online and time.monotonic() - self.started_at < 10:
            return  # Still starting.
        key, color = ("status_online", "#0B6B5E") if online else ("status_error", "#A1203A")
        self.status_label.configure(text=f"● {self.home.t(key)}", fg=color)

    def _start_server(self):
        self.uvicorn_server = uvicorn.Server(create_server_config())
        self.server_thread = threading.Thread(
            target=self.uvicorn_server.run,
            name="DeskLinkServer",
            daemon=True,
        )
        self.server_thread.start()

    # ----- Running in the background -----
    def _tray_labels(self) -> dict:
        text = LANGUAGES[self.language]
        return {"open": text["tray_open"], "quit": text["tray_quit"]}

    def _setup_background(self):
        self.tray = desktop_background.TrayIcon(
            ICON_PATH, "DeskLink", self._tray_labels(),
            on_open=lambda: self.root.after(0, self.show_window),
            on_quit=lambda: self.root.after(0, self.quit_app),
        )
        self.has_tray = self.tray.start()
        if sys.platform == "darwin":
            # Clicking the Dock icon brings the window back.
            self.root.createcommand("::tk::mac::ReopenApplication", self.show_window)
        server.state.on_show_window = lambda: self.root.after(0, self.show_window)
        if self.cfg.get("autostart", True) and desktop_background.autostart_supported():
            # Written again on every start, so it follows the app when it is moved.
            desktop_background.set_autostart(True)

    def set_autostart(self, enabled: bool):
        if desktop_background.set_autostart(enabled):
            self.cfg["autostart"] = bool(enabled)
            self.save()

    def show_window(self):
        if self.closing:
            return
        self.root.deiconify()
        self.root.lift()
        try:
            self.root.focus_force()
        except tk.TclError:
            pass

    def hide_window(self):
        if self.has_tray or sys.platform == "darwin":
            self.root.withdraw()
        else:
            self.root.iconify()  # No tray here: keep it on the taskbar instead.
        if not self.cfg.get("hidden_notice_shown"):
            self.cfg["hidden_notice_shown"] = True
            self.save()
            message = LANGUAGES[self.language]["hidden_notice"]
            if self.has_tray:
                self.tray.notify(message)
            else:
                self.panels.toast(message)

    def quit_app(self):
        if self.closing:
            return
        self.closing = True
        self.tray.stop()
        if self.uvicorn_server:
            self.uvicorn_server.should_exit = True
        self.root.destroy()

    def _on_close(self):
        """Closing the window keeps DeskLink running, so the phone can still connect."""
        if not self.closing:
            self.hide_window()


def main():
    tls_roots.ensure()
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
    background = desktop_background.BACKGROUND_FLAG in sys.argv[1:]
    root = tk.Tk()
    port = cfg["port"]
    if not port_is_free(port):
        root.withdraw()
        if desklink_runs_on(port):
            # Opening DeskLink again shows the window of the one already running.
            if not background and not show_running_window(port):
                messagebox.showinfo("DeskLink", text["already_running"])
            return
        port = find_free_port(port)
        if port is None:
            messagebox.showerror("DeskLink", text["no_port"])
            return
        root.deiconify()
    gui = DeskLinkGUI(root, cfg, port)
    if background:
        # Started with the computer: only the icon shows, or the taskbar button without a tray.
        if gui.has_tray or sys.platform == "darwin":
            root.withdraw()
        else:
            root.iconify()
    root.mainloop()


if __name__ == "__main__":
    main()
