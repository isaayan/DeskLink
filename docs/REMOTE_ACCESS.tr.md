# Her yerden erişim, dosyalar ve bilgisayarı uzaktan açma

[English](REMOTE_ACCESS.md) | **Türkçe**

DeskLink ile telefonun mobil veride ya da başka bir Wi-Fi'dayken, başka bir bilgisayardan ya da sadece dosya taşımak için bilgisayarına bağlanabilirsin. Önce aynı ağda olman gerekmez ve ek bir şey kurman gerekmez: web uygulaması her tarayıcıda çalışır; Android, Windows, macOS ve Linux için uygulamalar da var.

## Açmak

1. Bilgisayarda DeskLink'i aç ve yan menüden **Her yerden**'e tıkla.
2. Aç düğmesine bas. Birkaç saniye sonra durum **Hazır, telefonlar bağlanabilir** olur.
3. **Bağlan** sayfasında **Her yerden**'i seç ve QR kodu telefonla okut ya da linki kendine gönder. Link şöyle görünür:
   `https://isaayan.github.io/DeskLink/app/#r=123456789.ABCD…`
4. Telefon bir kez eşleşir ve bilgisayarı hatırlar. Sonra `isaayan.github.io/DeskLink/app/` adresini (ya da Android uygulamasını) aç, **Her yerden** sekmesine geç ve **Bağlan**'a dokun.

Her link **tek bir** telefonu eşleştirir. Bir telefon eşleşir eşleşmez bilgisayar yeni bir link üretir; eski bir ekran görüntüsü ya da mesaj işe yaramaz. Kullanılana kadar linki ev anahtarı gibi sakla. Başkasının eline geçerse **Yeni anahtar**'a tıkla: eski link çalışmaz olur, daha önce eşleşmiş telefonlar çalışmaya devam eder. En fazla 20 telefon eşleştirilebilir.

Telefon daha önce görmediği bir bilgisayarla eşleşmeden önce o bilgisayarın **Bilgisayar kimliği**'ni ve hangi sunucudan geçeceğini gösterip sorar. Kimliğin kendi bilgisayarındaki **Her yerden** sayfasındakiyle aynı olduğuna bak. Linki başka biri gönderdiyse vazgeç: yazdıkların ve gönderdiğin dosyalar onun bilgisayarına gider. DeskLink'in kendi sunucusu yerine başka bir sunucu kullanan link için ayrıca uyarı çıkar.

**Eşleşmiş telefonlar** listesinde her telefonu görür, istediğini kaldırırsın. Kaldırılan telefonun bağlantısı hemen kesilir ve yeni link olmadan geri gelemez.

## Bilgisayarda onay vermek

3.1'den itibaren her yerden gelen **her** bağlantı, yalnızca ilk eşleşme değil, bilgisayarda onaylanır. Bir telefon bağlanınca bilgisayar kim olduğunu ve ekranı mı yoksa yalnızca dosyaları mı istediğini gösterir; **İzin ver** ve **Reddet** düğmeleri çıkar. Bir dakika içinde yanıt gelmezse reddedilmiş sayılır. Telefon bu sırada "Bilgisayarda onay bekleniyor" yazar.

Bağlantı koparsa ve aynı telefon iki dakika içinde geri gelirse yeniden sorulmaz.

### Bilgisayarın başında kimse yokken bağlanmak

Bazen bilgisayar evdedir, sen dışarıdasın. Bunun için **Eşleşmiş telefonlar** altında her telefonun bir **Sormadan bağlansın** ayarı var:

- **Hayır, her seferinde sor** (varsayılan)
- **Yalnızca dosyalar için**: telefon, bilgisayarın başında kimse yokken yalnızca dosya bağlantısı açabilir. Ekran için yine onay gerekir.
- **Evet, ekran ve dosyalar**

Bunu yalnızca **o telefon bağlıyken** açabilirsin; böylece o an hem telefon hem bilgisayar senin elindedir. Bilgisayar kaydetmeden önce uyarır. Telefon kaybolursa **Eşleşmiş telefonlar**'dan kaldır: bağlantısı hemen kesilir.

Her telefonun bir de **Erişim** ayarı var:

- **Ekran ve dosyalar**: her şey.
- **Ekranı izlesin ve dosyalar**: ekranı görür ve paylaşılan dosyaları kullanır; fare, klavye, pano ve güç düğmeleri çalışmaz. Bağlantı sırasında değiştirsen bile hemen geçerli olur.
- **Yalnızca dosyalar**: aşağıya bak.

Yalnızca dosyalara izinli bir telefon, diğer ayarlar ne olursa olsun ekranı açamaz; bağlıyken bunu değiştirirsen ekran bağlantısı hemen kesilir. Yalnızca dosyalar için eşleşen telefon da böyle başlar.

### Aynı ağ

Aynı ağdaki bağlantıları PIN korur. Bunlar için de bilgisayarda onay istiyorsan **Aynı Wi-Fi'daki cihazlar bağlanırken de sor** kutusunu işaretle (Her yerden erişim kapalıyken de görünür). Wi-Fi'dan düşüp iki dakika içinde geri gelen cihaza yeniden sorulmaz.

**Bir telefon eşleşmeden veya bağlanmadan önce bu bilgisayarda sor** ayarını tamamen kapatabilirsin; ama o zaman eşleşmiş her telefon ve kullanılmamış bir linki ele geçiren herkes, kimse yokken bağlanabilir. Bilgisayar bunu onaylatır.

## Nasıl çalışır

```
telefon ──── aracı sunucu (buluşma noktası) ──── bilgisayar
   └──────────── doğrudan şifreli bağlantı ────────────┘
```

1. Bilgisayar internetteki bir **aracı sunucuya** (buluşma noktasına) küçük bir bağlantı açık tutar ve 9 haneli kimliğiyle kayıt olur.
2. Telefon aracıdan bu kimliği ister. İki taraf birbirine nasıl ulaşacağını anlatan kısa bir tarif alışverişi yapar.
3. Sonra **doğrudan, şifreli bir WebRTC bağlantısı** açarlar. Ekran, klavye, fare ve dosyalar bu bağlantıdan gider. Çoğu evde ve çoğu mobil ağda aracıdan hiç geçmez.
4. Bağlantı açılınca telefon aracıyla bağlantısını kapatır.

### Aracı sunucu neyi görür, neyi göremez

Aracı şunları görür:

- bilgisayarın kimliği
- bir telefonun bağlanmak istediği ve ne zaman istediği
- iki tarafın IP adresi

Ekranı, tuşları, panoyu ve dosyaları asla görmez. Tanışmadan sonraki her şey telefonla bilgisayar arasında DTLS ile şifrelenir.

Aracıya, tanışmayı dürüstçe iletmesi konusunda bile güvenilmez. İki taraf da tanışmadaki kendi kısmını aracıya hiç gitmeyen bir sırla imzalar:

- ilk seferde linkteki bağlantı anahtarıyla
- sonrasında, eşleşme başarılı olunca bilgisayarın şifreli bağlantıdan verdiği telefona özel bir sırla

Aracı araya kendi anahtarlarını koymaya kalkarsa imzalar tutmaz ve telefon bağlanmayı reddeder. Linkteki anahtar `#` işaretinden sonra durur; tarayıcılar bu kısmı GitHub Pages dahil hiçbir sunucuya göndermez.

Bir kimliği yalnızca onu ilk kaydeden bilgisayar kullanabilir. Bilgisayarın kapalıyken başkası senin kimliğini alamaz.

### Doğrudan bağlantı kurulamazsa

Bazı ağlar (katı şirket Wi-Fi'ları, "simetrik NAT" kullanan bazı mobil operatörler) doğrudan bağlantıyı engeller. O zaman şifreli veriyi okuyamadan aktaran bir **TURN** sunucusu gerekir.

Ücretsiz Cloudflare aracısı, sahibi bir Cloudflare Realtime TURN anahtarı eklerse TURN da sunar (bkz. [relay/README.md](../relay/README.md)). Anahtar yoksa bu az sayıdaki ağdan bağlanırken "Bağlantı kurulamadı" hatası çıkar.

## Kendi aracı sunucunu çalıştırmak

Uygulama varsayılan olarak projenin aracısını kullanır. İstersen kendininkini kurup adresini **Her yerden erişim → Aracı sunucu** alanına yazabilirsin. O bilgisayarla eşleşen telefonlar aynı adresi kendiliğinden kullanır.

| Seçenek | Maliyet | Zahmet |
| --- | --- | --- |
| **Cloudflare Workers (önerilen)** | Ücretsiz plan: günde 100.000 istek. Her bağlantı birkaç istek tutar. | Tek komut, bkz. [relay/README.md](../relay/README.md) |
| **Kendi sunucun** (`relay/selfhost.py`) | Küçük bir VPS ya da evdeki bir sunucu | Önüne HTTPS gerekir, örneğin Caddy |

## Ekran olmadan yalnızca dosyalar

Sadece dosya taşımak istiyorsan **Her yerden** sekmesinde **Bağlan**'ın yanındaki **Dosyalar** ile, **Aynı ağ** sekmesinde **Bağlan**'ın altındaki **Yalnızca dosyalar** ile bağlan. Ekran gönderilmez; fare, klavye ve güç düğmeleri kapalıdır. Dosya tarayıcısı tüm sayfayı kaplar, kapatınca bağlantı kesilir. Normal ekran bağlantısındaki dosya aktarımı eskisi gibi çalışır.

## Görüntü olmadan yalnızca panel

Bir telefonu, örneğin masandaki eski bir telefonu, yalnızca kontrol paneli olarak kullanmak için **Her yerden** sekmesinde **Bağlan**'ın yanındaki **Panel** ile, **Aynı ağ** sekmesinde **Yalnızca panel** ile ya da eşleşirken **Eşleş ve yalnızca paneli aç** ile bağlan. Telefon bilgisayardan görüntü istemez; hiçbir şey yakalanmaz ya da gönderilmez. Panel tüm sayfayı kaplar: saat, canlı değerler, kendi düğmelerin ve **Sesle**. **Ekranı göster** normal görünüme geçer; paneli kapatınca bağlantı kesilir. Bu görüntüsüz bir ekran bağlantısıdır, yani telefonun izin seviyesi yine geçerlidir: yalnızca izleyebilen bir telefon değerleri görür ama düğmeleri bir şey yapmaz.

## İkinci ekran

Bilgisayara sanal bir ekran ekle ve telefonda onu seç. Bkz. [Telefonu ikinci ekran yap](SECOND_SCREEN.tr.md).

## Dosyalar

Bilgisayarda **Dosyalar**'a tıklayıp telefonun hangi klasörleri açabileceğini seç. Varsayılan olarak Masaüstü, Belgeler ve İndirilenler paylaşılır; OneDrive'a taşınmış klasörler de bulunur. İstediğin klasörü ekleyip çıkarabilir ya da dosya erişimini tamamen kapatabilirsin.

Telefonda ek araçlardan **Dosyalar**'ı aç:

- **Son dosyalar** paylaşılan klasörlerdeki en yeni dosyaları gösterir. "Raporu bilgisayarda unuttum" durumu için birebir.
- **Klasörler** ile gezinirsin.
- **Ara** ile dosyayı adından bulursun.
- **Klasör gönder** bir klasörü içindeki klasörlerle birlikte gönderir. Bilgisayarda dosya ya da klasörleri sayfaya sürükleyip bırakabilirsin de. Çok sayıda dosya üçer üçer gider, kalanlar sırasını bekler.
- **Bilgisayara gönder** telefondan dosya yükler. Gelen dosyalar bilgisayarda `İndirilenler\DeskLink` klasörüne ya da **Gelen dosyalar buraya kaydedilir** altında seçtiğin klasöre düşer. Yazılabilir işaretlediğin bir klasörün içindeyken düğme **Bu klasöre gönder** olur.

Bilgisayardaki **Telefona dosya gönder** düğmesi bir dosyayı bağlı tüm telefonlara sunar; telefon indirmek için dokunur.

Kurallar:

- Telefon paylaşılan klasörlerin dışına asla çıkamaz. `..`, kısayollar ve sürücü harfleri reddedilir; gizli ve sistem dosyaları listelenmez.
- **Sadece izleme** modunda dosyalar kapalıdır.
- Android uygulaması indirilenleri `Downloads/DeskLink` klasörüne kaydeder. Tarayıcıda, tarayıcının dosyaları kaydettiği yere gider.
- Disk dolacaksa yükleme durur.

Bunlar hem aynı Wi-Fi'da hem her yerden çalışır.

### Bilgisayardaki dosya ayarları

| Ayar | Varsayılan | Ne yapar |
| --- | --- | --- |
| Telefon paylaşılan klasörlere bakıp dosya alabilsin | Açık | Kapalıyken telefon klasör, son dosya veya arama göremez ama dosya gönderebilir. |
| Telefon bu bilgisayara dosya gönderebilsin | Açık | Kapalıyken yüklemeler reddedilir. |
| Gelen programları ve betikleri engelle | Kapalı | `.exe`, `.msi`, `.bat`, `.cmd`, `.ps1`, `.vbs`, `.js`, `.lnk`, `.reg`, `.jar`, `.dll`, `.sh`, `.app` ve benzerlerini reddeder. |
| Tek dosya için sınır | 4 GB | 100 MB, 1 GB ya da 4 GB. İki yönde de geçerli. |
| Gelen dosyalar buraya kaydedilir | `İndirilenler\DeskLink` | İstediğin klasör. |
| Telefon bu klasöre de dosya kaydedebilsin | Kapalı, her paylaşılan klasör için ayrı | Telefon o klasöre doğrudan yükleyebilir. |

### Sınırlar

- Tek dosya en fazla 4 GB olabilir.
- Aynı anda 3 indirme ve 3 gönderme çalışır; fazlası sırada bekler.
- Bir klasörde ilk 2.000 öğe listelenir, arama en fazla 200 sonuç döndürür.
- Telefonun tarayıcısında indirme bitene kadar bellekte tutulur, bu yüzden yaklaşık 1 GB üstü dosyalar başarısız olabilir. Android uygulaması doğrudan diske yazar. Bilgisayarda Chrome ve Edge nereye kaydedileceğini sorar ve yine doğrudan diske yazar.
- Hız, iki taraftan yavaş olanın internetine bağlıdır; aynı Wi-Fi'da en hızlıdır.

## İki bilgisayar arasında

Web uygulaması bilgisayarın tarayıcısında da çalışır, yani bir bilgisayar başka bir bilgisayarla dosya alışverişi yapabilir:

1. Dosyaların olduğu bilgisayarda **Her yerden erişim**'i aç ve linkini kopyala.
2. Öbür bilgisayarda DeskLink'te **Başka bilgisayara bağlan**'a tıkla (ya da `isaayan.github.io/DeskLink/app/` adresini aç), linki yapıştır ve eşleş. Aynı ağdaysan adres ve PIN ile de bağlanabilirsin.
3. Dosya alışverişi için **Dosyalar** ile, öbür bilgisayarı görüp kullanmak için **Bağlan** ile bağlan. Göndermek için dosya ya da klasörleri sayfaya sürükle.

Her cihazın neler yapabileceğine sen karar verirsin; aynısı telefondan bilgisayara, bilgisayardan bilgisayara ve bilgisayardan telefona (bilgisayardaki **Telefona dosya gönder**) çalışır. Web uygulaması her tarayıcıda çalışır; uygulama istersen bağlanma ekranının altındaki link Android, Windows, macOS ve Linux indirmelerine götürür.

## Güç

Telefondaki **Güç** düğmesi bilgisayarı kilitler, uyutur, hazırda bekletir, yeniden başlatır ve kapatır. Her birini onaylarsın.

Yeniden başlatma ve kapatma 15 saniye bekler, böylece **İptal**'e dokunabilirsin. Kapattıktan sonra bilgisayara ancak uyandırarak (aşağıda) geri dönebileceğini unutma.

## Kapalı ya da uyuyan bilgisayarı açmak

Bu kısım donanımına bağlı. DeskLink kontrol edebildiklerini kontrol edip sana söyler. Bilgisayarda **Uzaktan açma** penceresini aç; her şartın yanında ✓, ✗ ya da ? görürsün.

### Hangi şartlar gerekiyor

Uzaktan açma **Wake-on-LAN** kullanır: bilgisayarın geri kalanı kapalıyken ağ kartının dinlediği özel bir "sihirli paket".

| Şart | Neden | Nasıl |
| --- | --- | --- |
| **Kablolu (Ethernet) bağlantı** | Neredeyse hiçbir Wi-Fi kartı kapalı ya da hazırda beklemedeyken uyandırılamaz. Bazı dizüstüleri uykudan Wi-Fi ile uyanır ("Wake on Wireless LAN") ama nadirdir ve güvenilmezdir. | Kablo tak. |
| **Ağ kartında Wake on Magic Packet açık** | Kart dinlemeye devam etmeli. | Windows: Aygıt Yöneticisi → Ağ bağdaştırıcıları → Ethernet kartın → Özellikler. **Gelişmiş** sekmesinde *Wake on Magic Packet*'i Enabled yap. **Güç Yönetimi** sekmesinde *Bu aygıtın bilgisayarı uyandırmasına izin ver* ve *Yalnızca sihirli paket* kutularını işaretle. |
| **Hızlı Başlatma kapalı** (Windows) | Hızlı Başlatma açıkken "Kapat" aslında bir hazırda beklemedir ve ağ kartını çoğu zaman tamamen kapatır. | Denetim Masası → Güç Seçenekleri → *Güç düğmelerinin yapacaklarını seçin* → *Şu anda kullanılamayan ayarları değiştirin* → **Hızlı başlatmayı aç** kutusunun işaretini kaldır. |
| **BIOS/UEFI'de Wake-on-LAN açık** | Birçok masaüstünde varsayılan olarak kapalıdır. DeskLink bunu kontrol edemez. | Yeniden başlat, kuruluma gir (genelde Del, F2 ya da F10) ve *Wake on LAN*, *Power On By PCI-E* ya da *Resume by LAN* seçeneğini bul. *ErP / EuP Ready* görürsen **kapat**, çünkü ağ kartının elektriğini keser. |
| **Bilgisayar prizde kalmalı** | Pille çalışan dizüstü ya da düğmesi kapatılmış uzatma kablosuna bağlı masaüstü uyanamaz. | — |

**Uyku** en güvenilir şekilde uyanır. **Hazırda bekletme** ve **kapatma** için tablodaki her şey gerekir.

### Seçenekler ve her birinin ne zaman çalıştığı

DeskLink önce ek donanım gerektirmeyen seçenekleri dener, diğerlerini de sunar.

**1. Kapatmak yerine uyut.** Çoğu bilgisayarda hiç ayar gerektirmez ve en güvenilir yoldur. Telefondaki güç menüsünden **Uyut**'u kullan. Uyuyan bilgisayar aynı ağdan gelen sihirli paketle uyanır.

**2. Aynı Wi-Fi'dan Android uygulamasıyla aç.** Ek donanım gerekmez. Uygulama paketi doğrudan ev ağına gönderir. Tarayıcılar bu paketi gönderemez, bu yüzden Android uygulaması gerekir. **Her yerden** sekmesinde bilgisayarın yanındaki **Uyandır**'a dokun.

**3. İnternetten Android uygulamasıyla aç.** Ek donanım gerekmez ama modemde bir ayar değiştirirsin.

- Modemin bir UDP bağlantı noktasını (örneğin 9) bilgisayarın yerel IP'sine yönlendirmeli. Uzaktan açma penceresi hem yerel IP'yi hem genel IP'ni gösterir.
- Bazı modemler uyuyan bilgisayarı birkaç dakika sonra unutur. Bu yüzden modemde bilgisayara sabit (DHCP rezervasyonlu) bir adres ver.
- İnternet sağlayıcın seni **CGNAT** arkasına koyuyorsa (mobil genişbantta ve bazı fiber hatlarda yaygın) bu yol **çalışmaz**. DeskLink'in gösterdiği genel IP, modemin WAN adresi olarak gösterdiğinden farklıysa CGNAT arkasındasın.
- Bağlantı noktası yönlendirmek yalnızca sihirli paketleri içeri alır. DeskLink'in kendisini internete açmaz ve sihirli paket bilgisayarı yalnızca açabilir.

**4. Evdeki başka bir bilgisayar üzerinden aç (yardımcı).** Her yerden çalışır ve modem ayarı gerektirmez. Evde açık duran ve DeskLink çalıştıran ikinci bir bilgisayar gerekir; başka bir PC ya da eski bir dizüstü olabilir.

- Yardımcıda da **Her yerden erişim**'i aç ve telefonunu onunla da eşleştir.
- Uyuyan bilgisayar için **Uyandır**'a dokunduğunda telefon, yardımcıdan sihirli paketi ev ağına göndermesini ister.
- Yardımcı ile uyuyan bilgisayar aynı ev ağında olmalı ve uyuyan bilgisayar yine de tablodaki şartları karşılamalı.

Telefon bunları şu sırayla dener: Android uygulamasıyla yerel ağ, sonra genel IP'n, sonra çevrimiçi olan eşleşmiş bir yardımcı. Hiçbiri bilgisayara ulaşamazsa bunu söyler.

## Sorun giderme

| Mesaj | Ne yapmalı |
| --- | --- |
| Bilgisayar şu an çevrimiçi değil | DeskLink çalışmıyor, bilgisayar uyuyor ya da *Her yerden erişim* kapalı. |
| Bağlantı anahtarı uymadı | Bilgisayardan yeni bir link al. Anahtar yenilenmiş olabilir. |
| Bu telefon bilgisayardan kaldırılmış | Yeni bir linkle yeniden eşleş. |
| Bilgisayarda izin verilmedi | Bilgisayarın başındaki biri bir dakika içinde **İzin ver**'e basmalı. Kimse yokken bağlanmak için *Bilgisayarın başında kimse yokken bağlanmak* bölümüne bak. |
| Bu telefona yalnızca dosya erişimi verilmiş | Telefonun erişimi **Yalnızca dosyalar**. **Dosyalar** ile bağlan. |
| Bağlantı kurulamadı | Telefonun internetini kontrol et. Hep aynı ağda oluyorsa o ağ doğrudan bağlantıyı engelliyordur: aracıya TURN anahtarı eklemek bunu çözer. |
| Bu kimlik başka bir bilgisayarda (bilgisayarda) | *Her yerden erişim*'de **Yeni kimlik**'e tıkla. Telefonların yeni linke ihtiyacı olur. |

## Gizlilik

- Projenin aracısı yalnızca her bilgisayarın kimliğini ve sahiplik sırrının özetini (hash) saklar. Ekran, dosya ya da tuş kaydı tutmaz, çünkü bunları hiç almaz.
- Aracıyı barındıran Cloudflare, her web barındırıcısı gibi IP adresleri gibi bağlantı bilgilerini görür.
- Ayarlar, eşleşmiş telefonlar ve anahtarlar bilgisayarındaki DeskLink ayar dosyasında ve telefonunun tarayıcı deposunda kalır.
