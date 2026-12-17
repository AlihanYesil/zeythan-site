# #0004 — Kaynak Kodları sayfası (IP kısıtlı)

- **Tarih:** 2026-12-17
- **Tür:** feat
- **Durum:** done

## Özet
Projelerimiz menüsüne "Kaynak Kodları" eklendi. Sayfa VDS'teki `/usr/kaynak-kodlar` klasörünü nginx autoindex (JSON) ile otomatik listeler; klasöre eklenen proje kendiliğinden görünür. Yalnız izinli IP'ler erişir, diğerleri 404 alır ve menüde link görünmez.

## Yapılanlar
| Dosya | Değişiklik |
|---|---|
| kaynak-kodlari.html | Yeni sayfa: proje kartları (Gözat / İndir .zip), klasör gezgini (`#Proje/alt/klasor`) |
| kaynak.js | `/kaynak/` 200 dönerse `[data-kaynak-link]` menü linkini gösterir |
| 7 HTML sayfası | Projelerimiz altına gizli Kaynak Kodları linki + kaynak.js |
| /root/.coolify-api/zeythan-site/default.conf | Cloudflare kenarı doğrulamalı gerçek IP, `geo $kk_izin` izin listesi, `/kaynak/` + `/kaynak-kodlari` |
| compose (Coolify API) | `/usr/kaynak-kodlar:/usr/share/nginx/kaynak:ro` |

## Kaynakları güncelleme
PC: `D:\Projeler\kaynak-yukle.bat` (cmd veya çift tık) iki yönlü eşitler: her dosyada hangi taraf (PC / VDS) daha yeniyse eski tarafa yazılır, aynı içeriğe dokunulmaz, silme karşıya geçmez. Üzerine yazılanlar yedeklenir (PC `.kaynak-yedek\<tarih>`, VDS `/root/.toparlama-kayitlari/kaynak-kodlar/<tarih>.tar`). Gizli dosyalar ve derleme çıktıları hariç. `-Dene` yalnız planı gösterir. VDSOptimize: `/usr/local/bin/optimize` yeniyse kopyası güncellenir.

## Doğrulama
İzinli IP v4+v6: 200. VDS'ten (izinsiz) Cloudflare üzerinden: 404. Doğrudan kaynağa sahte CF-Connecting-IP / X-Real-IP / X-Forwarded-For: 404. Zip/js Cloudflare önbelleğine girmiyor (BYPASS).

## İzinli IP yönetimi (sonradan eklendi)
VDS komutu `kaynak-ip`: listele, `kaynak-ip ekle <ip> <ad>` (aynı adın eski IPv4/IPv6 kaydını değiştirir), `kaynak-ip sil <ip|ad>`, `kaynak-ip ben`. Liste default.conf içinde `# KAYNAK-IP-BAS/SON` arasında; değişiklik nginx -t ile sınanır, hata varsa geri alınır. `/etc/profile.d/kaynak-ip.sh`: listede adı olan kişi ZeythanSSH ile girince IPv4 değiştiyse kayıt kendiliğinden güncellenir. Kayıt: /var/log/kaynak-ip.log.
