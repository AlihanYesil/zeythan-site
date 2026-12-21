# #0006 — SEO turu 2 ve arayüz cilası

- **Tarih:** 2026-12-22
- **Tür:** feat
- **Durum:** done
- **İlgili:** Related #0005
- **Commit/PR:** dac761c

## Özet
Görünüm bozulmadan sosyal paylaşım görseli 1200x630 yapıldı, apple-touch-icon ve cdnjs preconnect eklendi, alt sayfalara BreadcrumbList/WebPage JSON-LD girdi, özel 404 sayfası ve robots/sitemap düzeltmeleri yapıldı.

## Yapılanlar
| Dosya | Değişiklik |
|---|---|
| zeythan-og.jpg, apple-touch-icon.png | yeni görseller (41 KB; eski og 422 KB kare PNG idi) |
| *.html | og:image güncel, twitter:card summary_large_image, icons, JSON-LD |
| 404.html + default.conf | error_page 404; conf değişince konteyner yeniden başlatıldı (tek dosya bind-mount, sed -i yeni inode yapar) |
| robots.txt | /kaynak/ ve /kaynak-kodlari Disallow |
| sitemap.xml | lastmod 2026-12-22 |
| site.css | kenar çubuğu kapat düğmesi 36 → 40 px (?v=20261222a) |

## Doğrulama
11 sayfa mobil 375 px: yatay taşma yok, kırık görsel yok, konsol temiz; JSON-LD json.loads ile geçerli; /yok → özel 404.
Yedek: /root/.toparlama-kayitlari/zeythan-site/seo2-oncesi-20261222.tgz
