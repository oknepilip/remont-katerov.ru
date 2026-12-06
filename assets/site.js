
  // ─── NAV ───
  const nav = document.getElementById('mainNav');
  const heroSec = document.querySelector('.page-hero');
  function updateNavScroll() {
    const heroH = heroSec ? heroSec.offsetHeight : 300;
    nav.classList.toggle('scrolled', window.scrollY > heroH - 80);
  }
  window.addEventListener('scroll', updateNavScroll, { passive: true });
  updateNavScroll();

  // ─── BURGER ───
  const burger   = document.getElementById('burger');
  const navLinks = document.getElementById('navLinks');
  function openMenu() {
    burger.classList.add('open'); navLinks.classList.add('open');
    document.body.classList.add('menu-open'); nav.classList.add('scrolled');
    burger.setAttribute('aria-expanded', 'true');
  }
  function closeMenu() {
    burger.classList.remove('open'); navLinks.classList.remove('open');
    document.body.classList.remove('menu-open');
    burger.setAttribute('aria-expanded', 'false');
  }
  burger.addEventListener('click', function(e) {
    e.stopPropagation();
    navLinks.classList.contains('open') ? closeMenu() : openMenu();
  });
  navLinks.querySelectorAll('a').forEach(function(a) { a.addEventListener('click', closeMenu); });
  document.addEventListener('click', function(e) {
    if (navLinks.classList.contains('open') && !nav.contains(e.target)) closeMenu();
  });

  // ─── УСЛУГИ DROPDOWN ───
  (function() {
    const li      = document.getElementById('navServicesLi');
    const trigger = document.getElementById('navServicesTrigger');
    if (!li || !trigger) return;
    function setDrop(open) { li.classList.toggle('open', open); trigger.setAttribute('aria-expanded', open ? 'true' : 'false'); }
    trigger.addEventListener('click', function(e) { e.preventDefault(); setDrop(!li.classList.contains('open')); });
    document.addEventListener('click', function(e) { if (!li.contains(e.target)) setDrop(false); });
    document.addEventListener('keydown', function(e) { if (e.key === 'Escape') setDrop(false); });
  })();

  // ─── СКРЫТИЕ NAV ПРИ СКРОЛЛЕ ───
  (function() {
    let lastY = window.scrollY;
    window.addEventListener('scroll', function() {
      if (navLinks && navLinks.classList.contains('open')) { lastY = window.scrollY; return; }
      const isMobile = window.getComputedStyle(burger).display !== 'none';
      if (isMobile) { lastY = window.scrollY; return; }
      const y = window.scrollY;
      if (y > lastY && y > 120) nav.classList.add('nav-hidden');
      else if (y < lastY) nav.classList.remove('nav-hidden');
      lastY = y;
    }, { passive: true });
  })();

  // ─── REVEAL ───
  const obs = new IntersectionObserver(entries => {
    entries.forEach(e => { if (e.isIntersecting) e.target.classList.add('visible'); });
  }, {threshold: 0.1});
  document.querySelectorAll('.reveal').forEach(el => obs.observe(el));

  // ─── WAVY FOOTER ───
  const wavyEl = document.getElementById('wavyFooter');
  if (wavyEl) { 'СУДОРЕМОНТ'.split('').forEach(ch => { const s = document.createElement('span'); s.textContent = ch; wavyEl.appendChild(s); }); }
  const wavyEl2 = document.getElementById('wavyFooter2');
  if (wavyEl2) { 'remont-katerov.ru'.split('').forEach(ch => { const s = document.createElement('span'); s.textContent = ch; wavyEl2.appendChild(s); }); }

  // ─── MODALS ───
  function openModal(id) {
    const sw = window.innerWidth - document.documentElement.clientWidth;
    document.documentElement.style.setProperty('--scrollbar-w', sw + 'px');
    document.getElementById('modal-' + id).classList.add('open');
    document.body.classList.add('modal-open');
  }
  function closeModal(id) {
    document.getElementById('modal-' + id).classList.remove('open');
    document.body.classList.remove('modal-open');
    document.documentElement.style.setProperty('--scrollbar-w', '0px');
  }
  function closeModalOutside(e, id) {
    if (e.target === document.getElementById('modal-' + id)) closeModal(id);
  }
  document.addEventListener('keydown', function(e) {
    if (e.key === 'Escape') {
      document.querySelectorAll('.modal-overlay.open').forEach(m => m.classList.remove('open'));
      document.body.classList.remove('modal-open');
    }
  });

  
  window.openModal=openModal;window.closeModal=closeModal;window.closeModalOutside=closeModalOutside;
