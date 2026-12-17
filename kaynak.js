// "Kaynak Kodları" menü bağlantısı yalnız izinli IP'lere görünür.
// /kaynak/ nginx'te IP listesiyle korunur; izin yoksa 404 döner ve bağlantı gizli kalır.
(function () {
  var linkler = document.querySelectorAll('[data-kaynak-link]');
  if (!linkler.length) return;
  fetch('/kaynak/', { cache: 'no-store' }).then(function (r) {
    if (!r.ok) return;
    linkler.forEach(function (a) { a.style.display = ''; });
  }).catch(function () {});
})();
