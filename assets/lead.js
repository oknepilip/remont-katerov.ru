/* Заявки с сайта, панель связи на телефоне, цели Яндекс Метрики.
   Форма: <div class="lead-form" data-type="service" data-topic="Механика" data-message="..."></div> */
(function () {
  var WORKER = 'https://soft-cherry-0d1a.pilipenko470.workers.dev/';
  var MAIL = 'https://formsubmit.co/ajax/info@mmgmt.ru';
  var YM = 109135905, TG = 'Remont_katerov', PHONE = '+79217727177', PHONE_TXT = '+7 921 772-71-77';

  function goal(name, params) { try { if (window.ym) ym(YM, 'reachGoal', name, params || {}); } catch (e) {} }
  window.leadGoal = goal;

  window.sendLead = function (d) {
    var lines = ['📬 *Заявка с сайта*' + (d.topic ? ' — ' + d.topic : '')];
    if (d.name) lines.push('👤 ' + d.name);
    lines.push('📞 ' + d.contact);
    if (d.vessel) lines.push('🚤 ' + d.vessel);
    if (d.motor) lines.push('⚙️ ' + d.motor);
    if (d.message) lines.push('💬 ' + d.message);
    lines.push('🌐 ' + location.href);
    var text = lines.join('\n');
    function post(url, body, headers) {
      var c = window.AbortController ? new AbortController() : null;
      var t = setTimeout(function () { if (c) c.abort(); }, 10000);
      return fetch(url, { method: 'POST', headers: headers, body: JSON.stringify(body), signal: c ? c.signal : undefined })
        .then(function (r) { clearTimeout(t); return r.json().catch(function () { return {}; }).then(function (j) { return r.ok && j && (j.ok === true || j.success === true || j.success === 'true'); }); })
        .catch(function () { clearTimeout(t); return false; });
    }
    var tg = post(WORKER, { text: text }, { 'Content-Type': 'application/json' });
    var mail = post(MAIL, { _subject: 'Заявка с сайта: ' + (d.topic || 'общая'), _template: 'table', _captcha: 'false',
        'Тема': d.topic || '', 'Имя': d.name || '', 'Контакт': d.contact, 'Судно': d.vessel || '', 'Мотор': d.motor || '',
        'Сообщение': d.message || '', 'Страница': location.href }, { 'Content-Type': 'application/json', 'Accept': 'application/json' });
    return new Promise(function (res, rej) {
      var left = 2, done = false;
      function fin(ok) { if (done) return; if (ok) { done = true; goal('lead', { type: d.type || 'other' }); goal('lead_' + (d.type || 'other')); res(true); } else if (--left === 0) { done = true; goal('lead_failed'); rej(); } }
      tg.then(fin); mail.then(fin);
    });
  };

  function esc(s) { return String(s || '').replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); }

  function renderForm(box, i) {
    var t = box.dataset, id = 'lf' + i;
    box.innerHTML =
      (t.title ? '<div class="lf-title">' + esc(t.title) + '</div>' : '') +
      '<div class="lf-grid">' +
      '<input class="lf-in" name="name" placeholder="Имя" autocomplete="name">' +
      '<input class="lf-in" name="contact" placeholder="Телефон или Telegram *" required autocomplete="tel">' +
      (t.noVessel ? '' : '<input class="lf-in" name="vessel" placeholder="Тип судна">') +
      '<input class="lf-in" name="motor" placeholder="' + esc(t.motorLabel || 'Марка и мощность мотора') + '"' + (t.motor ? ' value="' + esc(t.motor) + '"' : '') + '>' +
      '</div>' +
      '<textarea class="lf-in lf-ta" name="message" rows="3" placeholder="' + esc(t.placeholder || 'Опишите задачу или неисправность') + '">' + esc(t.message || '') + '</textarea>' +
      '<label class="lf-consent"><input type="checkbox" name="consent"> <span>Согласен(а) на <a href="/soglasie/" target="_blank">обработку персональных данных</a></span></label>' +
      '<button type="button" class="lf-btn">' + esc(t.button || 'Отправить заявку') + ' →</button>' +
      '<div class="lf-msg" role="status"></div>' +
      '<div class="lf-note">Фото и видео удобно прислать в Telegram <a href="https://t.me/' + TG + '" target="_blank" rel="noopener">@' + TG + '</a> или в MAX на номер ' + PHONE_TXT + '. Отвечаем в рабочее время, 9:00–18:00.</div>';
    var btn = box.querySelector('.lf-btn'), msg = box.querySelector('.lf-msg');
    btn.addEventListener('click', function () {
      var v = function (n) { var el = box.querySelector('[name=' + n + ']'); return el ? el.value.trim() : ''; };
      if (!v('contact')) { msg.textContent = 'Укажите телефон или Telegram.'; msg.className = 'lf-msg err'; return; }
      if (!box.querySelector('[name=consent]').checked) { msg.textContent = 'Подтвердите согласие на обработку данных.'; msg.className = 'lf-msg err'; return; }
      btn.disabled = true; btn.textContent = 'Отправляем…';
      sendLead({ type: t.type, topic: t.topic, name: v('name'), contact: v('contact'), vessel: v('vessel'), motor: v('motor'), message: v('message') })
        .then(function () { box.classList.add('sent'); msg.textContent = '✓ Заявка отправлена. Ответим в рабочее время, 9:00–18:00.'; msg.className = 'lf-msg ok'; btn.style.display = 'none'; })
        .catch(function () { btn.disabled = false; btn.textContent = 'Отправить ещё раз →'; msg.innerHTML = 'Не удалось отправить заявку. Пожалуйста, позвоните <a href="tel:' + PHONE + '">' + PHONE_TXT + '</a> или напишите в Telegram <a href="https://t.me/' + TG + '" target="_blank" rel="noopener">@' + TG + '</a>.'; msg.className = 'lf-msg err'; });
    });
  }

  function bar() {
    if (document.querySelector('.cbar')) return;
    var b = document.createElement('div'); b.className = 'cbar';
    b.innerHTML = '<a href="tel:' + PHONE + '" class="cb-call"><svg viewBox="0 0 24 24"><path d="M6.6 10.8a15.1 15.1 0 0 0 6.6 6.6l2.2-2.2a1 1 0 0 1 1-.25 11.4 11.4 0 0 0 3.6.57 1 1 0 0 1 1 1V20a1 1 0 0 1-1 1A17 17 0 0 1 3 4a1 1 0 0 1 1-1h3.5a1 1 0 0 1 1 1c0 1.25.2 2.45.57 3.6a1 1 0 0 1-.25 1z"/></svg>Позвонить</a>' +
      '<a href="https://t.me/' + TG + '" target="_blank" rel="noopener" class="cb-tg"><svg viewBox="0 0 24 24"><path d="M21.4 3.6 2.9 10.7c-1.3.5-1.2 1.2-.2 1.5l4.7 1.5 1.8 5.6c.2.6.4.8.9.8.4 0 .6-.2.9-.4l2.3-2.2 4.8 3.5c.9.5 1.5.2 1.7-.8l3.1-14.7c.3-1.3-.5-1.9-1.5-1.4zM8.4 13.4l10-6.3c.5-.3.9-.1.5.2l-8.6 7.8-.3 3.6z"/></svg>Telegram</a>' +
      '<button type="button" class="cb-max"><b>MAX</b>MAX</button>';
    document.body.appendChild(b); document.body.classList.add('has-cbar');
    b.querySelector('.cb-max').addEventListener('click', function () {
      goal('click_max');
      var pop = document.querySelector('.cb-pop');
      if (pop) { pop.remove(); return; }
      pop = document.createElement('div'); pop.className = 'cb-pop';
      pop.innerHTML = 'В MAX напишите нам на номер<br><b>' + PHONE_TXT + '</b><div><button type="button" class="cb-copy">Скопировать номер</button> <a href="tel:' + PHONE + '">Позвонить</a></div>';
      document.body.appendChild(pop);
      pop.querySelector('.cb-copy').addEventListener('click', function () {
        var done = function () { pop.querySelector('.cb-copy').textContent = 'Скопировано ✓'; };
        if (navigator.clipboard) navigator.clipboard.writeText(PHONE).then(done, done); else done();
      });
    });
  }

  var CSS = '.lead-form{margin:28px 0;padding:24px;background:#fff;border:1px solid #e3e7ec;border-left:4px solid #d45a00;font-family:inherit}' +
    '.lf-title{font-weight:800;font-size:20px;margin-bottom:14px;color:#0d1b2a}' +
    '.lf-grid{display:grid;grid-template-columns:1fr 1fr;gap:10px;margin-bottom:10px}' +
    '.lf-in{width:100%;box-sizing:border-box;border:1px solid #cfd6de;background:#f7f9fb;padding:12px 14px;font:inherit;font-size:15px;color:#1a2535;border-radius:0}' +
    '.lf-in:focus{outline:none;border-color:#d45a00;background:#fff}.lf-ta{resize:vertical;margin-bottom:10px}' +
    '.lf-consent{display:flex;gap:8px;align-items:flex-start;font-size:13px;color:#5a6a7e;margin:4px 0 14px}.lf-consent a{color:#d45a00}' +
    '.lf-btn{background:#d45a00;color:#fff;border:0;padding:14px 24px;font-weight:700;font-size:15px;letter-spacing:.5px;cursor:pointer}.lf-btn:disabled{opacity:.7}' +
    '.lf-msg{margin-top:10px;font-size:15px}.lf-msg.ok{color:#1d7a3a;font-weight:700}.lf-msg.err{color:#b3261e}' +
    '.lf-note{margin-top:12px;font-size:13px;color:#5a6a7e}.lf-note a{color:#d45a00}' +
    '.cta-form .lead-form{background:transparent;border:0;padding:0;margin:0}.cta-form .lf-title{color:#fff}' +
    '.cta-form .lf-in{background:rgba(255,255,255,.08);border-color:rgba(255,255,255,.25);color:#fff}.cta-form .lf-in::placeholder{color:rgba(255,255,255,.55)}' +
    '.cta-form .lf-consent,.cta-form .lf-note{color:rgba(255,255,255,.7)}.cta-form .lf-msg.ok{color:#7dde9a}.cta-form .lf-msg.err{color:#ffb4ab}' +
    '@media(max-width:600px){.lf-grid{grid-template-columns:1fr}.lead-form{padding:18px}}' +
    '.cbar{display:none}' +
    '@media(max-width:760px){.cbar{display:grid;grid-template-columns:1fr 1fr 1fr;position:fixed;left:0;right:0;bottom:0;z-index:9000;background:#0d1b2a;border-top:2px solid #d45a00;padding-bottom:env(safe-area-inset-bottom)}' +
    '.cbar a,.cbar button{display:flex;flex-direction:column;align-items:center;justify-content:center;gap:3px;padding:9px 4px;color:#fff;text-decoration:none;font:600 12px/1.2 inherit;letter-spacing:.3px;background:none;border:0;cursor:pointer}' +
    '.cbar .cb-call{background:#d45a00}.cbar svg{width:20px;height:20px;fill:#fff}.cbar .cb-max b{font-size:11px;font-weight:900;border:2px solid #fff;border-radius:6px;padding:1px 4px;line-height:1.2}' +
    '.cb-pop{position:fixed;left:12px;right:12px;bottom:72px;z-index:9001;background:#fff;color:#1a2535;padding:16px;box-shadow:0 10px 30px rgba(0,0,0,.3);border-left:4px solid #d45a00;font-size:15px;text-align:center}' +
    '.cb-pop div{margin-top:10px;display:flex;gap:10px;justify-content:center}.cb-pop button,.cb-pop a{background:#d45a00;color:#fff;border:0;padding:9px 14px;font:inherit;font-size:14px;text-decoration:none}' +
    'body.has-cbar{padding-bottom:58px}.m-call,.mobile-call,.mobile-cta{display:none!important}}';

  function init() {
    var st = document.createElement('style'); st.textContent = CSS; document.head.appendChild(st);
    [].forEach.call(document.querySelectorAll('.lead-form'), renderForm);
    bar();
    document.addEventListener('click', function (e) {
      var a = e.target.closest && e.target.closest('a'); if (!a) return;
      var h = a.getAttribute('href') || '';
      if (h.indexOf('tel:') === 0) goal('click_phone');
      else if (h.indexOf('t.me/') > -1) goal('click_tg');
      else if (h.indexOf('mailto:') === 0) goal('click_email');
    }, true);
    if (location.pathname.indexOf('/ceny/') === 0) goal('view_prices');
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init); else init();
})();
