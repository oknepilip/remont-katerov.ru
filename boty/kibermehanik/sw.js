/* Кибермеханик без связи. Файл собирает tools/kiber/make.py, руками не править. */
var NAME = 'kiber-a70c2415', PAGE = '/boty/kibermehanik/', CORE = ["/boty/kibermehanik/", "/assets/site.css?v=15", "/assets/pages.css?v=68", "/assets/site.js?v=12", "/assets/kiber/meh-orange.webp", "/images/logo-head.webp", "/assets/kiber/qa.json?v=a70c2415", "/assets/kiber/engine.js?v=a70c2415", "/assets/kiber/kiber.js?v=a70c2415", "/assets/kiber/kiber.css?v=a70c2415", "/assets/kiber/parts/crusader.json?v=a70c2415", "/assets/kiber/parts/fnm-marine.json?v=a70c2415", "/assets/kiber/parts/hidea.json?v=a70c2415", "/assets/kiber/parts/honda.json?v=a70c2415", "/assets/kiber/parts/hyundai-seasall.json?v=a70c2415", "/assets/kiber/parts/indmar.json?v=a70c2415", "/assets/kiber/parts/lombardini-marine.json?v=a70c2415", "/assets/kiber/parts/man.json?v=a70c2415", "/assets/kiber/parts/marine-power.json?v=a70c2415", "/assets/kiber/parts/mercruiser.json?v=a70c2415", "/assets/kiber/parts/mercury-diesel.json?v=a70c2415", "/assets/kiber/parts/mercury.json?v=a70c2415", "/assets/kiber/parts/parsun.json?v=a70c2415", "/assets/kiber/parts/pcm.json?v=a70c2415", "/assets/kiber/parts/selva.json?v=a70c2415", "/assets/kiber/parts/suzuki.json?v=a70c2415", "/assets/kiber/parts/tohatsu.json?v=a70c2415", "/assets/kiber/parts/volvo-penta.json?v=a70c2415", "/assets/kiber/parts/yamaha.json?v=a70c2415", "/assets/kiber/parts/yamz.json?v=a70c2415", "/assets/kiber/parts/yanmar.json?v=a70c2415", "/assets/fonts/golos-text-cyrillic-wght-normal.woff2", "/assets/fonts/golos-text-latin-wght-normal.woff2", "/assets/fonts/noto-serif-display-cyrillic-300-normal.woff2", "/assets/fonts/noto-serif-display-latin-300-normal.woff2"];
self.addEventListener('install', function (e) { e.waitUntil(caches.open(NAME).then(function (c) { return c.addAll(CORE); }).then(function () { return self.skipWaiting(); })); });
self.addEventListener('activate', function (e) { e.waitUntil(caches.keys().then(function (k) { return Promise.all(k.filter(function (x) { return x.indexOf('kiber-') === 0 && x !== NAME; }).map(function (x) { return caches.delete(x); })); }).then(function () { return self.clients.claim(); })); });
function keep(key, r) { if (r.ok && r.type === 'basic') { var c = r.clone(); caches.open(NAME).then(function (x) { x.put(key, c); }); } return r; }
function page(q) { // связь есть, но слабая: четыре секунды ждём сеть, потом открываем сохранённую копию
  return new Promise(function (ok, no) {
    var copy = function (last) { caches.match(PAGE).then(function (h) { if (h) ok(h); else if (last) no(new Error('нет связи')); }); }, t = setTimeout(copy, 4000);
    fetch(q).then(function (r) { clearTimeout(t); ok(keep(PAGE, r)); }, function () { clearTimeout(t); copy(true); });
  });
}
self.addEventListener('fetch', function (e) {
  var u = new URL(e.request.url); if (e.request.method !== 'GET' || u.origin !== location.origin || e.request.headers.get('range')) return;
  if (e.request.mode === 'navigate') { if (u.pathname === PAGE) e.respondWith(page(e.request)); return; }
  if (!/^\/(assets|images)\//.test(u.pathname)) return;
  e.respondWith(caches.match(e.request).then(function (h) { return h || fetch(e.request).then(function (r) { return keep(e.request, r); }); }));
});
