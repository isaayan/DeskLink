# Contributing

Thanks for wanting to help DeskLink. Bug reports, ideas, tests, documentation and code are all welcome, in English or Turkish.

## How to contribute

1. Press **Fork** on GitHub to copy the project to your account.
2. Clone your copy and create a branch:

   ```bash
   git clone https://github.com/YOUR_USERNAME/DeskLink.git
   cd DeskLink
   git switch -c my-change
   ```

3. Make your change, test it, commit it and push it with `git push -u origin my-change`.
4. On GitHub, press **Compare & pull request**.
5. The automatic tests run and the maintainer reviews your change. Once it is merged, it is part of `main`.

## Development setup

- The desktop app needs Python 3.10 or later.
- The Android app needs Node.js 22 and JDK 21.
- Test platform-specific behavior and permissions on that platform.

On Windows, `scripts/windows/Kurulum.bat` creates the virtual environment and installs the Python dependencies. On macOS or Linux:

```bash
cd pc-server
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt -r build-requirements.txt -r test-requirements.txt
python -m unittest discover -s tests -v
```

For Android changes:

```bash
cd android-app
npm ci
npm run cap:sync
```

## Pull requests

1. Keep each change small and focused on one goal.
2. Run the related tests. If the interface or a platform behavior changes, say so in the description.
3. For changes people can see, update the README and, if needed, the phone and desktop translations.
4. In the description, explain the problem, your fix and how you checked it.

## Privacy and secrets

Never add these to the repository, a pull request or an issue: `config.json` files (they contain the PIN), `.env` files, signing certificates, private keys, Android keystores or passwords. Release signing values live only in the repository's secrets and variables.

If you think you found a security problem, follow the [security policy](SECURITY.md) instead of opening a public issue.

By contributing, you agree that your work is released under the [MIT license](LICENSE) and that you follow the [code of conduct](CODE_OF_CONDUCT.md).

---

# Katkıda bulunma

DeskLink'e yardım etmek istediğin için teşekkürler. Hata bildirimleri, fikirler, testler, belgeler ve kod memnuniyetle karşılanır; Türkçe ya da İngilizce yazabilirsin.

## Nasıl katkı verilir?

1. GitHub'da **Fork** ile projeyi kendi hesabına kopyala.
2. Kopyanı indir ve yeni bir dal aç:

   ```bash
   git clone https://github.com/KULLANICI_ADIN/DeskLink.git
   cd DeskLink
   git switch -c degisikligim
   ```

3. Değişikliğini yap, test et, commit'le ve `git push -u origin degisikligim` ile gönder.
4. GitHub'da **Compare & pull request** düğmesine bas.
5. Otomatik testler çalışır, proje sahibi inceler. Birleştirildiğinde değişikliğin `main` dalına girer.

## Geliştirme ortamı

- Masaüstü uygulaması için Python 3.10 veya üzeri gerekir.
- Android uygulaması için Node.js 22 ve JDK 21 gerekir.
- Bir platforma özgü davranışı ve izinleri o platformda test et.

Windows'ta `scripts/windows/Kurulum.bat` sanal ortamı ve Python bağımlılıklarını hazırlar. macOS ve Linux komutları yukarıdaki İngilizce bölümle aynıdır.

## Pull request

1. Değişikliği küçük ve tek bir amaca odaklı tut.
2. İlgili testleri çalıştır. Arayüz ya da platform davranışı değiştiyse açıklamada belirt.
3. Kullanıcının göreceği değişikliklerde README'yi ve gerekiyorsa telefon ve masaüstü çevirilerini güncelle.
4. Açıklamada sorunu, çözümünü ve nasıl doğruladığını yaz.

## Gizlilik ve sırlar

Şunları asla depoya, pull request'e ya da issue'ya ekleme: `config.json` dosyaları (PIN içerir), `.env` dosyaları, imzalama sertifikaları, özel anahtarlar, Android keystore dosyaları ya da parolalar. Yayın imzalama değerleri yalnızca deponun secrets ve variables bölümünde durur.

Bir güvenlik açığı bulduğunu düşünüyorsan herkese açık issue yerine [güvenlik politikasını](SECURITY.md) izle.

Katkı vererek çalışmanın [MIT lisansı](LICENSE) ile yayınlanmasını ve [davranış kurallarına](CODE_OF_CONDUCT.md) uymayı kabul etmiş olursun.
