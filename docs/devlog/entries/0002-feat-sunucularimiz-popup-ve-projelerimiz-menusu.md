# #0002 — Sunucularımız popup ve Projelerimiz menüsü

- **Tarih:** 2026-12-16
- **Tür:** feat
- **Durum:** done
- **İlgili:** —
- **Commit/PR:** (commit edilmedi)

## Özet
Ana sayfadaki "CS2 Sunucusuna Bağlan" düğmesi "Sunucularımız" oldu. Tıklanınca açık/kapalı sunucuları canlı durumla gösteren bir pencere açılır (oyuncu sayısı, adres kopyalama, Bağlan bağlantısı, gerekli program). Tüm sayfaların menüsüne "Sunucularımız" bağlantısı ve "Projelerimiz" klasörü eklendi.

## Yapılanlar
| Dosya | Değişiklik |
|---|---|
| `sunucular.json` | Sunucu listesi (elle düzenlenir): FiveM Zombi, CS2 |
| `scripts/sunucu-durum.py` | Her sunucuyu sorgular (a2s / fivem / tcp), `sunucu-durum.json` yazar |
| `sunucular.js` | Bootstrap'sız dialog penceresi; `[data-sunucular-ac]` açar, `[data-sunucular-ozet]` "x/y açık" gösterir, 30 sn'de yeniler |
| `*.html` (7 sayfa) | sunucular.js eklendi, eski CS2 menü bağlantısı/modali kaldırıldı, Sunucularımız + Projelerimiz menüsü |

## Kararlar ve alternatifler
- **Karar:** Durum sunucu tarafında toplanıyor (Coolify görevi `sunucu-durum`, gecit-nginx/gorevler, her dakika). **Gerekçe:** tarayıcı UDP/A2S sorgulayamaz.
- **Reddedilen:** TS3 (166.1.5.227). **Neden:** başkasının sunucusu; TCP her portu kabul ediyor, ServerQuery yanıt vermiyor, güvenilir durum yok.

## Doğrulama
`python3 scripts/sunucu-durum.py -v` → FiveM açık 0/32, CS2 kapalı. Tarayıcıda index + dpikalkan sayfasında pencere açıldı; görev dosyayı dakikada bir yeniliyor.

## Sonraki adımlar / Açık konular
Yeni sunucu: `sunucular.json`a ekle (JSON anında geçerli). `sunucular.js` değişirse sayfalardaki `?v=` değerini artır (Cloudflare JS'i önbellekler).

## Güncelleme (aynı gün): minimal kartlar + otomatik keşif
- Kartlar aktivite penceresi tarzında (2 sütun, ikon, ad, "Açık/Kapalı · oyun", sağda kişi sayısı). Açık karta tıklamak `fivem://` / `steam://` ile doğrudan bağlar; kopyalama küçük ikonla.
- `sunucu-durum.py` artık `ss` ile dışa açık portları tarar; A2S (UDP), FiveM/RedM `dynamic.json` ve Minecraft SLP (TCP) yanıt veren portu listeye ekler. Yeni kurulan sunucu ilk dakikada görünür; kapanınca 3 gün "kapalı" kalır (kayıt: /var/lib/zeythan-sunucular/kayit.json).
- `sunucular.json` yalnız ayar: `sabit` (port eşleşmesiyle ad/ikon, kapalıyken de göster), `gizle` (port listesi), `genelIp`.
- Doğrulama: 27099 UDP sahte CS2 yanıtçısı ayağa kaldırıldı, betik onu "TEST CS2 Sunucusu 4/10 de_dust2" olarak buldu; tarayıcıda kart `fivem://connect/31.42.127.74:30120` bağlantısı.
