# #0013 — ZeythanSSH sayfasi RemoteZ oldu

- **Tarih:** 2026-12-24
- **Tür:** feat
- **Durum:** in-progress
- **İlgili:** (örn. Supersedes #0003, Related #0005)
- **Commit/PR:** (varsa hash)

## Özet
Tek paragraf: ne yapıldı, sonuç ne.

## Bağlam / Neden
Hangi problem veya ihtiyaç bunu tetikledi?

## Yapılanlar
| Dosya | Değişiklik |
|---|---|
| `path/to/file` | tek satır amaç |

## Kararlar ve alternatifler
- **Karar:** …  **Gerekçe:** …
- **Reddedilen:** … **Neden:** …

## Etki
Davranış değişikliği, uyumluluk, (perf için) **önce → sonra** ölçümler ve yöntem.

## Doğrulama
Çalıştırılan komutlar ve sonuçları (kısa).

## Sonraki adımlar / Açık konular
- [ ] …

ZeythanSSH -> RemoteZ: yeni sayfa remotez.html, menu ve pencere karti, sitemap, nginx /zeythanssh 301. Indirme: Linux RemoteZ 2.0.0, Windows hala ZeythanSSH 1.10.1. Commit edilmedi (depoda onceden bekleyen degisiklikler vardi). Yedek: /root/web/yedek-zeythan-site-20261225-remotez.
Guncelleme: RemoteZ 2.0.1 Windows ve Linux yayinda; sayfaya Windows indirme dugmesi eklendi.
2.1.0: ID+sifre uzak masaustu karti eklendi. Sunucuda remotez-aktarma servisi (127.0.0.1:8787, /opt/remotez-aktarma), coturn (3478, UDP 49160-49400) ve /data/coolify/proxy/dynamic/remotez.yaml (zeythan.net/remotez-aktarma) kuruldu.
