# DeskLink

[English](README.md) | **Türkçe**

**Süre sınırı ve kapanma olmadan, tamamen ev Wi-Fi ağı üzerinden bilgisayarını telefonundan kontrol et.**

![Platform](https://img.shields.io/badge/Platform-Windows%20%7C%20macOS%20%7C%20Linux%20%7C%20Android%20%7C%20Mobile%20Web-4F46E5?style=flat-square)
![Backend](https://img.shields.io/badge/Backend-Python%20%7C%20FastAPI%20%7C%20WebSocket-10B981?style=flat-square)
![Mobile](https://img.shields.io/badge/Android-Capacitor%207-38BDF8?style=flat-square)
![License](https://img.shields.io/badge/License-MIT-6366F1?style=flat-square)

DeskLink, AnyDesk veya TeamViewer gibi uygulamalardaki **oturum süresi kısıtlaması, reklam veya bulut gecikmesi olmadan**, aynı yerel ağ (LAN/Wi-Fi) içindeki Windows, macOS veya X11 oturumlu Linux bilgisayarını telefonundan canlı olarak görmeni ve kontrol etmeni sağlayan açık kaynaklı uzaktan masaüstü uygulamasıdır.

Katkıda bulunmak için [CONTRIBUTING.md](CONTRIBUTING.md) dosyasına göz at. Kişisel PIN, imzalama sertifikası veya başka bir gizli bilgiyi repoya ya da issue'lara ekleme.

---

## Öne Çıkan Özellikler

- **Sıfır Limit & Sınırsız Oturum:** Harici sunucu, hesap veya zaman aşımı yoktur. Telefon ekranı kapansa bile açtığında otomatik yeniden bağlanır.
- **Ultra Düşük Gecikme (`ms`):** Kalıcı `mss` ekran yakalama, 4:2:0 JPEG sıkıştırma, `<canvas>` (`createImageBitmap`) donanım hızlandırmalı çizim ve ACK tabanlı akış kontrolü ile kare birikmesi yaşanmaz.
- **İki Kontrol Modu & Görünür İmleç:**
  - **Dokunmatik Mod:** Ekranda dokunduğun noktaya direkt tıkla, çift dokunma = çift tık, uzun basma = sağ tık, 2 parmak = kaydırma, iki parmağı açarak 5 kata kadar yakınlaştırma.
  - **Touchpad Modu:** Telefonu laptop touchpad'i gibi kullan; WebSocket üzerinden anlık senkronize olan yüksek kontrastlı **SVG fare imleci katmanı** ile imlecin konumunu 0 ms hissiyle gör.
- **Yenilenen Görsel Dil:** Masaüstü, Android, PWA ve mobil arayüzde eşleşen DeskLink logosu; Windows Görev Yöneticisi'nde logolu `DeskLink Remote Desktop` uygulaması görünür.
- **Modern Arayüz & Koyu / Açık Mod:** Cam efektli üst çubuk, yatay tam ekran desteği ve tek dokunuşla gizlenebilir HUD.
- **Üç Dil & Yenilenen Masaüstü:** Mobil arayüz ve masaüstü başlatıcısı Türkçe, İngilizce ve Almanca kullanılabilir. Mobilde dil bağlantı ekranından veya bağlıyken ayarlardan değiştirilebilir.
- **Kolay Kurulum ve Durum Takibi:** Masaüstü başlatıcısı sunucu bağlantısını, bağlı telefonları ve QR kodu gösterir; PIN kopyalanabilir, yenilenebilir ve akış kalitesi seçilebilir. Kurulum betiği bozuk sanal ortamı ve eksik paketleri onarır.
- **Kolay Erişim Araçları:** Alt çubukta klavye, site açma ve yeni sekme kısayolları önde; sekme/pencere gezinme, adres çubuğu, geri ve yenile komutları genişletilebilir ek araçlarda. PIN alanında güvenli göster/gizle düğmesi bulunur.
- **Platforma Özel Kontrol:** Windows `SendInput` ve macOS CoreGraphics yerel fare/klavye olaylarını kullanır; macOS'ta Windows kısayolları uygun olduğunda Command kısayollarına eşlenir.
- **Linux X11 Desteği:** Linux'ta fare/klavye kontrolü X11/Xorg oturumlarında `pynput` ile çalışır. Wayland şu an desteklenmez; XWayland açık olsa da giriş denetimi garanti edilmez.
- **Ortak Pano:** Telefonla bilgisayar arasında metin taşı; kopyaladığın bağlantı, kod veya notu iki yöne gönder.
- **Sunum Kumandası:** Dev ileri/geri düğmeleri, süre sayacı ve ekran karartma ile slaytları telefondan yönet.
- **Yalnızca İzleme & Telefonları Çıkar:** Bilgisayardan tek tıkla kontrolü kapat (görüntü devam eder) veya bağlı tüm telefonları çıkar.
- **Pil ve Wi-Fi Tasarrufu:** Ekran değişmediğinde aynı kare yeniden gönderilmez.
- **QR Kod & PIN Güvenliği:** Art arda yanlış PIN giren cihaz giderek uzayan sürelerle kilitlenir, yabancı web siteleri bağlanamaz. Masaüstü başlatıcısında yerel IP, 4–8 haneli değiştirilebilir PIN ve anında bağlanmak için QR kod yer alır.
- **Otomatik Android APK Derleme:** GitHub Actions iş akışı ile Android Studio kurmadan bulutta otomatik `.apk` oluşturabilirsin.

---

## Proje Yapısı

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
├── .github/workflows/
│   ├── desktop-ci.yml          # Windows/macOS/Linux Python testleri
│   ├── release.yml             # Etiketle çoklu platform paket ve GitHub Release
│   └── build-apk.yml           # Android APK derleme iş akışı
├── scripts/windows/            # Windows kurulum ve derleme betikleri
├── pc-server/Build-DeskLink-Mac.sh # macOS .app paketi oluşturur (Mac'te)
├── pc-server/Build-DeskLink-Linux.sh # Linux X11 paketi oluşturur (Linux'ta)
└── Baslat.bat                  # Windows tek tık başlatıcı
```

---

## Kurulum ve Kullanım

### 1. Bilgisayar (Windows)
> Gereksinim: **Python 3.10+**

1. Depoyu bilgisayarına indir veya klonla:
   ```bash
   git clone https://github.com/isaayan/DeskLink.git
   cd DeskLink
   ```
2. **`Baslat.bat`** dosyasına çift tıkla. Eksik ortam veya paket varsa kurulum otomatik başlatılır.
3. `Baslat.bat` ilk çalıştırmada logolu `DeskLink.exe` uygulamasını oluşturur; sonraki açılışlarda kaynak dosyalarda değişiklik yoksa doğrudan açar, varsa güncel uygulamayı yeniden derler. Paketleme için ilk derlemede internet bağlantısı gerekir.
4. Windows Güvenlik Duvarı uyarı verirse **"Özel ağlar (Ev)"** seçeneğine izin ver.

### 2. Bilgisayar (macOS)
> Gereksinim: macOS 12+, Python 3.10+ (Tk desteği olan resmi Python kurulumu önerilir).

1. Depoyu Mac'e indir/klonla ve Terminal'de proje klasörüne geç.
2. Bağımlılıkları kurup masaüstü uygulamasını kaynak koddan çalıştır:
   ```bash
   cd pc-server
   python3 -m venv .venv
   source .venv/bin/activate
   python -m pip install -r requirements.txt -r build-requirements.txt
   python desktop_app.py
   ```
3. Ekran görüntüsü için **System Settings > Privacy & Security > Screen Recording**, fare/klavye kontrolü için **Accessibility** iznini DeskLink'e (kaynak çalıştırmada Terminal/Python'a) ver. İzinlerden sonra uygulamayı kapatıp yeniden aç.
4. İsteğe bağlı, imzasız yerel `.app` üretmek için proje kökünden `bash pc-server/Build-DeskLink-Mac.sh` çalıştır; çıktı `pc-server/dist-macos/DeskLink.app` olur. İlk açılışta Finder'da uygulamaya Control-tıkla ve **Open** seç.
5. Mac ve telefon aynı Wi-Fi ağında olmalı. QR kodu okut; Mac güvenlik duvarı gelen yerel bağlantı izni isterse onayla.

**Mac testi:** macOS GitHub Actions iş akışı Python testlerini çalıştırır; Release iş akışı Intel ve Apple Silicon için `.app` paketler. Gerçek ekran yakalama ve fare/klavye kontrolü için yukarıdaki gizlilik izinleri verilmiş fiziksel bir Mac'te uygulamayı açıp telefondan bağlanarak test et; GitHub derlemesi bu izinleri otomatik doğrulayamaz.

### 3. Bilgisayar (Linux)
> Gereksinim: 64-bit Linux, Python 3.10+ ve X11/Xorg masaüstü oturumu. Wayland oturumları desteklenmez.

Kaynak koddan çalıştır:
```bash
cd pc-server
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt -r build-requirements.txt
python desktop_app.py
```

İsteğe bağlı yerel paket için Linux bilgisayarda proje kökünden `bash pc-server/Build-DeskLink-Linux.sh` çalıştır; `pc-server/dist-linux/DeskLink-Linux-x64.tar.gz` (ARM64'te `...-arm64.tar.gz`) oluşur. Paket açıldıktan sonra `DeskLink/DeskLink` uygulamasını başlat. Ortak pano için `xclip` veya `xsel`, Linux dağıtımına göre `python3-tk`, X11 çalışma kitaplıkları ve ekran yakalama izinleri gerekebilir.

### GitHub Releases'tan indirme

GitHub'daki **Releases** bölümünden platformuna uygun dosyayı indir:
- Windows x64: `DeskLink-Windows-x64.exe` (tek dosya)
- Windows ARM64: `DeskLink-Windows-arm64.exe` (ARM tabanlı Windows cihazlar için)
- macOS Apple Silicon / Intel: `DeskLink-macOS-arm64.zip` veya `DeskLink-macOS-x64.zip`
- Linux x64 / ARM64: `DeskLink-Linux-x64.tar.gz` veya `DeskLink-Linux-arm64.tar.gz` (X11/Xorg)
- Android: `DeskLink-Android.apk` (test/debug imzalı, Android'de sideload gerekir; kalıcı dağıtım ve sorunsuz sürüm yükseltmeleri için kendi release anahtarınla imzala)
- `SHA256SUMS.txt`, indirilen paketlerin bütünlüğünü doğrulamak içindir.

Gerekli SignPath ve Apple Developer kimlik bilgileri GitHub Secrets/Variables'a eklendikten sonra Windows Release dosyaları imzalanır, macOS paketleri Apple Developer ID ile imzalanıp notarize edilir. Yerel, imzasız derlemelerde ilk açılışta Windows veya Gatekeeper uyarısı görülebilir. Paketi yalnızca projenin resmi GitHub deposundan indir.

Depo yöneticileri `v2.1.0` gibi `v*` biçimli bir Git tag'ini push ederek yeni Release oluşturabilir. GitHub Actions x64 ve ARM64 hedefleri için derleme ve test yapar, paketleri ve SHA-256 listesini Release'e yükler. Linux'ta yalnızca X11/Xorg desteklenir; Wayland için yerel paket sunulmaz.

### Masaüstü paketlerinde yayıncı imzası ve güven uyarıları

Windows ve macOS Release iş akışları imza doğrulanmadan paket yayımlamaz:

- **Windows:** Açık kaynak projeler için ücretsiz [SignPath Foundation](https://signpath.org/) başvurusu yap. Onaydan sonra SignPath'te DeskLink projesi, `.exe` dosyasını içeren ZIP artifact yapılandırması ve imzalama politikası oluştur. GitHub deposunda `SIGNPATH_API_TOKEN` secret'ını; `SIGNPATH_ORGANIZATION_ID`, `SIGNPATH_PROJECT_SLUG`, `SIGNPATH_SIGNING_POLICY_SLUG` ve `SIGNPATH_ARTIFACT_CONFIGURATION_SLUG` değişkenlerini tanımla. Workflow imzalı EXE'nin Authenticode imzasını yayımdan önce doğrular.
- **macOS:** Apple Developer Program üyeliği ve **Developer ID Application** sertifikası gerekir. Sertifikayı `.p12` olarak dışa aktar, Apple hesabında app-specific password oluştur ve GitHub secrets olarak `APPLE_DEVELOPER_ID_P12_BASE64`, `APPLE_DEVELOPER_ID_P12_PASSWORD`, `APPLE_ID`, `APPLE_APP_SPECIFIC_PASSWORD`, `APPLE_TEAM_ID` değerlerini tanımla. Workflow geçici keychain kullanır, uygulamayı hardened runtime ile imzalar, Apple `notarytool` ile notarize eder ve bileti pakete ekler. Özel anahtarları kaynak koduna veya sohbete koyma.
- **Android:** Güncellemelerin eski sürümün üzerine kurulabilmesi için her sürüm aynı anahtarla imzalanmalıdır. Anahtarı bir kez oluştur ve **yedekle** (kaybolursa kullanıcılar uygulamayı silip yeniden kurmak zorunda kalır):
  ```bash
  keytool -genkeypair -v -keystore desklink-release.jks -alias desklink -keyalg RSA -keysize 4096 -validity 10000
  ```
  Dosyanın base64 hâlini `ANDROID_KEYSTORE_BASE64`, diğer bilgileri `ANDROID_KEYSTORE_PASSWORD`, `ANDROID_KEY_ALIAS`, `ANDROID_KEY_PASSWORD` secret'larına ekle. Eklenmezse Release durur; `ALLOW_UNSIGNED_RELEASE` açıksa `DeskLink-Android-debug.apk` yayımlanır.
- **İmza gelene kadar yayımlamak:** Depo ayarlarında **Secrets and variables > Actions > Variables** bölümüne `ALLOW_UNSIGNED_RELEASE` = `true` ekle. Dosyalar `-unsigned` adıyla yayımlanır; Windows SmartScreen ve macOS Gatekeeper uyarı gösterir.
- Bu değişken yoksa ve imzalama bilgileri eksikse veya imza/notarizasyon başarısızsa Release durur; imzasız masaüstü paketleri yayımlanmaz. Linux arşivleri SHA-256 manifestiyle yayımlanır.

İmza, dosyanın yayımlayıcısını ve bütünlüğünü doğrular; her antivirüsün uyarı vermeyeceğini garanti etmez. Windows SmartScreen yeni dosyalarda imzalı olsa bile itibar oluşana kadar uyarı gösterebilir. PyInstaller'ın Windows paketlerinde UPX kapalıdır; bu, paketleme kaynaklı sezgisel yanlış pozitif riskini azaltır ama tamamen ortadan kaldırmaz.

İşletim sisteminin gösterdiği yayıncı adı sertifikadaki doğrulanmış kimliktir; ürün adıyla aynı olmak zorunda değildir. SignPath Foundation imzasında imzalayan kuruluş SignPath Foundation olarak görünebilir. Yayıncıda kendi yasal kişi/kurum adının görünmesi için o adla doğrulanmış bir kod imzalama sertifikası gerekir.

### 4. Telefon (Android / Mobil Tarayıcı)

#### Yöntem A — Kurulumsuz Anında Bağlantı (QR Kod / PWA)
1. Telefonunun bilgisayarla **aynı Wi-Fi ağına** bağlı olduğundan emin ol.
2. Bilgisayardaki DeskLink penceresinde çıkan **QR kodu kameranla okut** (veya tarayıcıya `http://<BILGISAYAR-IP>:8765` yaz).
3. İstersen tarayıcı menüsünden **"Ana ekrana ekle"** diyerek tam ekran uygulama gibi kullanabilirsin.

#### Yöntem B — Android APK Kurulumu
- **GitHub Actions ile (Önerilen — Android Studio gerekmez):**
  1. Bu repoyu kendi hesabına kopyala (**Fork**) ve **Actions** sekmesinde iş akışlarını etkinleştir.
  2. GitHub'da **Actions** sekmesine gir → **`Build DeskLink Android APK`** iş akışının tamamlanmasını bekle (veya *Run workflow* butonuna bas).
  3. Sayfanın altındaki **Artifacts** bölümünden **`DeskLink-Android-APK`** dosyasını indirip telefonuna kur.
- **Android Studio ile (Yerel):**
  1. Node.js 22+ ve JDK 21 kur.
  2. Proje kökünde `cd android-app`, ardından `npm ci` ve `npm run cap:sync` çalıştır.
  3. `android-app/android` klasörünü Android Studio ile aç.
  4. `Build > Build Bundle(s) / APK(s) > Build APK(s)` ile `.apk` dosyasını oluştur.

---

## Güvenlik Notu
- DeskLink, telefon bağlantısı için `0.0.0.0:8765` üzerinde tüm ağ arayüzlerini dinler. Yalnızca güvendiğin yerel ağda kullan; yönlendiricide port yönlendirmesi yapma ve internetten erişime açma. Bağlantı HTTP/WebSocket üzerinden şifrelenmez.
- PIN bilginiz Windows'ta `pc-server/config.json` (paketlenmiş uygulamada EXE'nin yanında), macOS'ta `~/Library/Application Support/DeskLink/config.json` dosyasında saklanır; yapılandırma dosyaları `.gitignore` ile GitHub'a yüklenmez.

## Lisans
Bu proje [MIT Lisansı](LICENSE) ile lisanslanmıştır.
