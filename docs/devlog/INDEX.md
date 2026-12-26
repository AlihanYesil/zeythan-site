# Geliştirme Günlüğü — INDEX

> **Yeni gelen yapay zeka / geliştirici:** önce "Proje Özeti"ni oku, sonra aşağıdaki tabloda ilgili numaraya tıkla. Hepsini okuma.
> Kurallar: `AGENTS.md` · Şablon: `TEMPLATE.md` · Yeni kayıt: `bash scripts/devlog-new.sh <tür> "<başlık>"`

## Proje Özeti (snapshot)
<!-- SNAPSHOT:START — `onboard` skill'i bu bloğu doldurur/günceller (maks ~40 satır) -->
- **Ne yapar:** (doldurulacak)
- **Stack:** (doldurulacak)
- **Yapı:** (ana klasörler ve giriş noktaları)
- **Çalıştır / Test / Build:** (doğrulanmış komutlar)
- **Konvansiyonlar:** (isimlendirme, katmanlar, hata yönetimi, test stili)
- **Riskler / sıcak noktalar:** (doldurulacak)
<!-- SNAPSHOT:END -->

## Kayıtlar
Türler: `feat` `fix` `perf` `refactor` `docs` `chore` `decision` · Durum: `done` `in-progress` `reverted` `superseded`

| # | Tarih | Tür | Başlık | Durum | Özet | Detay |
|---|---|---|---|---|---|---|
<!-- ROWS:APPEND-BELOW -->
| [#0001](entries/0001-fix-aktivite-mixed-content.md) | 2026-10-23 | fix | Aktivite isteği mixed content düzeltmesi | done | HTTPS sayfada HTTP API adresi engelleniyordu; fallback + no-store eklendi | [detay](entries/0001-fix-aktivite-mixed-content.md) |
| 0002 | 2026-12-16 | feat | Sunucularımız popup ve Projelerimiz menüsü | done | CS2 düğmesi canlı durumlu sunucu penceresine dönüştü; menüye Projelerimiz klasörü | [0002](entries/0002-feat-sunucularimiz-popup-ve-projelerimiz-menusu.md) |
| [#0003](entries/0003-feat-menuye-zeythanssh-indirme-linki.md) | 2026-12-17 | feat | Menüye ZeythanSSH indirme linki | done | Yan menüye ZeythanSSH indirme linki | [detay](entries/0003-feat-menuye-zeythanssh-indirme-linki.md) |
| [#0004](entries/0004-feat-kaynak-kodlari-sayfasi.md) | 2026-12-17 | feat | Kaynak Kodları sayfası (IP kısıtlı) | done | Projelerimiz altına sunucudan otomatik listelenen kaynak kodları; yalnız izinli IP | [detay](entries/0004-feat-kaynak-kodlari-sayfasi.md) |
| [#0005](entries/0005-feat-uygulamalarimiz-tanitim-sayfalari.md) | 2026-12-17 | feat | Uygulamalarımız: tanıtım sayfaları | done | Menü adı Uygulamalarımız; uygulama linkleri indirme yerine tanıtım sayfası açar; dpikalkan alt alanı ana sayfaya yönlenir | [detay](entries/0005-feat-uygulamalarimiz-tanitim-sayfalari.md) |
| [#0006](entries/0006-feat-seo-turu-2-ve-arayuz-cilasi.md) | 2026-12-22 | feat | SEO turu 2 ve arayüz cilası | done | OG 1200x630, apple-touch-icon, breadcrumb JSON-LD, özel 404 | [detay](entries/0006-feat-seo-turu-2-ve-arayuz-cilasi.md) |
| [#0007](entries/0007-feat-uygulamalarimiza-oyunayar.md) | 2026-12-23 | feat | Uygulamalarımıza OyunAyar | done | Tanıtım sayfası, menü linki, pencere kartı; üç sayfada yan menü kaydırılabilir oldu | [detay](entries/0007-feat-uygulamalarimiza-oyunayar.md) |
| [#0008](entries/0008-docs-dpi-kalkan-sayfasi-yeni-arayuz.md) | 2026-12-23 | docs | DPI Kalkan sayfası 1.1.0 arayüzüne göre | done | Üç ekran görüntüsü ve eski ekranı anlatan tarifler yenilendi | [detay](entries/0008-docs-dpi-kalkan-sayfasi-yeni-arayuz.md) |
| [#0009](entries/0009-feat-uygulamalarimiza-gecit-ve-xtreamly.md) | 2026-12-23 | feat | Uygulamalarımıza Geçit ve Xtreamly | done | İki tanıtım sayfası, menü linki, pencere kartı; Geçit laptoplar için önerilen | [detay](entries/0009-feat-uygulamalarimiza-gecit-ve-xtreamly.md) |
| [#0010](entries/0010-feat-dpi-kalkan-yeni-adi-zeythandpi.md) | 2026-12-23 | feat | DPI Kalkan'ın yeni adı ZeythanDPI | done | Sayfa /zeythandpi oldu, /dpikalkan 301 ile yönlenir | [detay](entries/0010-feat-dpi-kalkan-yeni-adi-zeythandpi.md) |
| 0011 | 2026-12-24 | chore | GameOptimizer ve CleanerPro yeni adlar | done | Görünen adlar değişti, adresler aynı | [0011](entries/0011-chore-gameoptimizer-ve-cleanerpro-yeni-adlar.md) |
| 0012 | 2026-12-24 | feat | ZeythanDPI sayfasina Linux indirme dugmesi | done | Linux 1.4.1 indirme düğmesi | [0012](entries/0012-feat-zeythandpi-sayfasina-linux-indirme-dugmesi.md) |
| 0013 | 2026-12-24 | feat | ZeythanSSH sayfasi RemoteZ oldu | in-progress | (özet yaz) | [0013](entries/0013-feat-zeythanssh-sayfasi-remotez-oldu.md) |
| 0014 | 2026-12-27 | feat | Uygulamalarimiza Zeythan Launcher | done | Tanıtım sayfası, menü linki, pencere kartı, sitemap | [0014](entries/0014-feat-uygulamalar-m-za-zeythan-launcher.md) |
