#!/usr/bin/env python3
"""sunucu-list: zeythann.com.tr "Sunucularımız" listesini yönetir.

Kullanım:
  sunucu-list                 TUI (oklar + kısayollar; düz menü: sunucu-list menu)
  sunucu-list liste           listeyi göster
  sunucu-list yenile          şimdi tara (site hemen güncellenir)
  sunucu-list ekle            sunucu ekle / sabitle (soru sorar)
  sunucu-list duzenle <port>  ad, oyun, ikon vb. değiştir
  sunucu-list kaldir <port>   elle eklenen (sabit) girişi sil
  sunucu-list gizle <port>    sitede hiç gösterme
  sunucu-list goster <port>   gizlemeyi kaldır
  sunucu-list yardim

Oyun sunucuları zaten otomatik bulunur (scripts/sunucu-durum.py). Bu araç
yalnız sunucular.json'daki ayarları (sabit / gizle) düzenler.
Kurulum: /usr/local/bin/sunucu-list -> /root/web/zeythan-site/scripts/sunucu-list.py
"""
import json
import os
import subprocess
import sys
import time

KOK = "/root/web/zeythan-site"
AYAR = os.path.join(KOK, "sunucular.json")
DURUM = os.path.join(KOK, "sunucu-durum.json")
TARAYICI = os.path.join(KOK, "scripts", "sunucu-durum.py")
KAYIT = "/var/lib/zeythan-sunucular/kayit.json"

TURLER = [
    ("cs2", "Counter-Strike 2"),
    ("a2s", "Diğer Steam/Source oyunu (Rust, GMod, ARK...)"),
    ("fivem", "GTA V · FiveM"),
    ("redm", "RDR2 · RedM"),
    ("minecraft", "Minecraft"),
    ("tcp", "Diğer (yalnız port açık mı bakılır; TeamSpeak vb.)"),
]
IKON_ORNEK = "fab fa-steam, fas fa-biohazard, fas fa-car-side, fas fa-cube, fas fa-headset, fas fa-skull, fas fa-crosshairs"

R = "\033[0m"; K = "\033[1m"; YES = "\033[32m"; KIR = "\033[31m"; SAR = "\033[33m"; MAV = "\033[36m"; GRI = "\033[90m"


# ---------- dosyalar ----------

def ayar_oku():
    with open(AYAR, encoding="utf-8") as f:
        a = json.load(f)
    a.setdefault("sabit", [])
    a.setdefault("gizle", [])
    return a


def ayar_yaz(a):
    yedek = "/var/lib/zeythan-sunucular/sunucular.json.onceki"  # web kökü dışında
    os.makedirs(os.path.dirname(yedek), exist_ok=True)
    if os.path.exists(AYAR):
        with open(AYAR, encoding="utf-8") as f, open(yedek, "w", encoding="utf-8") as g:
            g.write(f.read())
    gecici = AYAR + ".tmp"
    with open(gecici, "w", encoding="utf-8") as f:
        json.dump(a, f, ensure_ascii=False, indent=2)
        f.write("\n")
    os.chmod(gecici, 0o644)
    os.replace(gecici, AYAR)


def durum_oku():
    try:
        with open(DURUM, encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return {"sunucular": []}


def tara(sessiz=False):
    if not sessiz:
        print(GRI + "Taranıyor..." + R)
    subprocess.run([sys.executable, TARAYICI], check=False)


def kayit_sil(port):
    """Tarama hafızasından portu sil (kapalı sunucu 3 gün beklemeden düşsün)."""
    try:
        with open(KAYIT, encoding="utf-8") as f:
            k = json.load(f)
    except Exception:
        return
    if k.pop(str(port), None) is not None:
        with open(KAYIT + ".tmp", "w", encoding="utf-8") as f:
            json.dump(k, f)
        os.replace(KAYIT + ".tmp", KAYIT)


def sabit_bul(a, port):
    for s in a["sabit"]:
        if int(s.get("port", -1)) == port:
            return s
    return None


# ---------- giriş yardımcıları ----------

def sor(metin, varsayilan=None):
    ek = (" [%s]" % varsayilan) if varsayilan not in (None, "") else ""
    try:
        cevap = input("%s%s: " % (metin, ek)).strip()
    except (EOFError, KeyboardInterrupt):
        print()
        raise SystemExit(1)
    return cevap if cevap else (varsayilan if varsayilan is not None else "")


def sor_port(metin="Port"):
    while True:
        p = sor(metin)
        if p.isdigit() and 0 < int(p) < 65536:
            return int(p)
        print(KIR + "Geçerli bir port yaz (1-65535)." + R)


def evet_mi(metin, varsayilan=True):
    c = sor(metin + (" (E/h)" if varsayilan else " (e/H)")).lower()
    if not c:
        return varsayilan
    return c in ("e", "evet", "y", "yes")


def tur_sec(varsayilan=None):
    for i, (k, ad) in enumerate(TURLER, 1):
        isaret = " <" if k == varsayilan else ""
        print("  %d) %-9s %s%s" % (i, k, ad, isaret))
    while True:
        c = sor("Tür numarası", str([k for k, _ in TURLER].index(varsayilan) + 1) if varsayilan in dict(TURLER) else None)
        if c.isdigit() and 1 <= int(c) <= len(TURLER):
            return TURLER[int(c) - 1][0]
        if c in dict(TURLER):
            return c
        print(KIR + "Listeden seç." + R)


# ---------- komutlar ----------

def liste():
    a = ayar_oku()
    d = durum_oku()
    gizli = {int(p) for p in a["gizle"]}
    print()
    print(K + "ZEYTHAN · Sunucularımız" + R + GRI + "   (site: zeythann.com.tr, son tarama: %s UTC)" % d.get("guncelleme", "?") + R)
    print(GRI + "%-3s %-7s %-6s %-9s %-30s %-8s %s" % ("#", "DURUM", "PORT", "TÜR", "AD", "OYUNCU", "KAYNAK") + R)
    sunucular = d.get("sunucular", [])
    for i, s in enumerate(sunucular, 1):
        durum = (YES + "AÇIK   " + R) if s.get("acik") else (KIR + "KAPALI " + R)
        oy = "%s/%s" % (s["oyuncu"], s.get("max") or "?") if s.get("oyuncu") is not None else "-"
        kaynak = s.get("kaynak") or ("sabit" if sabit_bul(a, s.get("port", -1)) else "otomatik")
        kaynak = (MAV + kaynak + R) if kaynak == "sabit" else (GRI + kaynak + R)
        print("%-3d %s %-6s %-9s %-30s %-8s %s" % (i, durum, s.get("port", "?"), s.get("tur", ""), (s.get("ad") or "")[:30], oy, kaynak))
    if not sunucular:
        print(GRI + "  (liste boş)" + R)
    if gizli:
        print(SAR + "Gizli portlar: " + ", ".join(str(p) for p in sorted(gizli)) + R)
    print()
    return sunucular


def ekle():
    a = ayar_oku()
    print(K + "\nSunucu ekle / sabitle" + R)
    print(GRI + "Bu VDS'te çalışan CS2/FiveM/RedM/Minecraft sunucusu zaten otomatik görünür;" + R)
    print(GRI + "eklemek ona ad/ikon verir ve kapalıyken de listede tutar." + R)
    port = sor_port()
    mevcut = next((s for s in durum_oku().get("sunucular", []) if s.get("port") == port), None)
    if sabit_bul(a, port):
        print(SAR + "Bu port zaten ekli. Düzenleme açılıyor." + R)
        return duzenle(port)
    host = sor("Sunucu adresi (bu VDS ise Enter)", "")
    tur = tur_sec((mevcut or {}).get("tur"))
    ad = sor("Görünen ad (Enter: sunucunun kendi adı)", (mevcut or {}).get("ad", ""))
    oyun = sor("Alt yazı / oyun adı (Enter: varsayılan)", "")
    print(GRI + "İkon örnekleri (Font Awesome): " + IKON_ORNEK + R)
    ikon = sor("İkon (Enter: varsayılan)", "")
    renk = sor("Renk, ör. #f97316 (Enter: varsayılan)", "")
    baglan = ""
    if tur in ("tcp", "minecraft") or evet_mi("Özel bağlan adresi yazmak ister misin? (genelde gerekmez)", False):
        print(GRI + "Ör. ts3server://ip?port=9987 · boş bırakırsan karta tıklayınca adres kopyalanır" + R)
        baglan = sor("Bağlan adresi", "")
    giris = {"port": port, "tur": tur}
    for k, v in (("host", host), ("ad", ad), ("oyun", oyun), ("ikon", ikon), ("renk", renk), ("baglan", baglan)):
        if v:
            giris[k] = v
    a["sabit"].append(giris)
    if port in [int(p) for p in a["gizle"]]:
        a["gizle"] = [p for p in a["gizle"] if int(p) != port]
    ayar_yaz(a)
    print(YES + "Eklendi." + R)
    tara()
    liste()


def duzenle(port=None):
    a = ayar_oku()
    if port is None:
        port = sor_port("Düzenlenecek port")
    s = sabit_bul(a, port)
    mevcut = next((x for x in durum_oku().get("sunucular", []) if x.get("port") == port), None)
    if not s:
        if not mevcut:
            print(KIR + "Bu portta sunucu yok. Önce 'ekle' kullan." + R)
            return
        s = {"port": port, "tur": mevcut.get("tur")}
        a["sabit"].append(s)
        print(GRI + "Otomatik bulunan sunucu sabitleniyor (ayarları kalıcı olur)." + R)
    print(K + "\nDüzenle: port %d" % port + R + GRI + "  (Enter: aynı kalsın, '-' : sil/varsayılana dön)" + R)
    s["tur"] = tur_sec(s.get("tur"))
    for anahtar, etiket in (("ad", "Görünen ad"), ("oyun", "Alt yazı / oyun adı"), ("ikon", "İkon"),
                            ("renk", "Renk"), ("host", "Sunucu adresi (boş = bu VDS)"), ("baglan", "Bağlan adresi")):
        if anahtar == "ikon":
            print(GRI + "İkon örnekleri: " + IKON_ORNEK + R)
        v = sor(etiket, s.get(anahtar, ""))
        if v == "-":
            s.pop(anahtar, None)
        elif v:
            s[anahtar] = v
    ayar_yaz(a)
    print(YES + "Kaydedildi." + R)
    tara()
    liste()


def kaldir(port=None):
    a = ayar_oku()
    if port is None:
        port = sor_port("Kaldırılacak port")
    if not sabit_bul(a, port):
        print(SAR + "Bu port elle eklenmemiş (otomatik bulunuyor)." + R)
        if evet_mi("Sitede gizlensin mi?", True):
            return gizle(port)
        return
    a["sabit"] = [s for s in a["sabit"] if int(s.get("port", -1)) != port]
    ayar_yaz(a)
    kayit_sil(port)
    print(YES + "Elle eklenen giriş silindi." + R)
    print(GRI + "Sunucu hâlâ çalışıyorsa otomatik olarak listede kalır; tamamen kaldırmak için: sunucu-list gizle %d" % port + R)
    tara()
    liste()


def gizle(port=None):
    a = ayar_oku()
    if port is None:
        port = sor_port("Gizlenecek port")
    if port not in [int(p) for p in a["gizle"]]:
        a["gizle"].append(port)
    ayar_yaz(a)
    print(YES + "Port %d sitede gizlendi." % port + R)
    tara()
    liste()


def goster(port=None):
    a = ayar_oku()
    if port is None:
        port = sor_port("Gösterilecek port")
    a["gizle"] = [p for p in a["gizle"] if int(p) != port]
    ayar_yaz(a)
    print(YES + "Port %d yeniden görünür." % port + R)
    tara()
    liste()


def yenile():
    tara()
    liste()


def menu():
    liste()
    secenekler = [
        ("1", "Şimdi tara / yenile", yenile),
        ("2", "Sunucu ekle / sabitle", ekle),
        ("3", "Düzenle (ad, ikon, tür...)", duzenle),
        ("4", "Kaldır (elle ekleneni sil)", kaldir),
        ("5", "Gizle (sitede gösterme)", gizle),
        ("6", "Göster (gizlemeyi kaldır)", goster),
    ]
    while True:
        for k, ad, _ in secenekler:
            print("  %s%s)%s %s" % (K, k, R, ad))
        print("  %s0)%s Çıkış" % (K, R))
        c = sor("Seçim")
        if c in ("0", "q", "çıkış", "cikis", ""):
            return
        f = next((f for k, _, f in secenekler if k == c), None)
        if f:
            f()
        else:
            print(KIR + "Geçersiz seçim." + R)


# ====================================================================== TUI
# `sunucu-list` (argümansız) bunu açar. Oklar ile gez, kısayol tuşları altta.

FORM_ALANLARI = [
    ("port", "Port"),
    ("host", "Adres (boş = bu VDS)"),
    ("tur", "Tür"),
    ("ad", "Görünen ad"),
    ("oyun", "Alt yazı / oyun"),
    ("ikon", "İkon"),
    ("renk", "Renk (#rrggbb)"),
    ("baglan", "Bağlan adresi"),
]
FORM_IPUCU = {
    "host": "Başka makinedeki sunucu için IP/alan adı. Boşsa bu VDS.",
    "tur": "←/→ ile seç. 'tcp' = yalnız port açık mı (TeamSpeak vb.)",
    "ad": "Boş: sunucunun kendi adı kullanılır.",
    "oyun": "Kartta adın altındaki yazı. Boş: türün varsayılanı.",
    "ikon": "Font Awesome: " + IKON_ORNEK,
    "renk": "Boş: türün rengi. Ör. #f97316",
    "baglan": "Boş: otomatik (steam://, fivem://). Ör. ts3server://ip?port=9987",
}


class Tui:
    def __init__(self, scr):
        import curses
        self.c = curses
        self.scr = scr
        self.sec = 0
        self.ust = 0
        self.mesaj = ("", 0)
        self.satirlar = []
        self.guncelleme = ""
        self.durum_mtime = 0
        curses.curs_set(0)
        scr.keypad(True)
        scr.timeout(1000)
        self.renkler()

    # ---------- çizim yardımcıları
    def renkler(self):
        c = self.c
        c.start_color()
        try:
            c.use_default_colors()
            bg = -1
        except c.error:
            bg = c.COLOR_BLACK
        cift = {"yesil": (c.COLOR_GREEN, bg), "kirmizi": (c.COLOR_RED, bg), "sari": (c.COLOR_YELLOW, bg),
                "mavi": (c.COLOR_CYAN, bg), "beyaz": (c.COLOR_WHITE, bg), "secili": (c.COLOR_BLACK, c.COLOR_CYAN),
                "baslik": (c.COLOR_BLACK, c.COLOR_YELLOW), "alan": (c.COLOR_WHITE, c.COLOR_BLUE)}
        self.r = {}
        for i, (k, (on, ark)) in enumerate(cift.items(), 1):
            c.init_pair(i, on, ark)
            self.r[k] = c.color_pair(i)
        self.r["gri"] = self.r["beyaz"] | c.A_DIM

    def yaz(self, y, x, metin, attr=0, en=None):
        h, w = self.scr.getmaxyx()
        if y < 0 or y >= h or x >= w:
            return
        yer = w - x - (1 if y == h - 1 else 0)
        if en is not None:
            yer = min(yer, en)
        if yer <= 0:
            return
        try:
            self.scr.addstr(y, x, str(metin)[:yer], attr)
        except self.c.error:
            pass

    def kutu(self, y, x, h, w, baslik=None, attr=0):
        self.yaz(y, x, "╭" + "─" * (w - 2) + "╮", attr)
        for i in range(1, h - 1):
            self.yaz(y + i, x, "│" + " " * (w - 2) + "│", attr)
        self.yaz(y + h - 1, x, "╰" + "─" * (w - 2) + "╯", attr)
        if baslik:
            self.yaz(y, x + 2, " " + baslik + " ", attr | self.c.A_BOLD)

    def bildir(self, metin, tur="yesil"):
        self.mesaj = (metin, time.time(), tur)

    # ---------- veri
    def yukle(self, zorla=False):
        try:
            mt = os.path.getmtime(DURUM)
        except OSError:
            mt = 0
        if not zorla and mt == self.durum_mtime and self.satirlar:
            return
        self.durum_mtime = mt
        a = ayar_oku()
        d = durum_oku()
        self.guncelleme = d.get("guncelleme", "")
        satirlar = []
        for s in d.get("sunucular", []):
            s = dict(s)
            s["sabit"] = bool(sabit_bul(a, s.get("port", -1)))
            satirlar.append(s)
        for p in sorted(int(x) for x in a["gizle"]):
            sb = sabit_bul(a, p) or {}
            satirlar.append({"port": p, "tur": sb.get("tur", ""), "ad": sb.get("ad") or "(gizli sunucu)",
                             "gizli": True, "sabit": bool(sb), "acik": False})
        self.satirlar = satirlar
        self.sec = max(0, min(self.sec, len(satirlar) - 1))

    def secili(self):
        return self.satirlar[self.sec] if self.satirlar else None

    def tara(self):
        self.bildir("Taranıyor…", "sari")
        self.ciz()
        self.scr.refresh()
        subprocess.run([sys.executable, TARAYICI], check=False, capture_output=True)
        self.yukle(zorla=True)

    # ---------- ana ekran
    def ciz(self):
        c = self.c
        scr = self.scr
        scr.erase()
        h, w = scr.getmaxyx()
        if h < 12 or w < 60:
            self.yaz(0, 0, "Pencere çok küçük (en az 60x12).", self.r["kirmizi"])
            return
        acik = sum(1 for s in self.satirlar if s.get("acik"))
        kapali = sum(1 for s in self.satirlar if not s.get("acik") and not s.get("gizli"))
        gizli = sum(1 for s in self.satirlar if s.get("gizli"))
        self.yaz(0, 0, " " * w, self.r["baslik"])
        self.yaz(0, 1, " ZEYTHAN · Sunucularımız ", self.r["baslik"] | c.A_BOLD)
        saat = self.guncelleme.replace("T", " ").replace("Z", " UTC") if self.guncelleme else "?"
        self.yaz(0, max(28, w - len(saat) - 16), "son tarama " + saat, self.r["baslik"])
        self.yaz(1, 1, "● %d açık" % acik, self.r["yesil"] | c.A_BOLD)
        self.yaz(1, 13, "● %d kapalı" % kapali, self.r["kirmizi"] | c.A_BOLD)
        self.yaz(1, 27, "● %d gizli" % gizli, self.r["gri"])
        self.yaz(1, 40, "zeythann.com.tr", self.r["gri"])

        # tablo
        sut = [("DURUM", 8), ("PORT", 7), ("TÜR", 10), ("AD", max(16, w - 62)), ("OYUNCU", 9), ("KAYNAK", 9)]
        x = 2
        for ad, gen in sut:
            self.yaz(3, x, ad, c.A_BOLD | self.r["gri"])
            x += gen + 1
        liste_h = h - 13
        if self.sec < self.ust:
            self.ust = self.sec
        if self.sec >= self.ust + liste_h:
            self.ust = self.sec - liste_h + 1
        for i, s in enumerate(self.satirlar[self.ust:self.ust + liste_h]):
            idx = self.ust + i
            y = 4 + i
            sec = idx == self.sec
            if s.get("gizli"):
                durum, dr = "GİZLİ", self.r["gri"]
            elif s.get("acik"):
                durum, dr = "● AÇIK", self.r["yesil"] | c.A_BOLD
            else:
                durum, dr = "● KAPALI", self.r["kirmizi"]
            oy = "%s/%s" % (s["oyuncu"], s.get("max") or "?") if s.get("oyuncu") is not None else "-"
            kaynak = "gizli" if s.get("gizli") else ("sabit" if s.get("sabit") else "otomatik")
            deger = [durum, str(s.get("port", "")), s.get("tur", ""), s.get("ad", ""), oy, kaynak]
            if sec:
                self.yaz(y, 1, " " * (w - 2), self.r["secili"])
            x = 2
            for (ad, gen), v in zip(sut, deger):
                attr = self.r["secili"] if sec else (dr if ad == "DURUM" else (self.r["mavi"] if v == "sabit" else (self.r["gri"] if ad == "KAYNAK" else 0)))
                self.yaz(y, x, v, attr, gen)
                x += gen + 1
        if not self.satirlar:
            self.yaz(5, 2, "Liste boş. 'a' ile sunucu ekle.", self.r["gri"])

        # ayrıntı
        s = self.secili()
        dy = h - 8
        self.kutu(dy, 0, 6, w, "Ayrıntı", self.r["gri"])
        if s:
            self.yaz(dy + 1, 2, (s.get("ad") or "") + ("  ·  " + s["oyun"] if s.get("oyun") else ""), c.A_BOLD)
            self.yaz(dy + 2, 2, "Adres : " + (s.get("adres") or "-"))
            self.yaz(dy + 3, 2, "Bağlan: " + (s.get("baglan") or "(tıklayınca adres kopyalanır)"))
            ek = []
            if s.get("harita"):
                ek.append("Harita: " + s["harita"])
            if s.get("ikon"):
                ek.append("İkon: " + s["ikon"])
            if s.get("gizli"):
                ek.append("Sitede gösterilmiyor ('g' ile göster)")
            elif not s.get("sabit"):
                ek.append("Otomatik bulundu ('d' ile ad/ikon ver)")
            self.yaz(dy + 4, 2, "   ".join(ek), self.r["gri"])

        # alt çubuk
        tuslar = [("↑↓", "gez"), ("a", "ekle"), ("d/Enter", "düzenle"), ("k", "kaldır"), ("g", "gizle/göster"), ("r", "tara"), ("q", "çık")]
        x = 1
        for t, ad in tuslar:
            self.yaz(h - 1, x, " " + t + " ", self.r["secili"] | c.A_BOLD)
            x += len(t) + 2
            self.yaz(h - 1, x, " " + ad + "  ")
            x += len(ad) + 3
        m = self.mesaj
        if m[0] and time.time() - m[1] < 4:
            self.yaz(h - 2, 1, m[0], self.r.get(m[2], 0) | c.A_BOLD)

    # ---------- pencereler
    def onay(self, soru):
        h, w = self.scr.getmaxyx()
        gen = min(w - 4, max(40, len(soru) + 6))
        y, x = h // 2 - 2, (w - gen) // 2
        self.kutu(y, x, 5, gen, "Onay", self.r["sari"])
        self.yaz(y + 1, x + 2, soru, 0, gen - 4)
        self.yaz(y + 3, x + 2, "e = evet    diğer tuş = vazgeç", self.r["gri"])
        self.scr.timeout(-1)
        t = self.scr.get_wch()
        self.scr.timeout(1000)
        return t in ("e", "E", "y", "Y")

    def form(self, baslik, degerler, port_kilitli=False):
        """Alan düzenleme penceresi. Kaydedilirse dict, iptalse None döner."""
        c = self.c
        tur_kod = [k for k, _ in TURLER]
        d = {k: str(degerler.get(k, "") or "") for k, _ in FORM_ALANLARI}
        if d["tur"] not in tur_kod:
            d["tur"] = "cs2"
        alan = 3 if port_kilitli else 0  # düzenlemede "Görünen ad"dan başla
        hata = ""
        c.curs_set(1)
        self.scr.timeout(-1)
        try:
            while True:
                self.ciz()
                h, w = self.scr.getmaxyx()
                gen = min(w - 2, 86)
                yuk = len(FORM_ALANLARI) + 7
                y0, x0 = max(0, (h - yuk) // 2), (w - gen) // 2
                self.kutu(y0, x0, yuk, gen, baslik, self.r["mavi"])
                etiket_g = 22
                kutu_g = gen - etiket_g - 5
                imlec = None
                for i, (k, et) in enumerate(FORM_ALANLARI):
                    y = y0 + 1 + i
                    aktif = i == alan
                    self.yaz(y, x0 + 2, et, (c.A_BOLD if aktif else self.r["gri"]))
                    if k == "tur":
                        ad = dict(TURLER)[d["tur"]]
                        metin = "◀ %s ▶  %s" % (d["tur"], ad)
                    else:
                        metin = d[k]
                    if k == "port" and port_kilitli:
                        self.yaz(y, x0 + etiket_g + 2, metin + "  (değişmez)", self.r["gri"], kutu_g)
                        continue
                    attr = self.r["alan"] if aktif else self.r["beyaz"] | c.A_UNDERLINE
                    gorunen = metin[-(kutu_g - 1):] if k != "tur" else metin
                    self.yaz(y, x0 + etiket_g + 2, gorunen.ljust(kutu_g), attr, kutu_g)
                    if aktif and k != "tur":
                        imlec = (y, x0 + etiket_g + 2 + len(gorunen))
                ipucu_y = y0 + len(FORM_ALANLARI) + 2
                self.yaz(ipucu_y, x0 + 2, FORM_IPUCU.get(FORM_ALANLARI[alan][0], ""), self.r["gri"], gen - 4)
                if hata:
                    self.yaz(ipucu_y + 1, x0 + 2, hata, self.r["kirmizi"] | c.A_BOLD, gen - 4)
                self.yaz(ipucu_y + 3, x0 + 2, "Enter kaydet · Esc iptal · ↑↓/Tab alan · ←→ tür · Ctrl-U alanı temizle", self.r["sari"], gen - 4)
                if imlec:
                    c.curs_set(1)
                    try:
                        self.scr.move(*imlec)
                    except c.error:
                        pass
                else:
                    c.curs_set(0)
                self.scr.refresh()

                t = self.scr.get_wch()
                k = FORM_ALANLARI[alan][0]
                if t == "\x1b":
                    return None
                if t in ("\n", "\r") or t == c.KEY_ENTER:
                    if not d["port"].isdigit() or not 0 < int(d["port"]) < 65536:
                        hata = "Port 1-65535 arası bir sayı olmalı."
                        alan = 0
                        continue
                    return d
                if t in (c.KEY_DOWN, "\t"):
                    alan = (alan + 1) % len(FORM_ALANLARI)
                    if port_kilitli and alan == 0:
                        alan = 1
                elif t in (c.KEY_UP, c.KEY_BTAB):
                    alan = (alan - 1) % len(FORM_ALANLARI)
                    if port_kilitli and alan == 0:
                        alan = len(FORM_ALANLARI) - 1
                elif k == "tur" and t in (c.KEY_LEFT, c.KEY_RIGHT, " "):
                    i = tur_kod.index(d["tur"]) + (-1 if t == c.KEY_LEFT else 1)
                    d["tur"] = tur_kod[i % len(tur_kod)]
                elif k == "tur":
                    continue
                elif t in (c.KEY_BACKSPACE, "\x7f", "\b", "\x08"):
                    d[k] = d[k][:-1]
                elif t == "\x15":  # Ctrl-U
                    d[k] = ""
                elif isinstance(t, str) and t.isprintable():
                    if k == "port" and not t.isdigit():
                        continue
                    d[k] += t
                hata = ""
        finally:
            c.curs_set(0)
            self.scr.timeout(1000)

    # ---------- işlemler
    def ekle(self):
        d = self.form("Sunucu ekle", {"tur": "cs2"})
        if not d:
            return
        a = ayar_oku()
        port = int(d["port"])
        a["sabit"] = [s for s in a["sabit"] if int(s.get("port", -1)) != port]
        a["sabit"].append(self.giris(d))
        a["gizle"] = [p for p in a["gizle"] if int(p) != port]
        ayar_yaz(a)
        self.tara()
        self.konuma_git(port)
        self.bildir("Port %d eklendi." % port)

    def duzenle(self):
        s = self.secili()
        if not s:
            return self.ekle()
        a = ayar_oku()
        port = int(s["port"])
        sb = sabit_bul(a, port) or {"port": port, "tur": s.get("tur") or "cs2"}
        d = self.form("Düzenle · port %d" % port, sb, port_kilitli=True)
        if not d:
            return
        a["sabit"] = [x for x in a["sabit"] if int(x.get("port", -1)) != port]
        a["sabit"].append(self.giris(d))
        ayar_yaz(a)
        self.tara()
        self.konuma_git(port)
        self.bildir("Port %d kaydedildi." % port)

    def kaldir(self):
        s = self.secili()
        if not s:
            return
        port = int(s["port"])
        a = ayar_oku()
        if not sabit_bul(a, port):
            if s.get("gizli"):
                self.bildir("Bu port zaten gizli. 'g' ile göster.", "sari")
                return
            if self.onay("Port %d otomatik bulunuyor, silinemez. Sitede gizlensin mi?" % port):
                self.gizle_goster()
            return
        if not self.onay("Port %d için elle girilen ayarlar silinsin mi?" % port):
            return
        a["sabit"] = [x for x in a["sabit"] if int(x.get("port", -1)) != port]
        ayar_yaz(a)
        kayit_sil(port)
        self.tara()
        self.bildir("Port %d ayarları silindi. Hâlâ çalışıyorsa otomatik görünür ('g' ile gizle)." % port)

    def gizle_goster(self):
        s = self.secili()
        if not s:
            return
        port = int(s["port"])
        a = ayar_oku()
        if port in [int(p) for p in a["gizle"]]:
            a["gizle"] = [p for p in a["gizle"] if int(p) != port]
            mesaj = "Port %d yeniden sitede." % port
        else:
            a["gizle"].append(port)
            mesaj = "Port %d sitede gizlendi." % port
        ayar_yaz(a)
        self.tara()
        self.konuma_git(port)
        self.bildir(mesaj)

    @staticmethod
    def giris(d):
        g = {"port": int(d["port"]), "tur": d["tur"]}
        for k in ("host", "ad", "oyun", "ikon", "renk", "baglan"):
            if d.get(k, "").strip():
                g[k] = d[k].strip()
        return g

    def konuma_git(self, port):
        for i, s in enumerate(self.satirlar):
            if s.get("port") == port:
                self.sec = i
                return

    # ---------- döngü
    def calis(self):
        c = self.c
        self.yukle(zorla=True)
        while True:
            self.yukle()
            self.ciz()
            self.scr.refresh()
            try:
                t = self.scr.get_wch()
            except c.error:
                continue
            if t in ("q", "Q", "\x1b"):
                return
            if t == c.KEY_DOWN:
                self.sec = min(self.sec + 1, max(0, len(self.satirlar) - 1))
            elif t == c.KEY_UP:
                self.sec = max(0, self.sec - 1)
            elif t == c.KEY_HOME:
                self.sec = 0
            elif t == c.KEY_END:
                self.sec = max(0, len(self.satirlar) - 1)
            elif t in ("a", "A", "e", "E", c.KEY_IC):
                self.ekle()
            elif t in ("d", "D", "\n", "\r", c.KEY_ENTER):
                self.duzenle()
            elif t in ("k", "K", "s", "S", c.KEY_DC):
                self.kaldir()
            elif t in ("g", "G", "h", "H"):
                self.gizle_goster()
            elif t in ("r", "R", c.KEY_F5):
                self.tara()
                self.bildir("Tarandı.")
            elif t == c.KEY_RESIZE:
                self.scr.erase()


def tui():
    import curses
    import locale
    # PuTTY LANG göndermeyebilir: Türkçe karakter ve kutu çizimi için UTF-8.
    if "UTF-8" not in (os.environ.get("LC_ALL", "") + os.environ.get("LANG", "")).upper():
        os.environ["LC_ALL"] = "C.UTF-8"
    locale.setlocale(locale.LC_ALL, "")
    os.environ.setdefault("ESCDELAY", "25")
    curses.wrapper(lambda scr: Tui(scr).calis())


def main():
    if os.geteuid() != 0:
        print(KIR + "root olarak çalıştır." + R)
        sys.exit(1)
    arg = sys.argv[1:]
    if not arg:
        if sys.stdin.isatty() and sys.stdout.isatty():
            try:
                return tui()
            except Exception as hata:  # terminal desteklemiyorsa düz menü
                print(SAR + "TUI açılamadı (%s), düz menüye geçiliyor." % hata + R)
        return menu()
    if arg[0].lower() in ("menu", "menü"):
        return menu()
    komut = arg[0].lower()
    port = int(arg[1]) if len(arg) > 1 and arg[1].isdigit() else None
    komutlar = {
        "liste": lambda: liste(), "list": lambda: liste(), "ls": lambda: liste(),
        "yenile": yenile, "tara": yenile,
        "ekle": ekle, "add": ekle,
        "duzenle": lambda: duzenle(port), "düzenle": lambda: duzenle(port), "edit": lambda: duzenle(port),
        "kaldir": lambda: kaldir(port), "kaldır": lambda: kaldir(port), "sil": lambda: kaldir(port), "rm": lambda: kaldir(port),
        "gizle": lambda: gizle(port), "hide": lambda: gizle(port),
        "goster": lambda: goster(port), "göster": lambda: goster(port), "show": lambda: goster(port),
    }
    if komut in komutlar:
        komutlar[komut]()
    else:
        print(__doc__)


if __name__ == "__main__":
    main()
