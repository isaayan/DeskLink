# DeskLink

<p align="center">
  <a href="https://isaayan.github.io/DeskLink/tr/"><img src="website/images/banner.png" alt="DeskLink" width="100%"></a>
</p>

<p align="center"><b>Bilgisayarını kendi Wi-Fi ağın üzerinden telefonundan gör ve kontrol et.</b><br>Ücretsiz ve açık kaynaklı. Hesap yok, bulut yok, süre sınırı yok.</p>

<p align="center">
  <a href="https://github.com/isaayan/DeskLink/actions/workflows/desktop-ci.yml"><img src="https://github.com/isaayan/DeskLink/actions/workflows/desktop-ci.yml/badge.svg" alt="Tests"></a>
  <img src="https://img.shields.io/badge/Windows%20%7C%20macOS%20%7C%20Linux-4B53E0" alt="Windows, macOS, Linux">
  <img src="https://img.shields.io/badge/Android%20%7C%20iPhone-4B53E0" alt="Android, iPhone">
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-62D5D0" alt="MIT"></a>
</p>

<p align="center"><a href="README.md">English</a> · <b>Türkçe</b><br><a href="https://isaayan.github.io/DeskLink/tr/">Web sitesi</a> · <a href="https://github.com/isaayan/DeskLink/releases">İndir</a> · <a href="#hızlı-başlangıç">Hızlı başlangıç</a> · <a href="CONTRIBUTING.md">Katkıda bulun</a></p>

<table>
  <tr>
    <td width="33%"><img src="website/images/remote-tr.png" alt="Kontrol"></td>
    <td width="33%"><img src="website/images/present-tr.png" alt="Sunum"></td>
    <td width="33%"><img src="website/images/settings-tr.png" alt="Ayarlar"></td>
  </tr>
  <tr align="center"><td>Kontrol</td><td>Sunum</td><td>Ayarlar</td></tr>
</table>

## Özellikler

| | |
| --- | --- |
| **Dokunmatik veya touchpad** | Doğrudan ekrana dokun ya da telefonu dizüstü touchpad'i gibi kullan. 5 kata kadar yakınlaştır. |
| **Klavye ve kısayollar** | Yaz, kopyala, yapıştır; sekme ve pencere değiştir; sesi ve medyayı yönet. |
| **Sunum kumandası** | Büyük ileri ve geri düğmeleri, süre sayacı ve ekran karartma. |
| **Ortak pano** | Telefonla bilgisayar arasında metin taşı. |
| **PIN koruması** | Yanlış PIN deneyen cihaz kilitlenir, yabancı web siteleri bağlanamaz. |
| **Kontrol sende** | Bilgisayardan yalnızca izlemeye geç veya bütün telefonları çıkar. |
| **Pil ve Wi-Fi tasarrufu** | Değişmeyen ekran yeniden gönderilmez. |
| **Üç dil** | Türkçe, İngilizce ve Almanca; açık veya koyu görünüm. |

## Desteklenen platformlar

| Cihaz | Destek |
| --- | --- |
| Windows | x64 ve ARM64 |
| macOS 12+ | Intel ve Apple silicon |
| Linux | x64 ve ARM64; yalnızca X11/Xorg, Wayland yok |
| Android | Uygulama (APK) veya tarayıcı |
| iPhone ve iPad | Tarayıcı |

## Hızlı başlangıç

1. DeskLink'i [Releases](https://github.com/isaayan/DeskLink/releases) sayfasından indir veya [kaynaktan çalıştır](#kaynaktan-çalıştırma).
2. Bilgisayarında aç. Güvenlik duvarı sorarsa **özel ağlara** izin ver.
3. Aynı Wi-Fi ağındayken QR kodu telefonunla okut.

> [!IMPORTANT]
> Bağlantı şifreli değildir. DeskLink'i yalnızca güvendiğin Wi-Fi ağında kullan ve `8765` portunu internete açma.

## Kaynaktan çalıştırma

Python 3.10 veya üzeri gerekir.

**Windows:** `Baslat.bat` dosyasına çift tıkla. İlk açılışta gerekenleri kurar ve DeskLink'i derler.

**macOS ve Linux:**

```bash
git clone https://github.com/isaayan/DeskLink.git
cd DeskLink/pc-server
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python desktop_app.py
```

- **macOS:** Sistem Ayarları'ndan Terminal'e (veya DeskLink'e) Ekran Kaydı ve Erişilebilirlik izni ver, sonra yeniden başlat. Python'un Tk desteği olmalı.
- **Linux:** X11/Xorg oturumu kullan. Dağıtımına göre Tk paketi, ortak pano için `xclip` veya `xsel` gerekebilir.

<details>
<summary><b>Android uygulamasını derle</b></summary>

Node.js 22 ve JDK 21 gerekir.

```bash
cd android-app
npm ci
npm run cap:sync
cd android
./gradlew assembleDebug
```

Debug APK deneme içindir; başka anahtarla imzalanan sürüme güncellenemez.

</details>

<details>
<summary><b>Masaüstü paketlerini derle</b></summary>

- macOS: `bash pc-server/Build-DeskLink-Mac.sh`
- Linux: `bash pc-server/Build-DeskLink-Linux.sh`
- Windows: `scripts\windows\Build-DeskLink.bat`

Proje yöneticileri için: [yeni sürüm yayımlama](docs/RELEASING.tr.md).

</details>

<details>
<summary><b>Proje yapısı</b></summary>

```text
DeskLink/
├── pc-server/                  # Windows/macOS/Linux sunucu ve masaüstü arayüzü (Python)
│   ├── server.py               # FastAPI + WebSocket canlı ekran akışı ve imleç yayını
│   ├── security.py             # PIN kilidi ve web sitesi (Origin) koruması
│   ├── clipboard.py            # Telefon-bilgisayar ortak panosu
│   ├── input_controller.py     # Platforma göre yerel giriş denetleyicisi seçimi
│   ├── input_controller_windows.py # Windows SendInput fare/klavye denetleyicisi
│   ├── input_controller_macos.py # macOS CoreGraphics fare/klavye denetleyicisi
│   ├── input_controller_linux.py # Linux X11 fare/klavye denetleyicisi
│   ├── desktop_app.py          # QR kodlu ve PIN korumalı masaüstü başlatıcı (Tkinter)
│   ├── assets/                 # Paylaşılan DeskLink marka simgesi (SVG/PNG)
│   ├── requirements.txt        # Python bağımlılıkları
│   └── tests/                  # Giriş doğrulama ve yapılandırma regresyon testleri
├── mobile-web/                 # Mobil kontrol arayüzü (HTML/CSS/JS, Dark/Light tema)
├── android-app/                # Capacitor tabanlı yerel Android (Gradle) projesi
├── website/                    # Tanıtım sitesi (GitHub Pages)
├── .github/workflows/
│   ├── desktop-ci.yml          # Windows/macOS/Linux Python testleri
│   ├── release.yml             # Etiketle çoklu platform paket ve GitHub Release
│   └── build-apk.yml           # Android APK derleme iş akışı
├── scripts/windows/            # Windows kurulum ve derleme betikleri
├── pc-server/Build-DeskLink-Mac.sh # macOS .app paketi oluşturur (Mac'te)
├── pc-server/Build-DeskLink-Linux.sh # Linux X11 paketi oluşturur (Linux'ta)
└── Baslat.bat                  # Windows tek tık başlatıcı
```

</details>

## Güvenlik

- DeskLink, telefon bağlantısı için `0.0.0.0:8765` üzerinde tüm ağ arayüzlerini dinler. Yalnızca güvendiğin yerel ağda kullan; yönlendiricide port yönlendirmesi yapma ve internetten erişime açma. Bağlantı HTTP/WebSocket üzerinden şifrelenmez.
- PIN bilgin Windows'ta `pc-server/config.json` (paketlenmiş uygulamada EXE'nin yanında), macOS'ta `~/Library/Application Support/DeskLink/config.json` dosyasında saklanır; yapılandırma dosyaları `.gitignore` ile GitHub'a yüklenmez.

Güvenlik açığını [özel olarak bildir](SECURITY.md).

## Katkıda bulunma

Hata bildirimi, fikir ve pull request'ler memnuniyetle karşılanır. [CONTRIBUTING.md](CONTRIBUTING.md) ile başla.

## Lisans

[MIT](LICENSE)
