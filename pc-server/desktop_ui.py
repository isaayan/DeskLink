"""Look and building blocks of the desktop window, matched to the DeskLink website.

The site pairs a sea-green opening with deep navy, Gabarito headings and Instrument
Sans text. The window does the same: a sea-green side bar with the pages, and the
page itself on navy.
"""

import sys
import tkinter as tk
from pathlib import Path
from tkinter import font as tkfont
from typing import Callable, Dict, Optional

COLORS: Dict[str, str] = {
    "sea": "#7BE0D8",
    "sea_deep": "#A3EDE7",
    "navy": "#141A42",
    "bg": "#0E1230",
    "surface": "#171D45",
    "elevated": "#222A5C",
    "hover": "#2C3570",
    "border": "#2E3672",
    "text": "#F1F3FF",
    "muted": "#B9C1EC",
    "accent": "#4B53E0",
    "accent_hover": "#5F67F0",
    "link": "#AAB0FF",
    "sun": "#FFD45E",
    "success": "#7BE0D8",
    "danger": "#FF8F8F",
    "field": "#0A0E26",
}

FONT_FILES = ("display-bold.ttf", "text-regular.ttf", "text-bold.ttf")
DISPLAY_FAMILY = "DeskLink Display"
TEXT_FAMILY = "DeskLink Text"


def load_fonts(font_dir: Path) -> None:
    """Make the site's fonts available to this process only (Windows)."""
    if sys.platform != "win32":
        return
    import ctypes

    private = 0x10
    for name in FONT_FILES:
        path = font_dir / name
        if path.is_file():
            ctypes.windll.gdi32.AddFontResourceExW(str(path), private, 0)


def pick_families(root: tk.Misc) -> Dict[str, str]:
    available = set(tkfont.families(root))
    fallback = "Segoe UI" if "Segoe UI" in available else tkfont.nametofont("TkDefaultFont").actual("family")
    return {
        "display": DISPLAY_FAMILY if DISPLAY_FAMILY in available else fallback,
        "text": TEXT_FAMILY if TEXT_FAMILY in available else fallback,
        "mono": "Consolas" if "Consolas" in available else "Courier",
    }


def hover(widget: tk.Widget, normal: str, over: str) -> None:
    widget.bind("<Enter>", lambda e: widget.cget("state") != "disabled" and widget.configure(bg=over), add="+")
    widget.bind("<Leave>", lambda e: widget.configure(bg=normal), add="+")


def button(parent, text: str, command: Callable, fonts: Dict[str, str], kind: str = "secondary",
           size: int = 10) -> tk.Button:
    """kind: primary (indigo), secondary (raised navy), quiet (text only) or danger."""
    colors = {
        "primary": (COLORS["accent"], COLORS["accent_hover"], "#FFFFFF"),
        "secondary": (COLORS["elevated"], COLORS["hover"], COLORS["text"]),
        "quiet": (parent["bg"], COLORS["elevated"], COLORS["link"]),
        "danger": (COLORS["elevated"], "#5A2A44", COLORS["danger"]),
        "sea": (COLORS["navy"], "#232B66", COLORS["sea"]),
    }[kind]
    widget = tk.Button(
        parent, text=text, command=command, font=(fonts["text"], size, "bold"),
        fg=colors[2], bg=colors[0], activebackground=colors[1], activeforeground=colors[2],
        disabledforeground=COLORS["muted"], relief="flat", bd=0, padx=14, pady=7, cursor="hand2",
        highlightthickness=0,
    )
    hover(widget, colors[0], colors[1])
    return widget


class ScrollPage:
    """A page that scrolls when it is taller than the window."""

    def __init__(self, host: tk.Frame, key: str):
        self.key = key
        self.frame = tk.Frame(host, bg=COLORS["bg"])
        self.frame.pack(fill="both", expand=True)
        canvas = tk.Canvas(self.frame, bg=COLORS["bg"], highlightthickness=0, bd=0)
        bar = tk.Scrollbar(self.frame, orient="vertical", command=canvas.yview)
        self.body = tk.Frame(canvas, bg=COLORS["bg"])
        item = canvas.create_window((0, 0), window=self.body, anchor="nw")

        def fit(_event=None) -> None:
            canvas.configure(scrollregion=canvas.bbox("all"))
            needed = self.body.winfo_reqheight() > canvas.winfo_height()
            if needed and not bar.winfo_ismapped():
                bar.pack(side="right", fill="y")
            elif not needed and bar.winfo_ismapped():
                bar.pack_forget()

        self.body.bind("<Configure>", fit)
        canvas.bind("<Configure>", lambda e: (canvas.itemconfigure(item, width=e.width), fit()))
        canvas.configure(yscrollcommand=bar.set)
        canvas.pack(side="left", fill="both", expand=True)
        self.canvas = canvas

    def scroll(self, event) -> None:
        if self.body.winfo_reqheight() > self.canvas.winfo_height():
            self.canvas.yview_scroll(int(-event.delta / 120), "units")

    def winfo_exists(self) -> bool:
        try:
            return bool(self.frame.winfo_exists())
        except tk.TclError:
            return False


def qr_image(data: str, size: int):
    import qrcode
    from PIL import ImageTk

    code = qrcode.QRCode(box_size=6, border=2)
    code.add_data(data)
    code.make(fit=True)
    image = code.make_image(fill_color=COLORS["navy"], back_color="#FFFFFF").resize((size, size))
    return ImageTk.PhotoImage(image)


def wifi_name() -> Optional[str]:
    """The Wi-Fi this computer is on, so the window can name it. None when unknown or wired."""
    if sys.platform != "win32":
        return None
    import subprocess

    try:
        output = subprocess.run(
            ["netsh", "wlan", "show", "interfaces"], capture_output=True, timeout=4,
            creationflags=0x08000000,  # no console window
        ).stdout.decode("utf-8", "replace")
    except (OSError, subprocess.SubprocessError):
        return None
    for line in output.splitlines():
        key, _, value = line.partition(":")
        if key.strip() == "SSID" and value.strip():
            return value.strip()[:64]
    return None
