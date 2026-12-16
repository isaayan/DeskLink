# Yeni sürüm yayımlama

[English](RELEASING.md) | **Türkçe**

Depo yöneticileri `v2.1.0` gibi `v*` biçimli bir Git tag'ini push ederek yeni Release oluşturabilir. GitHub Actions x64 ve ARM64 hedefleri için derleme ve test yapar, paketleri ve SHA-256 listesini Release'e yükler. Linux'ta yalnızca X11/Xorg desteklenir; Wayland için yerel paket sunulmaz.

## Paket imzaları ve güven uyarıları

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

## Uzaktan erişim için aracı sunucu

Aracı sunucu sürüm iş akışının parçası değildir. Bir kez, sonra yalnızca `relay/` değiştiğinde [relay/README.md](../relay/README.md) dosyasındaki gibi `npx wrangler deploy` ile yayımla. Adresi `pc-server/remote.py` ve `mobile-web/transport.js` dosyalarındaki `DEFAULT_RELAY` ile aynı olmalı. `/app/` adresindeki telefon uygulaması, web sitesiyle birlikte Pages iş akışıyla yayımlanır.

## Yayın herkese kendiliğinden gider

Yüklü uygulamalar kendilerini en son yayından günceller. Bu yüzden dosya adları ve `SHA256SUMS.txt` aynı kalmalı. Bütün dosyalar yüklenene kadar yayın taslak olarak bekler. Hatalı bir yayın saatler içinde herkese ulaşır; düzeltmek için daha yüksek numaralı yeni bir sürüm çıkar, çünkü uygulamalar daha düşük bir sürüme dönmez. Bkz. [Güncellemeler](UPDATES.tr.md).
