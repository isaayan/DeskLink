# Katkıda Bulunma

DeskLink'e katkı vermek istediğin için teşekkürler. Hata bildirimleri, testler, dokümantasyon ve kod iyileştirmeleri memnuniyetle karşılanır.

## Nasıl katkı verilir?

1. GitHub'da **Fork** ile projeyi kendi hesabına kopyala.
2. Kopyanı indir ve yeni bir dal aç:

   ```bash
   git clone https://github.com/KULLANICI_ADIN/DeskLink.git
   cd DeskLink
   git switch -c yeni-ozellik
   ```

3. Değişikliğini yap, test et, commit'le ve `git push -u origin yeni-ozellik` ile gönder.
4. GitHub'da **Compare & pull request** düğmesine bas.
5. Otomatik testler çalışır, proje sahibi inceler. Kabul edilip birleştirildiğinde `main` dalındaki kod güncellenir.

**English:** Fork the repository, create a branch, test your change, push it and open a pull request against `main`. The maintainer reviews and merges it. Issues and pull requests in English are welcome.

## Geliştirme ortamı

- Masaüstü sunucusu için Python 3.10 veya üzeri gerekir.
- Android uygulaması için Node.js 22 ve JDK 21 gerekir.
- İşletim sistemine özgü paketleri ve izinleri yerel platformunda test et.

Windows'ta `scripts/windows/Kurulum.bat` sanal ortamı ve Python bağımlılıklarını hazırlar. macOS veya Linux'ta:

```bash
cd pc-server
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt -r build-requirements.txt -r test-requirements.txt
python -m unittest discover -s tests -v
```

Android değişiklikleri için:

```bash
cd android-app
npm ci
npm run cap:sync
```

## Pull request

1. Değişikliği küçük ve tek bir amaca odaklı tut.
2. İlgili testleri çalıştır; arayüz veya platform davranışı değiştiyse bunu PR açıklamasında belirt.
3. Kullanıcıya görünen değişikliklerde README'yi ve gerekiyorsa mobil/masaüstü çevirilerini güncelle.
4. PR'da sorunu, yapılan çözümü ve doğrulama adımlarını açıkla.

## Gizlilik ve sırlar

PIN içeren `pc-server/config.json`, `.env` dosyaları, imzalama sertifikaları, özel anahtarlar, Android keystore dosyaları ve parolalar repoya eklenmemelidir. Bunları PR'a veya issue'ya ekleme. Yayın imzalama değerleri yalnızca GitHub repository secrets/variables içinde tutulmalıdır.

Güvenlik açığı şüphesi varsa ayrıntıları herkese açık issue yerine depo ayarlarında etkinleştirilmiş özel güvenlik bildirim kanalından ilet.
