/* Чат кибермеханика. База — /assets/kiber/qa.json (собирается из tools/kiber/qa.json), поиск — engine.js */
(function () {
  var $ = function (i) { return document.getElementById(i); }, V = '?v=' + (window.KIBER_V || 1), log = $('kLog'), QA = [], SPEC = [], IX = null, DB = {}, ready;
  if (!log) return;
  function E(s) { return String(s == null ? '' : s).replace(/[&<>"']/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]; }); }
  function goal(n, p) { if (window.leadGoal) window.leadGoal(n, p); }
  function stat(q) { // вопрос без ответа — в параметры визита Метрики, без телефонов и почты
    var t = q.replace(/\S+@\S+/g, '').replace(/\+?\d[\d\s()-]{6,}/g, '').trim().slice(0, 100);
    try { if (t && window.ym) window.ym(109135905, 'params', { kibermehanik: { 'нет ответа': t } }); } catch (e) {}
  }
  // Диагностика по шагам: q — вопрос и кнопки, a — ответ; '#id' — строка базы
  var TREE = {
    start: { q: 'Что происходит, когда вы заводите мотор?', o: [['Стартер молчит или щёлкает', 's1'], ['Крутит, но не схватывает', 's2'], ['Схватывает и сразу глохнет', 's3']] },
    s1: { a: ['Дело в питании или защите от пуска', ['Поставьте рукоятку в нейтраль: на передаче стартер не сработает.', 'Почистите и затяните клеммы аккумулятора.', 'Зарядите аккумулятор: щелчки часто значат, что он сел.']] },
    s2: { q: 'Чека на месте, сапун бака открыт, груша тугая?', o: [['Не проверял', 's2a'], ['Да, всё в порядке', 's2b']] },
    s2a: { a: ['Начните с этого', ['Вставьте чеку аварийной остановки: без неё стартер крутит, но мотор не заведётся.', 'Откройте сапун на крышке бака.', 'Качайте грушу, пока она не станет упругой.']], n: [['Проверил, не помогло', 's2b']] },
    s2b: { q: 'Когда мотор не заводится?', o: [['Холодный', '#cold'], ['Горячий', '#hot'], ['После зимы', '#spring']] },
    s3: { q: 'Он работает, если оставить подсос?', o: [['Да, глохнет без подсоса', 's3a'], ['Нет, глохнет всё равно', 's3b'], ['Подсоса нет, мотор инжекторный', 's3b']] },
    s3a: { a: ['Скорее всего, засорены жиклёры карбюратора', ['Топлива не хватает на обычной смеси, поэтому мотор держится только на подсосе.', 'Обычно помогает чистка карбюратора с заменой прокладок.']] },
    s3b: { a: ['Проверьте подачу топлива', ['Откройте сапун бака, подкачайте грушу и осмотрите шланг.', 'Посмотрите фильтр и отстойник: нет ли там воды или грязи.', 'Слейте старое топливо и залейте свежее.']] },
    stall: { q: 'Когда он глохнет?', o: [['На холостых', '#stall-idle'], ['При добавлении газа', 't1'], ['При включении передачи', '#stall-gear'], ['На ходу, на полном газу', '#stall-run'], ['Без подсоса', 's3a']] },
    t1: { a: ['Мотору не хватает топлива', ['Проверьте фильтр, шланг, сапун бака и грушу.', 'Посмотрите отстойник фильтра: возможна вода в топливе.', 'Карбюраторный мотор «проваливается»: изношен ускорительный насос.', 'Инжекторный: слабый топливный насос или грязные форсунки.']] },
    heat: { q: 'Контрольная струйка воды идёт?', o: [['Нет', '#jet'], ['Слабая', 'h1'], ['Идёт нормально', 'h2']] },
    h1: { a: ['Помпа качает плохо', ['Очистите водозаборные решётки на корпусе редуктора.', 'Идите к берегу на малых оборотах и следите за индикатором.', 'Поменяйте крыльчатку помпы до следующего выхода.']] },
    h2: { a: ['Проверьте термостат и датчик', ['Термостат мог заклинить: вода идёт, а мотор греется.', 'Каналы охлаждения бывают забиты солью и песком, их промывают.', 'После перегрева проверьте компрессию.']] }
  };
  function contact(q) {
    var t = encodeURIComponent('Здравствуйте! Вопрос кибермеханику на сайте: ' + q);
    return '<div class="kb-row"><a class="kb-go" data-via="tg" target="_blank" rel="noopener" href="https://t.me/Remont_katerov?text=' + t + '">Спросить механика в Telegram</a><a data-via="wa" target="_blank" rel="noopener" href="https://wa.me/79217727177?text=' + t + '">WhatsApp</a><a data-via="max" target="_blank" rel="noopener" href="https://max.ru/u/f9LHodD0cOI1N1qFl1Eb7KUrCI3uWOSfiHIY3FNTqloJN3x5KZoaxPAHCyY">MAX</a><a data-via="call" href="tel:+79217727177">+7 921 772-71-77</a></div>';
  }
  function me(t) { var d = document.createElement('div'); d.className = 'kb-me'; d.textContent = t; log.append(d); }
  // цвет персонажа: синий — ответ, оранжевый — диагностика, зелёный — детали и характеристики, серый — ответа нет
  function say(color, head, body) {
    var d = document.createElement('div'), p = log.lastElementChild; d.className = 'kb-m';
    d.innerHTML = '<div class="kb-h"><img src="/assets/kiber/meh-' + color + '.webp" width="44" height="44" alt=""><h3>' + E(head) + '</h3></div>' + body; log.append(d);
    var to = p && p.className === 'kb-me' ? p : d;
    log.scrollTo({ top: to.offsetTop - log.offsetTop - 10, behavior: matchMedia('(prefers-reduced-motion:reduce)').matches ? 'auto' : 'smooth' });
    fit();
  }
  // телефон: окно чата встаёт на экран целиком, между шапкой и нижней панелью
  function fit() {
    if (innerWidth > 860) return;
    var r = document.querySelector('.kb-chat').getBoundingClientRect();
    if (r.top < 60 || r.bottom > innerHeight - (innerWidth <= 760 ? 58 : 0)) $('chat').scrollIntoView({ behavior: 'smooth', block: 'start' });
  }
  function ul(l) { return l && l.length ? '<ul>' + l.map(function (x) { return '<li>' + E(x) + '</li>'; }).join('') + '</ul>' : ''; }
  function btn(x) { return '<button type="button" data-id="' + x.id + '">' + E(x.q) + '</button>'; }
  function answer(e, more, noTree) {
    if (e.st === 'gap') { stat(e.q); return unknown(e.q, [], true); }
    var b = '<p>' + E(e.s) + '</p>' + (e.w ? '<p class="kb-bad">' + E(e.w) + '</p>' : '') + ul(e.l) + (e.m ? '<p><b>К мастеру, если:</b> ' + E(e.m.charAt(0).toLowerCase() + e.m.slice(1)) + '</p>' : '');
    if (e.src) b += '<p class="kb-n">Источник: ' + e.src.map(function (s) { return '<a target="_blank" rel="noopener" href="' + E(s[1]) + '">' + E(s[0]) + '</a>'; }).join('; ') + '</p>';
    b += '<div class="kb-row">' + (e.go && !noTree ? '<button type="button" class="kb-go" data-t="' + e.go + '">Найти причину по шагам</button>' : '') + (e.u ? '<a href="' + E(e.u) + '">Подробнее: ' + E(e.ut) + '</a>' : '') + '<button type="button" data-help="' + E(e.q) + '">Не помогло</button></div>';
    if (more && more.length) b += '<p class="kb-n">Похожие вопросы</p><div class="kb-row">' + more.map(btn).join('') + '</div>';
    say(noTree ? 'orange' : 'blue', e.q, b); goal('kiber_answer', { id: e.id });
  }
  function byId(i) { return QA.filter(function (x) { return x.id === i; })[0]; }
  function step(k) {
    if (k.charAt(0) === '#') return answer(byId(k.slice(1)), null, true);
    var n = TREE[k], bt = function (o) { return '<button type="button" data-t="' + o[1] + '">' + E(o[0]) + '</button>'; };
    if (n.q) say('orange', n.q, '<div class="kb-row">' + n.o.map(bt).join('') + '</div>');
    else say('orange', n.a[0], ul(n.a[1]) + '<div class="kb-row">' + (n.n || []).map(bt).join('') + '<button type="button" data-help="' + E(n.a[0]) + '">Не помогло</button></div>');
  }
  function unknown(q, near, gap) {
    say('gray', gap ? 'На этот вопрос ответа пока нет' : 'Не нашёл точного ответа', '<p>Гадать не буду. Отправьте вопрос механику, он ответит в рабочее время, с 9:00 до 18:00.</p>' + contact(q) + (near.length ? '<p class="kb-n">Может быть, вы об этом</p><div class="kb-row">' + near.map(btn).join('') + '</div>' : ''));
    goal('kiber_unknown');
  }
  var NAME = { oil: 'Масляный фильтр', fuel: 'Топливный фильтр', fuel_element: 'Вставка топливного фильтра', separator: 'Фильтр-сепаратор', separator_element: 'Вставка сепаратора', spark: 'Свечи зажигания', glow: 'Свечи накаливания', impeller: 'Крыльчатка помпы', belt: 'Ремень', thermostat: 'Термостат', anode: 'Аноды', kit: 'Комплект ТО' };
  var LINK = '<div class="kb-row"><a href="/boty/#podbor-rashodnikov">Открыть подбор запчастей</a></div>';
  function group(hits, val) { var g = [], ix = {}; hits.forEach(function (r) { var k = JSON.stringify(val(r)); if (ix[k] === undefined) { ix[k] = g.length; g.push({ m: [], r: r }); } g[ix[k]].m.push(r[1]); }); return g; }
  function names(m) { return m.slice(0, 3).join(', ') + (m.length > 3 ? ' и\u00a0ещё\u00a0' + (m.length - 3) : ''); }
  function showParts(p, q) {
    var what = p.kindName || 'Детали для ТО', val = function (r) { return p.kind ? (r[2][p.kind] || []) : r[2]; };
    goal('kiber_parts');
    if (!p.asked) return say('green', what + ' ' + p.brand + ': какая модель?', '<p>Допишите модель, например «' + E((p.kindName || 'детали').toLowerCase()) + ' ' + E(p.brand) + ' ' + ({ Yamaha: 'F150', Suzuki: 'DF140', Mercury: '60', Honda: 'BF50', 'Volvo Penta': 'D4', 'Mercury Diesel': 'QSD 4.2 320' }[p.brand] || '9.9') + '».</p>' + LINK);
    if (!p.hits.length) { stat(q); return say('gray', 'Такой модели ' + p.brand + ' нет в базе', '<p>Пришлите фото таблички с серийным номером, механик подберёт детали.</p>' + contact(q)); }
    var L = group(p.hits, val).filter(function (x) { return p.kind ? val(x.r).length : true; }), S = L.slice(0, 3);
    if (!S.length) { stat(q); return say('gray', what + ' ' + p.brand, '<p>Модель в базе есть, а номера этой детали пока нет.</p>' + contact(q)); }
    say('green', what + ', ' + p.brand, S.map(function (x) {
      return (p.kind ? '' : '<p><b>' + E(names(x.m)) + '</b></p>') + (p.kind ? [p.kind] : Object.keys(x.r[2])).map(function (k) { return '<div class="kb-det"><b>' + E(p.kind ? names(x.m) : NAME[k] || k) + '</b>' + x.r[2][k].map(function (v) { return '<span class="kb-num">' + E(v) + '</span>'; }).join('') + '</div>'; }).join('');
    }).join('') + (L.length > S.length ? '<p class="kb-n">Показаны первые варианты. Напишите модель полностью, чтобы сузить.</p>' : '') + '<p class="kb-n">Номера из каталогов производителей. Перед покупкой сверьте по серийному номеру.</p>' + LINK);
  }
  function showSpec(p) {
    var L = group(p.hits.filter(function (r) { return r[2][p.want]; }), function (r) { return r[2][p.want]; }).slice(0, 4); if (!L.length) return false;
    say('green', { o: 'Сколько масла в моторе ', g: 'Сколько масла в редукторе ', w: 'Вес ' }[p.want] + p.brand, L.map(function (x) { return '<div class="kb-det"><b>' + E(names(x.m)) + '</b><span class="kb-num">' + E(x.r[2][p.want]) + '</span></div>'; }).join('') +
      '<p class="kb-n">' + (p.want === 'w' ? 'Точный вес зависит от исполнения и длины ноги.' : 'Объём нужен, чтобы купить достаточно масла. Уровень проверяйте ' + (p.want === 'g' ? 'по верхнему отверстию редуктора.' : 'щупом.')) + '</p>' + (p.want === 'w' ? '' : '<div class="kb-row">' + btn(byId(p.want === 'g' ? 'gear-oil' : 'oil')) + '</div>'));
    goal('kiber_spec'); return true;
  }
  function ask(q) {
    q = q.trim(); if (!q) return; me(q); $('kSug').hidden = true;
    ready.then(function () {
      var s = Kiber.spec(SPEC, q); if (s && showSpec(s)) return;
      var b = Kiber.brand(q), go = function () {
        var p = b && DB[b] && Kiber.parts(DB[b], q); if (p) return showParts(p, q);
        var r = Kiber.search(IX, q);
        if (r[0] && r[0].s >= Kiber.OK) return answer(r[0].e, r.slice(1).filter(function (x) { return x.s > 0.45 && x.e.st !== 'gap' && x.e.cat === r[0].e.cat; }).slice(0, 2).map(function (x) { return x.e; }));
        stat(q); unknown(q, r.filter(function (x) { return x.s > 0.28 && x.e.st !== 'gap'; }).slice(0, 3).map(function (x) { return x.e; }));
      };
      if (!b || DB[b]) return go();
      return fetch('/assets/kiber/parts/' + b.toLowerCase().replace(/ /g, '-') + '.json' + V).then(function (x) { return x.json(); }).then(function (d) { DB[b] = d.map(function (r) { return [b, r[0], r[1]]; }); }).catch(function () {}).then(go);
    }).catch(function () { say('gray', 'База не загрузилась', '<p>Обновите страницу или напишите механику.</p>' + contact(q)); });
  }
  ready = fetch('/assets/kiber/qa.json' + V).then(function (r) { return r.json(); }).then(function (d) { QA = d.qa.map(function (x) { x.p = x.p || []; return x; }); SPEC = d.specs; IX = Kiber.build(QA); });
  ready.catch(function () {});
  $('kForm').addEventListener('submit', function (ev) { ev.preventDefault(); var v = $('kQ').value; $('kQ').value = ''; ask(v); });
  $('kQ').addEventListener('input', function () {
    var v = this.value.trim(), r = IX && v.length > 3 && !Kiber.brand(v) ? Kiber.search(IX, v).filter(function (x) { return x.s > 0.3 && x.e.st !== 'gap'; }).slice(0, 4) : [];
    $('kSug').innerHTML = r.map(function (x) { return btn(x.e); }).join(''); $('kSug').hidden = !r.length;
  });
  $('kQ').addEventListener('keydown', function (ev) { if (ev.key === 'Escape') $('kSug').hidden = true; });
  document.addEventListener('click', function (ev) {
    var v = ev.target.closest('.kb a[data-via]'); if (v) return goal('kiber_ask', { via: v.dataset.via });
    var b = ev.target.closest('.kb button'); if (!b) { $('kSug').hidden = true; return; }
    if (b.dataset.id) { me(b.textContent); $('kSug').hidden = true; $('kQ').value = ''; ready.then(function () { answer(byId(b.dataset.id)); }); if (b.closest('.kb-pop') && innerWidth < 861) $('chat').scrollIntoView({ behavior: 'smooth' }); }
    else if (b.dataset.t) { me(b.textContent); goal('kiber_step', { step: b.dataset.t }); ready.then(function () { step(b.dataset.t); }); }
    else if (b.dataset.help) { me('Не помогло'); say('orange', 'Тогда нужен механик', '<p>Напишите марку мотора и что уже проверили. Можно приложить фото или видео.</p>' + contact(b.dataset.help)); }
  });
  function open() { var d = location.hash.length > 1 && document.getElementById(decodeURIComponent(location.hash.slice(1))); if (d && d.tagName === 'DETAILS') d.open = true; }
  open(); addEventListener('hashchange', open);
})();
