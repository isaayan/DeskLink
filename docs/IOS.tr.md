# iPhone uygulamasını yayınlama

iPhone uygulaması `android-app/ios` klasöründe. Android'deki web uygulamasının aynısı, Capacitor ile paketleniyor. GitHub her değişiklikte uygulamayı bir Mac'te derliyor (**Build DeskLink iPhone app**); normal bir sürüm için Xcode'a ihtiyacın yok.

## Bir kerelik kurulum

1. **App ID.** [Certificates, Identifiers & Profiles](https://developer.apple.com/account/resources/identifiers/list) sayfasında `com.desklink.remote` paket kimliğiyle bir App ID ekle. Bu kimlik alınmışsa başka bir tane seç; `android-app/ios/App/App.xcodeproj/project.pbxproj` içindeki `PRODUCT_BUNDLE_IDENTIFIER` ile `android-app/capacitor.config.json` içindeki `appId`'yi değiştir.
2. **Uygulama kaydı.** [App Store Connect](https://appstoreconnect.apple.com)'te **Apps > New App**: platform iOS, ad DeskLink, yukarıdaki paket kimliği, SKU `desklink`.
3. **API anahtarı.** App Store Connect'te **Users and Access > Integrations > App Store Connect API** bölümünde **Admin** rolüyle bir anahtar oluştur (derleme, imza sertifikalarını oluşturmak için buna ihtiyaç duyar). `.p8` dosyasını indir; Apple bunu yalnızca bir kez gösterir.
4. **GitHub gizli değerleri.** Depoda **Settings > Secrets and variables > Actions** bölümüne şunları ekle:

   | Ad | Değer |
   | --- | --- |
   | `APPLE_TEAM_ID` | 10 karakterlik Team ID (Membership details) |
   | `ASC_KEY_ID` | Anahtarın ID'si |
   | `ASC_ISSUER_ID` | Anahtarların üstünde yazan Issuer ID |
   | `ASC_KEY_P8_BASE64` | `.p8` dosyasının base64 hali |

   Windows'ta base64 değerini panoya kopyalamak için:

   ```powershell
   [Convert]::ToBase64String([IO.File]::ReadAllBytes("AuthKey_XXXXXXXXXX.p8")) | Set-Clipboard
   ```

   Mac'te: `base64 -i AuthKey_XXXXXXXXXX.p8 | pbcopy`. Anahtarı asla depoya koyma ya da başka bir yere yapıştırma.

## Her sürümde

`v*` etiketi gönderilince uygulama derlenir, imzalanır ve TestFlight'a yüklenir. Elle de başlatabilirsin: **Actions > Build DeskLink iPhone app > Run workflow**, sonra **Upload to TestFlight** kutusunu işaretle.

Sonra App Store Connect'te:

1. TestFlight'tan kendi iPhone'unda dene.
2. Mağaza sayfasını doldur: açıklama, anahtar kelimeler, destek adresi (`https://github.com/isaayan/DeskLink/issues`), gizlilik politikası adresi (`https://github.com/isaayan/DeskLink/blob/main/docs/CODE_SIGNING.tr.md`), ekran görüntüleri (6,9" ve 13" iPad).
3. **Yaş sınırı:** uygulamanın yaptığına göre yanıtla. Bağlanan iki telefon birbirine yazı ve dosya gönderebilir; mesajlaşma ve paylaşılan içerik sorularını dikkatli oku.
4. **App Privacy:** DeskLink hiçbir veri toplamaz. Telefondan, kullanıcının kendi bilgisayarı ya da bağlandığı telefon dışında hiçbir yere bir şey gitmez.
5. **Şifreleme (export compliance):** uygulama, kullanıcının kendi bilgisayarına giden bağlantıyı standart algoritmalarla şifreler. Uygulama Apple'ınkinin yanında kendi standart şifrelemesini de kullanır; "yalnızca sistemin şifrelemesi" deme. App Store Connect ne istiyorsa onu izle; Fransa için ayrı bir soru var.
6. **İnceleyiciye not:** uygulamanın inceleyicinin kendi bilgisayarını kontrol ettiğini, **Başka bir telefona bağlan** bölümünün bilgisayar olmadan web uygulamasıyla denenebildiğini anlat; ücretsiz masaüstü indirmesini ve [canlı demoyu](https://isaayan.github.io/DeskLink/tr/#demo) ekle, gerçek bir bağlantının kısa bir ekran kaydını iliştir.
7. **AB tüccar durumu:** uygulama AB'de görünmeden önce Apple bunu sorar. Açıklamasını okuyup kendi durumuna göre yanıtla.
8. İncelemeye gönder.

## Uygulamanın kullanabildiği izinler

| İzin | Neden |
| --- | --- |
| Yerel ağ | Aynı Wi-Fi'daki bilgisayara ulaşmak |
| Kamera | DeskLink penceresindeki QR kodu okumak |
| Mikrofon ve konuşma | **Sesle**: konuşarak bilgisayarda yazmak |
| Fotoğraflar | Kullanıcının seçtiği fotoğraf ve videoları göndermek |

İndirilen dosyalar Dosyalar uygulamasında **iPhone'umda > DeskLink > Downloads** altına kaydedilir.
