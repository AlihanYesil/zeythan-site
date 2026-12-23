# #0008 — DPI Kalkan sayfası 1.1.0 arayüzüne göre

- **Tarih:** 2026-12-23
- **Tür:** docs
- **Durum:** done
- **İlgili:** Related #0005

## Özet
DPI Kalkan 1.1.0 yeni bir arayüzle yayınlandı. Tanıtım sayfasındaki üç ekran görüntüsü ve eski ekranı anlatan tarifler yenilendi.

## Yapılanlar
| Dosya | Değişiklik |
|---|---|
| dpikalkan-discord.png, dpikalkan-hersey.png, dpikalkan-ayarlar.png | 1.1.0 görüntüleri, koyu tema, 720x1008 (iki kat çözünürlük) |
| dpikalkan.html | Görüntü ölçüleri 360x504, adreslerde `?v=20261223a` (og:image ve JSON-LD dahil). Üçüncü adım, "Yöntem seçimi" kartı ve mod anlatımı yeni ekrana göre |
| sitemap.xml | /dpikalkan lastmod |

## Kararlar
- Dosya adları aynı kaldı, adreslere `?v=` eklendi: Cloudflare PNG dosyalarını 7 gün önbellekte tutuyor.
- Görüntüler programın çekim aracından gelir (DPI Kalkan projesinde `araclar\test\hepsi.ps1 -Yalniz cekim`, çıktı `cikti\sinama\cekim\koyu-*.png`). Arayüz değişince aynı yolla yenilenir.

## Doğrulama
Canlı sayfa 1280, 768 ve 375 piksel genişlikte: üç görüntü yükleniyor, yatay taşma yok, JSON-LD geçerli, indirme linki değişmedi.
Yedek: /root/.toparlama-kayitlari/zeythan-site/dpikalkan-oncesi-20261223-2247.tgz
