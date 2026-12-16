"""Windows for remote access, file sharing and waking, plus pop-up notices."""

import asyncio
import os
import subprocess
import sys
import threading
import time
import tkinter as tk
import webbrowser
from pathlib import Path
from tkinter import messagebox
from typing import Callable, Dict

import desktop_ui
import power
import remote
import server
from desktop_files import FilesWindow

TEXT: Dict[str, Dict[str, str]] = {
    "tr": {
        "remote": "Uzaktan erişim",
        "files": "Dosyalar",
        "wake": "Uzaktan açma",
        "remote_intro": "Açınca telefonun başka bir Wi-Fi'da ya da mobil veride olsa bile bu bilgisayara bağlanır. Ekran, tuşlar ve dosyalar uçtan uca şifreli gider; aradaki sunucu bunları göremez.",
        "remote_on": "Uzaktan erişim açık",
        "remote_off": "Uzaktan erişim kapalı",
        "turn_on": "Aç",
        "turn_off": "Kapat",
        "status_off": "Kapalı",
        "status_connecting": "Bağlanıyor…",
        "status_online": "Hazır, telefonlar bağlanabilir",
        "status_error": "Sunucuya ulaşılamıyor, tekrar deneniyor",
        "status_taken": "Bu kimlik başka bir bilgisayarda. Yeni kimlik oluşturun.",
        "pc_id": "Bilgisayar kimliği",
        "key": "Bağlantı anahtarı",
        "show": "Göster",
        "hide": "Gizle",
        "copy_link": "Bağlantı linkini kopyala",
        "link_copied": "Link kopyalandı. Yalnızca kendine gönder: linki bilen bu bilgisayarı kontrol edebilir.",
        "scan_where": "Eşleştirme kodu Bağlan sayfasında, \"Uzaktan\" seçeneğinde. Linki kopyalayıp yalnızca kendine de gönderebilirsin; her link tek bir telefonu eşleştirir.",
        "show_code": "Kodu göster",
        "new_key": "Yeni anahtar",
        "new_key_confirm": "Eski anahtar ve link çalışmaz olur. Eşleşmiş telefonlar bağlanmaya devam eder. Devam edilsin mi?",
        "new_id": "Yeni kimlik",
        "ask": "Bir telefon eşleşmeden veya bağlanmadan önce bu bilgisayarda sor",
        "ask_off_warn": "Kapatırsan eşleşmiş her telefon ve linki ele geçiren biri, burada kimse yokken de bağlanabilir. Kapatılsın mı?",
        "connected_now": "şu an bağlı",
        "access_label": "Erişim",
        "access_all": "Ekran ve dosyalar",
        "access_files": "Yalnızca dosyalar",
        "access_view": "Ekranı izlesin ve dosyalar",
        "other_pc": "Başka bilgisayara bağlan",
        "ask_local": "Aynı Wi-Fi'daki cihazlar bağlanırken de sor (PIN'e ek olarak)",
        "unattended_label": "Sormadan bağlansın",
        "unattended_off": "Hayır, her seferinde sor",
        "unattended_files": "Yalnızca dosyalar için",
        "unattended_all": "Evet, ekran ve dosyalar",
        "unattended_hint": "Bunu açmak için telefon şu an bağlı olmalı. Böylece hem telefon hem bu bilgisayar senin elindeyken açılır.",
        "unattended_need_connected": "Bu telefon şu an bağlı değil. Önce telefondan bağlan, sonra tekrar dene.",
        "unattended_warn": "{name} artık burada kimse onay vermeden bağlanabilecek ({what}). Telefon kaybolursa buradan kaldır. Açılsın mı?",
        "devices": "Eşleşmiş telefonlar",
        "no_devices": "Henüz eşleşmiş telefon yok.",
        "remove": "Kaldır",
        "remove_confirm": "{name} kaldırılsın mı? Bu telefon bir daha bağlanamaz.",
        "last_seen": "son bağlantı",
        "never": "hiç",
        "relay": "Aracı sunucu",
        "relay_help": "Telefonla bilgisayarı tanıştıran sunucu. Kendi sunucunu kullanmak istersen adresini yaz.",
        "save": "Kaydet",
        "relay_invalid": "Adres https:// ile başlamalı.",
        "files_on": "Dosya erişimi açık",
        "files_off": "Dosya erişimi kapalı",
        "shared": "Paylaşılan klasörler",
        "add_folder": "Klasör ekle",
        "open_inbox": "Gelen dosyalar klasörünü aç",
        "send_to_phone": "Telefona dosya gönder",
        "no_phone": "Bağlı telefon yok. Telefon bağlanınca tekrar dene.",
        "sent_to_phone": "{count} dosya telefona gönderildi.",
        "desktop": "Masaüstü",
        "documents": "Belgeler",
        "downloads": "İndirilenler",
        "wake_intro": "Bilgisayar kapalıyken DeskLink da kapalıdır. Onu açmanın yolu ağ kartına gönderilen bir \"uyan\" sinyalidir (Wake-on-LAN). Aşağıda bu bilgisayarın durumu ve seçenekler var.",
        "checking": "Kontrol ediliyor…",
        "check_wired": "Kabloyla (Ethernet) bağlı",
        "check_wired_bad": "Wi-Fi ile bağlı. Wi-Fi kartları kapalıyken çoğu zaman sinyali duymaz; bilgisayarı kabloyla bağla.",
        "check_magic": "Ağ kartı \"uyan\" sinyalini dinliyor",
        "check_magic_bad": "Aygıt Yöneticisi > Ağ bağdaştırıcısı > Güç Yönetimi ve Gelişmiş sekmesinde \"Wake on Magic Packet\" seçeneğini aç.",
        "check_fast": "Windows Hızlı Başlatma kapalı",
        "check_fast_bad": "Hızlı Başlatma açıkken kapatılan bilgisayar uyandırılamaz. Denetim Masası > Güç Seçenekleri > Güç düğmelerinin yapacaklarını seçin bölümünden kapat.",
        "check_bios": "BIOS'ta Wake-on-LAN açık",
        "check_bios_help": "Bunu program okuyamaz. Bilgisayar açılırken BIOS'a gir (genelde Del veya F2) ve \"Wake on LAN\" ya da \"Power on by PCI-E\" seçeneğini aç.",
        "unknown": "okunamadı",
        "mac": "Ağ kartı adresi (MAC)",
        "options": "Seçenekler",
        "opt_sleep": "Kolay yol: kapatmak yerine uyut",
        "opt_sleep_text": "Uyuyan bilgisayar saniyeler içinde uyanır ve uyandırmak çoğu zaman daha kolaydır. Telefondaki Güç menüsünden uyutabilirsin.",
        "opt_lan": "Aynı ağdan aç (Android uygulaması)",
        "opt_lan_text": "Evdeyken Android uygulamasındaki Uyandır düğmesi sinyali doğrudan gönderir. Yukarıdaki şartlar yeterli.",
        "opt_internet": "Yardımcı olmadan internetten aç (Android uygulaması)",
        "opt_internet_text": "Modemde UDP 9 numaralı bağlantı noktasını bu bilgisayarın yerel adresine ({ip}) yönlendir ve modemde bu bilgisayara sabit adres ver. Uygulama sinyali ev internet adresine ({public}) gönderir. Uyku ve hazırda bekleme modundan çoğu bilgisayarda çalışır; tamamen kapalıyken modeme bağlıdır.",
        "opt_helper": "Evdeki başka bir DeskLink bilgisayarıyla aç (en güvenilir)",
        "opt_helper_text": "Evde açık duran başka bir bilgisayarda DeskLink varsa telefon ona bağlanıp bu bilgisayarı uyandırır. Modem ayarı gerekmez.",
        "public_unknown": "uzaktan erişimi açınca görünür",
        "open_power": "Güç seçeneklerini aç",
        "open_adapters": "Ağ bağdaştırıcılarını aç",
        "recheck": "Yeniden kontrol et",
        "toast_connected": "{name} bağlandı",
        "toast_connected_remote": "{name} uzaktan bağlandı",
        "toast_file": "Telefondan dosya geldi: {name}",
        "toast_files": "{count} dosya geldi: {folder}",
        "disconnect": "Bağlantıyı kes",
        "open": "Göster",
        "approve_title": "DeskLink bağlantı isteği",
        "approve_pair": "\"{name}\" bu bilgisayarla eşleşmek istiyor.",
        "approve_connect": "\"{name}\" bu bilgisayara bağlanmak istiyor.",
        "approve_screen": "Ekranı görebilir, fare ve klavyeyi kullanabilir, dosyalara erişebilir.",
        "approve_files": "Yalnızca dosyalar: ekranı göremez, fare ve klavyeyi kullanamaz.",
        "approve_view": "Ekranı izleyebilir ve paylaşılan dosyalara erişebilir; fare, klavye ve güç düğmelerini kullanamaz.",
        "approve_local": "Aynı ağdaki bir cihaz ({name}) bu bilgisayara bağlanmak istiyor.",
        "approve_wait": "{s} sn içinde yanıt verilmezse reddedilir.",
        "allow": "İzin ver",
        "deny": "Reddet",
    },
    "en": {
        "remote": "Remote access",
        "files": "Files",
        "wake": "Remote power on",
        "remote_intro": "When on, your phone can reach this computer from another Wi-Fi or mobile data. The screen, keys and files are encrypted end to end; the server in between cannot see them.",
        "remote_on": "Remote access is on",
        "remote_off": "Remote access is off",
        "turn_on": "Turn on",
        "turn_off": "Turn off",
        "status_off": "Off",
        "status_connecting": "Connecting…",
        "status_online": "Ready for phones",
        "status_error": "Cannot reach the server, retrying",
        "status_taken": "This id is used by another computer. Create a new id.",
        "pc_id": "Computer id",
        "key": "Connection key",
        "show": "Show",
        "hide": "Hide",
        "copy_link": "Copy connection link",
        "link_copied": "Link copied. Send it only to yourself: anyone with it can control this computer.",
        "scan_where": "The pairing code is on the Connect page, under \"Remote\". You can also copy the link and send it only to yourself; each link pairs one phone.",
        "show_code": "Show the code",
        "new_key": "New key",
        "new_key_confirm": "The old key and link will stop working. Paired phones keep working. Continue?",
        "new_id": "New id",
        "ask": "Ask on this computer before a phone pairs or connects",
        "ask_off_warn": "If you turn this off, every paired phone, and anyone who gets hold of the link, can connect while nobody is here. Turn it off?",
        "connected_now": "connected now",
        "access_label": "Access",
        "access_all": "Screen and files",
        "access_files": "Files only",
        "access_view": "Watch the screen and files",
        "other_pc": "Connect to another computer",
        "ask_local": "Also ask when a device on the same Wi-Fi connects (on top of the PIN)",
        "unattended_label": "Connect without asking",
        "unattended_off": "No, ask every time",
        "unattended_files": "For files only",
        "unattended_all": "Yes, screen and files",
        "unattended_hint": "To turn this on, the phone must be connected right now, so it happens while both the phone and this computer are in your hands.",
        "unattended_need_connected": "This phone is not connected now. Connect from the phone first, then try again.",
        "unattended_warn": "{name} will be able to connect with nobody saying yes here ({what}). If you lose the phone, remove it here. Turn this on?",
        "devices": "Paired phones",
        "no_devices": "No paired phones yet.",
        "remove": "Remove",
        "remove_confirm": "Remove {name}? This phone will not be able to connect again.",
        "last_seen": "last connected",
        "never": "never",
        "relay": "Relay server",
        "relay_help": "The server that introduces your phone to this computer. Enter your own server's address to use it instead.",
        "save": "Save",
        "relay_invalid": "The address must start with https://.",
        "files_on": "File access is on",
        "files_off": "File access is off",
        "shared": "Shared folders",
        "add_folder": "Add folder",
        "open_inbox": "Open received files folder",
        "send_to_phone": "Send a file to the phone",
        "no_phone": "No phone is connected. Try again once one connects.",
        "sent_to_phone": "Sent {count} file(s) to the phone.",
        "desktop": "Desktop",
        "documents": "Documents",
        "downloads": "Downloads",
        "wake_intro": "While the computer is off, DeskLink is off too. The way to turn it on is a \"wake\" signal sent to its network card (Wake-on-LAN). Here is how this computer stands, and your options.",
        "checking": "Checking…",
        "check_wired": "Connected by cable (Ethernet)",
        "check_wired_bad": "Connected over Wi-Fi. Wi-Fi cards rarely hear the signal while off; connect this computer by cable.",
        "check_magic": "Network card listens for the wake signal",
        "check_magic_bad": "In Device Manager > network adapter > Power Management and Advanced, turn on \"Wake on Magic Packet\".",
        "check_fast": "Windows Fast Startup is off",
        "check_fast_bad": "A computer shut down with Fast Startup on cannot be woken. Turn it off in Control Panel > Power Options > Choose what the power buttons do.",
        "check_bios": "Wake-on-LAN is on in the BIOS",
        "check_bios_help": "Programs cannot read this. Enter the BIOS while the computer starts (usually Del or F2) and turn on \"Wake on LAN\" or \"Power on by PCI-E\".",
        "unknown": "could not read",
        "mac": "Network card address (MAC)",
        "options": "Options",
        "opt_sleep": "Easy way: sleep instead of shutting down",
        "opt_sleep_text": "A sleeping computer wakes in seconds and is usually easier to wake. Use the Power menu on your phone to put it to sleep.",
        "opt_lan": "Wake from the same network (Android app)",
        "opt_lan_text": "At home, the Wake button in the Android app sends the signal directly. The conditions above are enough.",
        "opt_internet": "Wake over the internet without a helper (Android app)",
        "opt_internet_text": "On your router, forward UDP port 9 to this computer's local address ({ip}) and give this computer a fixed address. The app sends the signal to your home internet address ({public}). Works from sleep and hibernate on most computers; from full shutdown it depends on the router.",
        "opt_helper": "Wake with another DeskLink computer at home (most reliable)",
        "opt_helper_text": "If another computer at home is on and runs DeskLink, your phone connects to it and it wakes this one. No router settings needed.",
        "public_unknown": "shown once remote access is on",
        "open_power": "Open power options",
        "open_adapters": "Open network adapters",
        "recheck": "Check again",
        "toast_connected": "{name} connected",
        "toast_connected_remote": "{name} connected remotely",
        "toast_file": "File received from the phone: {name}",
        "toast_files": "{count} files received in {folder}",
        "disconnect": "Disconnect",
        "open": "Show",
        "approve_title": "DeskLink connection request",
        "approve_pair": "\"{name}\" wants to pair with this computer.",
        "approve_connect": "\"{name}\" wants to connect to this computer.",
        "approve_screen": "It can see the screen, use the mouse and keyboard, and reach shared files.",
        "approve_files": "Files only: it cannot see the screen or use the mouse and keyboard.",
        "approve_view": "It can watch the screen and reach shared files, but cannot use the mouse, keyboard or power.",
        "approve_local": "A device on the same network ({name}) wants to connect to this computer.",
        "approve_wait": "Refused if nobody answers within {s} s.",
        "allow": "Allow",
        "deny": "Deny",
    },
}
TEXT["de"] = {
    "remote": "Fernzugriff",
    "files": "Dateien",
    "wake": "Aus der Ferne einschalten",
    "turn_on": "Einschalten",
    "turn_off": "Ausschalten",
    "remote_intro": "Ist er an, erreicht dein Handy diesen Computer aus einem anderen WLAN oder über mobile Daten. Bild, Tasten und Dateien sind Ende-zu-Ende verschlüsselt; der Server dazwischen kann sie nicht sehen.",
    "remote_on": "Fernzugriff ist an",
    "remote_off": "Fernzugriff ist aus",
    "status_off": "Aus",
    "status_connecting": "Verbinde…",
    "status_online": "Bereit für Handys",
    "status_error": "Server nicht erreichbar, neuer Versuch läuft",
    "status_taken": "Diese Kennung nutzt ein anderer Computer. Erzeuge eine neue Kennung.",
    "pc_id": "Computer-Kennung",
    "key": "Verbindungsschlüssel",
    "show": "Anzeigen",
    "hide": "Verbergen",
    "copy_link": "Verbindungslink kopieren",
    "link_copied": "Link kopiert. Sende ihn nur an dich selbst: Wer ihn hat, kann diesen Computer steuern.",
    "scan_where": "Der Kopplungscode steht auf der Seite Verbinden unter „Fernzugriff“. Du kannst auch den Link kopieren und nur an dich selbst senden; jeder Link koppelt ein Handy.",
    "show_code": "Code anzeigen",
    "new_key": "Neuer Schlüssel",
    "new_key_confirm": "Der alte Schlüssel und Link gelten dann nicht mehr. Gekoppelte Handys funktionieren weiter. Fortfahren?",
    "new_id": "Neue Kennung",
    "ask": "An diesem Computer nachfragen, bevor sich ein Handy koppelt oder verbindet",
    "ask_off_warn": "Wenn du das ausschaltest, kann sich jedes gekoppelte Handy und jeder mit dem Link verbinden, während niemand hier ist. Ausschalten?",
    "devices": "Gekoppelte Handys",
    "connected_now": "jetzt verbunden",
    "access_label": "Zugriff",
    "access_all": "Bildschirm und Dateien",
    "access_files": "Nur Dateien",
    "access_view": "Bildschirm ansehen und Dateien",
    "other_pc": "Mit einem anderen Computer verbinden",
    "ask_local": "Auch nachfragen, wenn sich ein Gerät im gleichen WLAN verbindet (zusätzlich zur PIN)",
    "unattended_label": "Ohne Nachfrage verbinden",
    "unattended_off": "Nein, jedes Mal fragen",
    "unattended_files": "Nur für Dateien",
    "unattended_all": "Ja, Bildschirm und Dateien",
    "unattended_hint": "Zum Einschalten muss das Handy gerade verbunden sein. So geht es nur, wenn du Handy und Computer selbst in der Hand hast.",
    "unattended_need_connected": "Dieses Handy ist gerade nicht verbunden. Verbinde es zuerst und versuche es dann erneut.",
    "unattended_warn": "{name} kann sich dann verbinden, ohne dass hier jemand zustimmt ({what}). Verlierst du das Handy, entferne es hier. Einschalten?",
    "no_devices": "Noch keine gekoppelten Handys.",
    "remove": "Entfernen",
    "remove_confirm": "{name} entfernen? Dieses Handy kann sich dann nicht mehr verbinden.",
    "last_seen": "zuletzt verbunden",
    "never": "nie",
    "relay": "Vermittlungsserver",
    "relay_help": "Der Server, der dein Handy mit diesem Computer bekannt macht. Trage die Adresse deines eigenen Servers ein, um ihn stattdessen zu nutzen.",
    "relay_invalid": "Die Adresse muss mit https:// beginnen.",
    "save": "Speichern",
    "files_on": "Dateizugriff ist an",
    "files_off": "Dateizugriff ist aus",
    "shared": "Freigegebene Ordner",
    "add_folder": "Ordner hinzufügen",
    "open_inbox": "Ordner mit empfangenen Dateien öffnen",
    "send_to_phone": "Datei ans Handy senden",
    "no_phone": "Kein Handy verbunden. Versuche es erneut, sobald eines verbunden ist.",
    "sent_to_phone": "{count} Datei(en) ans Handy gesendet.",
    "desktop": "Desktop",
    "documents": "Dokumente",
    "downloads": "Downloads",
    "wake_intro": "Ist der Computer aus, ist auch DeskLink aus. Einschalten lässt er sich mit einem Wecksignal an die Netzwerkkarte (Wake-on-LAN). Hier siehst du den Stand dieses Computers und deine Möglichkeiten.",
    "checking": "Wird geprüft…",
    "recheck": "Erneut prüfen",
    "check_wired": "Per Kabel verbunden (Ethernet)",
    "check_wired_bad": "Über WLAN verbunden. WLAN-Karten hören das Signal im ausgeschalteten Zustand selten; verbinde diesen Computer per Kabel.",
    "check_magic": "Netzwerkkarte wartet auf das Wecksignal",
    "check_magic_bad": "Schalte im Geräte-Manager > Netzwerkadapter unter Energieverwaltung und Erweitert „Wake on Magic Packet“ ein.",
    "check_fast": "Windows-Schnellstart ist aus",
    "check_fast_bad": "Ein mit Schnellstart heruntergefahrener Computer lässt sich nicht wecken. Schalte ihn unter Systemsteuerung > Energieoptionen > Auswählen, was beim Drücken des Netzschalters geschehen soll, aus.",
    "check_bios": "Wake-on-LAN ist im BIOS an",
    "check_bios_help": "Programme können das nicht auslesen. Öffne beim Start das BIOS (meist Entf oder F2) und schalte „Wake on LAN“ oder „Power on by PCI-E“ ein.",
    "unknown": "nicht lesbar",
    "mac": "Adresse der Netzwerkkarte (MAC)",
    "options": "Möglichkeiten",
    "opt_sleep": "Der einfache Weg: Energie sparen statt herunterfahren",
    "opt_sleep_text": "Ein schlafender Computer ist in Sekunden wach und lässt sich meist leichter wecken. Schick ihn über das Menü Energie auf dem Handy schlafen.",
    "opt_lan": "Aus dem gleichen Netzwerk wecken (Android-App)",
    "opt_lan_text": "Zu Hause sendet die Taste Aufwecken in der Android-App das Signal direkt. Die Bedingungen oben genügen.",
    "opt_internet": "Über das Internet ohne Helfer wecken (Android-App)",
    "opt_internet_text": "Leite im Router den UDP-Port 9 an die lokale Adresse dieses Computers ({ip}) weiter und gib ihm eine feste Adresse. Die App sendet das Signal an deine Internetadresse zu Hause ({public}). Aus Energie sparen und Ruhezustand klappt das bei den meisten Computern; nach dem Herunterfahren hängt es vom Router ab.",
    "opt_helper": "Über einen anderen DeskLink-Computer zu Hause wecken (am zuverlässigsten)",
    "opt_helper_text": "Läuft zu Hause ein anderer Computer mit DeskLink, verbindet sich dein Handy mit ihm und er weckt diesen. Am Router muss nichts geändert werden.",
    "public_unknown": "sichtbar, sobald der Fernzugriff an ist",
    "open_power": "Energieoptionen öffnen",
    "open_adapters": "Netzwerkadapter öffnen",
    "toast_connected": "{name} ist verbunden",
    "toast_connected_remote": "{name} ist aus der Ferne verbunden",
    "toast_file": "Datei vom Handy empfangen: {name}",
    "toast_files": "{count} Dateien empfangen in {folder}",
    "approve_title": "DeskLink-Verbindungsanfrage",
    "approve_pair": "„{name}“ möchte sich mit diesem Computer koppeln.",
    "approve_connect": "„{name}“ möchte sich mit diesem Computer verbinden.",
    "approve_screen": "Es kann den Bildschirm sehen, Maus und Tastatur benutzen und freigegebene Dateien erreichen.",
    "approve_files": "Nur Dateien: Es kann weder den Bildschirm sehen noch Maus und Tastatur benutzen.",
    "approve_view": "Es kann den Bildschirm ansehen und freigegebene Dateien erreichen, aber weder Maus, Tastatur noch Energie steuern.",
    "approve_local": "Ein Gerät im gleichen Netzwerk ({name}) möchte sich mit diesem Computer verbinden.",
    "approve_wait": "Wird abgelehnt, wenn {s} s lang niemand antwortet.",
    "allow": "Erlauben",
    "deny": "Ablehnen",
    "disconnect": "Trennen",
    "open": "Öffnen",
}


def reveal_path(path: str) -> None:
    """Show a received file selected in its folder. DeskLink never opens the file itself."""
    target = Path(path)
    if not target.exists():
        open_path(str(target.parent))
        return
    if sys.platform == "win32":
        subprocess.Popen(["explorer", "/select,", str(target)])  # noqa: S603,S607
    elif sys.platform == "darwin":
        subprocess.Popen(["open", "-R", str(target)])  # noqa: S603,S607
    else:
        subprocess.Popen(["xdg-open", str(target.parent)])  # noqa: S603,S607


def open_path(path: str) -> None:
    if sys.platform == "win32":
        os.startfile(path)  # noqa: S606 - opens a folder the user chose
    elif sys.platform == "darwin":
        subprocess.Popen(["open", path])
    else:
        subprocess.Popen(["xdg-open", path])


class Panels:
    """Builds the extra windows. Owned by the main DeskLink window."""

    def __init__(self, gui):
        self.gui = gui
        self.root: tk.Tk = gui.root
        self.save_lock = threading.Lock()
        self.files_window = FilesWindow(self)

    @property
    def colors(self) -> Dict[str, str]:
        return self.gui.colors

    @property
    def font(self) -> str:
        return self.gui.font_family

    def t(self, key: str, **values) -> str:
        text = TEXT.get(self.gui.language, TEXT["en"]).get(key) or TEXT["en"][key]
        return text.format(**values) if values else text

    # ----- Shared building blocks -----
    @property
    def windows(self) -> Dict[str, object]:
        """The page on screen, under its name (pages replaced the old extra windows)."""
        page = self.gui.page
        return {page.key: page} if page is not None and page.winfo_exists() else {}

    def _label(self, parent, text, size=10, bold=False, color="text", wrap=600, **pack):
        family = self.gui.fonts["display"] if size >= 14 else self.font
        if size >= 14:
            size, bold = size + 8, True
            pack = {"padx": 36, "pady": (32, 6)} | {k: v for k, v in pack.items() if k != "pady"}
        label = tk.Label(
            parent, text=text, font=(family, size, "bold" if bold else "normal"),
            fg=self.colors[color], bg=parent["bg"], justify="left", anchor="w", wraplength=wrap,
        )
        default_pad = 36 if parent is getattr(self.gui.page, "body", None) else 22
        label.pack(fill="x", **({"padx": default_pad, "pady": (0, 6)} | pack))
        return label

    def _button(self, parent, text, command, primary=False, side="left", **pack):
        widget = desktop_ui.button(parent, text, command, self.gui.fonts, "primary" if primary else "secondary", 9)
        widget.pack(side=side, **({"padx": (0, 6)} | pack))
        return widget

    def _card(self, parent):
        card = tk.Frame(
            parent, bg=self.colors["surface"], highlightbackground=self.colors["border"],
            highlightthickness=1,
        )
        card.pack(fill="x", padx=36, pady=(0, 14))
        return card

    def _save(self) -> None:
        with self.save_lock:
            self.gui.cfg["remote"] = server.state.remote_settings.to_config()
            self.gui.cfg["files"] = server.state.files.to_config()
            self.gui.save()

    # ----- Remote access -----
    def open_remote(self) -> None:
        self.gui.show_page("remote")

    def refresh_remote(self) -> None:
        if self.gui.current_page == "remote":
            self.gui.show_page("remote")

    def status_text(self) -> str:
        agent = server.state.agent
        status = agent.status if agent else "off"
        return self.t(f"status_{status}")

    def fill_remote(self, body) -> None:
        settings = server.state.remote_settings
        self._label(body, self.t("remote"), 16, True)
        self._label(body, self.t("remote_intro"), 10, color="muted", pady=(0, 14))

        card = self._card(body)
        row = tk.Frame(card, bg=card["bg"])
        row.pack(fill="x", padx=14, pady=12)
        tk.Label(
            row, text=self.t("remote_on" if settings.enabled else "remote_off"),
            font=(self.font, 11, "bold"), fg=self.colors["text"], bg=card["bg"],
        ).pack(side="left")
        self._button(
            row, self.t("turn_off" if settings.enabled else "turn_on"), self._toggle_remote,
            primary=not settings.enabled, side="right", padx=0,
        )
        status_color = "success" if server.state.agent and server.state.agent.status == "online" else "muted"
        self._label(card, "● " + self.status_text(), 9, color=status_color, padx=14, pady=(0, 12))
        ask_local = tk.BooleanVar(value=settings.ask_local)
        tk.Checkbutton(
            body, text=self.t("ask_local"), variable=ask_local,
            command=lambda: self._set_ask_local(ask_local.get()),
            font=(self.font, 9), fg=self.colors["text"], bg=self.colors["bg"],
            selectcolor=self.colors["elevated"], activebackground=self.colors["bg"],
            activeforeground=self.colors["text"], anchor="w", justify="left", wraplength=560,
        ).pack(fill="x", padx=36, pady=(0, 10))
        if not settings.enabled:
            return

        card = self._card(body)
        self._label(card, self.t("scan_where"), 9, color="muted", padx=14, pady=(12, 8))
        line = tk.Frame(card, bg=card["bg"])
        line.pack(fill="x", padx=14, pady=(0, 10))
        self._button(line, self.t("show_code"), lambda: self.gui.show_page("connect"), primary=True)
        self._button(line, self.t("copy_link"), self._copy_link)

        for label, value, secret in (
            ("pc_id", remote.format_id(settings.pc_id), False),
            ("key", remote.format_key(settings.key), True),
        ):
            line = tk.Frame(card, bg=card["bg"])
            line.pack(fill="x", padx=14, pady=(0, 8))
            tk.Label(line, text=self.t(label), font=(self.font, 9), fg=self.colors["muted"], bg=card["bg"]).pack(side="left")
            shown = tk.StringVar(value="•" * 12 if secret else value)
            tk.Label(
                line, textvariable=shown, font=("Consolas", 11, "bold"), fg=self.colors["link"], bg=self.colors["field"],
                padx=8, pady=4,
            ).pack(side="left", padx=8)
            if secret:
                toggle = tk.Button(line, text=self.t("show"), font=(self.font, 8), relief="flat",
                                   fg=self.colors["text"], bg=self.colors["elevated"], cursor="hand2")
                toggle.configure(command=lambda v=value, s=shown, b=toggle: self._reveal(v, s, b))
                toggle.pack(side="left")
        actions = tk.Frame(card, bg=card["bg"])
        actions.pack(fill="x", padx=14, pady=(2, 12))
        self._button(actions, self.t("new_key"), self._renew_key)
        if server.state.agent and server.state.agent.status == "taken":
            self._button(actions, self.t("new_id"), self._renew_id)

        ask = tk.BooleanVar(value=settings.ask_to_connect)
        tk.Checkbutton(
            body, text=self.t("ask"), variable=ask,
            command=lambda: self._set_ask(ask, ask.get()),
            font=(self.font, 9), fg=self.colors["text"], bg=self.colors["bg"],
            selectcolor=self.colors["elevated"], activebackground=self.colors["bg"],
            activeforeground=self.colors["text"], anchor="w",
        ).pack(fill="x", padx=36, pady=(0, 10))

        self._label(body, self.t("devices"), 11, True, pady=(4, 6))
        card = self._card(body)
        if not settings.devices:
            self._label(card, self.t("no_devices"), 9, color="muted", padx=14, pady=12)
        for device_id, info in sorted(settings.devices.items(), key=lambda i: -i[1].get("last_seen", 0)):
            self._device_row(card, device_id, info)
        if settings.devices and settings.ask_to_connect:
            self._label(card, self.t("unattended_hint"), 8, color="muted", padx=14, pady=(0, 10))

        self._label(body, self.t("relay"), 11, True, pady=(8, 2))
        self._label(body, self.t("relay_help"), 9, color="muted")
        line = tk.Frame(body, bg=self.colors["bg"])
        line.pack(fill="x", padx=36, pady=(0, 24))
        relay = tk.StringVar(value=settings.relay)
        tk.Entry(
            line, textvariable=relay, font=("Consolas", 10), bg=self.colors["field"], fg=self.colors["text"],
            insertbackground=self.colors["text"], relief="flat",
        ).pack(side="left", fill="x", expand=True, ipady=5)
        self._button(line, self.t("save"), lambda: self._set_relay(relay.get()), side="right", padx=(6, 0))

    def _choice(self, parent, value: str, options, command, enabled=True) -> None:
        """A small drop-down; options are (value, label) pairs."""
        labels = dict(options)
        var = tk.StringVar(value=labels.get(value, options[0][1]))
        menu = tk.OptionMenu(parent, var, *labels.values(),
                             command=lambda label: command(next(k for k, v in options if v == label)))
        menu.configure(font=(self.font, 8), fg=self.colors["text"], bg=self.colors["elevated"],
                       activebackground=self.colors["hover"], activeforeground="#FFFFFF", relief="flat",
                       highlightthickness=0, state="normal" if enabled else "disabled")
        menu["menu"].configure(font=(self.font, 9))
        menu.pack(side="left", padx=(6, 12))
        parent.choice_vars = getattr(parent, "choice_vars", []) + [var]  # keep a reference

    def _device_row(self, card, device_id: str, info: dict) -> None:
        connected = server.state.device_connected(device_id)
        top = tk.Frame(card, bg=card["bg"])
        top.pack(fill="x", padx=14, pady=(10, 2))
        seen = info.get("last_seen")
        when = time.strftime("%d.%m.%Y %H:%M", time.localtime(seen)) if seen else self.t("never")
        status = self.t("connected_now") if connected else f"{self.t('last_seen')}: {when}"
        tk.Label(top, text=info.get("name") or "?", font=(self.font, 10, "bold"),
                 fg=self.colors["text"], bg=card["bg"]).pack(side="left")
        tk.Label(top, text=f"  ·  {status}", font=(self.font, 9),
                 fg=self.colors["success" if connected else "muted"], bg=card["bg"]).pack(side="left")
        self._button(top, self.t("remove"), lambda d=device_id: self._remove_device(d), side="right", padx=0)

        row = tk.Frame(card, bg=card["bg"])
        row.pack(fill="x", padx=14, pady=(0, 8))
        tk.Label(row, text=self.t("access_label"), font=(self.font, 8), fg=self.colors["muted"], bg=card["bg"]).pack(side="left")
        self._choice(row, info.get("access", "all"),
                     [("all", self.t("access_all")), ("view", self.t("access_view")), ("files", self.t("access_files"))],
                     lambda v, d=device_id: self._set_access(d, v))
        if not server.state.remote_settings.ask_to_connect:
            return
        tk.Label(row, text=self.t("unattended_label"), font=(self.font, 8), fg=self.colors["muted"], bg=card["bg"]).pack(side="left")
        options = [("off", self.t("unattended_off")), ("files", self.t("unattended_files"))]
        if info.get("access", "all") == "all":
            options.append(("all", self.t("unattended_all")))
        self._choice(row, info.get("unattended", "off"), options,
                     lambda v, d=device_id: self._set_unattended(d, v))

    def _reveal(self, value, shown, button) -> None:
        hidden = shown.get().startswith("•")
        shown.set(value if hidden else "•" * 12)
        button.configure(text=self.t("hide" if hidden else "show"))

    def _apply_remote(self) -> None:
        self._save()
        if server.state.agent:
            server.state.agent.restart()
        self.refresh_remote()
        self.gui.refresh_feature_row()

    def _toggle_remote(self) -> None:
        settings = server.state.remote_settings
        settings.enabled = not settings.enabled
        self._apply_remote()

    def _copy_link(self) -> None:
        self.root.clipboard_clear()
        self.root.clipboard_append(server.state.remote_settings.link())
        messagebox.showinfo(self.t("remote"), self.t("link_copied"), parent=self.root)

    def _renew_key(self) -> None:
        if messagebox.askyesno(self.t("new_key"), self.t("new_key_confirm"), parent=self.root):
            server.state.remote_settings.renew_key()
            self._apply_remote()

    def _renew_id(self) -> None:
        settings = server.state.remote_settings
        settings.pc_id = remote.new_pc_id()
        settings.claim = remote.RemoteSettings().claim
        settings.devices.clear()
        self._apply_remote()

    def _set_ask(self, var: tk.BooleanVar, value: bool) -> None:
        if not value and not messagebox.askyesno(
            self.t("remote"), self.t("ask_off_warn"), parent=self.root,
        ):
            var.set(True)
            return
        server.state.remote_settings.ask_to_connect = value
        self._save()
        self.refresh_remote()

    def _set_ask_local(self, value: bool) -> None:
        server.state.remote_settings.ask_local = value
        self._save()

    def _set_access(self, device_id: str, access: str) -> None:
        server.state.set_access(device_id, access)
        self._save()
        self.refresh_remote()

    def _set_unattended(self, device_id: str, level: str) -> None:
        info = server.state.remote_settings.devices.get(device_id, {})
        parent = self.root
        if level != "off":
            if not server.state.device_connected(device_id):
                messagebox.showinfo(self.t("unattended_label"), self.t("unattended_need_connected"), parent=parent)
                self.refresh_remote()
                return
            what = self.t("unattended_files" if level == "files" else "unattended_all")
            if not messagebox.askyesno(
                self.t("unattended_label"), self.t("unattended_warn", name=info.get("name") or "?", what=what),
                parent=parent,
            ):
                self.refresh_remote()
                return
        server.state.set_unattended(device_id, level)
        self._save()
        self.refresh_remote()

    def _remove_device(self, device_id: str) -> None:
        info = server.state.remote_settings.devices.get(device_id, {})
        if messagebox.askyesno(
            self.t("remove"), self.t("remove_confirm", name=info.get("name") or "?"),
            parent=self.root,
        ):
            server.state.remote_settings.devices.pop(device_id, None)
            server.state.disconnect_device(device_id)
            self._save()
            self.refresh_remote()

    def _set_relay(self, raw: str) -> None:
        relay = remote.clean_relay(raw)
        if not relay:
            messagebox.showwarning(self.t("relay"), self.t("relay_invalid"), parent=self.root)
            return
        server.state.remote_settings.relay = relay
        self._apply_remote()

    # ----- Files -----
    def open_files(self) -> None:
        self.files_window.open()

    def open_web_app(self) -> None:
        """This computer can reach another one through the web app, like a phone."""
        webbrowser.open(remote.APP_URL)

    # ----- Waking -----
    def open_wake(self) -> None:
        self.gui.show_page("wake")

    def fill_wake(self, body) -> None:
        page = self.gui.page
        self._label(body, self.t("wake"), 16, True)
        self._label(body, self.t("wake_intro"), 10, color="muted", pady=(0, 14))
        waiting = self._label(body, self.t("checking"), 10)

        def check():
            info = power.check_wake_readiness(server.get_local_ip())
            server.state.features.wake_info = info
            self.root.after(0, lambda: self._fill_wake(page, waiting, info))

        threading.Thread(target=check, daemon=True).start()

    def _fill_wake(self, window, waiting, info) -> None:
        if not window.winfo_exists() or self.gui.page is not window:
            return
        waiting.destroy()
        body = window.body
        card = self._card(body)
        marks = {"ok": ("✓", "success"), "bad": ("✗", "danger"), "unknown": ("?", "muted")}
        checks = info["checks"]
        rows = [("wired", "check_wired", "check_wired_bad"), ("magic_packet", "check_magic", "check_magic_bad")]
        if sys.platform == "win32":
            rows.append(("fast_startup", "check_fast", "check_fast_bad"))
        rows.append(("bios", "check_bios", "check_bios_help"))
        for key, title, help_key in rows:
            state = checks.get(key, "unknown")
            mark, color = marks[state]
            line = tk.Frame(card, bg=card["bg"])
            line.pack(fill="x", padx=14, pady=(10, 0))
            tk.Label(line, text=mark, font=(self.font, 12, "bold"), fg=self.colors[color], bg=card["bg"], width=2).pack(side="left", anchor="n")
            text = tk.Frame(line, bg=card["bg"])
            text.pack(side="left", fill="x", expand=True)
            suffix = f" ({self.t('unknown')})" if state == "unknown" and key != "bios" else ""
            tk.Label(text, text=self.t(title) + suffix, font=(self.font, 10, "bold"), fg=self.colors["text"], bg=card["bg"], anchor="w").pack(fill="x")
            if state != "ok":
                tk.Label(text, text=self.t(help_key), font=(self.font, 9), fg=self.colors["muted"], bg=card["bg"], wraplength=400, justify="left", anchor="w").pack(fill="x")
        self._label(card, f"{self.t('mac')}: {info.get('mac') or '?'}  ·  {info.get('adapter', '')}", 9, color="muted", padx=14, pady=(10, 12))
        if sys.platform == "win32":
            actions = tk.Frame(body, bg=self.colors["bg"])
            actions.pack(fill="x", padx=36, pady=(0, 12))
            self._button(actions, self.t("open_power"), lambda: subprocess.Popen(["control", "/name", "Microsoft.PowerOptions", "/page", "pageGlobalSettings"]))
            self._button(actions, self.t("open_adapters"), lambda: subprocess.Popen(["control", "ncpa.cpl"]))
            self._button(actions, self.t("recheck"), self.open_wake)

        self._label(body, self.t("options"), 11, True, pady=(6, 6))
        agent = server.state.agent
        public = agent.public_ip if agent and agent.public_ip else self.t("public_unknown")
        for title, text in (
            ("opt_sleep", self.t("opt_sleep_text")),
            ("opt_helper", self.t("opt_helper_text")),
            ("opt_lan", self.t("opt_lan_text")),
            ("opt_internet", self.t("opt_internet_text", ip=info.get("ip", "?"), public=public)),
        ):
            card = self._card(body)
            self._label(card, self.t(title), 10, True, padx=14, pady=(10, 4))
            self._label(card, text, 9, color="muted", padx=14, pady=(0, 10), wrap=460)

    # ----- Notices -----
    def _file_arrived(self, path: str) -> None:
        """Many files at once give one notice when they stop arriving, not one each."""
        self._arrived = getattr(self, "_arrived", [])
        self._arrived.append(path)
        if getattr(self, "_arrived_job", None):
            self.root.after_cancel(self._arrived_job)
        self._arrived_job = self.root.after(1500, self._show_arrived)
        if self.gui.current_page == "files":
            self.gui.show_page("files")

    def _show_arrived(self) -> None:
        paths, self._arrived, self._arrived_job = self._arrived, [], None
        if not paths:
            return
        last = paths[-1]
        if len(paths) == 1:
            message = self.t("toast_file", name=Path(last).name)
        else:
            message = self.t("toast_files", count=len(paths), folder=Path(last).parent.name)
        self.toast(message, self.t("open"), lambda: reveal_path(last))

    def toast(self, message: str, action_text: str = "", action: Callable[[], None] = None) -> None:
        notice = tk.Toplevel(self.root, bg=self.colors["surface"])
        notice.overrideredirect(True)
        notice.attributes("-topmost", True)
        frame = tk.Frame(notice, bg=self.colors["surface"], highlightbackground=self.colors["accent"], highlightthickness=1)
        frame.pack(fill="both", expand=True)
        tk.Label(frame, text="DeskLink", font=(self.font, 8, "bold"), fg=self.colors["muted"], bg=frame["bg"]).pack(anchor="w", padx=12, pady=(8, 0))
        tk.Label(frame, text=message, font=(self.font, 10, "bold"), fg=self.colors["text"], bg=frame["bg"], wraplength=300, justify="left").pack(anchor="w", padx=12, pady=(2, 8))
        row = tk.Frame(frame, bg=frame["bg"])
        row.pack(fill="x", padx=12, pady=(0, 10))
        if action:
            self._button(row, action_text, lambda: (action(), notice.destroy()), primary=True)
        self._button(row, "×", notice.destroy, side="right", padx=0)
        notice.update_idletasks()
        width, height = 340, notice.winfo_reqheight()
        x = notice.winfo_screenwidth() - width - 24
        y = notice.winfo_screenheight() - height - 72
        notice.geometry(f"{width}x{height}+{x}+{y}")
        notice.after(8000, lambda: notice.winfo_exists() and notice.destroy())

    def on_event(self, event: str, info: Dict[str, str]) -> None:
        """Called on the window thread for server events."""
        if event == "connected":
            key = "toast_connected_remote" if info.get("kind") == "remote" else "toast_connected"
            self.toast(self.t(key, name=info.get("name") or "?"), self.t("disconnect"), server.state.disconnect_all)
        elif event == "file":
            self._file_arrived(info.get("path", ""))
        if event in ("connected", "disconnected"):
            self.refresh_remote()

    def approve(self, loop: asyncio.AbstractEventLoop, request: dict) -> "asyncio.Future":
        """Ask the user about a phone that wants in; resolves to True or False."""
        future = loop.create_future()

        def answer(allowed: bool) -> None:
            loop.call_soon_threadsafe(lambda: future.done() or future.set_result(allowed))

        self.root.after(0, lambda: self._approval_dialog(request, answer))
        return future

    def _approval_dialog(self, request: dict, answer: Callable[[bool], None]) -> None:
        name = request.get("name") or "?"
        dialog = tk.Toplevel(self.root, bg=self.colors["surface"])
        dialog.title(self.t("approve_title"))
        dialog.attributes("-topmost", True)
        dialog.resizable(False, False)
        frame = tk.Frame(dialog, bg=dialog["bg"], highlightbackground=self.colors["accent"], highlightthickness=1)
        frame.pack(fill="both", expand=True)
        heading = "approve_local" if request.get("local") else "approve_pair" if request.get("pairing") else "approve_connect"
        self._label(frame, self.t(heading, name=name), 11, True, wrap=360, padx=16, pady=(14, 6))
        what = ("approve_files" if request.get("mode") == "files"
                else "approve_view" if request.get("access") == "view" else "approve_screen")
        self._label(frame, self.t(what), 9, wrap=360, padx=16, pady=(0, 6))
        left = tk.StringVar()
        tk.Label(frame, textvariable=left, font=(self.font, 8), fg=self.colors["muted"],
                 bg=frame["bg"], anchor="w").pack(fill="x", padx=16, pady=(0, 10))
        buttons = tk.Frame(frame, bg=frame["bg"])
        buttons.pack(fill="x", padx=16, pady=(0, 14))
        done = {"value": False}

        def finish(allowed: bool) -> None:
            if done["value"]:
                return
            done["value"] = True
            answer(allowed)
            if dialog.winfo_exists():
                dialog.destroy()

        self._button(buttons, self.t("allow"), lambda: finish(True), primary=True)
        self._button(buttons, self.t("deny"), lambda: finish(False))
        dialog.protocol("WM_DELETE_WINDOW", lambda: finish(False))
        deadline = time.monotonic() + remote.APPROVAL_SECONDS

        def tick() -> None:
            if done["value"] or not dialog.winfo_exists():
                return
            remaining = int(deadline - time.monotonic())
            if remaining <= 0:
                finish(False)
                return
            left.set(self.t("approve_wait", s=remaining))
            dialog.after(500, tick)

        tick()
        dialog.update_idletasks()
        width, height = 400, dialog.winfo_reqheight()
        x = (dialog.winfo_screenwidth() - width) // 2
        y = (dialog.winfo_screenheight() - height) // 3
        dialog.geometry(f"{width}x{height}+{x}+{y}")
        dialog.lift()
        dialog.focus_force()
