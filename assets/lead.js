/* Заявки с сайта (открытие чата в приложении пользователя), панель связи на телефоне, цели Яндекс Метрики.
   Форма: <div class="lead-form" data-type="service" data-topic="Механика" data-message="..."></div> */
(function () {
  var MAXURL = 'https://max.ru/u/f9LHodD0cOI1N1qFl1Eb7KUrCI3uWOSfiHIY3FNTqloJN3x5KZoaxPAHCyY';
  var YM = 109135905, TG = 'Remont_katerov', PHONE = '+79217727177', PHONE_TXT = '+7 921 772-71-77';

  function goal(name, params) { try { if (window.ym) ym(YM, 'reachGoal', name, params || {}); } catch (e) {} }
  window.leadGoal = goal;

  window.sendLead = function (d) { window.openChat('tg', d); return Promise.resolve(true); };

  function esc(s) { return String(s || '').replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); }

  // Заявка = начало диалога в приложении пользователя: Telegram, WhatsApp, MAX, почта или звонок.
  // Текст заявки собирается здесь и подставляется в сообщение (где приложение это позволяет) и копируется в буфер.
  var WA = '79217727177', MAIL_TO = 'info@mmgmt.ru';
  window.openChat = function (kind, d) {
    var lines = ['Здравствуйте!' + (d.topic && d.topic !== 'Главная' ? ' Тема: ' + d.topic + '.' : '')];
    if (d.vessel) lines.push('Судно: ' + d.vessel);
    if (d.motor) lines.push('Мотор: ' + d.motor);
    if (d.message) lines.push(d.message);
    lines.push('Со страницы: ' + location.href.split('#')[0]);
    var text = lines.join('\n');
    try { navigator.clipboard.writeText(text).catch(function () {}); } catch (e) {}
    goal('lead', { type: d.type || 'other', via: kind }); goal('lead_' + (d.type || 'other')); goal('lead_via_' + kind);
    var url = kind === 'tg' ? 'https://t.me/' + TG + '?text=' + encodeURIComponent(text)
      : kind === 'wa' ? 'https://wa.me/' + WA + '?text=' + encodeURIComponent(text)
      : kind === 'max' ? MAXURL
      : kind === 'mail' ? 'mailto:' + MAIL_TO + '?subject=' + encodeURIComponent('Заявка с сайта' + (d.topic ? ': ' + d.topic : '')) + '&body=' + encodeURIComponent(text)
      : 'tel:' + PHONE;
    if (kind === 'mail' || kind === 'call') location.href = url; else window.open(url, '_blank', 'noopener');
    return text;
  };
  var CHAN = [['tg', 'Telegram'], ['wa', 'WhatsApp'], ['max', 'MAX'], ['mail', 'Почта'], ['call', 'Позвонить']];
  function renderForm(box, i) {
    var t = box.dataset;
    box.innerHTML =
      (t.title ? '<div class="lf-title">' + esc(t.title) + '</div>' : '') +
      '<div class="lf-grid">' +
      (t.noVessel ? '' : '<input class="lf-in" name="vessel" placeholder="Тип судна">') +
      '<input class="lf-in" name="motor" placeholder="' + esc(t.motorLabel || 'Марка и мощность мотора') + '"' + (t.motor ? ' value="' + esc(t.motor) + '"' : '') + (t.noVessel ? ' style="grid-column:1/-1"' : '') + '>' +
      '</div>' +
      '<textarea class="lf-in lf-ta" name="message" rows="3" placeholder="' + esc(t.placeholder || 'Опишите задачу или неисправность') + '">' + esc(t.message || '') + '</textarea>' +
      '<div class="lf-lbl">Написать нам — откроется ваше приложение с готовым сообщением:</div>' +
      '<div class="lf-chan">' + CHAN.map(function (c) { return '<button type="button" class="lf-c lf-' + c[0] + '" data-k="' + c[0] + '">' + c[1] + '</button>'; }).join('') + '</div>' +
      '<div class="lf-msg" role="status"></div>' +
      '<div class="lf-note">Фото и видео прикрепите в чате. Отвечаем в рабочее время, 9:00–18:00, телефон <a href="tel:' + PHONE + '">' + PHONE_TXT + '</a>.</div>';
    var msg = box.querySelector('.lf-msg');
    [].forEach.call(box.querySelectorAll('.lf-c'), function (bt) {
      bt.addEventListener('click', function () {
        var v = function (n) { var el = box.querySelector('[name=' + n + ']'); return el ? el.value.trim() : ''; };
        var k = bt.dataset.k;
        openChat(k, { type: t.type, topic: t.topic, vessel: v('vessel'), motor: v('motor'), message: v('message') });
        msg.className = 'lf-msg ok';
        msg.textContent = k === 'call' ? 'Звоним…' : k === 'mail' ? 'Открываем почту с готовым письмом — нажмите «Отправить».'
          : k === 'max' ? 'Открываем MAX. Текст заявки скопирован — вставьте его в чат и отправьте.'
          : 'Открываем ' + (k === 'tg' ? 'Telegram' : 'WhatsApp') + ' с готовым сообщением — нажмите «Отправить». Текст также скопирован.';
      });
    });
  }

  function bar() {
    if (document.querySelector('.cbar')) return;
    var b = document.createElement('div'); b.className = 'cbar';
    b.innerHTML = '<a href="tel:' + PHONE + '" class="cb-call"><svg viewBox="0 0 24 24"><path d="M6.6 10.8a15.1 15.1 0 0 0 6.6 6.6l2.2-2.2a1 1 0 0 1 1-.25 11.4 11.4 0 0 0 3.6.57 1 1 0 0 1 1 1V20a1 1 0 0 1-1 1A17 17 0 0 1 3 4a1 1 0 0 1 1-1h3.5a1 1 0 0 1 1 1c0 1.25.2 2.45.57 3.6a1 1 0 0 1-.25 1z"/></svg>Позвонить</a>' +
      '<a href="https://t.me/' + TG + '" target="_blank" rel="noopener" class="cb-tg"><svg viewBox="0 0 24 24"><path d="M21.4 3.6 2.9 10.7c-1.3.5-1.2 1.2-.2 1.5l4.7 1.5 1.8 5.6c.2.6.4.8.9.8.4 0 .6-.2.9-.4l2.3-2.2 4.8 3.5c.9.5 1.5.2 1.7-.8l3.1-14.7c.3-1.3-.5-1.9-1.5-1.4zM8.4 13.4l10-6.3c.5-.3.9-.1.5.2l-8.6 7.8-.3 3.6z"/></svg>Telegram</a>' +
      '<a href="' + MAXURL + '" target="_blank" rel="noopener" class="cb-max"><b>MAX</b>MAX</a>';
    document.body.appendChild(b); document.body.classList.add('has-cbar');
  }

  var CSS = '.nav-services-li.open .nav-services-drop{max-height:1200px!important}.nav-links.open{max-height:calc(100vh - 80px)!important;max-height:calc(100dvh - 80px)!important;overflow-y:auto!important;-webkit-overflow-scrolling:touch;overscroll-behavior:contain}' +
    '.lead-form{margin:28px 0;padding:24px;background:#fff;border:1px solid #e3e7ec;border-left:4px solid #d45a00;font-family:inherit}' +
    '.lf-title{font-weight:800;font-size:20px;margin-bottom:14px;color:#0d1b2a}' +
    '.lf-grid{display:grid;grid-template-columns:1fr 1fr;gap:10px;margin-bottom:10px}' +
    '.lf-in{width:100%;box-sizing:border-box;border:1px solid #cfd6de;background:#f7f9fb;padding:12px 14px;font:inherit;font-size:15px;color:#1a2535;border-radius:0}' +
    '.lf-in:focus{outline:none;border-color:#d45a00;background:#fff}.lf-ta{resize:vertical;margin-bottom:10px}' +
    '.lf-lbl{font-size:14px;color:#5a6a7e;margin:4px 0 8px}.lf-chan{display:flex;flex-wrap:wrap;gap:8px}' +
    '.lf-c{border:1px solid #cfd6de;background:#fff;color:#1a2535;font:inherit;font-weight:700;font-size:15px;padding:12px 18px;cursor:pointer}.lf-c:hover{border-color:#d45a00}' +
    '.lf-tg{background:#229ed9;border-color:#229ed9;color:#fff}.lf-wa{background:#1da851;border-color:#1da851;color:#fff}.lf-max{background:#0d1b2a;border-color:#0d1b2a;color:#fff}' +
    '.lf-btn{background:#d45a00;color:#fff;border:0;padding:14px 24px;font-weight:700;font-size:15px;letter-spacing:.5px;cursor:pointer}.lf-btn:disabled{opacity:.7}' +
    '.lf-msg{margin-top:10px;font-size:15px}.lf-msg.ok{color:#1d7a3a;font-weight:700}.lf-msg.err{color:#b3261e}' +
    '.lf-note{margin-top:12px;font-size:13px;color:#5a6a7e}.lf-note a{color:#d45a00}' +
    '.cta-form .lead-form{background:transparent;border:0;padding:0;margin:0}.cta-form .lf-title{color:#fff}' +
    '.cta-form .lf-in{background:rgba(255,255,255,.08);border-color:rgba(255,255,255,.25);color:#fff}.cta-form .lf-in::placeholder{color:rgba(255,255,255,.55)}' +
    '.cta-form .lf-lbl,.cta-form .lf-note{color:rgba(255,255,255,.7)}.cta-form .lf-max{border-color:rgba(255,255,255,.4)}.cta-form .lf-mail,.cta-form .lf-call{background:transparent;color:#fff;border-color:rgba(255,255,255,.4)}.cta-form .lf-msg.ok{color:#7dde9a}.cta-form .lf-msg.err{color:#ffb4ab}' +
    '@media(max-width:600px){.lf-grid{grid-template-columns:1fr}.lead-form{padding:18px}}' +
    '.cbar{display:none}' +
    '@media(max-width:760px){.cbar{display:grid;grid-template-columns:1fr 1fr 1fr;position:fixed;left:0;right:0;bottom:0;z-index:9000;background:#0d1b2a;border-top:2px solid #d45a00;padding-bottom:env(safe-area-inset-bottom)}' +
    '.cbar a,.cbar button{display:flex;flex-direction:column;align-items:center;justify-content:center;gap:3px;padding:9px 4px;color:#fff;text-decoration:none;font:600 12px/1.2 inherit;letter-spacing:.3px;background:none;border:0;cursor:pointer}' +
    '.cbar .cb-call{background:#d45a00}.cbar svg{width:20px;height:20px;fill:#fff}.cbar .cb-max b{font-size:11px;font-weight:900;border:2px solid #fff;border-radius:6px;padding:1px 4px;line-height:1.2}' +
    '.cb-pop{position:fixed;left:12px;right:12px;bottom:72px;z-index:9001;background:#fff;color:#1a2535;padding:16px;box-shadow:0 10px 30px rgba(0,0,0,.3);border-left:4px solid #d45a00;font-size:15px;text-align:center}' +
    '.cb-pop div{margin-top:10px;display:flex;gap:10px;justify-content:center}.cb-pop button,.cb-pop a{background:#d45a00;color:#fff;border:0;padding:9px 14px;font:inherit;font-size:14px;text-decoration:none}' +
    'body.menu-open .cbar,body.menu-open .cb-pop,body:has(.nav-links.open) .cbar{display:none!important}body.has-cbar{padding-bottom:58px}.m-call,.mobile-call,.mobile-cta{display:none!important}}';

  function init() {
    var st = document.createElement('style'); st.textContent = CSS; document.head.appendChild(st);
    [].forEach.call(document.querySelectorAll('.lead-form'), renderForm);
    bar();
    document.addEventListener('click', function (e) {
      var a = e.target.closest && e.target.closest('a'); if (!a) return;
      var h = a.getAttribute('href') || '';
      if (h.indexOf('tel:') === 0) goal('click_phone');
      else if (h.indexOf('t.me/') > -1) goal('click_tg');
      else if (h.indexOf('max.ru/') > -1) goal('click_max');
      else if (h.indexOf('mailto:') === 0) goal('click_email');
      else if (h.indexOf('wa.me/') > -1) goal('click_wa');
    }, true);
    if (location.pathname.indexOf('/ceny/') === 0) goal('view_prices');
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init); else init();
})();
