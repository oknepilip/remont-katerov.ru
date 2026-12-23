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
    lines.push('Со страницы: ' + location.href.split('#')[0]);
    if (d.vessel) lines.push('Судно: ' + d.vessel);
    if (d.motor) lines.push('Мотор: ' + d.motor);
    if (d.message) lines.push(d.message);
    (d.ask || []).forEach(function (a) { lines.push(a); });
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
  // Полей нет: клиент сразу пишет в чат. В сообщение подставляются тема, страница и короткие подсказки, что указать.
  function low(t) { return t.charAt(0).toLowerCase() + t.slice(1); }
  function renderForm(box) {
    var t = box.dataset, known = (t.motor || '').trim(), label = t.motorLabel || 'Марка и мощность мотора';
    var brand = known && /\s$/.test(t.motor); // «Mercury » — марка известна, модель допишет клиент
    var needVessel = !t.noVessel && !/судн|катер/i.test((t.placeholder || '') + (t.motorLabel || ''));
    var hint = [], ask = [];
    if (needVessel) { hint.push('тип судна'); ask.push('Судно: '); }
    if (!known) hint.push(low(label)); else if (brand) hint.push('модель мотора');
    ask.push((known && !brand ? 'Интересует' : label) + ': ' + (t.motor || ''));
    hint.push(low(t.placeholder || 'что случилось или что нужно сделать'));
    ask.push('Что нужно: ');
    box.innerHTML =
      (t.title ? '<div class="lf-title">' + esc(t.title) + '</div>' : '') +
      '<div class="lf-lbl">Напишите нам в удобном приложении:</div>' +
      '<div class="lf-chan">' + CHAN.map(function (c) { return '<button type="button" class="lf-c lf-' + c[0] + '" data-k="' + c[0] + '">' + c[1] + '</button>'; }).join('') + '</div>' +
      '<div class="lf-msg" role="status"></div>' +
      '<div class="lf-note">Что указать: ' + esc(hint.join('; ')) + '. Фото и видео прикрепите в чате. Отвечаем в рабочее время, 9:00–18:00, телефон <a href="tel:' + PHONE + '">' + PHONE_TXT + '</a>.</div>';
    var msg = box.querySelector('.lf-msg');
    [].forEach.call(box.querySelectorAll('.lf-c'), function (bt) {
      bt.addEventListener('click', function () {
        var k = bt.dataset.k;
        openChat(k, { type: t.type, topic: t.topic, message: t.message, ask: ask });
        msg.className = 'lf-msg ok';
        msg.textContent = k === 'call' ? 'Звоним…' : k === 'mail' ? 'Открываем почту — допишите письмо и отправьте.'
          : k === 'max' ? 'Открываем MAX. Начало сообщения скопировано — вставьте его в чат и допишите.'
          : 'Открываем ' + (k === 'tg' ? 'Telegram' : 'WhatsApp') + ' — допишите сообщение и отправьте.';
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

  var CSS = '.cbar{display:none}' +
    '@media(max-width:760px){.cbar{display:grid;grid-template-columns:1fr 1fr 1fr;position:fixed;left:0;right:0;bottom:0;z-index:9000;background:#0a142c;padding-bottom:env(safe-area-inset-bottom)}' +
    '.cbar a{display:flex;align-items:center;justify-content:center;min-height:58px;color:#fff;text-decoration:none;font-weight:500;font-size:17px}.cbar .cb-call{background:#bd4f00}.cbar svg,.cbar .cb-max b{display:none}' +
    'body.menu-open .cbar{display:none!important}body.has-cbar{padding-bottom:58px}}';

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
