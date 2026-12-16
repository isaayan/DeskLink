# Telefonu ikinci ekran yap

DeskLink bilgisayardaki her ekranı zaten gösterebiliyor. Telefonuna kendi ekranını vermek için bilgisayara sanal bir ekran ekle, sonra telefonda onu seç. Bilgisayar onu gerçek bir monitör gibi görür: pencereleri üstüne sürükle, telefonda gör ve dokunarak kullan.

En hızlısı aynı Wi-Fi'da çalışır; uzaktan da çalışır.

## Windows 10 ve 11

1. Ücretsiz ve açık kaynak [Virtual Display Driver](https://github.com/VirtualDrivers/Virtual-Display-Driver)'ı kur. Kurulum dosyaları SignPath ile imzalı. İki yol var:
   - [sürümler sayfasından](https://github.com/VirtualDrivers/Virtual-Display-Driver/releases/latest) kurulum dosyasını indir, ya da
   - bir terminalde şunu çalıştır:

     ```powershell
     winget install --id=VirtualDrivers.Virtual-Display-Driver -e
     ```

   İkisi de DeskLink'te **Ayarlar > Telefonu ikinci ekran yap** bölümünde var.
2. Windows'ta **Ayarlar > Sistem > Ekran**'ı aç. Yeni ekran orada; **Bu ekranları genişlet**'i seç ve çözünürlüğünü ayarla. Yan tutulan bir telefon için 1920 x 1080 ya da 2400 x 1080 iyi olur.
3. Telefonda DeskLink ile bağlan, hızlı kontrollerdeki ekran düğmesine (**Ekran 1**) dokun ve yeni ekranı seç.

Sonradan kaldırmak için Virtual Display Driver'ı **Ayarlar > Uygulamalar**'dan kaldır.

## macOS

1. Ücretsiz [BetterDisplay](https://github.com/waydabber/BetterDisplay) uygulamasını kur ve içinde yeni bir sanal ekran oluştur.
2. **Sistem Ayarları > Ekranlar**'da onu ana ekranının yanına yerleştir.
3. Telefonda ekran düğmesine dokun ve yeni ekranı seç.

## Linux

Sanal ekran ekleme yolu masaüstüne ve ekran kartı sürücüsüne göre değişir:

- **Intel ekran kartlı X11:** `xrandr` çoğu zaman bir `VIRTUAL1` çıkışı gösterir. Ona bir mod ekleyip aç; örneğin `xrandr --newmode`, `--addmode VIRTUAL1` ve `--output VIRTUAL1 --mode ... --right-of ...`.
- **Diğer kurulumlar:** [EVDI](https://github.com/DisplayLink/evdi) çekirdek modülü birçok sistemde sanal ekran ekler.

Sonra telefonda ekran düğmesinden yeni ekranı seç.

## Bilmen gerekenler

- DeskLink ekranı yalnızca gösterir; ekranı yukarıdaki sürücü ya da uygulama oluşturur. DeskLink kendi başına sürücü kurmaz.
- Yalnızca izleme izni olan telefon ikinci ekranı görür ama kullanamaz.
