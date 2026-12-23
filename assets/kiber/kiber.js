/* Кибермеханик: помощник по шагам, один вопрос на экран.
   База — /assets/kiber/qa.json (собирается из tools/kiber/qa.json), поиск — engine.js, номера деталей — parts/.
   Экран = { v: вид, … }; история экранов связана с кнопкой «Назад» браузера. */
(function () {
  var $ = function (i) { return document.getElementById(i); }, V = '?v=' + (window.KIBER_V || 1), box = $('kScr'), QA = [], SPEC = [], IX = null, DB = {}, ready;
  if (!box) return;
  var START = box.innerHTML, KEY = 'kiber-motor';
  function E(s) { return String(s == null ? '' : s).replace(/[&<>"']/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]; }); }
  function T(s) { return E(s).replace(/(\d) (?=\d{3}(\D|$))/g, '$1\u00a0').replace(/ ₽/g, '\u00a0₽'); }
  function goal(n, p) { if (window.leadGoal) window.leadGoal(n, p); }
  function stat(q) { // вопрос без ответа — в параметры визита Метрики, без телефонов и почты
    var t = q.replace(/\S+@\S+/g, '').replace(/\+?\d[\d\s()-]{6,}/g, '').trim().slice(0, 100);
    try { if (t && window.ym) window.ym(109135905, 'params', { kibermehanik: { 'нет ответа': t } }); } catch (e) {}
  }

  // ── Диагностика: q — вопрос и кнопки, a — вывод и проверки, n — куда дальше, если не помогло, w — предупреждение; '#id' — строка базы
  var TREE = {
    start: { k: 'Не заводится', q: 'Что происходит, когда вы заводите мотор?', o: [['Стартер молчит или щёлкает', 's1'], ['Крутит, но не схватывает', 's2'], ['Схватывает и сразу глохнет', 's3']] },
    s1: { a: ['Проверьте питание и защиту от пуска', ['Поставьте рукоятку в нейтраль: на передаче стартер не сработает.', 'Почистите и затяните клеммы аккумулятора.', 'Зарядите аккумулятор: щелчки часто значат, что он сел.']] },
    s2: { a: ['Начните с трёх быстрых проверок', ['Вставьте чеку аварийной остановки: без неё стартер крутит, но мотор не заведётся.', 'Откройте сапун на крышке бака.', 'Качайте грушу, пока она не станет упругой.']], n: 's2b' },
    s2b: { q: 'Когда мотор не заводится?', o: [['Холодный', '#cold'], ['Горячий', '#hot'], ['После зимы', '#spring']] },
    s3: { q: 'Он работает, если оставить подсос?', o: [['Да, глохнет без подсоса', 's3a'], ['Нет, глохнет всё равно', 's3b'], ['Подсоса нет, мотор инжекторный', 's3b']] },
    s3a: { a: ['Скорее всего, засорены жиклёры карбюратора', ['Почистите карбюратор и замените прокладки: на обычной смеси топлива не хватает, поэтому мотор держится только на подсосе.']] },
    s3b: { a: ['Проверьте подачу топлива', ['Откройте сапун бака, подкачайте грушу и осмотрите шланг.', 'Посмотрите фильтр и отстойник: нет ли там воды или грязи.', 'Слейте старое топливо и залейте свежее.']] },
    stall: { k: 'Глохнет', q: 'Когда он глохнет?', o: [['На холостых', '#stall-idle'], ['При добавлении газа', 't1'], ['При включении передачи', '#stall-gear'], ['На ходу, на полном газу', '#stall-run'], ['Без подсоса', 's3a']] },
    t1: { a: ['Мотору не хватает топлива', ['Проверьте фильтр, шланг, сапун бака и грушу.', 'Посмотрите отстойник фильтра: возможна вода в топливе.', 'Карбюраторный мотор «проваливается»: изношен ускорительный насос.', 'Инжекторный: слабый топливный насос или грязные форсунки.']] },
    heat: { k: 'Греется', w: 'Струйки нет — сразу заглушите мотор. За несколько минут можно повредить прокладку головки, поршни и кольца.', q: 'Контрольная струйка воды идёт?', o: [['Нет', '#jet'], ['Слабая', 'h1'], ['Идёт нормально', 'h2']] },
    h1: { a: ['Помпа качает плохо', ['Очистите водозаборные решётки на корпусе редуктора.', 'Поменяйте крыльчатку помпы до следующего выхода.']], w: 'Идите к берегу на малых оборотах и следите за индикатором.' },
    h2: { a: ['Проверьте термостат и каналы охлаждения', ['Проверьте термостат: он мог заклинить, тогда вода идёт, а мотор греется.', 'Промойте каналы охлаждения: они бывают забиты солью и песком.', 'После перегрева проверьте компрессию.']] }
  };
  var NAME = { spark: 'Свечи зажигания', glow: 'Свечи накаливания', oil: 'Масляный фильтр', fuel: 'Топливный фильтр', fuel_element: 'Вставка топливного фильтра', separator: 'Фильтр-сепаратор', separator_element: 'Вставка сепаратора', impeller: 'Крыльчатка помпы', belt: 'Ремень', thermostat: 'Термостат', anode: 'Аноды', kit: 'Комплект ТО' };
  var MAIN = ['Yamaha', 'Suzuki', 'Mercury', 'Honda', 'Tohatsu', 'Parsun', 'Volvo Penta'], MORE = ['MerCruiser', 'Mercury Diesel', 'Yanmar', 'Hidea', 'Hyundai SeasAll', 'Selva', 'Lombardini Marine', 'Crusader', 'Indmar', 'FNM Marine', 'Marine Power', 'PCM', 'MAN', 'ЯМЗ'];
  var HINT = { Yamaha: 'F150', Suzuki: 'DF140', Mercury: 'F60', Honda: 'BF50', Tohatsu: 'MFS15', Parsun: 'F9.8', 'Volvo Penta': 'D4', 'Mercury Diesel': 'QSD 4.2 320' };

  // ── Мотор посетителя: хранится только в его браузере
  var motor = null;
  try { motor = JSON.parse(localStorage.getItem(KEY)); if (!motor || typeof motor.b !== 'string') motor = null; } catch (e) { motor = null; }
  function mname() { return motor ? (motor.b + ' ' + (motor.m || '')).trim() : ''; }
  function save(b, m) { motor = b || m ? { b: b, m: m } : null; try { if (motor) localStorage.setItem(KEY, JSON.stringify(motor)); else localStorage.removeItem(KEY); } catch (e) {} }

  // ── Экраны
  var stack = [{ v: 'start' }], cur = 0, done = {};
  function S() { return stack[cur]; }
  function go(s) {
    stack.length = cur + 1; stack.push(s); cur++;
    try { history.pushState({ kb: cur }, '', location.pathname + location.search); } catch (e) {}
    draw(true);
  }
  function put(s) { stack[cur] = s; draw(true); } // заменить текущий экран
  addEventListener('popstate', function (ev) {
    var k = ev.state && ev.state.kb; if (k == null) return; // переход по ссылке внутри страницы
    k = Math.min(k, stack.length - 1); if (k === cur) return; cur = k; draw(true);
  });
  try { history.replaceState({ kb: 0 }, ''); } catch (e) {}

  function h(t) { return '<h2 tabindex="-1">' + E(t) + '</h2>'; }
  function trail(s) { return s.path && s.path.length ? '<p class="kb-tr">' + s.path.map(E).join(' → ') + '</p>' : s.asked ? '<p class="kb-tr">Вы спросили: «' + E(s.asked) + '»</p>' : ''; }
  function opt(t, d) { return '<button type="button" class="kb-o" ' + d + '>' + E(t) + '</button>'; }
  function qbtn(x) { return opt(x.q, 'data-id="' + E(x.id) + '"'); }
  function bad(w) { return w ? '<p class="kb-bad">' + E(w) + '</p>' : ''; }
  function checks(l, id) {
    return '<div class="kb-ch">' + l.map(function (t, i) { return '<label><input type="checkbox" data-c="' + E(id + ':' + i) + '"' + (done[id + ':' + i] ? ' checked' : '') + '><span>' + T(t) + '</span></label>'; }).join('') + '</div>';
  }
  function yesno(main) { return '<div class="kb-yn"><button type="button" class="kb-b" data-y="1">Помогло</button><button type="button" class="kb-b' + (main ? ' kb-go' : '') + '" data-y="0">Не помогло</button></div>'; }
  function copy(t) { try { return navigator.clipboard.writeText(t).then(function () { return true; }, function () { return false; }); } catch (e) { return Promise.resolve(false); } }

  var VIEW = {
    start: function () { return START; },
    step: function (s) { var n = TREE[s.id]; return trail(s) + h(n.q) + bad(n.w) + '<div class="kb-os">' + n.o.map(function (o) { return opt(o[0], 'data-t="' + o[1] + '"'); }).join('') + '</div><button type="button" class="kb-l" data-v="hand">Не могу определить</button>'; },
    tree: function (s) { var n = TREE[s.id]; return trail(s) + h(n.a[0]) + bad(n.w) + checks(n.a[1], s.id) + yesno(true); },
    qa: function (s) {
      var e = byId(s.id), fix = e.cat === 'Ремонт и поломки' && e.l && e.l.length, b = trail(s) + h(e.q) + bad(e.w) + '<p class="kb-s">' + T(e.s) + '</p>';
      if (e.l && e.l.length) b += fix ? checks(e.l, '#' + e.id) : '<ul>' + e.l.map(function (x) { return '<li>' + T(x) + '</li>'; }).join('') + '</ul>';
      if (e.m) b += '<p><b>К мастеру, если:</b> ' + E(e.m.charAt(0).toLowerCase() + e.m.slice(1)) + '</p>';
      b += yesno(fix);
      if (e.u) b += '<p class="kb-more"><a href="' + E(e.u) + '">Подробнее: ' + E(e.ut) + '</a></p>';
      if (e.src) b += '<p class="kb-n">Источник: ' + e.src.map(function (x) { return '<a target="_blank" rel="noopener" href="' + E(x[1]) + '">' + E(x[0]) + '</a>'; }).join('; ') + '</p>';
      if (s.more && s.more.length) b += '<h3>Похожие вопросы</h3><div class="kb-os">' + s.more.map(byId).map(qbtn).join('') + '</div>';
      return b;
    },
    ok: function (s) { return h(s.fix ? 'Отлично, что получилось' : 'Рады, что помогло') + '<p>' + (s.fix ? 'Если неисправность вернётся, откройте кибермеханика снова' + (motor ? ': ваш мотор он запомнил.' : '.') : 'Появится ещё вопрос — спрашивайте.') + '</p><button type="button" class="kb-b" data-v="start">Задать другой вопрос</button>'; },
    ask: function (s) {
      return (s.hi ? '' : trail(s)) + h(s.hi ? 'Здравствуйте! О чём вопрос?' : s.gap ? 'На этот вопрос ответа пока нет' : 'Уточните, пожалуйста, о чём вопрос') + '<div class="kb-os">' + (s.near || []).map(byId).map(qbtn).join('') +
        ((s.near || []).length > 1 ? '' : opt('Мотор не заводится', 'data-t="start"') + opt('Мотор глохнет', 'data-t="stall"') + opt('Мотор греется', 'data-t="heat"') + opt('Нужна деталь', 'data-v="parts"')) + '</div>' +
        (s.hi ? '' : '<p>Ничего не подходит? Механик ответит сам, ваш вопрос мы ему передадим.</p><button type="button" class="kb-b kb-go kb-w" data-v="hand">Написать механику</button>');
    },
    spec: function (s) {
      return trail(s) + h({ o: 'Сколько масла в моторе ', g: 'Сколько масла в редукторе ', w: 'Вес ' }[s.want] + s.b) + '<div class="kb-ps">' + s.rows.map(function (r) { return '<div><span><small>' + E(r[0]) + '</small><b>' + E(r[1]) + '</b></span></div>'; }).join('') + '</div><p class="kb-n">' +
        (s.want === 'w' ? 'Точный вес зависит от исполнения и длины ноги.' : 'Объём нужен, чтобы купить достаточно масла. Уровень проверяйте ' + (s.want === 'g' ? 'по верхнему отверстию редуктора.' : 'щупом.')) + '</p>' + (s.want === 'w' ? '' : '<div class="kb-os">' + qbtn(byId(s.want === 'g' ? 'gear-oil' : 'oil')) + '</div>');
    },
    parts: function (s) {
      var r = s.hits[s.i || 0], ks = Object.keys(r[2]).sort(function (a, b) { return (b === s.kind) - (a === s.kind) || Object.keys(NAME).indexOf(a) - Object.keys(NAME).indexOf(b); });
      return trail(s) + h((s.kind && r[2][s.kind] ? NAME[s.kind] : 'Детали') + ' для ' + r[0] + ' ' + (s.hits.length > 1 ? s.m || r[1] : r[1])) +
        (s.hits.length > 1 ? '<label class="kb-f" for="kVar">Исполнение, как на табличке мотора</label><select id="kVar">' + s.hits.map(function (x, i) { return '<option value="' + i + '"' + (i === (s.i || 0) ? ' selected' : '') + '>' + E(x[1]) + '</option>'; }).join('') + '</select>' : '') +
        (s.kind && !r[2][s.kind] ? '<p>Номера этой детали для ' + E(r[1]) + ' в базе пока нет. Вот что есть:</p>' : '') +
        '<div class="kb-ps">' + ks.map(function (k) { return r[2][k].map(function (v) { return '<div><span><small>' + E(NAME[k] || k) + '</small><b>' + E(v) + '</b></span><button type="button" class="kb-b" data-copy="' + E(v) + '" aria-label="Копировать номер ' + E(v) + '">Копировать</button></div>'; }).join(''); }).join('') + '</div>' +
        '<button type="button" class="kb-b kb-go kb-w" data-v="order">Спросить цену и срок</button><p class="kb-n">Номера из каталогов производителей. Перед покупкой сверьте по серийному номеру.</p><p class="kb-more"><a href="/boty/#' + encodeURIComponent(r[0] + '|' + r[1]) + '">Регламент ТО и все детали</a></p>';
    },
    nomodel: function (s) { return trail(s) + h('Такой модели ' + s.b + ' нет в базе') + '<p>Пришлите фото таблички с серийным номером, механик подберёт детали.</p><button type="button" class="kb-b kb-go kb-w" data-v="hand">Написать механику</button><button type="button" class="kb-l" data-v="motor">Изменить мотор</button>'; },
    motor: function (s) {
      var other = s.b && MAIN.indexOf(s.b) < 0;
      return h('Какой у вас мотор?') + '<p class="kb-s">Укажите один раз. Он запомнится только на этом устройстве, и ответы будут точнее.</p><div class="kb-br" role="group" aria-label="Марка">' + MAIN.concat('Другая').map(function (b) { var on = b === 'Другая' ? other : s.b === b; return '<button type="button" class="kb-b" data-br="' + E(b) + '" aria-pressed="' + !!on + '">' + E(b) + '</button>'; }).join('') + '</div>' +
        (other ? '<label class="kb-f" for="kBr">Марка</label><select id="kBr">' + ['—'].concat(MORE).map(function (b) { return '<option' + (b === s.b ? ' selected' : '') + '>' + E(b) + '</option>'; }).join('') + '</select>' : '') +
        '<label class="kb-f" for="kMd">Модель, как на табличке</label><input id="kMd" autocomplete="off" maxlength="40" value="' + E(s.m || '') + '" placeholder="Например, ' + E(HINT[s.b] || 'F150') + '"><div id="kMs" class="kb-ms"></div><p id="kMe" class="kb-bad" role="alert" hidden></p><button type="button" class="kb-b kb-go kb-w" data-v="save">Сохранить</button>' + (motor ? '<button type="button" class="kb-l" data-v="forget">Забыть мотор</button>' : '');
    },
    hand: function (s) {
      return h('Передадим механику') + '<p class="kb-s">Письмо уже составлено, его можно поправить. Отвечаем с 9:00 до 18:00.</p><label class="kb-f" for="kMsg">Текст сообщения</label><textarea id="kMsg" rows="' + Math.max(7, s.msg.split('\n').length + 3) + '">' + E(s.msg) + '</textarea>' +
        '<a class="kb-b kb-go kb-w" data-via="tg" target="_blank" rel="noopener" href="https://t.me/Remont_katerov">Отправить в Telegram</a><div class="kb-3"><a class="kb-b" data-via="wa" target="_blank" rel="noopener" href="https://wa.me/79217727177">WhatsApp</a><a class="kb-b" data-via="max" target="_blank" rel="noopener" href="https://max.ru/u/f9LHodD0cOI1N1qFl1Eb7KUrCI3uWOSfiHIY3FNTqloJN3x5KZoaxPAHCyY">MAX</a><a class="kb-b" data-via="call" href="tel:+79217727177">Позвонить</a></div><p class="kb-n" id="kVia" aria-live="polite">Фото и видео можно приложить прямо в чате.</p>';
    },
    fail: function () { return h('База не загрузилась') + '<p>Проверьте связь и обновите страницу или напишите механику.</p><button type="button" class="kb-b kb-go kb-w" data-v="hand">Написать механику</button>'; }
  };
  function draw(move) {
    var s = S(), v = s.v; box.innerHTML = VIEW[v](s); box.className = 'kb-scr kb-v-' + v;
    $('kBack').hidden = !cur; $('kName').hidden = !!cur; $('kMot').textContent = mname() || 'Указать мотор';
    $('kForm').hidden = v === 'motor' || v === 'hand' || v === 'ok'; $('kFast').hidden = v !== 'start' && v !== 'step';
    $('kQ').placeholder = v === 'start' || v === 'step' ? 'Или своими словами' : 'Другой вопрос'; $('kSug').hidden = true;
    if (v === 'motor') models();
    if (!move) return;
    var r = $('chat').getBoundingClientRect(), nav = $('mainNav'), top = nav ? nav.offsetHeight : 0;
    if (r.top < top - 1 || r.top > innerHeight * 0.5) scrollTo({ top: Math.max(0, r.top + scrollY - top), behavior: 'instant' });
    var t = box.querySelector('h2'); if (t) t.focus({ preventScroll: true });
  }

  // ── Что показать
  function byId(i) { return QA.filter(function (x) { return x.id === i; })[0]; }
  function step(k, label, asked) {
    var s = S(), n = TREE[k], path = n && n.k ? [n.k] : (s.path || []).concat(label ? [label] : []);
    if (n && n.k) done = {};
    goal('kiber_step', { step: k });
    if (k.charAt(0) === '#') return go({ v: 'qa', id: k.slice(1), path: path });
    go({ v: n.q ? 'step' : 'tree', id: k, path: path, asked: asked });
  }
  function answer(e, asked, more) {
    if (e.st === 'gap') { stat(e.q); goal('kiber_unknown'); return go({ v: 'ask', gap: true, asked: asked || e.q, near: [] }); }
    if (e.go) return step(e.go, '', asked);
    done = {}; goal('kiber_answer', { id: e.id }); go({ v: 'qa', id: e.id, asked: asked, more: more });
  }
  function letter() {
    var s = S(), l = [], c = Object.keys(done).map(function (k) { return done[k]; });
    l.push('Здравствуйте!'); l.push('Мотор: ' + (mname() || ''));
    if (s.v === 'parts') { var r = s.hits[s.i || 0]; l[1] = 'Мотор: ' + r[0] + ' ' + r[1]; l.push(s.kind && r[2][s.kind] ? 'Нужна деталь: ' + NAME[s.kind].toLowerCase() + ', ' + r[2][s.kind].join(', ') + '.' : 'Нужны детали: ' + Object.keys(r[2]).map(function (k) { return NAME[k].toLowerCase() + ' ' + r[2][k].join(', '); }).join('; ') + '.'); l.push('Подскажите цену и срок.'); return l.join('\n'); }
    if (s.path && s.path.length) l.push('Что случилось: ' + s.path.map(function (x, i) { return x.charAt(0).toLowerCase() + x.slice(1); }).join(', ') + '.');
    else if (s.asked) l.push('Вопрос: ' + s.asked);
    else if (s.v === 'qa') l.push('Вопрос: ' + byId(s.id).q);
    else l.push('Что случилось: ');
    if (c.length) { l.push('Выполнено из списка на сайте:'); c.forEach(function (x) { l.push('– ' + x.replace(/[:.].*$/, '')); }); l.push('Не помогло.'); }
    else if (s.v === 'qa' || s.v === 'tree') l.push('Подсказки на сайте не помогли.');
    return l.join('\n');
  }
  // номера деталей: файл марки грузится один раз
  function load(b) {
    if (DB[b]) return Promise.resolve();
    return fetch('/assets/kiber/parts/' + (b === 'ЯМЗ' ? 'yamz' : b.toLowerCase().replace(/ /g, '-')) + '.json' + V).then(function (x) { return x.ok ? x.json() : []; }).then(function (d) { DB[b] = d.map(function (r) { return [b, r[0], r[1]]; }); });
  }
  function K(s) { return String(s).toLowerCase().replace(/[^a-zа-я0-9]/g, ''); }
  function hits(b, m) {
    var rows = DB[b] || [], k = K(m); if (!k) return [];
    var ex = rows.filter(function (r) { return K(r[1]) === k; }); if (ex.length) return ex;
    var p = Kiber.parts(rows, b + ' ' + m); if (p && p.brand === b && p.hits.length) return p.hits;
    return rows.filter(function (r) { return K(r[1]).indexOf(k) > -1; });
  }
  function best(x, kind) { var w = function (r) { return Object.keys(r[2]).length + (kind && r[2][kind] ? 20 : 0); }, i = 0; x.forEach(function (r, j) { if (w(r) > w(x[i])) i = j; }); return i; }
  function showParts(b, m, kind, asked) {
    if (!b || !K(m)) return go({ v: 'motor', b: b, m: m, then: 'parts', kind: kind, asked: asked });
    return load(b).then(function () {
      var x = hits(b, m); goal('kiber_parts');
      if (!x.length) { stat(asked || b + ' ' + m); return go({ v: 'nomodel', b: b, asked: asked || b + ' ' + m }); }
      go({ v: 'parts', hits: x, i: best(x, kind), m: m, kind: kind, asked: asked });
    });
  }
  function ask(q) {
    q = q.trim(); if (!q) return; $('kSug').hidden = true;
    if (/^(привет|здрав|добр(ый|ое|ого)|хай|hello|hi|спасибо)[\s!.,а-яё]{0,14}$/i.test(q)) return go({ v: 'ask', hi: true, near: [] });
    ready.then(function () {
      var mm = Kiber.model(q), sick = Kiber.sick(q), low = q.toLowerCase();
      if (mm && mm[1] && !motor) save(mm[0], mm[1]);
      var full = mm || !motor || !/сколько|об[ъь][её]м|(^|\s)вес/.test(low) ? q : q + ' ' + mname(), kd = Kiber.KIND.filter(function (x) { return x[0].test(low); })[0], how = /(^|\s)(как|почему|зачем|когда|чем|можно|нужно|надо|какой|какие|какая)(\s|$)/.test(low);
      var sp = sick ? null : Kiber.spec(SPEC, full);
      if (sp) {
        var g = [], ix = {}; sp.hits.forEach(function (r) { var v = r[2][sp.want]; if (!v) return; if (ix[v] === undefined) { ix[v] = g.length; g.push([[], v]); } g[ix[v]][0].push(r[1]); });
        if (g.length) { goal('kiber_spec'); return go({ v: 'spec', b: sp.brand, want: sp.want, asked: q, rows: g.slice(0, 4).map(function (x) { return [x[0].slice(0, 3).join(', ') + (x[0].length > 3 ? ' и\u00a0ещё\u00a0' + (x[0].length - 3) : ''), x[1]]; }) }); }
      }
      if (mm && !mm[1] && !kd && !sick && low.split(/\s+/).length < 3) return go({ v: 'motor', b: mm[0], m: '', then: 'parts', asked: q });
      if (!sick && !/масл/.test(low.replace(/масл\S* фильтр|фильтр\S* масл/, ''))) {
        if (mm && (kd || mm[1]) && !(how && !mm[1])) return showParts(mm[0], mm[1] || (motor && motor.b === mm[0] ? motor.m : ''), kd ? kd[1] : '', q);
        if (!mm && kd && !how && low.split(/\s+/).length < 5) return showParts(motor ? motor.b : '', motor ? motor.m : '', kd[1], q);
      }
      var r = Kiber.search(IX, sick ? Kiber.clean(q) : q);
      if (sick && !/генератор|электростанц/.test(low)) r = r.filter(function (x) { return !/генератор/i.test(x.e.q); }).sort(function (a, b) { var f = function (x) { return x.s + (x.e.cat === 'Ремонт и поломки' ? 0.12 : 0); }; return f(b) - f(a); });
      if (/генератор|электростанц/.test(low)) { var ge = r.filter(function (x) { return /генератор/i.test(x.e.q); }); if (ge.length) r = ge; }
      var good = r[0] && r[0].s >= (sick ? 0.36 : Kiber.OK);
      if (good) return answer(r[0].e, q, r.slice(1).filter(function (x) { return x.s > 0.45 && x.e.st !== 'gap' && x.e.cat === r[0].e.cat; }).slice(0, 2).map(function (x) { return x.e.id; }));
      stat(q); goal('kiber_unknown'); go({ v: 'ask', asked: q, near: r.filter(function (x) { return x.s > 0.35 && x.e.st !== 'gap'; }).slice(0, 3).map(function (x) { return x.e.id; }) });
    }).catch(function () { go({ v: 'fail', asked: q }); });
  }
  function models() { // подсказки моделей под полем
    var s = S(), v = $('kMd'); if (!v || !s.b || s.b === '—' || s.b === 'Другая') return;
    load(s.b).then(function () {
      var k = K(v.value), l = k ? DB[s.b].filter(function (r) { return K(r[1]).indexOf(k) > -1 && K(r[1]) !== k; }).sort(function (a, b) { return K(a[1]).indexOf(k) - K(b[1]).indexOf(k) || Object.keys(b[2]).length - Object.keys(a[2]).length || a[1].length - b[1].length; }).slice(0, 6) : [];
      if ($('kMs')) $('kMs').innerHTML = l.map(function (r) { return '<button type="button" class="kb-b" data-md="' + E(r[1]) + '">' + E(r[1]) + '</button>'; }).join('');
    }).catch(function () {});
  }

  // ── События
  ready = fetch('/assets/kiber/qa.json' + V).then(function (r) { return r.json(); }).then(function (d) { QA = d.qa.map(function (x) { x.p = x.p || []; return x; }); SPEC = d.specs; IX = Kiber.build(QA); });
  ready.catch(function () {});
  $('kForm').addEventListener('submit', function (ev) { ev.preventDefault(); var v = $('kQ').value; $('kQ').value = ''; $('kQ').blur(); ask(v); });
  $('kQ').addEventListener('input', function () {
    var v = this.value.trim(), r = IX && v.length > 3 && !Kiber.brand(v) ? Kiber.search(IX, v).filter(function (x) { return x.s > 0.3 && x.e.st !== 'gap'; }).slice(0, 4) : [];
    $('kSug').innerHTML = r.map(function (x) { return '<button type="button" data-id="' + E(x.e.id) + '">' + E(x.e.q) + '</button>'; }).join(''); $('kSug').hidden = !r.length;
  });
  $('kQ').addEventListener('keydown', function (ev) { if (ev.key === 'Escape') $('kSug').hidden = true; });
  box.addEventListener('input', function (ev) { var t = ev.target; if (t.id === 'kMd') { S().m = t.value; models(); } if (t.id === 'kMsg') S().msg = t.value; });
  box.addEventListener('keydown', function (ev) { if (ev.target.id === 'kMd' && ev.key === 'Enter') act('save'); });
  box.addEventListener('change', function (ev) {
    var t = ev.target;
    if (t.dataset.c) { if (t.checked) done[t.dataset.c] = t.nextElementSibling.textContent; else delete done[t.dataset.c]; }
    if (t.id === 'kVar') { S().i = +t.value; if (motor && motor.b === S().hits[0][0] || !motor) save(S().hits[+t.value][0], S().hits[+t.value][1]); draw(); $('kVar').focus(); }
    if (t.id === 'kBr') { S().b = t.value; draw(); $('kMd').focus(); }
  });
  function act(v) {
    if (v === 'start') { done = {}; return cur ? go({ v: 'start' }) : draw(true); }
    if (v === 'motor') return S().v === 'motor' ? null : go({ v: 'motor', b: motor ? motor.b : '', m: motor ? motor.m : '' });
    if (v === 'parts') return ready.then(function () { return showParts(motor ? motor.b : '', motor ? motor.m : '', ''); }).catch(function () { go({ v: 'fail' }); });
    if (v === 'hand' || v === 'order') return go({ v: 'hand', msg: letter() });
    if (v === 'forget') { save(); return back(); }
    if (v === 'save') {
      var s = S(), b = s.b === 'Другая' || s.b === '—' ? '' : s.b || '', m = $('kMd').value.trim();
      if (!b && !m || s.then && (!b || !m)) { $('kMe').textContent = s.then ? 'Чтобы найти номер детали, нужны марка и модель.' : 'Выберите марку или впишите модель.'; $('kMe').hidden = false; return; }
      save(b, m); goal('kiber_motor', { b: b });
      if (s.then) { cur--; stack.length = cur + 1; return load(b).then(function () { var n = cur; showNext(b, m, s, n); }).catch(function () { put({ v: 'fail' }); }); }
      back();
    }
  }
  function showNext(b, m, s, n) { // экран выбора мотора заменяется деталями, чтобы «Назад» вёл дальше него
    var x = hits(b, m);
    goal('kiber_parts'); cur = n + 1; stack[cur] = x.length ? { v: 'parts', hits: x, i: best(x, s.kind), m: m, kind: s.kind, asked: s.asked } : { v: 'nomodel', b: b, asked: s.asked || b + ' ' + m }; draw(true);
  }
  function back() { if (cur) history.back(); }
  $('kBack').addEventListener('click', back);
  document.addEventListener('click', function (ev) {
    var v = ev.target.closest('.kb a[data-via]');
    if (v) {
      var t = $('kMsg').value, k = v.dataset.via; goal('kiber_ask', { via: k }); if (k === 'call') return;
      copy(t).then(function (ok) { if ($('kVia')) $('kVia').textContent = (ok ? 'Текст скопирован. ' : '') + (k === 'max' ? 'Вставьте его в чат MAX.' : 'Если он не подставился, вставьте его в чат.') + ' Фото и видео можно приложить там же.'; });
      if (k !== 'max') v.href = v.href.split('?')[0] + '?text=' + encodeURIComponent(t); return;
    }
    var b = ev.target.closest('.kb button'); if (!b) { $('kSug').hidden = true; return; }
    var d = b.dataset;
    if (d.id) { $('kSug').hidden = true; $('kQ').value = ''; ready.then(function () { answer(byId(d.id)); }).catch(function () { go({ v: 'fail' }); }); }
    else if (d.t) ready.then(function () { step(d.t, b.textContent); }).catch(function () { go({ v: 'fail' }); });
    else if (d.v) act(d.v);
    else if (d.br) { S().b = d.br; draw(); box.querySelector('[data-br="' + d.br + '"]').focus(); }
    else if (d.md) { $('kMd').value = S().m = d.md; models(); }
    else if (d.copy) copy(d.copy).then(function (ok) { b.textContent = ok ? 'Скопировано' : 'Не вышло'; setTimeout(function () { b.textContent = 'Копировать'; }, 2000); });
    else if (d.y) {
      var s = S(), fix = s.v === 'tree' || byId(s.id).cat === 'Ремонт и поломки'; goal('kiber_helped', { id: s.id, ok: d.y });
      if (d.y === '1') return go({ v: 'ok', fix: fix });
      if (s.v === 'tree' && TREE[s.id].n) return step(TREE[s.id].n);
      act('hand');
    }
  });
  function open() { var d = location.hash.length > 1 && $(decodeURIComponent(location.hash.slice(1))); if (d && d.tagName === 'DETAILS') d.open = true; }
  open(); addEventListener('hashchange', open);
  draw();
})();
