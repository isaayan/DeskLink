"""The update side of the window: when to look, when to install, and the card in Settings."""

import logging
import sys
import threading
import time
import tkinter as tk
import webbrowser
from pathlib import Path
from tkinter import messagebox

import desktop_background
import desktop_ui
import server
import updater

logger = logging.getLogger("desklink.updates")

FIRST_LOOK_MS = 25 * 1000
TICK_MS = 60 * 1000
LOOK_EVERY = 6 * 3600
QUIET_SECONDS = 180  # Nobody connected for this long before an update goes in by itself.

TEXT = {
    "tr": {
        "title": "Güncellemeler",
        "help": "Yeni sürümler DeskLink'in GitHub sayfasından iner, doğrulanır ve bu sürümün yerine geçer. Ayarların ve eşleşen telefonların kalır. Kurulum, pencere kapalıyken ve hiçbir telefon bağlı değilken yapılır.",
        "help_mac": "Yeni sürüm çıkınca haber verilir; tek tıkla kurulur, ayarların ve eşleşen telefonların kalır. macOS, imzasız uygulamalarda her güncellemeden sonra Ekran Kaydı ve Erişilebilirlik iznini yeniden isteyebilir. Bu yüzden kurulum sen bilgisayarın başındayken başlar.",
        "auto": "DeskLink'i otomatik güncelle",
        "source": "DeskLink kaynaktan çalışıyor: yeni sürümü git ile al.",
        "version": "Bu sürüm: {version}",
        "checking": "Yeni sürüm aranıyor…",
        "current": "DeskLink güncel: {version}",
        "available": "Yeni sürüm var: {version}",
        "downloading": "{version} indiriliyor: %{percent}",
        "ready": "{version} hazır. Telefon bağlı değilken ve pencere kapalıyken kurulur.",
        "ready_now": "{version} hazır.",
        "installing": "Güncelleniyor…",
        "check": "Şimdi denetle",
        "install": "Şimdi güncelle",
        "page": "İndirme sayfasını aç",
        "toast": "DeskLink {version} çıktı.",
        "updated": "DeskLink {version} sürümüne güncellendi.",
        "busy": "Şu an bağlı telefon var. Güncelleme bağlantıyı kısa süre keser. Devam edilsin mi?",
        "manual": "Yeni sürüm var: {version}. DeskLink bu klasöre yazamıyor ya da klasörde başka dosyalar var, bu yüzden yeni sürümü indirme sayfasından al.",
        "error_network": "GitHub'a ulaşılamadı. İnternet bağlantını kontrol edip yeniden dene.",
        "error_checksum": "İnen dosya doğrulanamadı, kurulmadı. Daha sonra yeniden dene.",
        "error_package": "Yayındaki paket beklendiği gibi değil, kurulmadı.",
        "error_folder": "Yeni sürüm DeskLink'in klasörüne yazılamadı. İndirme sayfasından alabilirsin.",
        "error_signature": "Yeni sürümün imzası bu sürümünkiyle aynı değil, kurulmadı.",
        "error_start": "Yeni sürüm açılmadı, önceki sürüme dönüldü.",
    },
    "en": {
        "title": "Updates",
        "help": "New versions are downloaded from DeskLink's GitHub page, checked, and put in place of this one. Your settings and paired phones stay. Installing waits until the window is closed and no phone is connected.",
        "help_mac": "DeskLink tells you when a new version is out; one click installs it, and your settings and paired phones stay. For unsigned apps, macOS may ask for Screen Recording and Accessibility again after every update. That is why installing starts while you are at the computer.",
        "auto": "Update DeskLink automatically",
        "source": "DeskLink is running from source: get new versions with git.",
        "version": "This version: {version}",
        "checking": "Looking for a new version…",
        "current": "DeskLink is up to date: {version}",
        "available": "New version available: {version}",
        "downloading": "Downloading {version}: {percent}%",
        "ready": "{version} is ready. It installs once no phone is connected and the window is closed.",
        "ready_now": "{version} is ready.",
        "installing": "Updating…",
        "check": "Check now",
        "install": "Update now",
        "page": "Open the download page",
        "toast": "DeskLink {version} is out.",
        "updated": "DeskLink was updated to {version}.",
        "busy": "A phone is connected. Updating interrupts it for a short while. Continue?",
        "manual": "New version available: {version}. DeskLink cannot write to this folder, or the folder holds other files, so get the new version from the download page.",
        "error_network": "GitHub could not be reached. Check your internet connection and try again.",
        "error_checksum": "The download could not be verified and was not installed. Try again later.",
        "error_package": "The published package is not as expected and was not installed.",
        "error_folder": "The new version could not be written to DeskLink's folder. You can get it from the download page.",
        "error_signature": "The new version is not signed like this one and was not installed.",
        "error_start": "The new version did not start, so the previous version is back.",
    },
    "de": {
        "title": "Updates",
        "help": "Neue Versionen werden von der GitHub-Seite von DeskLink geladen, geprüft und ersetzen diese Version. Deine Einstellungen und gekoppelten Handys bleiben. Installiert wird erst, wenn das Fenster geschlossen und kein Handy verbunden ist.",
        "help_mac": "DeskLink meldet neue Versionen; ein Klick installiert sie, Einstellungen und gekoppelte Handys bleiben. Bei nicht signierten Apps kann macOS nach jedem Update erneut nach Bildschirmaufnahme und Bedienungshilfen fragen. Deshalb startet die Installation, während du am Computer bist.",
        "auto": "DeskLink automatisch aktualisieren",
        "source": "DeskLink läuft aus dem Quellcode: Neue Versionen holst du mit git.",
        "version": "Diese Version: {version}",
        "checking": "Neue Version wird gesucht…",
        "current": "DeskLink ist aktuell: {version}",
        "available": "Neue Version verfügbar: {version}",
        "downloading": "{version} wird geladen: {percent} %",
        "ready": "{version} ist bereit. Installiert wird, sobald kein Handy verbunden und das Fenster geschlossen ist.",
        "ready_now": "{version} ist bereit.",
        "installing": "Wird aktualisiert…",
        "check": "Jetzt suchen",
        "install": "Jetzt aktualisieren",
        "page": "Download-Seite öffnen",
        "toast": "DeskLink {version} ist da.",
        "updated": "DeskLink wurde auf {version} aktualisiert.",
        "busy": "Ein Handy ist verbunden. Das Update unterbricht die Verbindung kurz. Fortfahren?",
        "manual": "Neue Version verfügbar: {version}. DeskLink kann in diesen Ordner nicht schreiben oder dort liegen andere Dateien. Hol dir die neue Version von der Download-Seite.",
        "error_network": "GitHub ist nicht erreichbar. Prüfe deine Internetverbindung und versuche es erneut.",
        "error_checksum": "Der Download konnte nicht geprüft werden und wurde nicht installiert. Versuche es später erneut.",
        "error_package": "Das veröffentlichte Paket ist nicht wie erwartet und wurde nicht installiert.",
        "error_folder": "Die neue Version konnte nicht in den DeskLink-Ordner geschrieben werden. Du findest sie auf der Download-Seite.",
        "error_signature": "Die neue Version ist anders signiert als diese und wurde nicht installiert.",
        "error_start": "Die neue Version ist nicht gestartet, die vorherige Version ist zurück.",
    },
}


class Updates:
    """Looks for new versions in the background and installs them when nobody is disturbed."""

    def __init__(self, gui, folder: Path) -> None:
        self.gui = gui
        self.folder = folder
        self.app = updater.app_path()
        self.release = None
        self.package = None
        self.state = "idle"  # idle, checking, current, available, manual, downloading, ready, installing, error
        self.error = ""
        self.percent = 0
        self.last_look = 0.0
        self.quiet_since = time.monotonic()
        self.announced = ""
        self.failed = updater.failed_version(folder)
        self._settled = False  # Until then the old version may still need its files back.
        self._unattended = None
        self._status = None
        self._button = None

    def t(self, key: str, **values) -> str:
        text = TEXT.get(self.gui.language, TEXT["en"])[key]
        return text.format(**values) if values else text

    @property
    def enabled(self) -> bool:
        return bool(self.gui.cfg.get("auto_update", True))

    # ----- Timing -----
    def start(self) -> None:
        if self.app is None:
            return
        self.gui.root.after(1000, self._report_started)
        self.gui.root.after(FIRST_LOOK_MS, self._tick)

    def _report_started(self) -> None:
        """Right after an update: tell the old version, which is still waiting, that this one works."""
        arguments = sys.argv[1:]
        if not any(a.startswith(updater.STARTED_FLAG) for a in arguments):
            self._settled = True
            if updater.is_newer(self.failed, server.VERSION):
                self._fail("start")
            return
        if not (self.gui.uvicorn_server and self.gui.uvicorn_server.started):
            self.gui.root.after(300, self._report_started)
            return
        try:
            done = updater.report_started(self.folder, arguments, server.VERSION)
        except OSError:
            logger.exception("Could not report the start")
            return
        self._settled = True
        if done:
            self.gui.panels.toast(self.t("updated", version=server.VERSION))

    def _tick(self) -> None:
        if self.gui.closing:
            return
        if self._settled and self.state not in ("downloading", "installing"):
            updater.clean_up(self.app)
        now = time.monotonic()
        if server.state.clients:
            self.quiet_since = now
        if self.enabled and self.state not in ("checking", "downloading", "installing"):
            if self.state == "ready" and self._nobody_disturbed(now):
                self.install()
            elif not self.last_look or now - self.last_look > LOOK_EVERY:
                self.look()
        self.gui.root.after(TICK_MS, self._tick)

    def _nobody_disturbed(self, now: float) -> bool:
        hidden = self.gui.root.state() != "normal"
        return bool(self._unattended and hidden and not server.state.clients
                    and now - self.quiet_since >= QUIET_SECONDS)

    # ----- Looking and downloading -----
    def look(self, asked: bool = False) -> None:
        """Look for a new version. asked: someone pressed the button, so show what went wrong."""
        if self.app is None or self.state in ("checking", "downloading", "installing"):
            return
        self.last_look = time.monotonic()
        self._set("checking")
        threading.Thread(target=self._look, args=(asked,), name="DeskLinkUpdate", daemon=True).start()

    def _look(self, asked: bool) -> None:
        try:
            release = updater.find_update(server.VERSION)
            if release is None:
                self._post(lambda: self._set("current"))
                return
            if self._unattended is None:
                self._unattended = updater.unattended_allowed(self.app)
            replaceable = updater.can_replace(self.app)
            skipped = release.version == self.failed and not asked
            if release != self.release:
                self.release, self.package = release, None
            if replaceable and self.enabled and self._unattended and not skipped:
                self._post(lambda: self._set("downloading"))
                self.package = updater.download(release, self.folder, self._progress)
                self._post(lambda: self._found("ready"))
            else:
                self._post(lambda: self._found("available" if replaceable else "manual"))
        except updater.UpdateError as exc:
            logger.warning("Update check failed: %s (%s)", exc.code, exc)
            code = exc.code
            # A computer that is offline is normal; only someone who asked needs to hear it.
            self._post(lambda: self._fail(code) if asked or code != "network" else self._set("idle"))
        except Exception:
            logger.exception("Update check failed")
            self._post(lambda: self._fail("package"))

    def _progress(self, part: float) -> None:
        percent = int(part * 100)
        if percent != self.percent:
            self.percent = percent
            self._post(self._refresh)

    def _found(self, state: str) -> None:
        self._set(state)
        version = self.release.version
        if version == self.announced or version == self.failed:
            return
        self.announced = version
        action = self.open_page if state == "manual" else self.install_now
        self.gui.panels.toast(
            self.t("toast", version=version), self.t("page" if state == "manual" else "install"), action)

    # ----- Installing -----
    def install_now(self) -> None:
        """Someone pressed the button."""
        if self.state not in ("available", "ready"):
            return
        if server.state.clients and not messagebox.askyesno("DeskLink", self.t("busy")):
            return
        self.install()

    def install(self) -> None:
        visible = self.gui.root.state() == "normal"
        self._set("downloading" if self.package is None else "installing")
        threading.Thread(target=self._install, args=(visible,), name="DeskLinkUpdate", daemon=False).start()

    def _install(self, visible: bool) -> None:
        """Everything that can fail happens before this version steps aside."""
        try:
            package = self.package or updater.download(self.release, self.folder, self._progress)
            if updater.file_sha256(package) != self.release.sha256:
                self.package = None
                raise updater.UpdateError("checksum", "the package changed on disk")
            self._post(lambda: self._set("installing"))
            fresh = updater.prepare(package, self.app)
        except (updater.UpdateError, OSError) as exc:
            logger.warning("Update failed: %s", exc)
            code = getattr(exc, "code", "folder")
            self._post(lambda: self._fail(code))
            return
        self._post(lambda: self._hand_over(fresh, visible))

    def _hand_over(self, fresh: Path, visible: bool) -> None:
        gui = self.gui
        if gui.closing:
            return
        gui.closing = True
        gui.root.withdraw()
        gui.tray.stop()
        arguments = [] if visible else [desktop_background.BACKGROUND_FLAG]
        server_thread, web = gui.server_thread, gui.uvicorn_server

        def work() -> None:
            try:
                web.should_exit = True
                server_thread.join(8)
                if server_thread.is_alive():
                    web.force_exit = True
                    server_thread.join(4)
                updater.switch(self.app, fresh, self.folder, self.release.version, arguments)
                if self.package:
                    self.package.unlink(missing_ok=True)
            except Exception:
                logger.exception("Update failed")
            finally:
                gui.root.after(0, gui.root.destroy)

        threading.Thread(target=work, name="DeskLinkUpdate", daemon=False).start()

    # ----- The card in Settings -----
    def build_card(self, home, body) -> None:
        colors = desktop_ui.COLORS
        card = home.card(body)
        home.text(card, self.t("title"), 12, "text", True, pady=(18, 4))
        if self.app is None:
            home.text(card, self.t("source"), 10, pady=(0, 10))
            home.text(card, self.t("version", version=server.VERSION), 10, pady=(0, 18))
            return
        home.text(card, self.t("help_mac" if sys.platform == "darwin" else "help"), 10, pady=(0, 10))
        self._auto_var = tk.BooleanVar(value=self.enabled)
        tk.Checkbutton(
            card, text=self.t("auto"), variable=self._auto_var, command=self._toggle,
            font=(home.fonts["text"], 10), fg=colors["text"], bg=colors["surface"],
            selectcolor=colors["field"], activebackground=colors["surface"], activeforeground=colors["text"],
            anchor="w",
        ).pack(fill="x", padx=22, pady=(0, 8))
        self._status = tk.Label(
            card, font=(home.fonts["text"], 10), fg=colors["muted"], bg=colors["surface"],
            wraplength=560, justify="left", anchor="w")
        self._status.pack(fill="x", padx=22, pady=(0, 10))
        row = tk.Frame(card, bg=colors["surface"])
        row.pack(fill="x", padx=22, pady=(0, 20))
        self._button = desktop_ui.button(row, self.t("check"), self._pressed, home.fonts)
        self._button.pack(side="left")
        self._refresh()

    def _toggle(self) -> None:
        self.gui.cfg["auto_update"] = bool(self._auto_var.get())
        self.gui.save()
        if self.enabled:
            self.look()
        self._refresh()

    def _pressed(self) -> None:
        if self.state in ("available", "ready"):
            self.install_now()
        elif self.state == "manual" or (self.state == "error" and self.error == "folder"):
            self.open_page()
        else:
            self.look(asked=True)

    def open_page(self) -> None:
        webbrowser.open(updater.RELEASES_PAGE)

    def status_text(self) -> str:
        version = self.release.version if self.release else server.VERSION
        if self.state == "error":
            return self.t(f"error_{self.error}")
        if self.state == "idle":
            return self.t("version", version=server.VERSION)
        if self.state == "current":
            return self.t("current", version=server.VERSION)
        if self.state == "downloading":
            return self.t("downloading", version=version, percent=self.percent)
        if self.state == "ready":
            return self.t("ready" if self.enabled else "ready_now", version=version)
        if self.state in ("available", "manual"):
            return self.t(self.state, version=version)
        return self.t(self.state)

    def button_text(self) -> str:
        if self.state in ("available", "ready"):
            return self.t("install")
        if self.state == "manual" or (self.state == "error" and self.error == "folder"):
            return self.t("page")
        return self.t("check")

    def _refresh(self) -> None:
        if self._status is None or not self._status.winfo_exists():
            return
        self._status.configure(text=self.status_text())
        busy = self.state in ("checking", "downloading", "installing")
        self._button.configure(text=self.button_text(), state="disabled" if busy else "normal")

    def _set(self, state: str) -> None:
        self.state = state
        self._refresh()

    def _fail(self, code: str) -> None:
        self.error = code
        self._set("error")

    def _post(self, action) -> None:
        try:
            self.gui.root.after(0, action)
        except (tk.TclError, RuntimeError):
            pass  # The window closed meanwhile.
