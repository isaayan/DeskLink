<h1 align="center"><img src="website/icon.svg" width="72" alt=""><br>DeskLink</h1>

<p align="center"><b>Bilgisayarını telefonundan ya da başka bir bilgisayardan kontrol et, dosyaları iki yönde gönder: kendi Wi-Fi ağında ya da uzaktan.</b><br>Ücretsiz ve açık kaynaklı. Hesap yok, abonelik yok, süre sınırı yok.</p>

<p align="center"><a href="README.md">English</a> &nbsp;|&nbsp; <b>Türkçe</b></p>

<p align="center">
  <a href="https://isaayan.github.io/DeskLink/tr/"><img src="website/images/button-demo-tr.png" height="52" alt="Canlı demoyu dene"></a>
  &nbsp;
  <a href="https://github.com/isaayan/DeskLink/releases/latest"><img src="website/images/button-download-tr.png" height="52" alt="İndir"></a>
</p>

<p align="center">
  <a href="https://isaayan.github.io/DeskLink/tr/"><img src="website/images/demo-tr.gif" width="100%" alt="Animasyon: Telefonda dokunmak, çizmek ve yazmak yandaki bilgisayarı kontrol ediyor. Canlı demo sitesini açar."></a>
</p>

<p align="center">İndirmen gerekmez. <a href="https://isaayan.github.io/DeskLink/tr/"><b>Canlı demoyu aç</b></a> ve örnek bir bilgisayarı tarayıcından kontrol et.</p>

<p align="center">
  <a href="https://github.com/isaayan/DeskLink/actions/workflows/desktop-ci.yml"><img src="https://github.com/isaayan/DeskLink/actions/workflows/desktop-ci.yml/badge.svg?branch=main" alt="Tests"></a>
  <a href="https://github.com/isaayan/DeskLink/releases/latest"><img src="https://img.shields.io/github/v/release/isaayan/DeskLink?color=4B53E0" alt="Release"></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-4B53E0" alt="MIT"></a>
</p>

## Özellikler

| | |
| --- | --- |
| **Uzaktan erişim** | Mobil veriden ya da herhangi bir Wi-Fi'dan şifreli, doğrudan bağlantıyla bağlan. QR kod ya da linkle bir kez eşleş; önce aynı ağda olman gerekmez. |
| **Dosyalar** | Bilgisayarda unuttuğun dosyaları al, ara; telefondan ya da başka bir bilgisayardan dosya gönder. Ekran olmadan yalnızca dosyalar için bağlan. Hangi klasörlerin paylaşılacağını, telefonun neler yapabileceğini ve dosya boyutu sınırını sen seçersin. |
| **İstediğin yere gönder** | Göndermeden önce bilgisayardaki klasörü seç; örneğin fotoğraflar Resimler'e, PDF'ler iş klasörüne. Telefondan yeni klasör de açabilirsin. Gönderirken bir çubuk ne kadarının gittiğini gösterir. Başka bir yer seçmezsen gelen dosyalar Masaüstü'ndeki DeskLink klasörüne gider. |
| **Telefon yedeği** | Fotoğraf ve videoları her gün, hafta ya da ay bilgisayara yedekle; istersen yalnızca aynı Wi-Fi'dayken. Her telefonun ay ay ayrılmış kendi klasörü olur, hiçbir şey iki kez kopyalanmaz. Android uygulaması yeni fotoğrafları kendisi bulur; diğer telefonlarda sen seçersin. |
| **Telefondan telefona** | İki telefonu QR kodla bağla; dosya, fotoğraf, yazı ve linkleri iki yönde gönder. Her ağda çalışır, uçtan uca şifrelidir. Uygulamalar ve web uygulaması arasında çalıştığı için Android ile iPhone da paylaşabilir. |
| **Kendini günceller** | Yeni sürüm eskisinin üstüne kurulur; ayarların ve eşleşen telefonların kalır. Bilgisayar uygulaması hiçbir telefon bağlı değilken güncellenir, yeni sürüm açılmazsa kendiliğinden eskisine döner. İstersen kapatabilirsin. [Ayrıntılar](docs/UPDATES.tr.md). |
| **Hep hazır** | DeskLink bilgisayarla birlikte açılır, pencereyi kapatınca da sistem tepsisinde çalışmaya devam eder; telefon, sen hiçbir şey açmadan bağlanabilir. |
| **Onay sende** | Uzaktan gelen her bağlantı bilgisayarda onaylanır. Güvendiğin telefonlar, evde kimse yokken yalnızca dosyalar ya da her şey için bağlanabilir. |
| **Güç ve uyandırma** | Bilgisayarı kilitle, uyut, yeniden başlat ya da kapat; Wake-on-LAN ile yeniden aç. |
| **Sesle yaz** | Mikrofona dokun ve konuş; söylediklerin bilgisayarda imlecin olduğu yere yazılır, örneğin Claude'a bir mesaj. İstersen Enter'a da o basar. Tarayıcıdaki uygulamada https üzerinden çalışır; başka yerlerde klavyenin mikrofonunu kullan. |
| **Kontrol paneli** | İşlemci, bellek, disk, ağ ve ekran kartı yükü ile sıcaklıkları canlı; büyük bir saat ve medya, pencere ve düzenleme butonları. Kısayol, yazı ya da site için kendi butonlarını ekle. **Yalnızca panel** ile bağlanınca eski bir telefon masa paneline dönüşür; ekran hiç gönderilmez. |
| **İkinci ekran** | Bilgisayara ücretsiz bir sanal ekran ekle, telefonun onu ikinci ekran olarak göstersin. [Nasıl yapılır](docs/SECOND_SCREEN.tr.md). |
| **Dokunmatik veya touchpad** | Doğrudan ekrana dokun ya da telefonu dizüstü touchpad'i gibi kullan. 5 kata kadar yakınlaştır. |
| **Klavye ve kısayollar** | Yaz, kopyala, yapıştır; sekme ve pencere değiştir; sesi ve medyayı yönet. |
| **Sunum kumandası** | Büyük ileri ve geri düğmeleri, süre sayacı ve ekran karartma. |
| **Ortak pano** | Telefonla bilgisayar arasında metin taşı. |
| **PIN koruması** | PIN ağa hiç çıkmaz: aynı Wi-Fi'da da her şey uçtan uca şifrelidir (SPAKE2, ChaCha20, HMAC-SHA256). Yanlış PIN deneyen cihaz kilitlenir, yabancı web siteleri bağlanamaz. |
| **Kontrol sende** | Bilgisayardan yalnızca izlemeye geç veya bütün telefonları çıkar. |
| **Pil ve Wi-Fi tasarrufu** | Değişmeyen ekran yeniden gönderilmez. |
| **Üç dil** | Türkçe, İngilizce ve Almanca; açık veya koyu görünüm. |

<table>
  <tr>
    <td width="33%"><img src="website/images/panel-tr.webp" alt="Kontrol paneli"></td>
    <td width="33%"><img src="website/images/voice-tr.webp" alt="Sesle yaz"></td>
    <td width="33%"><img src="website/images/files-tr.webp" alt="Dosyalar"></td>
  </tr>
  <tr align="center"><td>Kontrol paneli</td><td>Sesle yaz</td><td>Dosyalar</td></tr>
</table>

## Desteklenen platformlar

| Cihaz | Destek |
| --- | --- |
| Windows | x64 ve ARM64 |
| macOS 12+ | Intel ve Apple silicon |
| Linux | x64 ve ARM64; yalnızca X11/Xorg, Wayland yok |
| Android | Uygulama (APK) veya tarayıcı |
| iPhone ve iPad | Tarayıcı; iPhone uygulaması App Store'a hazırlanıyor |

## Hızlı başlangıç

Sitede önce tıklayarak deneyebileceğin [adım adım bir kılavuz](https://isaayan.github.io/DeskLink/tr/#how) var.

1. DeskLink'i [Releases](https://github.com/isaayan/DeskLink/releases/latest) sayfasından indir veya [kaynaktan çalıştır](#kaynaktan-çalıştırma).
2. Bilgisayarında aç. Güvenlik duvarı sorarsa **özel ağlara** izin ver.
3. **Bağlan** sayfasında telefonun nerede olduğunu seç ve o QR kodu telefonun kamerasıyla ya da DeskLink uygulamasındaki **QR kodu tara** ile okut. Adresi ve PIN'i elle yazmak da olur.
   - **Aynı Wi-Fi**, telefon bilgisayarın Wi-Fi'ındayken çalışır. Pencere ağın adını da yazar.
   - **Uzaktan**, mobil veride, başka bir Wi-Fi'da ya da evde çalışır. Bir kez açman yeter; bilgisayar her bağlantı için onayını ister. [Nasıl çalıştığını ve bilgisayarı nasıl uzaktan açacağını](docs/REMOTE_ACCESS.tr.md) oku.
4. Sadece dosyalar ya da kontrol paneli mi lazım? Telefonda **Bağlan** yerine **Dosyalar** ya da **Panel** ile bağlan. Başka bir bilgisayardan **Ayarlar > Başka bir bilgisayara bağlan**'ı ya da [web uygulamasını](https://isaayan.github.io/DeskLink/app/) herhangi bir tarayıcıda aç.

Bilgisayarda her cihazın kendi ayarları var: tam kontrol, yalnızca izleme ya da yalnızca dosyalar; ve kimse yokken bağlanıp bağlanamayacağı. Dosya ayarlarında paylaşılan klasörleri, gelen dosyaların yerini, boyut sınırını ve programların reddedilip reddedilmeyeceğini seçersin. Sınırlar için [Dosyalar](docs/REMOTE_ACCESS.tr.md#dosyalar) bölümüne bak.

İndirmeler henüz imzalı olmadığı için Windows ve macOS ilk açılışta uyarı gösterebilir. Gizliliği ve kaldırmayı da anlatan [kod imzalama politikamızı](docs/CODE_SIGNING.tr.md) oku.

> [!IMPORTANT]
> Aynı Wi-Fi'da telefonun açtığı sayfa düz `http` ile gelir; o ağı kontrol eden biri sayfayı değiştirebilir. Bağlantının kendisi şifrelidir, ama güvenmediğin Wi-Fi'larda uygulamayı ya da **Uzaktan erişim**'i kullan. `8765` portunu internete açma.

## Nasıl kullanılır

Bağlanınca telefon bilgisayarın ekranını gösterir. Alttaki çubukta klavye, **Sesle**, **Panel**, dosyalar, pano ve güç düğmeleri vardır.

| Telefonda | Bilgisayarda |
| --- | --- |
| Dokun | Dokunduğun yere tıklar |
| Hızlıca iki kez dokun | Çift tıklar |
| Basılı tut ya da iki parmakla dokun | Sağ tıklar |
| Tek parmakla sürükle | Sürükler, yazı seçer ya da pencere taşır |
| İki parmağı aşağı, yukarı ya da yana kaydır | Kaydırır |
| İki parmakla yakınlaştır | Yakınlaştırır ve uzaklaştırır; yakınken parmaklarını kaydırarak etrafa bakarsın |

- **Çift tık:** aynı yere hızlıca iki kez dokun.
- **Yan çevirince:** telefonu yan çevirince ekran tüm yüksekliği kaplar, düğmeler yanda ince bir sütuna geçer. Göz düğmesi yalnızca bilgisayarın ekranını gösterir; köşedeki soluk düğmeye dokununca düğmeler geri gelir.
- **Dokunmatik ya da touchpad:** üstteki düğme modu değiştirir. Touchpad modunda parmağın imleci dizüstü touchpad'i gibi oynatır; sol, çift ve sağ tık düğmeleri çıkar.
- **Net görüntü:** hareket varken görüntü akıcı kalır. Ekran bir an durunca net bir kare gelir; küçük yazıları yakınlaştırınca okunur.
- **Klavye ve Sesle:** telefonun klavyesiyle yaz ya da **Sesle**'ye basıp konuş. Yazı bilgisayarda yazılır.
- **Panel:** canlı saat, işlemci, ekran kartı, bellek, disk ve ağ; medya, pencere ve kısayol düğmeleri. Kısayol, yazı ya da site için kendi düğmelerini ekleyebilirsin. Eski bir telefonu sadece panel olarak kullanmak için **Panel** ile bağlan; bilgisayar o zaman ekranı hiç yakalamaz.
- **Dosyalar:** paylaşılan klasörlere göz at, dosya indir, bilgisayara dosya ya da klasör gönder. **Nereye** satırı dosyaların gideceği klasörü seçer. Gelen dosyalar sadece kaydedilir, asla açılmaz ya da çalıştırılmaz. Bir klasörün orada görünmesi için bilgisayarda o klasöre "Telefon bu klasöre de dosya kaydedebilsin" işaretini koy.
- **Yedekleme:** Dosyalar'da **Yedekleme > Ayarla** ile ne sıklıkla yedekleneceğini seç. Yedekler Resimler > DeskLink Backup > telefon > ay klasörüne gider.
- **Ekranlar:** bilgisayarda birden fazla ekran varsa hangisini göreceğini seç. Telefon [ikinci ekran](docs/SECOND_SCREEN.tr.md) da olabilir.
- **Güç:** kilitle, uyut, yeniden başlat ya da kapat. Uyuyan bilgisayar Wake-on-LAN ile uyandırılabilir; [bilgisayarı uzaktan açma](docs/REMOTE_ACCESS.tr.md) bölümüne bak.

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

- DeskLink, telefon bağlantısı için `0.0.0.0:8765` üzerinde tüm ağ arayüzlerini dinler. Yönlendiricide port yönlendirmesi yapma; dışarıdan erişim için "Uzaktan erişim"i kullan, o hiçbir port açmaz.
- Aynı ağdaki bağlantı da uçtan uca şifrelidir: PIN ağa hiç gönderilmez. Telefon PIN'i bildiğini SPAKE2 ile kanıtlar, ekran, klavye ve dosyalar ChaCha20 ile şifrelenip HMAC-SHA256 ile mühürlenir. Ağı dinleyen biri ne PIN'i ne de görüntüyü görebilir; yanlış PIN denemeleri sayılır ve kilitlenir.
- Bu sayfa bilgisayardan `http` ile gelir. Ağına saldırgan girebiliyorsa (ör. herkese açık Wi-Fi) en güvenli yol uygulama ya da "Uzaktan erişim"dir.
- Telefondan gelen dosyalar yalnızca kaydedilir, asla açılmaz ya da çalıştırılmaz. Windows onları internetten indirilmiş gibi işaretler (çalıştırmadan önce SmartScreen uyarır), başlangıç klasörlerine de hiçbir şey yazılamaz.
- Telefon PIN'in kendisini değil, ondan türetilen bir anahtarı saklar.
- PIN bilgin Windows'ta `%LOCALAPPDATA%\DeskLink\config.json`, Linux'ta `~/.config/DeskLink/config.json`, macOS'ta `~/Library/Application Support/DeskLink/config.json` dosyasında saklanır; yapılandırma dosyaları `.gitignore` ile GitHub'a yüklenmez.

Güvenlik açığını [özel olarak bildir](SECURITY.md).

## Katkıda bulunma

Hata bildirimi, fikir ve pull request'ler memnuniyetle karşılanır. [CONTRIBUTING.md](CONTRIBUTING.md) ile başla.

## Destek ol

DeskLink ücretsiz ve öyle kalacak. İşine yaradıysa bana bir kahve ısmarlayabilir veya GitHub'da sponsor olabilirsin. Destekler kod imzalama sertifikalarına ve yeni özelliklere daha çok zaman ayırmaya gider.

<a href="https://buymeacoffee.com/isaayan"><img src="website/images/button-coffee-tr.png" height="48" alt="Bir kahve ısmarla"></a>
&nbsp;
<a href="https://github.com/sponsors/isaayan"><img src="website/images/button-sponsor-tr.png" height="48" alt="GitHub'da sponsor ol"></a>

## Lisans

DeskLink [MIT lisansı](LICENSE) ile yayınlanır. Ticari amaçla da dahil kullanabilir, değiştirebilir ve paylaşabilirsin; yeter ki telif notunu koru. Hiçbir garanti verilmez.
