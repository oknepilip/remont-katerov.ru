/* Шапка, меню, окна, переключатель снимков на главной, фильтр работ */
(function () {
  var nav = document.getElementById('mainNav'), burger = document.getElementById('burger'), links = document.getElementById('navLinks');
  if (nav) {
    var hero = document.body.classList.contains('home') && document.querySelector('.hero');
    var upd = function () { nav.classList.toggle('scrolled', window.scrollY > (hero ? hero.offsetHeight - 90 : 8)); };
    window.addEventListener('scroll', upd, { passive: true }); upd();
  }
  function menu(open) {
    burger.classList.toggle('open', open); links.classList.toggle('open', open); document.body.classList.toggle('menu-open', open);
    burger.setAttribute('aria-expanded', open ? 'true' : 'false');
  }
  if (burger && links) {
    burger.addEventListener('click', function (e) { e.stopPropagation(); menu(!links.classList.contains('open')); });
    links.addEventListener('click', function (e) { if (e.target.closest('a')) menu(false); });
    document.addEventListener('click', function (e) { if (links.classList.contains('open') && !nav.contains(e.target)) menu(false); });
  }
  var li = document.getElementById('navServicesLi'), tr = document.getElementById('navServicesTrigger');
  function drop(open) { li.classList.toggle('open', open); tr.setAttribute('aria-expanded', open ? 'true' : 'false'); }
  if (li && tr) {
    tr.addEventListener('click', function () { drop(!li.classList.contains('open')); });
    document.addEventListener('click', function (e) { if (!li.contains(e.target)) drop(false); });
  }
  var last = null;
  window.openModal = function (id) {
    var m = document.getElementById('modal-' + id); if (!m) return;
    last = document.activeElement; m.classList.add('open'); document.body.classList.add('modal-open');
    var x = m.querySelector('.modal-close'); if (x) x.focus();
  };
  window.closeModal = function (id) {
    var m = document.getElementById('modal-' + id); if (m) m.classList.remove('open');
    document.body.classList.remove('modal-open'); if (last && last.focus) last.focus();
  };
  window.closeModalOutside = function (e, id) { if (e.target === document.getElementById('modal-' + id)) closeModal(id); };
  document.addEventListener('keydown', function (e) {
    if (e.key !== 'Escape') return;
    var m = document.querySelector('.modal-overlay.open'); if (m) closeModal(m.id.slice(6));
    if (li && tr) drop(false);
    if (links && links.classList.contains('open')) { menu(false); burger.focus(); }
  });
  [].forEach.call(document.querySelectorAll('[data-stage]'), function (box) {
    var im = box.querySelectorAll('.stage img'), bt = box.querySelectorAll('.steps button');
    [].forEach.call(bt, function (b, i) {
      b.addEventListener('click', function () {
        [].forEach.call(im, function (x, k) { x.classList.toggle('on', k === i); });
        [].forEach.call(bt, function (x, k) { x.setAttribute('aria-pressed', k === i ? 'true' : 'false'); });
      });
    });
  });
  var wf = document.getElementById('worksFilter');
  if (wf) wf.addEventListener('click', function (e) {
    var b = e.target.closest('button'); if (!b) return;
    [].forEach.call(wf.children, function (x) { x.setAttribute('aria-pressed', x === b ? 'true' : 'false'); });
    [].forEach.call(document.querySelectorAll('.jobs.all a'), function (a) { a.hidden = b.dataset.f !== 'all' && a.dataset.f !== b.dataset.f; });
    var g = document.querySelector('.big2'); if (g) g.classList.toggle('flt', b.dataset.f !== 'all'); if (wm) wm.hidden = b.dataset.f !== 'all' || g.classList.contains('open');
  });
  var wm = document.getElementById('worksMore');
  if (wm) wm.addEventListener('click', function () { document.querySelector('.big2').classList.add('open'); wm.hidden = true; });
})();
