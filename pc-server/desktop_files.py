"""The Files window: what phones may do with this computer's files.

Kept apart from desktop_panels.py so each window stays a readable size.
"""

import time
import tkinter as tk
import webbrowser
from pathlib import Path
from tkinter import filedialog, messagebox
from typing import Dict

import files
import remote
import server

TEXT: Dict[str, Dict[str, str]] = {
    "tr": {
        "files_intro": "Telefon yalnızca burada paylaştığın klasörleri görebilir ve yalnızca izin verdiğin şeyleri yapabilir.",
        "allow_browse": "Telefon paylaşılan klasörlere bakıp dosya alabilsin",
        "allow_upload": "Telefon bu bilgisayara dosya gönderebilsin",
        "block_risky": "Gelen programları ve betikleri engelle (.exe, .bat, .ps1, .msi…)",
        "max_size": "Tek dosya için sınır",
        "inbox": "Gelen dosyalar buraya kaydedilir",
        "change": "Değiştir",
        "reset": "Varsayılan",
        "writable": "Telefon bu klasöre de dosya kaydedebilsin",
        "limits_title": "Sınırlar",
        "limits_text": (
            "Tek dosya en fazla 4 GB (yukarıdan küçültebilirsin). Aynı anda 3 indirme ve 3 gönderme "
            "çalışır, fazlası sırada bekler. Bir klasörde ilk 2000 öğe, aramada en fazla 200 sonuç görünür. "
            "Telefonun tarayıcısında 1 GB'tan büyük dosyalar telefonun belleğine sığmayabilir; Android "
            "uygulaması ve bilgisayar tarayıcıları dosyayı doğrudan diske yazar. Hız, iki tarafın internet "
            "hızına bağlıdır; aynı Wi-Fi'da en hızlıdır."
        ),
        "pc_to_pc": "Başka bir bilgisayarla dosya alışverişi",
        "pc_to_pc_text": (
            "Öbür bilgisayarda da DeskLink açık olsun ve Uzaktan erişim'i açılsın. Bu bilgisayarda "
            "aşağıdaki düğmeyle DeskLink web uygulamasını aç, öbür bilgisayarın linkini yapıştır ve "
            "Yalnızca dosyalar ile bağlan. Dosyaları sürükleyip bırakarak gönderebilir, öbür bilgisayardaki "
            "dosyaları indirebilirsin."
        ),
        "received_title": "Gelen dosyalar",
        "received_empty": "Henüz dosya gelmedi. Telefondan gönderdiklerin burada listelenir.",
        "received_show": "Göster",
        "received_clear": "Listeyi temizle",
        "received_from": "{device} · {when} · {size}",
        "received_missing": "taşınmış ya da silinmiş",
        "open_web_app": "Web uygulamasını aç",
        "opens_in_browser": "Web uygulaması tarayıcında açılır.",
        "size_100": "100 MB",
        "size_1g": "1 GB",
        "size_4g": "4 GB (en fazla)",
    },
    "en": {
        "files_intro": "Your phone sees only the folders you share here and can do only what you allow.",
        "allow_browse": "The phone may look through shared folders and take files",
        "allow_upload": "The phone may send files to this computer",
        "block_risky": "Block incoming programs and scripts (.exe, .bat, .ps1, .msi…)",
        "max_size": "Limit for one file",
        "inbox": "Received files are saved here",
        "change": "Change",
        "reset": "Default",
        "writable": "The phone may also save files into this folder",
        "limits_title": "Limits",
        "limits_text": (
            "One file can be up to 4 GB (you can lower this above). Three downloads and three uploads run "
            "at once; more wait their turn. A folder shows its first 2,000 items and a search up to 200 "
            "results. In a phone's browser, files over 1 GB may not fit in the phone's memory; the Android "
            "app and computer browsers write the file straight to disk. Speed depends on the internet at "
            "both ends; the same Wi-Fi is fastest."
        ),
        "pc_to_pc": "Swap files with another computer",
        "pc_to_pc_text": (
            "Run DeskLink on the other computer too and turn on Remote access there. On this "
            "computer, open the DeskLink web app with the button below, paste the other computer's link "
            "and connect with Files only. Drag and drop files to send them, or download the other "
            "computer's files."
        ),
        "received_title": "Received files",
        "received_empty": "Nothing received yet. Files you send from the phone are listed here.",
        "received_show": "Show",
        "received_clear": "Clear list",
        "received_from": "{device} · {when} · {size}",
        "received_missing": "moved or deleted",
        "open_web_app": "Open the web app",
        "opens_in_browser": "The web app opens in your browser.",
        "size_100": "100 MB",
        "size_1g": "1 GB",
        "size_4g": "4 GB (most)",
    },
}
TEXT["de"] = {
    "files_intro": "Dein Handy sieht nur die Ordner, die du hier freigibst, und darf nur, was du erlaubst.",
    "allow_browse": "Das Handy darf freigegebene Ordner ansehen und Dateien holen",
    "allow_upload": "Das Handy darf Dateien an diesen Computer senden",
    "block_risky": "Eingehende Programme und Skripte blockieren (.exe, .bat, .ps1, .msi…)",
    "max_size": "Grenze pro Datei",
    "inbox": "Empfangene Dateien landen hier",
    "change": "Ändern",
    "reset": "Standard",
    "writable": "Das Handy darf auch in diesem Ordner speichern",
    "limits_title": "Grenzen",
    "limits_text": "Eine Datei darf bis zu 4 GB groß sein (oben kannst du das verkleinern). Drei Downloads und drei Uploads laufen gleichzeitig, weitere warten. Ein Ordner zeigt die ersten 2.000 Einträge, eine Suche bis zu 200 Treffer. Im Browser des Handys passen Dateien über 1 GB eventuell nicht in den Speicher; die Android-App und Browser auf Computern schreiben direkt auf den Datenträger. Das Tempo hängt vom Internet auf beiden Seiten ab; am schnellsten ist das gleiche WLAN.",
    "pc_to_pc": "Dateien mit einem anderen Computer tauschen",
    "pc_to_pc_text": "Starte DeskLink auch auf dem anderen Computer und schalte dort den Fernzugriff ein. Öffne auf diesem Computer mit dem Knopf unten die DeskLink-Web-App, füge den Link des anderen Computers ein und verbinde dich mit Nur Dateien. Zieh Dateien hinein, um sie zu senden, oder lade Dateien des anderen Computers herunter.",
    "received_title": "Empfangene Dateien",
    "received_empty": "Noch nichts empfangen. Was du vom Handy sendest, steht hier.",
    "received_show": "Anzeigen",
    "received_clear": "Liste leeren",
    "received_from": "{device} · {when} · {size}",
    "received_missing": "verschoben oder gelöscht",
    "open_web_app": "Web-App öffnen",
    "opens_in_browser": "Die Web-App öffnet sich im Browser.",
    "size_100": "100 MB",
    "size_1g": "1 GB",
    "size_4g": "4 GB (höchstens)",
}


def _size_text(size: int) -> str:
    for unit in ("B", "KB", "MB", "GB"):
        if size < 1024 or unit == "GB":
            return f"{size:.0f} {unit}" if unit == "B" else f"{size:.1f} {unit}"
        size /= 1024
    return f"{size} B"


SIZE_LABELS = dict(zip(files.SIZE_LIMITS, ("size_100", "size_1g", "size_4g")))


class FilesWindow:
    """Builds the Files window with the helpers of desktop_panels.Panels."""

    def __init__(self, panels):
        self.p = panels

    def t(self, key: str, **values) -> str:
        table = TEXT.get(self.p.gui.language, TEXT["en"])
        if key in table or key in TEXT["en"]:
            text = table.get(key) or TEXT["en"][key]
            return text.format(**values) if values else text
        return self.p.t(key, **values)

    def open(self) -> None:
        self.p.gui.show_page("files")

    def refresh(self) -> None:
        if self.p.gui.current_page == "files":
            self.p.gui.show_page("files")

    def _check(self, parent, text, value: bool, command, padx=14, pady=(0, 6), enabled=True):
        var = tk.BooleanVar(value=value)
        box = tk.Checkbutton(
            parent, text=text, variable=var, command=lambda: command(var.get()),
            font=(self.p.font, 9), fg=self.p.colors["text"], bg=parent["bg"],
            selectcolor=self.p.colors["elevated"], activebackground=parent["bg"],
            activeforeground=self.p.colors["text"], anchor="w", justify="left", wraplength=560,
            state="normal" if enabled else "disabled",
        )
        box.pack(fill="x", padx=padx, pady=pady)
        return box

    def fill(self, body) -> None:
        p, service = self.p, server.state.files
        p._label(body, self.t("files"), 16, True)
        p._label(body, self.t("files_intro"), 10, color="muted", pady=(0, 14))
        card = p._card(body)
        row = tk.Frame(card, bg=card["bg"])
        row.pack(fill="x", padx=14, pady=12)
        tk.Label(
            row, text=self.t("files_on" if service.enabled else "files_off"),
            font=(p.font, 11, "bold"), fg=p.colors["text"], bg=card["bg"],
        ).pack(side="left")
        p._button(
            row, self.t("turn_off" if service.enabled else "turn_on"), self._toggle,
            primary=not service.enabled, side="right", padx=0,
        )
        if not service.enabled:
            return

        actions = tk.Frame(body, bg=p.colors["bg"])
        actions.pack(fill="x", padx=36, pady=(0, 12))
        p._button(actions, self.t("send_to_phone"), self._send_to_phone, primary=True)
        p._button(actions, self.t("open_inbox"), self._open_inbox)

        card = p._card(body)
        self._check(card, self.t("allow_browse"), service.allow_browse,
                    lambda v: self._set("allow_browse", v), pady=(12, 4))
        self._check(card, self.t("allow_upload"), service.allow_upload, lambda v: self._set("allow_upload", v))
        self._check(card, self.t("block_risky"), service.block_risky, lambda v: self._set("block_risky", v),
                    enabled=service.allow_upload)
        line = tk.Frame(card, bg=card["bg"])
        line.pack(fill="x", padx=14, pady=(6, 6))
        tk.Label(line, text=self.t("max_size"), font=(p.font, 9), fg=p.colors["muted"], bg=card["bg"]).pack(side="left")
        for limit, key in SIZE_LABELS.items():
            tk.Radiobutton(
                line, text=self.t(key), value=limit, variable=self._size_var(service.max_bytes),
                command=lambda l=limit: self._set("max_bytes", l), font=(p.font, 9),
                fg=p.colors["text"], bg=card["bg"], selectcolor=p.colors["elevated"],
                activebackground=card["bg"], activeforeground=p.colors["text"],
            ).pack(side="left", padx=(8, 0))
        p._label(card, self.t("inbox"), 9, color="muted", padx=14, pady=(6, 2))
        line = tk.Frame(card, bg=card["bg"])
        line.pack(fill="x", padx=14, pady=(0, 12))
        tk.Label(line, text=str(service.inbox), font=("Consolas", 9), fg=p.colors["text"], bg=p.colors["field"],
                 padx=6, pady=3, anchor="w").pack(side="left", fill="x", expand=True)
        p._button(line, self.t("change"), self._choose_inbox, side="left", padx=(6, 0))
        if service.inbox != files.inbox_dir():
            p._button(line, self.t("reset"), self._reset_inbox, side="left", padx=(6, 0))

        self._received(body)

        p._label(body, self.t("shared"), 11, True, pady=(4, 6))
        card = p._card(body)
        for root in service.roots:
            line = tk.Frame(card, bg=card["bg"])
            line.pack(fill="x", padx=14, pady=(8, 0))
            name = self.t(root["id"]) if root["id"] in ("desktop", "documents", "downloads") else root["name"]
            p._button(line, self.t("remove"), lambda r=root["id"]: self._remove_root(r), side="right", padx=0)
            text = tk.Frame(line, bg=card["bg"])
            text.pack(side="left", fill="x", expand=True)
            tk.Label(text, text=name, font=(p.font, 10, "bold"), fg=p.colors["text"], bg=card["bg"]).pack(anchor="w")
            tk.Label(text, text=root["path"], font=(p.font, 8), fg=p.colors["muted"], bg=card["bg"]).pack(anchor="w")
            self._check(card, self.t("writable"), bool(root.get("write")),
                        lambda v, r=root["id"]: self._set_writable(r, v), padx=14, pady=(0, 4),
                        enabled=service.allow_upload)
        p._button(card, self.t("add_folder"), self._add_root, side="top", pady=10)

        p._label(body, self.t("limits_title"), 11, True, pady=(4, 2))
        p._label(body, self.t("limits_text"), 9, color="muted", pady=(0, 12))
        p._label(body, self.t("pc_to_pc"), 11, True, pady=(4, 2))
        p._label(body, self.t("pc_to_pc_text"), 9, color="muted", pady=(0, 6))
        line = tk.Frame(body, bg=p.colors["bg"])
        line.pack(fill="x", padx=36, pady=(0, 24))
        p._button(line, self.t("open_web_app"), lambda: webbrowser.open(remote.APP_URL))
        p._label(body, self.t("opens_in_browser"), 9, color="muted", pady=(0, 24))

    def _received(self, body) -> None:
        """The newest files the phones sent, each with a button that shows it in its folder."""
        from desktop_panels import reveal_path

        p, items = self.p, server.state.files.received()
        head = tk.Frame(body, bg=p.colors["bg"])
        head.pack(fill="x", padx=36, pady=(4, 6))
        tk.Label(head, text=self.t("received_title"), font=(p.font, 11, "bold"), fg=p.colors["text"],
                 bg=p.colors["bg"]).pack(side="left")
        if items:
            p._button(head, self.t("received_clear"), self._clear_received, side="right", padx=0)
        card = p._card(body)
        if not items:
            p._label(card, self.t("received_empty"), 9, color="muted", padx=14, pady=12)
            return
        for item in items[:12]:
            path = Path(item["path"])
            line = tk.Frame(card, bg=card["bg"])
            line.pack(fill="x", padx=14, pady=(8, 0))
            exists = path.exists()
            if exists:
                p._button(line, self.t("received_show"), lambda x=str(path): reveal_path(x), side="right", padx=0)
            text = tk.Frame(line, bg=card["bg"])
            text.pack(side="left", fill="x", expand=True)
            tk.Label(text, text=path.name, font=(p.font, 10, "bold"), fg=p.colors["text"], bg=card["bg"],
                     anchor="w").pack(anchor="w")
            when = time.strftime("%d.%m %H:%M", time.localtime(item.get("time") or 0))
            sub = self.t("received_from", device=item.get("device") or "?", when=when,
                         size=_size_text(int(item.get("size") or 0)))
            if not exists:
                sub += " · " + self.t("received_missing")
            tk.Label(text, text=f"{path.parent} · {sub}", font=(p.font, 8), fg=p.colors["muted"], bg=card["bg"],
                     anchor="w", wraplength=440, justify="left").pack(anchor="w")
        tk.Frame(card, bg=card["bg"], height=10).pack()

    def _clear_received(self) -> None:
        server.state.files.clear_history()
        self.refresh()

    def _size_var(self, value: int) -> tk.IntVar:
        # Kept on the instance so Tk does not drop it while the window is open.
        self.size = tk.IntVar(value=value)
        return self.size

    # ----- Changes -----
    def _apply(self) -> None:
        self.p._save()
        self.refresh()

    def _toggle(self) -> None:
        server.state.files.enabled = not server.state.files.enabled
        self._apply()

    def _set(self, name: str, value) -> None:
        setattr(server.state.files, name, value)
        self._apply()

    def _set_writable(self, root_id: str, value: bool) -> None:
        for root in server.state.files.roots:
            if root["id"] == root_id:
                root["write"] = bool(value)
        self._apply()

    def _choose_inbox(self) -> None:
        folder = filedialog.askdirectory(parent=self.p.root)
        if folder:
            server.state.files.inbox = Path(folder).resolve()
            self._apply()

    def _reset_inbox(self) -> None:
        server.state.files.inbox = files.inbox_dir()
        self._apply()

    def _add_root(self) -> None:
        folder = filedialog.askdirectory(parent=self.p.root)
        if not folder:
            return
        path = str(Path(folder).resolve())
        roots = server.state.files.roots
        if any(Path(r["path"]).resolve() == Path(path) for r in roots):
            return
        roots.append({"id": files.new_root_id(), "name": Path(path).name or path, "path": path, "write": False})
        self._apply()

    def _remove_root(self, root_id: str) -> None:
        server.state.files.roots[:] = [r for r in server.state.files.roots if r["id"] != root_id]
        self._apply()

    def _open_inbox(self) -> None:
        from desktop_panels import open_path

        inbox = server.state.files.inbox
        inbox.mkdir(parents=True, exist_ok=True)
        open_path(str(inbox))

    def _send_to_phone(self) -> None:
        parent = self.p.root
        if not server.state.clients:
            messagebox.showinfo(self.t("files"), self.t("no_phone"), parent=parent)
            return
        chosen = filedialog.askopenfilenames(parent=parent)
        for path in chosen:
            server.state.offer_file(path)
        if chosen:
            messagebox.showinfo(self.t("files"), self.t("sent_to_phone", count=len(chosen)), parent=parent)
