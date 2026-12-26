// ZEYTHAN "Sunucularımız" penceresi.
// Veri: sunucu-durum.json. VDS'te scripts/sunucu-durum.py her dakika oyun
// sunucularını kendisi bulur (yeni kurulan sunucu otomatik listeye girer).
// Karta tıklamak oyunu açıp sunucuya bağlar. Bootstrap'a bağlı değil:
// [data-sunucular-ac] olan öğe pencereyi açar, [data-sunucular-ozet] "x açık" yazar.
(function () {
  'use strict';

  var DURUM_URL = './sunucu-durum.json';
  var ESKI_SN = 300; // durum bundan eskiyse güvenme
  var YENILE_MS = 30000;

  var sunucular = null;
  var guncelleme = 0;
  var pencere = null;
  var zamanlayici = null;

  function el(etiket, sinif, metin) {
    var e = document.createElement(etiket);
    if (sinif) e.className = sinif;
    if (metin != null) e.textContent = metin;
    return e;
  }

  function yukle() {
    return fetch(DURUM_URL + '?t=' + Date.now(), { cache: 'no-store' })
      .then(function (y) { if (!y.ok) throw new Error(y.status); return y.json(); })
      .then(function (j) {
        sunucular = j.sunucular || [];
        guncelleme = Date.parse(j.guncelleme) || 0;
        if ((Date.now() - guncelleme) / 1000 > ESKI_SN) {
          sunucular.forEach(function (s) { s.acik = false; s.bilinmiyor = true; });
        }
      });
  }

  function ozetGuncelle() {
    if (!sunucular) return;
    var acik = sunucular.filter(function (s) { return s.acik; }).length;
    document.querySelectorAll('[data-sunucular-ozet]').forEach(function (e) {
      e.textContent = acik + ' açık';
      e.classList.toggle('zs-ozet-acik', acik > 0);
    });
  }

  function kopyala(metin) {
    if (navigator.clipboard && window.isSecureContext) {
      return navigator.clipboard.writeText(metin).catch(function () { yedekKopyala(metin); });
    }
    yedekKopyala(metin);
    return Promise.resolve();
  }

  function yedekKopyala(metin) {
    var t = document.createElement('textarea');
    t.value = metin; t.setAttribute('readonly', '');
    t.style.position = 'fixed'; t.style.opacity = '0';
    document.body.appendChild(t); t.select();
    try { document.execCommand('copy'); } catch (e) { /* yok say */ }
    t.remove();
  }

  function bildir(alt, yazi) {
    var eski = alt.dataset.eski || alt.textContent;
    alt.dataset.eski = eski;
    alt.textContent = yazi;
    clearTimeout(alt._z);
    alt._z = setTimeout(function () { alt.textContent = eski; delete alt.dataset.eski; }, 1800);
  }

  function kart(s) {
    var baglanabilir = s.acik && s.baglan;
    var k = el(baglanabilir ? 'a' : 'div', 'zs-kart' + (s.acik ? '' : ' zs-kapali'));
    k.style.setProperty('--zs-renk', s.renk || '#ff9a3d');
    k.title = s.komut || s.adres || '';
    if (baglanabilir) k.href = s.baglan;

    var ikon = el('div', 'zs-ikon');
    ikon.innerHTML = '<i class="' + (s.ikon || 'fas fa-server') + '" aria-hidden="true"></i>';

    var bilgi = el('div', 'zs-bilgi');
    bilgi.appendChild(el('p', 'zs-ad', s.ad));
    var alt = el('span', 'zs-alt', (s.acik ? 'Açık' : s.bilinmiyor ? 'Bilinmiyor' : 'Kapalı') + ' · ' + (s.oyun || ''));
    bilgi.appendChild(alt);

    var sayi = el('div', 'zs-sayi');
    if (s.acik && s.oyuncu != null) {
      sayi.appendChild(el('strong', null, String(s.oyuncu)));
      sayi.appendChild(el('span', null, (s.max ? '/' + s.max + ' ' : '') + 'kişi'));
    }

    var kopya = el('button', 'zs-kopya');
    kopya.type = 'button';
    kopya.setAttribute('aria-label', 'Adresi kopyala');
    kopya.innerHTML = '<i class="fas fa-copy" aria-hidden="true"></i>';
    kopya.addEventListener('click', function (e) {
      e.preventDefault(); e.stopPropagation();
      kopyala(s.komut || s.adres).then(function () { bildir(alt, 'Kopyalandı: ' + (s.komut || s.adres)); });
    });

    // Bağlantı adresi olmayan (ör. Minecraft) açık sunucu: tıklayınca adresi kopyala.
    if (s.acik && !s.baglan) {
      k.classList.add('zs-tiklanir');
      k.addEventListener('click', function () {
        kopyala(s.adres).then(function () { bildir(alt, 'Adres kopyalandı, oyunda yapıştır'); });
      });
    }

    k.appendChild(ikon); k.appendChild(bilgi); k.appendChild(sayi); k.appendChild(kopya);
    return k;
  }

  function saat(ms) {
    var d = new Date(ms);
    return ('0' + d.getHours()).slice(-2) + ':' + ('0' + d.getMinutes()).slice(-2);
  }

  function ciz() {
    if (!pencere) return;
    var izgara = pencere.querySelector('.zs-izgara');
    var ozet = pencere.querySelector('.zs-ozet');
    izgara.textContent = '';
    ozet.textContent = '';
    if (!sunucular) {
      izgara.appendChild(el('p', 'zs-bos', 'Yükleniyor…'));
      return;
    }
    if (!sunucular.length) {
      izgara.appendChild(el('p', 'zs-bos', 'Şu an listelenecek sunucu yok.'));
    }
    var acik = 0;
    sunucular.forEach(function (s) { if (s.acik) acik++; izgara.appendChild(kart(s)); });
    var p1 = el('span', 'zs-hap zs-hap-acik'); p1.innerHTML = '<i class="fas fa-circle" aria-hidden="true"></i> ';
    p1.appendChild(document.createTextNode(acik + ' açık'));
    var p2 = el('span', 'zs-hap zs-hap-kapali'); p2.innerHTML = '<i class="fas fa-circle" aria-hidden="true"></i> ';
    p2.appendChild(document.createTextNode((sunucular.length - acik) + ' kapalı'));
    ozet.appendChild(p1); ozet.appendChild(p2);
    if (guncelleme) ozet.appendChild(el('span', 'zs-saat', 'Son güncelleme ' + saat(guncelleme)));
  }

  function yenile() {
    return yukle().then(function () { ciz(); ozetGuncelle(); }).catch(function () {
      if (pencere && !sunucular) {
        var iz = pencere.querySelector('.zs-izgara');
        iz.textContent = '';
        iz.appendChild(el('p', 'zs-bos', 'Sunucu durumu şu an alınamadı. Biraz sonra tekrar dene.'));
      }
    });
  }

  function pencereOlustur() {
    pencere = document.createElement('dialog');
    pencere.className = 'zs-pencere';
    pencere.setAttribute('aria-labelledby', 'zsBaslik');
    pencere.innerHTML =
      '<div class="zs-kutu">' +
      '<header class="zs-ust"><h2 id="zsBaslik"><i class="fas fa-server" aria-hidden="true"></i> Sunucularımız</h2>' +
      '<button type="button" class="zs-x" aria-label="Kapat">&times;</button></header>' +
      '<div class="zs-govde"><div class="zs-ozet"></div><div class="zs-izgara"></div>' +
      '<p class="zs-ipucu">Karta tıkla, oyun açılıp sunucuya bağlanır.</p></div>' +
      '<footer class="zs-son"><button type="button" class="zs-kapat">Kapat</button></footer>' +
      '</div>';
    pencere.querySelector('.zs-x').addEventListener('click', kapat);
    pencere.querySelector('.zs-kapat').addEventListener('click', kapat);
    pencere.addEventListener('click', function (e) { if (e.target === pencere) kapat(); });
    pencere.addEventListener('close', function () { clearInterval(zamanlayici); zamanlayici = null; });
    pencere.addEventListener('close', function () {
      if (location.hash === '#sunucular') history.replaceState(history.state, '', location.pathname + location.search);
    });
    document.body.appendChild(pencere);
  }

  function ac(e) {
    if (e) e.preventDefault();
    if (!pencere) pencereOlustur();
    if (typeof pencere.showModal === 'function') { if (!pencere.open) pencere.showModal(); }
    else pencere.setAttribute('open', '');
    ciz();
    yenile();
    clearInterval(zamanlayici);
    zamanlayici = setInterval(yenile, YENILE_MS);
    history.replaceState(history.state, '', '#sunucular');
  }

  function kapat() {
    if (!pencere) return;
    if (typeof pencere.close === 'function') pencere.close(); else pencere.removeAttribute('open');
  }

  function stilEkle() {
    var css =
      '.zs-pencere{position:fixed;inset:0;margin:auto;height:fit-content;border:0;padding:0;background:transparent;color:#eef2fa;width:min(800px,calc(100% - 1.5rem));max-width:none;max-height:calc(100% - 2rem)}' +
      '.zs-pencere::backdrop{background:rgba(3,6,12,.7);backdrop-filter:blur(3px)}' +
      '.zs-pencere[open]{animation:zsGir .18s ease-out}@keyframes zsGir{from{opacity:0;transform:translateY(10px) scale(.98)}}' +
      '.zs-kutu{background:#161b22;border:1px solid #30363d;border-radius:14px;box-shadow:0 24px 70px rgba(0,0,0,.55);display:flex;flex-direction:column;max-height:calc(100vh - 2rem);overflow:hidden}' +
      '.zs-ust{display:flex;align-items:center;justify-content:space-between;padding:1rem 1.25rem;border-bottom:1px solid #30363d}' +
      '.zs-ust h2{font-size:1.25rem;margin:0;font-weight:500}.zs-ust h2 i{margin-right:.4rem}' +
      '.zs-x{background:none;border:0;color:#a7b0c0;font-size:1.9rem;line-height:1;cursor:pointer;padding:0 .2rem}.zs-x:hover{color:#fff}' +
      '.zs-govde{padding:1.1rem 1.25rem;overflow:auto}' +
      '.zs-ozet{display:flex;flex-wrap:wrap;align-items:center;gap:.6rem;margin-bottom:1.2rem}' +
      '.zs-hap{display:inline-flex;align-items:center;gap:.45rem;padding:.5rem 1rem;border:1px solid rgba(151,170,198,.16);border-radius:999px;background:rgba(18,25,36,.72);font-size:.92rem;font-weight:600}' +
      '.zs-hap i{font-size:.62rem}.zs-hap-acik i{color:#3fb950}.zs-hap-kapali i{color:#f85149}' +
      '.zs-saat{margin-left:auto;color:#a7b0c0;font-size:.82rem}' +
      '.zs-izgara{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:.85rem}' +
      '.zs-kart{position:relative;display:flex;align-items:center;gap:1rem;min-width:0;padding:1rem 1.15rem;border:1px solid rgba(151,170,198,.16);border-radius:18px;background:linear-gradient(145deg,rgba(21,29,42,.92),rgba(13,18,27,.94));color:inherit;text-decoration:none;transition:transform .2s ease,border-color .2s ease,box-shadow .2s ease}' +
      'a.zs-kart,.zs-kart.zs-tiklanir{cursor:pointer}' +
      'a.zs-kart:hover,.zs-kart.zs-tiklanir:hover{color:inherit;transform:translateY(-3px);border-color:color-mix(in srgb,var(--zs-renk) 55%,transparent);box-shadow:0 14px 30px rgba(0,0,0,.28)}' +
      '.zs-kart.zs-kapali{opacity:.5;filter:grayscale(.85)}' +
      '.zs-ikon{flex:none;width:56px;height:56px;display:grid;place-items:center;border-radius:16px;font-size:1.5rem;color:var(--zs-renk);border:1px solid color-mix(in srgb,var(--zs-renk) 35%,transparent);background:color-mix(in srgb,var(--zs-renk) 16%,#0d121b)}' +
      '.zs-bilgi{flex:1 1 auto;min-width:0}' +
      '.zs-ad{margin:0;overflow:hidden;color:#f4f6fb;font-size:1.02rem;font-weight:650;line-height:1.3;text-overflow:ellipsis;white-space:nowrap}' +
      '.zs-alt{display:block;color:#a7b0c0;font-size:.8rem;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}' +
      '.zs-alt::before{content:"";display:inline-block;width:7px;height:7px;border-radius:50%;background:#3fb950;margin-right:.4rem;vertical-align:middle}' +
      '.zs-kapali .zs-alt::before{background:#f85149}' +
      '.zs-sayi{flex:none;display:flex;align-items:baseline;gap:.3rem}' +
      '.zs-sayi strong{color:#fff;font-size:1.55rem;font-weight:750;line-height:1}.zs-sayi span{color:#a7b0c0;font-size:.78rem}' +
      '.zs-kopya{position:absolute;top:.4rem;right:.45rem;border:0;background:none;color:#a7b0c0;font-size:.75rem;padding:.2rem .3rem;border-radius:6px;cursor:pointer;opacity:0;transition:opacity .15s}' +
      '.zs-kart:hover .zs-kopya,.zs-kopya:focus-visible{opacity:.8}.zs-kopya:hover{color:#fff;background:rgba(255,255,255,.08)}' +
      '@media(hover:none){.zs-kopya{opacity:.6}}' +
      '.zs-bos{grid-column:1/-1;padding:2rem 1rem;border:1px dashed rgba(151,170,198,.16);border-radius:18px;color:#a7b0c0;text-align:center;margin:0}' +
      '.zs-ipucu{margin:1rem 0 0;color:#8b93a3;font-size:.78rem;text-align:center}' +
      '.zs-son{display:flex;justify-content:flex-end;padding:.8rem 1.25rem;border-top:1px solid #30363d}' +
      '.zs-kapat{border:0;border-radius:999px;padding:.55rem 1.4rem;background:#1f2630;color:#fff;font-weight:600;cursor:pointer}.zs-kapat:hover{background:#2a3340}' +
      '@media(max-width:640px){.zs-izgara{grid-template-columns:1fr}.zs-saat{margin-left:0;width:100%}}' +
      '@media(max-width:380px){.zs-kart{gap:.7rem;padding:.8rem .9rem}.zs-ikon{width:46px;height:46px;border-radius:13px}.zs-sayi strong{font-size:1.3rem}}' +
      '@media(prefers-reduced-motion:reduce){.zs-kart:hover{transform:none}}' +
      '[data-sunucular-ozet]{display:inline-block;font-size:.72rem;font-weight:700;padding:.15rem .5rem;border-radius:999px;background:rgba(0,0,0,.25);margin-left:.35rem;vertical-align:middle}' +
      '[data-sunucular-ozet]:empty{display:none}' +
      '[data-sunucular-ozet].zs-ozet-acik::before{content:"";display:inline-block;width:7px;height:7px;border-radius:50%;background:#4ade80;margin-right:.35rem;vertical-align:middle}';
    var s = document.createElement('style');
    s.textContent = css;
    document.head.appendChild(s);
  }

  function baslat() {
    stilEkle();
    document.addEventListener('click', function (e) {
      var t = e.target.closest && e.target.closest('[data-sunucular-ac]');
      if (t) ac(e);
    });
    if (location.hash === '#sunucular') ac();
    yukle().then(ozetGuncelle).catch(function () {});
  }

  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', baslat);
  else baslat();
})();
