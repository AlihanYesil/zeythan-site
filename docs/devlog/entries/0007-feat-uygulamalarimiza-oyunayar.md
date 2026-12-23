# #0007 — Uygulamalarımıza OyunAyar

- **Tarih:** 2026-12-23
- **Tür:** feat
- **Durum:** done
- **İlgili:** Related #0005

## Özet
OyunAyar (oyun içi ayarları ve ekran kartı ayarlarını yapan Windows uygulaması) Uygulamalarımız menüsüne, anasayfadaki pencereye ve site haritasına eklendi; tanıtım sayfası açıldı.

## Yapılanlar
| Dosya | Değişiklik |
|---|---|
| oyunayar.html, oyunayar-logo.png | Yeni tanıtım sayfası (temizlikpro.html kalıbı), .ico dosyasından 256 px logo, hub'ın kalıcı indirme linki |
| 11 HTML sayfası | Uygulamalarımız menüsüne ./oyunayar linki |
| uygulamalar.js, index.html | Pencereye OyunAyar kartı, ?v=20261223a |
| sitemap.xml | /oyunayar |
| index.html, oyunlar.html, yayincilarimiz.html | Yan menüye `overflow-y: auto` (aktiviteler.html'deki kural). Yeni satırla menü telefonda ekranı aşıyor, son link "Sunucularımız" görünmüyordu |

## Kararlar
- NVIDIA ayarları, Red Dead Redemption 2 ve The Witcher 3 sayfada "deneme aşamasında" yazıyor, çünkü gerçek kart ve dosyayla denenmediler. Denenince metin güncellenmeli.
- Ekran görüntüsü konmadı: programın görüntüsünde bilgisayar sahibinin donanımı ve oyun listesi yer alıyor.

## Doğrulama
12 sayfa, 375x667 ve 1280x720: OyunAyar linki ve menünün son linki tıklanabiliyor, yatay taşma yok, JSON-LD geçerli.
Yedek: /root/.toparlama-kayitlari/zeythan-site/oyunayar-oncesi-20261223-2213.tgz
