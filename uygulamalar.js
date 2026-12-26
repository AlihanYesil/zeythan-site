// ZEYTHAN "Uygulamalarımız" penceresi.
// Görünüm "Sunucularımız" penceresiyle aynı: zs-* stilleri sunucular.js ekler,
// bu yüzden sayfada sunucular.js de yüklü olmalı. [data-uygulamalar-ac] olan
// öğe pencereyi açar; karta tıklamak uygulamanın tanıtım sayfasını açar.
// Yeni uygulama: UYGULAMALAR listesine bir satır ekle.
(function () {
  'use strict';

  var UYGULAMALAR = [
    { ad: 'Zeythan Launcher', aciklama: 'Uygulamaların ve oyunların tek yerde', sayfa: './zeythan-launcher', logo: './zeythan-launcher-logo.png', renk: '#2fbf71' },
    { ad: 'ZeythanDPI', aciklama: "Discord'a tek tıkla bağlan", sayfa: './zeythandpi', logo: './zeythandpi-logo.svg', renk: '#22c55e' },
    { ad: 'Zeythan Downloader', aciklama: 'Hızlı indirme, video ve fotoğraf', sayfa: './zeythan-downloader', logo: './zeythan-downloader-logo.png', renk: '#3b82f6' },
    { ad: 'CleanerPro', aciklama: "Gereksiz dosya temizliği, RAM'i rahatlatır", sayfa: './temizlikpro', logo: './temizlikpro-logo.png', renk: '#a855f7' },
    { ad: 'RemoteZ', aciklama: 'Sunucuna tek tıkla bağlan', sayfa: './remotez', logo: './remotez-logo.png', renk: '#f59e0b' },
    { ad: 'GameOptimizer', aciklama: 'Oyun ayarlarını tek tıkla yap', sayfa: './oyunayar', logo: './oyunayar-logo.png', renk: '#06b6d4' },
    { ad: 'Geçit', aciklama: 'Laptoplar için önerilen DPI aracı', sayfa: './gecit', logo: './gecit-logo.svg', renk: '#6366f1' },
  ];

  var pencere = null;

  function el(etiket, sinif, metin) {
    var e = document.createElement(etiket);
    if (sinif) e.className = sinif;
    if (metin != null) e.textContent = metin;
    return e;
  }

  function kart(u) {
    var k = el('a', 'zs-kart');
    k.href = u.sayfa;
    k.style.setProperty('--zs-renk', u.renk);
    var ikon = el('div', 'zs-ikon zu-ikon');
    var img = el('img');
    img.src = u.logo; img.alt = ''; img.width = 34; img.height = 34; img.loading = 'lazy';
    ikon.appendChild(img);
    var bilgi = el('div', 'zs-bilgi');
    bilgi.appendChild(el('p', 'zs-ad', u.ad));
    bilgi.appendChild(el('span', 'zs-alt zu-alt', u.aciklama));
    var ok = el('div', 'zu-ok');
    ok.innerHTML = '<i class="fas fa-arrow-right" aria-hidden="true"></i>';
    k.appendChild(ikon); k.appendChild(bilgi); k.appendChild(ok);
    return k;
  }

  function pencereOlustur() {
    pencere = document.createElement('dialog');
    pencere.className = 'zs-pencere';
    pencere.setAttribute('aria-labelledby', 'zuBaslik');
    pencere.innerHTML =
      '<div class="zs-kutu">' +
      '<header class="zs-ust"><h2 id="zuBaslik"><i class="fas fa-grip" aria-hidden="true"></i> Uygulamalarımız</h2>' +
      '<button type="button" class="zs-x" aria-label="Kapat">&times;</button></header>' +
      '<div class="zs-govde"><div class="zs-ozet"></div><div class="zs-izgara"></div>' +
      '<p class="zs-ipucu">Karta tıkla, uygulamanın ne işe yaradığını ve indirme düğmesini gör.</p></div>' +
      '<footer class="zs-son"><button type="button" class="zs-kapat">Kapat</button></footer>' +
      '</div>';
    var ozet = pencere.querySelector('.zs-ozet');
    var p1 = el('span', 'zs-hap'); p1.innerHTML = '<i class="fas fa-grip" aria-hidden="true"></i> ';
    p1.appendChild(document.createTextNode(UYGULAMALAR.length + ' uygulama'));
    var p2 = el('span', 'zs-hap'); p2.innerHTML = '<i class="fas fa-download" aria-hidden="true"></i> ';
    p2.appendChild(document.createTextNode('İndirmesi ücretsiz'));
    ozet.appendChild(p1); ozet.appendChild(p2);
    var izgara = pencere.querySelector('.zs-izgara');
    UYGULAMALAR.forEach(function (u) { izgara.appendChild(kart(u)); });
    pencere.querySelector('.zs-x').addEventListener('click', kapat);
    pencere.querySelector('.zs-kapat').addEventListener('click', kapat);
    pencere.addEventListener('click', function (e) { if (e.target === pencere) kapat(); });
    pencere.addEventListener('close', function () {
      if (location.hash === '#uygulamalar') history.replaceState(history.state, '', location.pathname + location.search);
    });
    document.body.appendChild(pencere);
  }

  function ac(e) {
    if (e) e.preventDefault();
    if (!pencere) pencereOlustur();
    if (typeof pencere.showModal === 'function') { if (!pencere.open) pencere.showModal(); }
    else pencere.setAttribute('open', '');
    history.replaceState(history.state, '', '#uygulamalar');
  }

  function kapat() {
    if (!pencere) return;
    if (typeof pencere.close === 'function') pencere.close(); else pencere.removeAttribute('open');
  }

  function stilEkle() {
    var css =
      '.zu-ikon img{width:34px;height:34px;object-fit:contain}' +
      '.zu-alt::before{display:none}' +
      '.zs-hap .fa-grip,.zs-hap .fa-download{font-size:.85rem;color:#97a5ff}' +
      '.zu-ok{flex:none;color:#a7b0c0;font-size:.9rem;transition:transform .2s ease,color .2s ease}' +
      'a.zs-kart:hover .zu-ok{color:var(--zs-renk);transform:translateX(3px)}';
    var s = document.createElement('style');
    s.textContent = css;
    document.head.appendChild(s);
  }

  function baslat() {
    stilEkle();
    document.addEventListener('click', function (e) {
      var t = e.target.closest && e.target.closest('[data-uygulamalar-ac]');
      if (t) ac(e);
    });
    if (location.hash === '#uygulamalar') ac();
  }

  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', baslat);
  else baslat();
})();
