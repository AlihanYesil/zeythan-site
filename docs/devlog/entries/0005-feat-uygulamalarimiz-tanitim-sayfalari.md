# #0005 — Uygulamalarımız: tanıtım sayfaları

- **Tarih:** 2026-12-17
- **Tür:** feat
- **Durum:** done

## Özet
Menüdeki "Projelerimiz" klasörünün adı "Uygulamalarımız" oldu. Zeythan Downloader, TemizlikPro ve ZeythanSSH linkleri artık doğrudan kurulum dosyasını indirmiyor; DPI Kalkan gibi ne işe yaradığını anlatan bir sayfa açıyor. İndirme düğmesi sayfada.

## Yapılanlar
| Dosya | Değişiklik |
|---|---|
| zeythan-downloader.html, temizlikpro.html, zeythanssh.html | Yeni tanıtım sayfaları (dpikalkan.html kalıbı): özellik kartları, kurulum adımları, SSS, hub indirme linki |
| *-logo.png | Uygulama .ico dosyalarından çıkarılan 256 px logolar |
| 8 HTML sayfası | Menü adı Uygulamalarımız, linkler ./zeythan-downloader, ./temizlikpro, ./zeythanssh |
| dpikalkan.html | "tanıtım sitesi" linki kaldırıldı |
| sitemap.xml | Üç yeni sayfa |
| /data/coolify/proxy/dynamic/dpikalkan.yaml | dpikalkan.zeythann.online artık ayrı site sunmuyor, 301 ile https://zeythann.com.tr/dpikalkan adresine yönlenir |

Yedek: /root/.toparlama-kayitlari/zeythan-site/uygulamalar-oncesi-20261217-1818

## Anasayfa düğmesi (sonradan eklendi)
Anasayfadaki yeşil "VPN (DPI Kalkan)" düğmesi artık "Uygulamalarımız": Sunucularımız penceresiyle aynı görünümde pencere açar (uygulamalar.js, zs-* stillerini sunucular.js verir). Kart tıklanınca tanıtım sayfası açılır. Yeni uygulama: uygulamalar.js içindeki UYGULAMALAR listesine satır ekle, ?v= değerini artır.
