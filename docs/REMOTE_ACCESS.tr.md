# Her yerden erişim, dosyalar ve bilgisayarı uzaktan açma

[English](REMOTE_ACCESS.md) | **Türkçe**

DeskLink 3.0 ile telefonun mobil veride ya da başka bir Wi-Fi'dayken de bilgisayarına bağlanabilirsin. Önce aynı ağda olman gerekmez ve telefona ek bir şey kurmazsın: web sitesi de çalışır, Android uygulaması da.

## Açmak

1. Bilgisayarda DeskLink'i aç ve **Her yerden erişim**'e tıkla.
2. Aç düğmesine bas. Birkaç saniye sonra durum **Hazır, telefonlar bağlanabilir** olur.
3. QR kodu telefonla okut ya da linki kendine gönder. Link şöyle görünür:
   `https://isaayan.github.io/DeskLink/app/#r=123456789.ABCD…`
4. Telefon bir kez eşleşir ve bilgisayarı hatırlar. Sonra `isaayan.github.io/DeskLink/app/` adresini (ya da Android uygulamasını) aç, **Her yerden** sekmesine geç ve **Bağlan**'a dokun.

Her link **tek bir** telefonu eşleştirir. Bir telefon eşleşir eşleşmez bilgisayar yeni bir link üretir; eski bir ekran görüntüsü ya da mesaj işe yaramaz. Kullanılana kadar linki ev anahtarı gibi sakla. Başkasının eline geçerse **Yeni anahtar**'a tıkla: eski link çalışmaz olur, daha önce eşleşmiş telefonlar çalışmaya devam eder. En fazla 20 telefon eşleştirilebilir.

Telefon daha önce görmediği bir bilgisayarla eşleşmeden önce o bilgisayarın **Bilgisayar kimliği**'ni ve hangi sunucudan geçeceğini gösterip sorar. Kimliğin kendi bilgisayarındaki **Her yerden erişim** penceresindekiyle aynı olduğuna bak. Linki başka biri gönderdiyse vazgeç: yazdıkların ve gönderdiğin dosyalar onun bilgisayarına gider. DeskLink'in kendi sunucusu yerine başka bir sunucu kullanan link için ayrıca uyarı çıkar.

**Eşleşmiş telefonlar** listesinde her telefonu görür, istediğini kaldırırsın. Kaldırılan telefonun bağlantısı hemen kesilir ve yeni link olmadan geri gelemez.

Her yeni telefonu tek tek onaylamak istersen **Yeni telefon eşleşirken bu bilgisayarda onay iste** kutusunu işaretle. Bilgisayar bir soru penceresi açar; bir dakika içinde onaylanmayan telefon geri çevrilir.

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

## Dosyalar

Bilgisayarda **Dosyalar**'a tıklayıp telefonun hangi klasörleri açabileceğini seç. Varsayılan olarak Masaüstü, Belgeler ve İndirilenler paylaşılır; OneDrive'a taşınmış klasörler de bulunur. İstediğin klasörü ekleyip çıkarabilir ya da dosya erişimini tamamen kapatabilirsin.

Telefonda ek araçlardan **Dosyalar**'ı aç:

- **Son dosyalar** paylaşılan klasörlerdeki en yeni dosyaları gösterir. "Raporu bilgisayarda unuttum" durumu için birebir.
- **Klasörler** ile gezinirsin.
- **Ara** ile dosyayı adından bulursun.
- **Bilgisayara gönder** telefondan dosya yükler. Gelen dosyalar bilgisayarda `İndirilenler\DeskLink` klasörüne düşer.

Bilgisayardaki **Telefona dosya gönder** düğmesi bir dosyayı bağlı tüm telefonlara sunar; telefon indirmek için dokunur.

Kurallar:

- Telefon paylaşılan klasörlerin dışına asla çıkamaz. `..`, kısayollar ve sürücü harfleri reddedilir; gizli ve sistem dosyaları listelenmez.
- **Sadece izleme** modunda dosyalar kapalıdır.
- Android uygulaması indirilenleri `Downloads/DeskLink` klasörüne kaydeder. Tarayıcıda, tarayıcının dosyaları kaydettiği yere gider.
- Her yükleme en fazla 4 GB olabilir ve disk dolacaksa durur.

Bunlar hem aynı Wi-Fi'da hem her yerden çalışır.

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
| Bağlantı kurulamadı | Telefonun internetini kontrol et. Hep aynı ağda oluyorsa o ağ doğrudan bağlantıyı engelliyordur: aracıya TURN anahtarı eklemek bunu çözer. |
| Bu kimlik başka bir bilgisayarda (bilgisayarda) | *Her yerden erişim*'de **Yeni kimlik**'e tıkla. Telefonların yeni linke ihtiyacı olur. |

## Gizlilik

- Projenin aracısı yalnızca her bilgisayarın kimliğini ve sahiplik sırrının özetini (hash) saklar. Ekran, dosya ya da tuş kaydı tutmaz, çünkü bunları hiç almaz.
- Aracıyı barındıran Cloudflare, her web barındırıcısı gibi IP adresleri gibi bağlantı bilgilerini görür.
- Ayarlar, eşleşmiş telefonlar ve anahtarlar bilgisayarındaki DeskLink ayar dosyasında ve telefonunun tarayıcı deposunda kalır.
