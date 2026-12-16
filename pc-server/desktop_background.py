"""Keeping DeskLink running in the background.

Closing the window only hides it: the phone can still connect. An icon in the
system tray (Windows and Linux) or the Dock (macOS) brings it back, and DeskLink
can start by itself when the user signs in to the computer.
"""

import logging
import os
import subprocess
import sys
import threading
from pathlib import Path
from typing import Callable, List, Optional

logger = logging.getLogger(__name__)

BACKGROUND_FLAG = "--background"
_RUN_KEY = r"Software\Microsoft\Windows\CurrentVersion\Run"
_RUN_NAME = "DeskLink"
_MAC_LABEL = "com.desklink.remote"


# ----- Starting with the computer -----
def launch_command() -> Optional[List[str]]:
    """How to start this DeskLink hidden, or None when running from source."""
    if not getattr(sys, "frozen", False):
        return None
    exe = Path(sys.executable).resolve()
    if sys.platform == "darwin":
        # Inside DeskLink.app/Contents/MacOS: start the app bundle, not the bare binary.
        bundle = next((p for p in exe.parents if p.suffix == ".app"), None)
        if bundle is not None:
            return ["/usr/bin/open", "-g", "-a", str(bundle), "--args", BACKGROUND_FLAG]
    return [str(exe), BACKGROUND_FLAG]


def _mac_plist_path() -> Path:
    return Path.home() / "Library" / "LaunchAgents" / f"{_MAC_LABEL}.plist"


def _linux_desktop_path() -> Path:
    base = Path(os.environ.get("XDG_CONFIG_HOME") or Path.home() / ".config")
    return base / "autostart" / "desklink.desktop"


def autostart_supported() -> bool:
    return launch_command() is not None


def autostart_enabled() -> bool:
    try:
        if sys.platform == "win32":
            import winreg

            with winreg.OpenKey(winreg.HKEY_CURRENT_USER, _RUN_KEY) as key:
                winreg.QueryValueEx(key, _RUN_NAME)
            return True
        if sys.platform == "darwin":
            return _mac_plist_path().exists()
        return _linux_desktop_path().exists()
    except OSError:
        return False


def set_autostart(enabled: bool) -> bool:
    """Turn starting with the computer on or off. Returns whether it worked."""
    command = launch_command()
    if enabled and command is None:
        return False
    try:
        if sys.platform == "win32":
            _set_windows(enabled, command)
        elif sys.platform == "darwin":
            _set_mac(enabled, command)
        else:
            _set_linux(enabled, command)
        return True
    except OSError:
        logger.exception("Could not change starting with the computer")
        return False


def _set_windows(enabled: bool, command: Optional[List[str]]) -> None:
    import winreg

    with winreg.CreateKey(winreg.HKEY_CURRENT_USER, _RUN_KEY) as key:
        if enabled:
            value = subprocess.list2cmdline(command)
            winreg.SetValueEx(key, _RUN_NAME, 0, winreg.REG_SZ, value)
        else:
            try:
                winreg.DeleteValue(key, _RUN_NAME)
            except FileNotFoundError:
                pass


def _xml(text: str) -> str:
    return text.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def _set_mac(enabled: bool, command: Optional[List[str]]) -> None:
    path = _mac_plist_path()
    if not enabled:
        path.unlink(missing_ok=True)
        return
    args = "".join(f"<string>{_xml(part)}</string>" for part in command)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" '
        '"http://www.apple.com/DTDs/PropertyList-1.0.dtd">\n'
        '<plist version="1.0"><dict>'
        f"<key>Label</key><string>{_MAC_LABEL}</string>"
        f"<key>ProgramArguments</key><array>{args}</array>"
        "<key>RunAtLoad</key><true/>"
        "</dict></plist>\n",
        encoding="utf-8",
    )


def _desktop_quote(part: str) -> str:
    if not any(c in part for c in ' "\\`$'):
        return part
    escaped = part.replace("\\", "\\\\").replace('"', '\\"').replace("`", "\\`").replace("$", "\\$")
    return f'"{escaped}"'


def _set_linux(enabled: bool, command: Optional[List[str]]) -> None:
    path = _linux_desktop_path()
    if not enabled:
        path.unlink(missing_ok=True)
        return
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        "[Desktop Entry]\nType=Application\nName=DeskLink\n"
        f"Exec={' '.join(_desktop_quote(p) for p in command)}\n"
        "X-GNOME-Autostart-enabled=true\nTerminal=false\n",
        encoding="utf-8",
    )


# ----- The tray icon -----
class TrayIcon:
    """An icon next to the clock with Open and Quit. Not used on macOS, where the Dock does this."""

    def __init__(self, image_path: Path, title: str, labels: dict, on_open: Callable[[], None],
                 on_quit: Callable[[], None]) -> None:
        self._icon = None
        self._image_path = image_path
        self._title = title
        self._labels = labels
        self._on_open = on_open
        self._on_quit = on_quit

    @staticmethod
    def supported() -> bool:
        return sys.platform != "darwin"

    def set_labels(self, labels: dict) -> None:
        """The menu follows the language chosen in the window."""
        self._labels = labels
        if self._icon is not None:
            try:
                self._icon.update_menu()
            except Exception:
                logger.exception("Could not update the tray menu")

    def start(self) -> bool:
        if not self.supported():
            return False
        try:
            import pystray
            from PIL import Image

            image = Image.open(self._image_path)
            menu = pystray.Menu(
                pystray.MenuItem(lambda item: self._labels["open"], lambda: self._on_open(), default=True),
                pystray.MenuItem(lambda item: self._labels["quit"], lambda: self._on_quit()),
            )
            self._icon = pystray.Icon("DeskLink", image, self._title, menu)
            threading.Thread(target=self._icon.run, name="DeskLinkTray", daemon=True).start()
            return True
        except Exception:  # A desktop without a tray: the window simply stays as it is.
            logger.exception("No tray icon")
            self._icon = None
            return False

    def notify(self, message: str) -> None:
        if self._icon is None:
            return
        try:
            self._icon.notify(message, "DeskLink")
        except Exception:
            pass

    def stop(self) -> None:
        if self._icon is not None:
            try:
                self._icon.stop()
            except Exception:
                pass
            self._icon = None
