#!/usr/bin/env python3
"""Sunucularımız: oyun sunucularını otomatik bulur, durumlarını yazar.

Her dakika Coolify zamanlanmış görevi "sunucu-durum" çalıştırır
(gecit-nginx / gorevler, host-chroot: host ağı, `ss` görür).

1. `ss` ile VDS'te dışarıya açık dinleyen TCP/UDP portlarını bulur.
2. Her porta oyun sorgusu dener:
     UDP -> Source A2S_INFO (CS2, CS:GO, Rust, Garry's Mod ...)
     TCP -> FiveM/RedM /dynamic.json, sonra Minecraft Server List Ping
   Yanıt veren her port bir sunucu olarak listeye girer (yeni kurulan
   sunucu ilk dakikada kendiliğinden görünür).
3. sunucular.json "sabit" girişleri (eşleşme: port) ad/ikon verir ve
   sunucu kapalıyken de listede tutar; "gizle" portları listeden çıkarır.
4. Bulunan ama sonra kapanan sunucu KAYIT_GUN gün "kapalı" görünür, sonra düşer.

Çıktı: site kökünde sunucu-durum.json (sunucular.js okur).
"""
import json
import os
import re
import socket
import struct
import subprocess
import sys
import time
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone

KOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
AYAR = os.path.join(KOK, "sunucular.json")
CIKTI = os.path.join(KOK, "sunucu-durum.json")
KAYIT = "/var/lib/zeythan-sunucular/kayit.json"
KAYIT_GUN = 3
ZAMAN_ASIMI = 1.5

# Oyun sunucusu olamayacak / taranmaması gereken portlar.
HARIC_TCP = {22, 25, 53, 80, 443, 8443, 58913, 24443}
HARIC_UDP = {53, 67, 68, 123}

TURLER = {
    "cs2": {"oyun": "Counter-Strike 2", "ikon": "fab fa-steam", "renk": "#f59e0b", "url": "steam://connect/{a}", "komut": "connect {a}"},
    "a2s": {"oyun": "Steam oyunu", "ikon": "fab fa-steam", "renk": "#60a5fa", "url": "steam://connect/{a}", "komut": "connect {a}"},
    "fivem": {"oyun": "GTA V · FiveM", "ikon": "fas fa-car-side", "renk": "#f97316", "url": "fivem://connect/{a}", "komut": "connect {a}"},
    "redm": {"oyun": "RDR2 · RedM", "ikon": "fas fa-hat-cowboy", "renk": "#dc2626", "url": "redm://connect/{a}", "komut": "connect {a}"},
    "minecraft": {"oyun": "Minecraft", "ikon": "fas fa-cube", "renk": "#22c55e", "url": None, "komut": "{a}"},
    # Yalnız elle (sabit) eklenir: TCP portu açıksa "açık" sayılır, oyuncu bilgisi yok.
    "tcp": {"oyun": "Sunucu", "ikon": "fas fa-server", "renk": "#94a3b8", "url": None, "komut": "{a}"},
}
RENK_KODU = re.compile(r"\^[0-9]|§.")


def temiz(metin):
    return RENK_KODU.sub("", str(metin or "")).strip() or None


# ---------- sorgular (başarısızsa istisna fırlatır) ----------

def _cstr(veri, i):
    son = veri.index(b"\x00", i)
    return veri[i:son].decode("utf-8", "replace"), son + 1


def sorgu_a2s(host, port):
    istek = b"\xff\xff\xff\xffTSource Engine Query\x00"
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    s.settimeout(ZAMAN_ASIMI)
    try:
        s.sendto(istek, (host, port))
        veri, _ = s.recvfrom(4096)
        if len(veri) >= 9 and veri[4] == 0x41:  # challenge
            s.sendto(istek + veri[5:9], (host, port))
            veri, _ = s.recvfrom(4096)
    finally:
        s.close()
    if len(veri) < 6 or veri[4] != 0x49:
        raise ValueError("A2S değil")
    i = 6
    ad, i = _cstr(veri, i)
    harita, i = _cstr(veri, i)
    klasor, i = _cstr(veri, i)
    oyun, i = _cstr(veri, i)
    appid, oyuncu, en_fazla, bot = struct.unpack_from("<HBBB", veri, i)
    tur = "cs2" if appid == 730 or klasor == "cs2" else "a2s"
    return {"tur": tur, "sunucuAdi": temiz(ad), "harita": harita or None,
            "oyunAdi": oyun or None, "oyuncu": max(0, oyuncu - bot), "max": en_fazla}


def _http_json(host, port, yol):
    with urllib.request.urlopen("http://%s:%d%s" % (host, port, yol), timeout=ZAMAN_ASIMI) as y:
        return json.loads(y.read(65536).decode("utf-8", "replace"))


def sorgu_fivem(host, port):
    d = _http_json(host, port, "/dynamic.json")
    if "clients" not in d:
        raise ValueError("FiveM değil")
    tur = "fivem"
    try:
        if (_http_json(host, port, "/info.json").get("vars") or {}).get("gamename") == "rdr3":
            tur = "redm"
    except Exception:
        pass
    return {"tur": tur, "sunucuAdi": temiz(d.get("hostname")), "harita": temiz(d.get("mapname")),
            "oyuncu": int(d.get("clients") or 0), "max": int(d.get("sv_maxclients") or 0) or None}


def _varint(n):
    out = b""
    n &= 0xFFFFFFFF
    while True:
        b = n & 0x7F
        n >>= 7
        out += bytes([b | (0x80 if n else 0)])
        if not n:
            return out


def _oku_varint(s):
    sonuc, kay = 0, 0
    for _ in range(5):
        b = s.recv(1)
        if not b:
            raise ValueError("bağlantı kapandı")
        sonuc |= (b[0] & 0x7F) << kay
        if not b[0] & 0x80:
            return sonuc
        kay += 7
    raise ValueError("varint")


def sorgu_minecraft(host, port):
    s = socket.create_connection((host, port), ZAMAN_ASIMI)
    s.settimeout(ZAMAN_ASIMI)
    try:
        h = host.encode()
        govde = b"\x00" + _varint(-1) + _varint(len(h)) + h + struct.pack(">H", port) + _varint(1)
        s.sendall(_varint(len(govde)) + govde + b"\x01\x00")
        uzunluk = _oku_varint(s)
        if uzunluk > 1 << 20 or _oku_varint(s) != 0:
            raise ValueError("Minecraft değil")
        n = _oku_varint(s)
        veri = b""
        while len(veri) < n:
            parca = s.recv(n - len(veri))
            if not parca:
                break
            veri += parca
    finally:
        s.close()
    d = json.loads(veri.decode("utf-8", "replace"))
    aciklama = d.get("description")
    if isinstance(aciklama, dict):
        aciklama = aciklama.get("text", "") + "".join(x.get("text", "") for x in aciklama.get("extra", []) if isinstance(x, dict))
    oy = d.get("players") or {}
    return {"tur": "minecraft", "sunucuAdi": temiz(aciklama), "harita": None,
            "oyuncu": int(oy.get("online") or 0), "max": int(oy.get("max") or 0) or None}


def sorgu_tcp(host, port):
    socket.create_connection((host, port), ZAMAN_ASIMI).close()
    return {"tur": "tcp"}


TUR_SORGU = {"cs2": sorgu_a2s, "a2s": sorgu_a2s, "fivem": sorgu_fivem, "redm": sorgu_fivem,
             "minecraft": sorgu_minecraft, "tcp": sorgu_tcp}


# ---------- keşif ----------

def dinleyen_portlar():
    portlar = {"tcp": set(), "udp": set()}
    for proto, bayrak in (("tcp", "-lnt"), ("udp", "-lnu")):
        try:
            cikti = subprocess.run(["ss", "-H", bayrak], capture_output=True, text=True, timeout=10).stdout
        except Exception:
            continue
        for satir in cikti.splitlines():
            alanlar = satir.split()
            if len(alanlar) < 4:
                continue
            adres, _, port = alanlar[3].rpartition(":")
            adres = adres.strip("[]").replace("::ffff:", "")
            if not port.isdigit() or "%lo" in adres:
                continue
            if adres.startswith(("127.", "::1", "172.", "10.", "192.168.")):
                continue
            portlar[proto].add(int(port))
    portlar["tcp"] -= HARIC_TCP
    portlar["udp"] -= HARIC_UDP
    return portlar


def kesfet_tcp(host, port):
    for f in (sorgu_fivem, sorgu_minecraft):
        try:
            return port, f(host, port)
        except Exception:
            pass
    return port, None


def kesfet_udp(host, port):
    try:
        return port, sorgu_a2s(host, port)
    except Exception:
        return port, None


def sorgula_sabit(host, sabit):
    f = TUR_SORGU.get(sabit.get("tur"))
    if not f:
        return None
    try:
        return f(sabit.get("host") or host, int(sabit["port"]))
    except Exception:
        return None


# ---------- ana akış ----------

def oku_json(yol, varsayilan):
    try:
        with open(yol, encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return varsayilan


def yaz_json(yol, veri, mod=0o644):
    os.makedirs(os.path.dirname(yol), exist_ok=True)
    gecici = yol + ".tmp"
    with open(gecici, "w", encoding="utf-8") as f:
        json.dump(veri, f, ensure_ascii=False, separators=(",", ":"))
    os.chmod(gecici, mod)
    os.replace(gecici, yol)


def kart(port, tur, bilgi, ayar, ip, acik):
    t = TURLER.get(tur, TURLER["a2s"])
    a = "%s:%d" % (ayar.get("host") or ip, port)
    bilgi = bilgi or {}
    return {
        "id": "%s-%d" % (tur, port),
        "ad": ayar.get("ad") or bilgi.get("sunucuAdi") or t["oyun"],
        "oyun": ayar.get("oyun") or (bilgi.get("oyunAdi") if tur == "a2s" else None) or t["oyun"],
        "kaynak": "sabit" if ayar else "otomatik",
        "ikon": ayar.get("ikon") or t["ikon"],
        "renk": ayar.get("renk") or t["renk"],
        "tur": tur,
        "port": port,
        "adres": a,
        "komut": t["komut"].format(a=a),
        "baglan": ayar.get("baglan") or (t["url"].format(a=a) if t["url"] else None),
        "acik": acik,
        "oyuncu": bilgi.get("oyuncu") if acik else None,
        "max": bilgi.get("max") if acik else None,
        "harita": bilgi.get("harita") if acik else None,
    }


def main():
    ayar = oku_json(AYAR, {})
    ip = ayar.get("genelIp") or "127.0.0.1"
    gizle = {int(p) for p in ayar.get("gizle", [])}
    sabitler = {int(s["port"]): s for s in ayar.get("sabit", []) if "port" in s}
    kayit = oku_json(KAYIT, {})
    simdi = int(time.time())

    portlar = dinleyen_portlar()
    bulunan = {}  # port -> bilgi
    with ThreadPoolExecutor(max_workers=16) as havuz:
        isler = [havuz.submit(kesfet_tcp, ip, p) for p in portlar["tcp"] - gizle]
        isler += [havuz.submit(kesfet_udp, ip, p) for p in portlar["udp"] - gizle]
        sabit_isler = {p: havuz.submit(sorgula_sabit, ip, s) for p, s in sabitler.items() if p not in gizle}
        for i in isler:
            port, bilgi = i.result()
            if bilgi and port not in bulunan:
                bulunan[port] = bilgi
        # Yalnız taramayla bulunanlar kayda girer (kapanınca KAYIT_GUN gün görünsün diye).
        for port, bilgi in bulunan.items():
            kayit[str(port)] = {"tur": bilgi["tur"], "son": simdi}
        for p, i in sabit_isler.items():
            if p not in bulunan and i.result():
                bulunan[p] = i.result()

    kayit = {k: v for k, v in kayit.items() if simdi - v.get("son", 0) < KAYIT_GUN * 86400}

    kartlar = []
    for port in sorted(set(bulunan) | set(sabitler) | {int(k) for k in kayit}):
        if port in gizle:
            continue
        sabit = sabitler.get(port, {})
        bilgi = bulunan.get(port)
        tur = (bilgi or {}).get("tur") or sabit.get("tur") or (kayit.get(str(port)) or {}).get("tur") or "a2s"
        kartlar.append(kart(port, tur, bilgi, sabit, ip, bilgi is not None))
    kartlar.sort(key=lambda k: (not k["acik"], -(k["oyuncu"] or 0), k["ad"].lower()))

    yaz_json(KAYIT, kayit, 0o600)
    cikti = {"guncelleme": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"), "sunucular": kartlar}
    yaz_json(CIKTI, cikti)
    if "-v" in sys.argv:
        print(json.dumps(cikti, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
