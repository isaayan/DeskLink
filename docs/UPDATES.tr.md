# Güncellemeler

[English](UPDATES.md) | **Türkçe**

DeskLink 3.6.0'dan itibaren kendini günceller. 3.5.1 ve öncesi bunu yapamaz: 3.6.0'ı bir kez elle üstüne kur. Android'de uygulamayı silmeden yeni APK'yı açman yeterli.

| Cihaz | Ne olur | Kapatmak için |
| --- | --- | --- |
| Windows, Linux | Yeni sürümü indirir; pencere kapalıyken ve üç dakikadır hiçbir telefon bağlı değilken kurar. | **Ayarlar > Güncellemeler** |
| macOS | Haber verir, tek tıkla kurar. macOS, Ekran Kaydı ve Erişilebilirlik iznini uygulamanın imzasına bağlar; DeskLink'in Apple imzası olmadığı sürece güncellemeden sonra ikisini yeniden isteyebilir. İmzalı sürümler Windows'taki gibi güncellenir. | **Ayarlar > Güncellemeler** |
| Android 12 ve üstü | Wi-Fi'dayken indirir, uygulamadan çıkınca kurar. Android bir kez DeskLink'in uygulama yüklemesine izin verip vermediğini sorar. | Bağlantı ekranının altı |
| Daha eski Android | Wi-Fi'dayken indirir; **Güncelle**'ye dokunup onaylarsın. | Bağlantı ekranının altı |
| iPhone | Güncellemeleri App Store kurar. DeskLink yalnızca yeni sürüm çıktığını söyler. | App Store ayarları |
| Web uygulaması | Her zaman en yeni sürümdür. | |

Ayarların ve eşleşen telefonların kalır.

## Neler denetlenir

- Dosyalar yalnızca DeskLink'in GitHub yayınlarından, HTTPS ile iner.
- Paket ancak SHA-256 değeri tutarsa kullanılır. Bilgisayar uygulaması, yayındaki `SHA256SUMS.txt` ile GitHub'ın gösterdiği değeri karşılaştırır; ikisi de aynı olmalı.
- Android, yüklü uygulamayla aynı anahtarla imzalanmamış güncellemeyi reddeder.
- Bilgisayar uygulaması imzalandıktan sonra yalnızca aynı yayıncının imzaladığı güncellemeleri kabul eder. O zamana kadar bu denetimler dosyanın GitHub yayınındaki dosya olduğunu gösterir, kimin derlediğini göstermez.

## Bir şey ters giderse

Eski sürüm, yenisi açılana kadar bekler. Yeni sürüm iki dakika içinde açılmazsa eskisi yerine konur ve yeniden açılır; o sürüm kendiliğinden bir daha denenmez.

DeskLink kendi klasörüne yazamıyorsa ya da Linux'ta DeskLink klasöründe başka dosyaların varsa klasöre dokunmaz, indirme sayfasının linkini gösterir. Mac'te önce DeskLink'i Uygulamalar'a taşı; macOS yeni indirilen uygulamaları salt okunur bir kopyadan çalıştırır.
