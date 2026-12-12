[English](CODE_SIGNING.md) | **Türkçe**

# Kod imzalama politikası

DeskLink'in Windows indirmeleri henüz imzalı değil. [SignPath Foundation](https://signpath.org/) açık kaynak programına başvurmayı planlıyoruz. Başvuru onaylanırsa bu sayfada şu yazacak:

> Free code signing provided by [SignPath.io](https://about.signpath.io/), certificate by [SignPath Foundation](https://signpath.org/).

## Sürümler nasıl derlenir?

- Her sürüm, bu repodaki etiketli kaynak koddan [GitHub Actions](../.github/workflows/release.yml) ile derlenir. Elle derlenen veya yüklenen dosya yoktur.
- DeskLink yalnızca kendi kaynak kodundan derlenen dosyaları imzalar. Windows uygulaması, birlikte derlendiği Python çalışma ortamını ve açık kaynak kütüphaneleri içerir; bunlar DeskLink tarafından imzalanmaz.
- Her sürüm imzalanmadan önce elle kontrol edilip onaylanır.
- Her sürümdeki [SHA256SUMS.txt](https://github.com/isaayan/DeskLink/releases/latest), tüm dosyaların sağlama toplamını listeler.

## Ekip rolleri

| Rol | Üyeler |
| --- | --- |
| Kod yazan ve inceleyenler | [isaayan](https://github.com/isaayan) |
| Onaylayanlar | [isaayan](https://github.com/isaayan) |

Başkalarından gelen katkılar pull request olarak gelir ve [CODEOWNERS](../.github/CODEOWNERS) gereği birleştirilmeden önce proje sahibi tarafından incelenir. Ekip üyeleri GitHub ve SignPath için çok adımlı doğrulama kullanır.

## Gizlilik politikası

Bu program, kullanıcı veya programı kuran ya da çalıştıran kişi özellikle istemedikçe başka ağ sistemlerine hiçbir bilgi göndermez.

DeskLink ekranını, girdilerini ve dosyalarını yalnızca bilgisayarın ile bağladığın telefonlar arasında taşır. Hesap, analiz veya telemetri yoktur. Bir web adresini yalnızca sen telefonundan istediğinde açar.

**Her yerden erişim**, sen açana kadar kapalıdır. Açıkken bilgisayar, telefonları onunla tanıştıran bir aracı sunucuya bağlı kalır. Aracı, bilgisayarın kimliğini ve IP adreslerini görür; uçtan uca şifreli giden ekranı, girdileri ve dosyaları asla görmez. Ayrıntılar [Her yerden erişim](REMOTE_ACCESS.tr.md#gizlilik) belgesinde.

## Kurulum ve kaldırma

DeskLink bir şey kurmaz ve sistem ayarlarını değiştirmez. Sen ayarlamadıkça bilgisayarınla birlikte başlamaz.

Kaldırmak için:

1. DeskLink'i kapat ve indirdiğin uygulamayı sil.
2. PIN'ini ve tercihlerini tutan ayarlarını sil:
   - **Windows:** `%LOCALAPPDATA%\DeskLink` klasörü (DeskLink 3.1 ve öncesi `config.json` dosyasını `DeskLink.exe`'nin yanında tutardı; yeni sürümler onu buraya taşır)
   - **macOS:** `~/Library/Application Support/DeskLink`
   - **Linux:** `~/.config/DeskLink`
3. DeskLink'e güvenlik duvarında izin verdiysen, bu kuralı güvenlik duvarı ayarlarından kaldırabilirsin.
4. Android'de DeskLink uygulamasını diğer uygulamalar gibi kaldır.
