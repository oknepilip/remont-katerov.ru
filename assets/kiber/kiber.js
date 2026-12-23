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
  var TREE = {}; // приходит вместе с базой, исходник — tools/kiber/tree.json
  var NAME = { spark: 'Свечи зажигания', glow: 'Свечи накаливания', oil: 'Масляный фильтр', fuel: 'Топливный фильтр', fuel_element: 'Вставка топливного фильтра', separator: 'Фильтр-сепаратор', separator_element: 'Вставка сепаратора', impeller: 'Крыльчатка помпы', belt: 'Ремень', thermostat: 'Термостат', anode: 'Аноды', kit: 'Комплект ТО' };
  var MAIN = ['Yamaha', 'Suzuki', 'Mercury', 'Honda', 'Tohatsu', 'Parsun', 'Volvo Penta'], MORE = ['MerCruiser', 'Mercury Diesel', 'Yanmar', 'Hidea', 'Hyundai SeasAll', 'Selva', 'Lombardini Marine', 'Crusader', 'Indmar', 'FNM Marine', 'Marine Power', 'PCM', 'MAN', 'ЯМЗ'];
  var HINT = { Yamaha: 'F150', Suzuki: 'DF140', Mercury: 'F60', Honda: 'BF50', Tohatsu: 'MFS15', Parsun: 'F9.8', 'Volvo Penta': 'D4', 'Mercury Diesel': 'QSD 4.2 320' };

  // фото «где это»: ключ — имя файла images/kiber/<ключ>.webp, кнопка появляется, когда фото лежит в папке
  var PIC = { cheka: [/чек[уаи]/i, 'Чека аварийной остановки'], sapun: [/сапун/i, 'Сапун на крышке бака'], grusha: [/груш/i, 'Топливная груша'], reshetki: [/решётк/i, 'Водозаборные решётки'], strujka: [/струйк/i, 'Контрольная струйка'], filtr: [/топливный фильтр|отстойник/i, 'Топливный фильтр'], sbros: [/ручного сброса/i, 'Винт ручного сброса трима'], probki: [/нижнюю пробку|обе пробки/i, 'Пробки редуктора'], tablichka: [/табличк/i, 'Табличка с моделью и номером'] }, PICS = [], CODES = null;
  function pic(t) { return PICS.filter(function (k) { return PIC[k] && PIC[k][0].test(t); }).slice(0, 2).map(function (k) { return '<button type="button" class="kb-pic" data-pic="' + k + '">Где это: фото</button>'; }).join(''); }

  // ── Мотор посетителя: хранится только в его браузере
  var motor = null;
  try { motor = JSON.parse(localStorage.getItem(KEY)); if (!motor || typeof motor.b !== 'string') motor = null; } catch (e) { motor = null; }
  function mname() { return motor ? (motor.b + ' ' + (motor.m || '')).trim() : ''; }
  function save(b, m) { motor = b || m ? { b: b, m: m } : null; keep(); }
  function keep() { try { if (motor) localStorage.setItem(KEY, JSON.stringify(motor)); else localStorage.removeItem(KEY); } catch (e) {} }

  // разделы первого экрана: ветка, название, слово для поиска, подсказка в поле
  var ROOTS = [['mot', 'Мотор'], ['wb', 'Отопление, Webasto', 'вебасто', 'про отопление'], ['gen', 'Генератор', 'генератор', 'про генератор'], ['ac', 'Кондиционер', 'кондиционер', 'про кондиционер'], ['pw', 'Помпы, вода, туалет', 'помпа', 'про помпы'], ['wl', 'Брашпиль, лебёдки', 'брашпиль', 'про брашпиль'], ['hull', 'Корпус', 'корпус', 'про корпус'], ['pnt', 'Покраска', 'краска', 'про краску']];
  function room(s) { return s && s.root ? ROOTS.filter(function (r) { return r[0] === s.root; })[0] : null; }
  function section(k) { return Kiber.SYS.filter(function (x) { return x[1] === k; })[0] || ['Корпус и покраска', k, /(?!)/]; }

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
  function fx(e) { return e.ch || e.cat === 'Ремонт и поломки'; } // ответ — список проверок
  function qbtn(x) { return opt(x.q, 'data-id="' + E(x.id) + '"'); }
  function bad(w) { return w ? '<p class="kb-bad">' + E(w) + '</p>' : ''; }
  function checks(l, id) {
    return '<div class="kb-ch">' + l.map(function (t, i) { return '<label><input type="checkbox" data-c="' + E(id + ':' + i) + '"' + (done[id + ':' + i] ? ' checked' : '') + '><span>' + T(t) + '</span></label>' + pic(t).replace('kb-pic', 'kb-pic kb-pl'); }).join('') + '</div>';
  }
  function yesno(main) { return '<div class="kb-yn"><button type="button" class="kb-b" data-y="1">Помогло</button><button type="button" class="kb-b' + (main ? ' kb-go' : '') + '" data-y="0">Не помогло</button></div>'; }
  function copy(t) { try { return navigator.clipboard.writeText(t).then(function () { return true; }, function () { return false; }); } catch (e) { return Promise.resolve(false); } }

  var VIEW = {
    start: function () { return START; },
    step: function (s) { var n = TREE[s.id]; return trail(s) + h(n.q) + bad(n.w) + '<div class="kb-os">' + n.o.map(function (o) { return o[2] ? '<button type="button" class="kb-o" data-t="' + o[1] + '" data-l="' + E(o[0]) + '">' + E(o[0]) + '<small>' + E(o[2]) + '</small></button>' : opt(o[0], 'data-t="' + o[1] + '"'); }).join('') + '</div>' + (n.btn ? '<div class="kb-2">' + n.btn.map(function (x) { return '<button type="button" class="kb-b" data-v="' + x[1] + '">' + E(x[0]) + '</button>'; }).join('') + '</div>' : '<button type="button" class="kb-l" data-v="hand">Не могу определить</button>') + (n.faq ? '<h3>Частые вопросы</h3><div class="kb-fq">' + n.faq.map(byId).map(function (x) { return '<button type="button" data-id="' + E(x.id) + '">' + E(x.q) + '</button>'; }).join('') + '</div>' : ''); },
    tree: function (s) { var n = TREE[s.id]; return trail(s) + h(n.a[0]) + bad(n.w) + checks(n.a[1], s.id) + yesno(true); },
    qa: function (s) {
      var e = byId(s.id), fix = fx(e) && e.l && e.l.length, b = trail(s) + h(e.q) + bad(e.w) + '<p class="kb-s">' + T(e.s) + '</p>';
      if (e.l && e.l.length) b += fix ? checks(e.l, '#' + e.id) : '<ul>' + e.l.map(function (x) { return '<li>' + T(x) + '</li>'; }).join('') + '</ul>';
      if (e.m) b += '<p><b>К мастеру, если:</b> ' + E(e.m.charAt(0).toLowerCase() + e.m.slice(1)) + '</p>';
      if (e.cb) b += '<button type="button" class="kb-b kb-go kb-w" data-t="!codes:' + E(e.cb) + '">Расшифровать код</button>'; else if (/codes$/.test(e.id)) b += '<button type="button" class="kb-b kb-go kb-w" data-v="codes">Расшифровать код</button>';
      b += yesno(fix);
      if (e.u) b += '<p class="kb-more"><a href="' + E(e.u) + '">Подробнее: ' + E(e.ut) + '</a></p>';
      if (e.src) b += '<p class="kb-n">Источник: ' + e.src.map(function (x) { return x[1] ? '<a target="_blank" rel="noopener" href="' + E(x[1]) + '">' + E(x[0]) + '</a>' : E(x[0]); }).join('; ') + '</p>';
      if (s.more && s.more.length) b += '<h3>Похожие вопросы</h3><div class="kb-os">' + s.more.map(byId).map(qbtn).join('') + '</div>';
      return b;
    },
    ok: function (s) { return h(s.fix ? 'Отлично, что получилось' : 'Рады, что помогло') + '<p>' + (s.fix ? 'Если неисправность вернётся, откройте кибермеханика снова' + (motor && !s.sys ? ': ваш мотор он запомнил.' : '.') : 'Появится ещё вопрос — спрашивайте.') + '</p><button type="button" class="kb-b" data-v="start">Задать другой вопрос</button>'; },
    ask: function (s) {
      return (s.hi ? '' : trail(s)) + h(s.hi ? 'Здравствуйте! О чём вопрос?' : s.gap ? 'На этот вопрос ответа пока нет' : 'Уточните, пожалуйста, о чём вопрос') + '<div class="kb-os">' + (s.near || []).map(byId).map(qbtn).join('') +
        ((s.near || []).length > 1 ? '' : ROOTS.map(function (r) { return opt(r[1], 'data-t="' + r[0] + '"'); }).join('')) + '</div>' +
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
        '<button type="button" class="kb-b kb-go kb-w" data-v="order">Спросить цену и срок</button><p class="kb-n">Номера из каталогов производителей. Перед покупкой сверьте по серийному номеру.</p><p class="kb-more"><a href="/boty/podbor-zapchastej/#' + encodeURIComponent(r[0] + '|' + r[1]) + '">Регламент ТО и все детали</a></p>';
    },
    nomodel: function (s) { return trail(s) + h('Такой модели ' + s.b + ' нет в базе') + '<p>Пришлите фото таблички с серийным номером, механик подберёт детали.</p><button type="button" class="kb-b kb-go kb-w" data-v="hand">Написать механику</button><button type="button" class="kb-l" data-v="motor">Изменить мотор</button>'; },
    codes: function (s) {
      var l = CODES.codes[s.b] || [], g = CODES.sig[s.b] || [];
      var br = function (eq) { return '<div class="kb-br" role="group" aria-label="' + (eq ? 'Отопление, генераторы, кондиционеры' : 'Моторы') + '">' + Object.keys(CODES.sig).filter(function (b) { return !!CODES.eq[b] === eq; }).map(function (b) { return '<button type="button" class="kb-b" data-cb="' + E(b) + '" aria-pressed="' + (s.b === b) + '">' + E(b) + '</button>'; }).join('') + '</div>'; };
      return h('Код ошибки или сигнал') + (CODES.eq[s.b] ? br(true) : '<p class="kb-f">Моторы</p>' + br(false) + '<p class="kb-f">Отопление, генераторы, кондиционеры</p>' + br(true)) + (!s.b ? '<p class="kb-n">Выберите марку. Нет вашей — напишите механику: марка, код и что происходит.</p>' :
        '<p class="kb-n">' + E(CODES.how[s.b]) + '</p>' + (l.length ? '<label class="kb-f" for="kCd">Код</label><div class="kb-in"><input id="kCd" autocomplete="off" maxlength="24" value="' + E(s.c || '') + '" placeholder="Например, ' + E(CODES.ex[s.b]) + '"><button type="button" class="kb-b kb-go" data-v="code">Показать</button></div><p id="kCe" class="kb-bad" role="alert" hidden></p>' : '') +
        '<h3>' + (l.length ? 'Или выберите сигнал' : 'Какой сигнал?') + '</h3><div class="kb-os">' + g.map(function (x, i) { return opt(x.q, 'data-sg="' + i + '"'); }).join('') + '</div>');
    },
    code: function (s) {
      return '<p class="kb-tr">' + E(s.b + (s.c ? ', код ' + s.c : '')) + '</p>' + s.x.map(function (x, n) {
        var l = [].concat.apply([], x.f.split('+').map(function (k) { return CODES.fix[k]; }));
        return '<div class="kb-cd">' + (n ? '<h3>' + E(x.t) + '</h3>' : h(x.t)) + (x.m ? '<p class="kb-n">' + (CODES.eq[s.b] ? 'Модели: ' : 'Моторы: ') + E(x.m) + '</p>' : '') + (x.d ? '<p>' + T(x.d) + '</p>' : '') + (/hot|oil/.test(x.f) ? bad('Не ходите дальше с этим сигналом: мотор может заклинить.') : '') + (l.length ? checks(l, s.b + x.t) : '') + '<p class="kb-n">Источник: ' + x.s.split(' ').map(function (k) { return E(CODES.src[k]); }).join('; ') + '</p></div>';
      }).join('') + (s.c ? '<p>Код показывает, где искать. Причину подтверждают замерами.</p>' : '') + yesno(s.x.some(function (x) { return x.f !== 'ok'; }));
    },
    service: function (s) {
      var r = s.r, it = [], yr = [], N = +s.n || 0, L = Math.min(+s.l || 0, N);
      Object.keys(r[2]).forEach(function (k) {
        var x = r[2][k], nm = x[5] || NAME[k] || k, hit = function (H) { return H && Math.floor(N / H) > Math.floor(L / H); };
        var one = x[4] && L < x[4] && N >= x[4], rep = hit(x[0]) || (k === 'oil' && one), ins = hit(x[2]) || one, nx = [x[0], x[2]].filter(Boolean).map(function (H) { return (Math.floor(N / H) + 1) * H; }).concat(x[4] > N ? [x[4]] : []), a = Math.min.apply(0, nx);
        if (!x[0] && !x[2]) { yr.push(nm.toLowerCase() + (x[1] || x[3] ? ' раз в ' + (x[1] || x[3]) + ' мес.' : '')); return; }
        it.push({ k: k, nm: nm, rep: rep, ins: ins, nx: a, nr: x[0] && a % x[0] === 0 || k === 'oil' && a === x[4], h: x[0] && (rep || !ins) ? x[0] : x[2], mo: x[0] && (rep || !ins) ? x[1] : x[3] });
      });
      var due = it.filter(function (x) { return x.rep || x.ins; }).sort(function (a, b) { return b.rep - a.rep; }), next = Math.min.apply(0, it.map(function (x) { return x.nx; }));
      var row = function (x, w) { return '<div><span><small>' + w + (x.h ? ', каждые ' + x.h + ' мч' + (x.mo ? ' или ' + x.mo + ' мес.' : '') : '') + '</small><b>' + E(x.nm) + '</b>' + (w === 'Заменить' && r[1][x.k] ? '<small>' + E(r[1][x.k].slice(0, 2).join(', ')) + '</small>' : '') + '</span></div>'; };
      return h('ТО для ' + r[0]) + '<div class="kb-2" style="margin:0 0 16px"><div><label class="kb-f" for="kHn">Моточасы сейчас</label><input id="kHn" inputmode="numeric" maxlength="6" value="' + E(s.n || '') + '" placeholder="250"></div><div><label class="kb-f" for="kHl">На последнем ТО</label><input id="kHl" inputmode="numeric" maxlength="6" value="' + E(s.l || '') + '" placeholder="не знаю"></div></div><button type="button" class="kb-b kb-go kb-w" data-v="count">Показать, что пора</button>' + (!N ? '<p class="kb-n">Не знаете, когда было последнее ТО, оставьте поле пустым.</p>' :
        '<h3>' + (due.length ? 'Пора сделать' : 'Сейчас ничего не нужно') + '</h3>' + (due.length ? '<div class="kb-ps">' + due.map(function (x) { return row(x, x.rep ? 'Заменить' : 'Проверить'); }).join('') + '</div>' : '') +
        (isFinite(next) ? '<h3>Следующее ТО: на ' + next + ' мч</h3>' + [['Заменить', true], ['Проверить', false]].map(function (w) { var z = it.filter(function (x) { return x.nx === next && !!x.nr === w[1]; }); return z.length ? '<p><b>' + w[0] + ':</b> ' + z.map(function (x) { return E(x.nm.toLowerCase().replace('грм', 'ГРМ')); }).join(', ') + '.</p>' : ''; }).join('') : '') + (yr.length ? '<p>По времени, без часов: ' + E(yr.join('; ')) + '.</p>' : '') +
        (due.length ? '<button type="button" class="kb-b kb-go kb-w" data-v="to">Записаться на ТО</button>' : '') + '<p class="kb-n">По руководству производителя: что наступит раньше, часы или месяцы. Вместе с масляным фильтром меняйте моторное масло. Масло в редукторе и смазку смотрите в регламенте.</p><p class="kb-more"><a href="/boty/podbor-zapchastej/#' + encodeURIComponent(s.b + '|' + s.mm) + '">Полный регламент и детали</a></p>');
    },
    noservice: function (s) { return h('Регламента для ' + s.t + ' в базе пока нет') + '<p>Обычно ТО делают каждые 100 моточасов или раз в год, первое — после обкатки. Точные сроки указаны в руководстве мотора.</p><button type="button" class="kb-b kb-go kb-w" data-v="hand">Спросить механика</button><button type="button" class="kb-l" data-v="motor">Изменить мотор</button>'; },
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
    $('kBack').hidden = !cur; $('kName').hidden = !!cur; $('kMot').textContent = mname() || 'Указать мотор'; $('kMot').hidden = !!s.root;
    $('kForm').hidden = v === 'motor' || v === 'hand' || v === 'ok'; $('kFast').hidden = v !== 'start' && v !== 'step';
    $('kQ').placeholder = room(s) ? 'Спросите ' + room(s)[3] : v === 'start' || v === 'step' ? 'Или своими словами' : 'Другой вопрос'; $('kSug').hidden = true;
    if (v === 'motor') models();
    if (!move) return;
    var r = $('chat').getBoundingClientRect(), nav = $('mainNav'), top = nav ? nav.offsetHeight : 0;
    if (r.top < top - 1 || r.top > innerHeight * 0.5) scrollTo({ top: Math.max(0, r.top + scrollY - top), behavior: 'instant' });
    var t = box.querySelector('h2'); if (t) t.focus({ preventScroll: true });
  }

  // ── Что показать
  function byId(i) { return QA.filter(function (x) { return x.id === i; })[0]; }
  function step(k, label, asked, from) {
    if (k.indexOf('!codes') === 0) return codes(k.slice(7));
    var s = S(), n = TREE[k], sy = n && n.k ? n.sys || '' : s.sys || '', rt = n && n.k ? (n.sys ? k : '') : from || s.root || '', path = n && n.k ? [n.k] : (s.path || []).concat(label ? [label] : []);
    if (n && n.k) done = {};
    goal('kiber_step', { step: k });
    if (k.charAt(0) === '#') return go({ v: 'qa', id: k.slice(1), path: path, sys: sy, root: rt });
    go({ v: n.q ? 'step' : 'tree', id: k, path: path, asked: asked, sys: sy, root: rt });
  }
  function rootOf(e) { // раздел, к которому относится ответ
    var x = Kiber.SYS.filter(function (y) { return y[0] === e.cat; })[0]; if (x) return x[1];
    if (/^(bilge|windlass|anchor)$/.test(e.id)) return e.id === 'bilge' ? 'pw' : 'wl';
    return e.cat === 'Корпус и покраска' ? (/^(paint|antifoul)/.test(e.id) ? 'pnt' : 'hull') : '';
  }
  function answer(e, asked, more) {
    if (e.st === 'gap') { stat(e.q); goal('kiber_unknown'); return go({ v: 'ask', gap: true, asked: asked || e.q, near: [] }); }
    if (e.go) return step(e.go, '', asked, rootOf(e));
    done = {}; goal('kiber_answer', { id: e.id }); go({ v: 'qa', id: e.id, asked: asked, more: more, sys: rootOf(e) ? e.cat : '', root: rootOf(e) });
  }
  function letter() {
    var s = S(), l = [], c = Object.keys(done).map(function (k) { return done[k]; });
    l.push('Здравствуйте!'); l.push(s.sys ? s.sys + ', марка и модель: ' : 'Мотор: ' + (mname() || ''));
    if (s.v === 'parts') { var r = s.hits[s.i || 0]; l[1] = 'Мотор: ' + r[0] + ' ' + r[1]; l.push(s.kind && r[2][s.kind] ? 'Нужна деталь: ' + NAME[s.kind].toLowerCase() + ', ' + r[2][s.kind].join(', ') + '.' : 'Нужны детали: ' + Object.keys(r[2]).map(function (k) { return NAME[k].toLowerCase() + ' ' + r[2][k].join(', '); }).join('; ') + '.'); l.push('Подскажите цену и срок.'); return l.join('\n'); }
    if (s.v === 'service') { l[1] = 'Мотор: ' + s.b + ' ' + s.mm + ', ' + s.n + ' мч' + (s.l ? ', последнее ТО на ' + s.l + ' мч' : ''); l.push('Хочу записаться на ТО. Подскажите цену и время.'); return l.join('\n'); }
    if (s.v === 'code') { l[1] = CODES.eq[s.b] ? 'Оборудование: ' + s.b + ', модель: ' : 'Мотор: ' + (motor && motor.b === s.b ? mname() : s.b); l.push(s.c ? 'Код ошибки: ' + s.c + ', ' + s.x.map(function (x) { return x.t.charAt(0).toLowerCase() + x.t.slice(1); }).join(' / ') + '.' : 'Сигнал: ' + s.x[0].q.charAt(0).toLowerCase() + s.x[0].q.slice(1) + '.'); }
    else if (s.v === 'codes') { l[1] = CODES.eq[s.b] ? 'Оборудование: ' + s.b + ', модель: ' : 'Мотор: ' + (motor ? mname() : s.b || ''); l.push('Код или сигнал: ' + (s.c || '')); }
    else if (s.path && s.path.length) l.push('Что случилось: ' + s.path.map(function (x, i) { return x.charAt(0).toLowerCase() + x.slice(1); }).join(', ') + '.');
    else if (s.asked) l.push('Вопрос: ' + s.asked);
    else if (s.v === 'qa') l.push('Вопрос: ' + byId(s.id).q);
    else l.push('Что случилось: ');
    if (c.length) { l.push('Выполнено из списка на сайте:'); c.forEach(function (x) { l.push('– ' + x.replace(/[:.].*$/, '')); }); l.push('Не помогло.'); }
    else if (s.v === 'qa' || s.v === 'tree' || s.v === 'code') l.push('Подсказки на сайте не помогли.');
    return l.join('\n');
  }
  // номера деталей: файл марки грузится один раз
  function load(b) {
    if (DB[b]) return Promise.resolve();
    return fetch('/assets/kiber/parts/' + (b === 'ЯМЗ' ? 'yamz' : b.toLowerCase().replace(/ /g, '-')) + '.json' + V).then(function (x) { return x.ok ? x.json() : []; }).then(function (d) { DB[b] = d.map(function (r) { return [b, r[0], r[1], r[2]]; }); });
  }
  function K(s) { return String(s).toLowerCase().replace(/[^a-zа-я0-9]/g, ''); }
  function hits(b, m) {
    var rows = DB[b] || [], k = K(m); if (!k) return [];
    var ex = rows.filter(function (r) { return K(r[1]) === k; }); if (ex.length) return ex;
    var p = Kiber.parts(rows, b + ' ' + m); if (p && p.brand === b && p.hits.length) return p.hits;
    return rows.filter(function (r) { return K(r[1]).indexOf(k) > -1; });
  }
  function best(x, kind) { var w = function (r) { return Object.keys(r[2]).length + (kind && r[2][kind] ? 20 : 0); }, i = 0; x.forEach(function (r, j) { if (w(r) > w(x[i])) i = j; }); return i; }
  // коды и сигналы
  function eqroot(b) { return { 'Отопление': 'wb', 'Генераторы': 'gen', 'Кондиционеры': 'ac' }[CODES.eq[b]] || ''; }
  function codes(b, asked) { goal('kiber_codes', { b: b || '' }); b = b || (motor && CODES.sig[motor.b] ? motor.b : ''); go({ v: 'codes', b: b, asked: asked, root: eqroot(b) }); }
  function CN(s) { return String(s).toUpperCase().replace(/[–—_.,/]/g, '-').replace(/[^A-Z0-9-]/g, '').replace(/^-+|-+$/g, ''); }
  function code(b, c, asked) { // ищет код; '' — если такого нет
    if (CODES.eq[b]) c = String(c).toUpperCase().replace(/Ф/g, 'F').replace(/А/g, 'A').replace(/Е/g, 'E');
    var l = CODES.codes[b] || [], n = CN(c), num = n.replace(/\D/g, '');
    var x = l.filter(function (r) { return CN(r.c) === n; });
    if (!x.length && b === 'Suzuki' && /^\d\d$/.test(num)) x = l.filter(function (r) { return r.c.replace('-', '') === num; });
    if (!x.length && b === 'Volvo Penta') { var k = (n.match(/(PSID|PPID|SID|PID)-?(\d+)/) || []), q = k[2] || n; x = l.filter(function (r) { var z = r.c.split(' '); return z[1] === q && (!k[1] || z[0] === k[1]); }); }
    if (!x.length && CODES.eq[b]) { var P = /^([A-Z]*)-?0*(\d+)$/, z = n.match(P); if (z) x = l.filter(function (r) { var w = r.c.match(P); return w && +w[2] === +z[2] && (!z[1] || w[1] === z[1]); }); }
    if (!x.length) return false;
    done = {}; goal('kiber_code', { b: b, c: n }); go({ v: 'code', b: b, c: x[0].c, x: x, asked: asked, root: eqroot(b) }); return true;
  }
  // ТО по моточасам
  function service() {
    if (!motor || !motor.b || !K(motor.m)) return go({ v: 'motor', b: motor ? motor.b : '', m: motor ? motor.m : '', then: 'service' });
    var b = motor.b, m = motor.m;
    return load(b).then(function () { go(svc(b, m)); }).catch(function () { go({ v: 'fail' }); });
  }
  function svc(b, m) {
    var x = hits(b, m).filter(function (r) { return r[3]; }).sort(function (p, q) { return Object.keys(q[3]).length - Object.keys(p[3]).length; }); goal('kiber_service');
    if (!x.length) return { v: 'noservice', t: b + ' ' + m };
    return { v: 'service', b: b, mm: x[0][1], r: [b + ' ' + x[0][1], x[0][2], x[0][3]], n: motor && motor.n || '', l: motor && motor.l || '' };
  }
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
      var sy = Kiber.sys(q), eq = Kiber.equip(q), at = room(S());
      if ((sy || eq || at) && !Kiber.brand(q) && /сколько .{0,12}стои|почем|цен[аыу](\s|$|\?)|стоимост|расценк/i.test(q) && byId('price')) return answer(byId('price'), q);
      if (sy || eq) return system(q, sy, eq);
      if (at && !Kiber.brand(q) && !/мотор|двигател/i.test(q)) return system(q, section(at[0]), Kiber.eqcode(q) ? { wb: 'Webasto', gen: 'Cummins Onan', ac: 'Webasto BlueCool' }[at[0]] || '' : '', at[2]); // вопрос задан внутри раздела
      var cb = Kiber.brand(q), cq = q.toLowerCase(), cd = (cq.match(/(?:^|[^\d])(\d{1,2}\s?[-–]\s?\d)(?!\d)/) || cq.match(/(p?s?id\s*\d+)/) || (/код|ошибк|мига|вспыш/.test(cq) ? cq.replace(/[a-zа-я]{1,4}-?\d{2,3}[a-z]*/g, ' ').match(/(?:^|\s)(\d{1,2})(?=\s|$)/) : null) || [])[1];
      cb = cb && CODES.sig[cb] ? cb : !cb && motor && CODES.sig[motor.b] ? motor.b : '';
      if (cd && cb && code(cb, cd.replace(/\s/g, ''), q)) return;
      if (/^чек[\s!?.]*$/.test(cq) || cb && Kiber.brand(q) && /мига/.test(cq)) return codes(cb, q);
      if (!/гре(е|л)|кип/.test(cq) && (/пищ|зуммер|гуд(о|к)|сирен/.test(cq) || /код|ошибк|чек|check/.test(cq) && (cd || /мига|горит|вспых|check|ошибк/.test(cq)) && !/как |чек[уаи]/.test(cq))) return codes(cb, q);
      if (/моточас|(^|\s)(пора|что|когда).{0,18}(то|менять)(\s|$|\?)/.test(cq) && /(^|\s)то(\s|$|\?)|моточас/.test(cq) && motor) return service();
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
      r = r.filter(function (x) { return !Kiber.SYS.some(function (y) { return y[0] === x.e.cat; }) && !/генератор/i.test(x.e.q); });
      if (sick) r = r.sort(function (a, b) { var f = function (x) { return x.s + (x.e.cat === 'Ремонт и поломки' ? 0.12 : 0); }; return f(b) - f(a); });
      var good = r[0] && r[0].s >= (sick ? 0.36 : Kiber.OK);
      if (good) return answer(r[0].e, q, r.slice(1).filter(function (x) { return x.s > 0.45 && x.e.st !== 'gap' && x.e.cat === r[0].e.cat; }).slice(0, 2).map(function (x) { return x.e.id; }));
      stat(q); goal('kiber_unknown'); go({ v: 'ask', asked: q, near: r.filter(function (x) { return x.s > 0.35 && x.e.st !== 'gap'; }).slice(0, 3).map(function (x) { return x.e.id; }) });
    }).catch(function () { go({ v: 'fail', asked: q }); });
  }
  // отопитель, генератор, кондиционер, помпы, брашпиль: ищем только в своём разделе
  function system(q, sy, eq, word) {
    var ec = eq && Kiber.eqcode(q), cat = sy && sy[0]; goal('kiber_system', { s: cat || eq });
    if (ec && code(eq, ec, q)) return;
    if (eq && /код|ошибк/.test(q.toLowerCase()) && !/сброс|сбит|снять|как /.test(q.toLowerCase())) return codes(eq, q);
    var r = sy ? Kiber.sysfind(IX, q, sy) : [], top = r[0];
    if (word) { var r2 = Kiber.sysfind(IX, word + ' ' + q, sy); if (r2[0] && (!top || r2[0].s > top.s)) { r = r2; top = r[0]; } }
    if (word && !(top && top.s >= 0.4)) { var r3 = Kiber.search(IX, q); if (r3[0] && r3[0].s >= Kiber.OK) return answer(r3[0].e, q); stat(q); goal('kiber_unknown'); return go({ v: 'ask', asked: q, near: r.slice(0, 3).map(function (x) { return x.e.id; }), sys: S().sys, root: S().root }); }
    if (top && top.s >= 0.4) return answer(top.e, q, r.slice(1).filter(function (x) { return x.s > 0.4 && x.e.cat === cat; }).slice(0, 2).map(function (x) { return x.e.id; }));
    if (sy) { if (q.split(/\s+/).length > 2) stat(q); return step(sy[1], '', q); }
    codes(eq, q);
  }
  function models() { // подсказки моделей под полем
    var s = S(), v = $('kMd'); if (!v || !s.b || s.b === '—' || s.b === 'Другая') return;
    load(s.b).then(function () {
      var k = K(v.value), l = k ? DB[s.b].filter(function (r) { return K(r[1]).indexOf(k) > -1 && K(r[1]) !== k; }).sort(function (a, b) { return K(a[1]).indexOf(k) - K(b[1]).indexOf(k) || Object.keys(b[2]).length - Object.keys(a[2]).length || a[1].length - b[1].length; }).slice(0, 6) : [];
      if ($('kMs')) $('kMs').innerHTML = l.map(function (r) { return '<button type="button" class="kb-b" data-md="' + E(r[1]) + '">' + E(r[1]) + '</button>'; }).join('');
    }).catch(function () {});
  }

  // ── События
  ready = fetch('/assets/kiber/qa.json' + V).then(function (r) { return r.json(); }).then(function (d) { QA = d.qa.map(function (x) { x.p = x.p || []; return x; }); SPEC = d.specs; TREE = d.tree; CODES = d.codes; PICS = d.pics || []; IX = Kiber.build(QA); });
  ready.catch(function () {});
  $('kForm').addEventListener('submit', function (ev) { ev.preventDefault(); var v = $('kQ').value; $('kQ').value = ''; $('kQ').blur(); ask(v); });
  $('kQ').addEventListener('input', function () {
    var v = this.value.trim(), at = room(S()), r = IX && v.length > 3 && !Kiber.brand(v) ? (at && !Kiber.sys(v) ? Kiber.sysfind(IX, at[2] + ' ' + v, section(at[0])) : Kiber.search(IX, v)).filter(function (x) { return x.s > 0.3 && x.e.st !== 'gap'; }).slice(0, 4) : [];
    $('kSug').innerHTML = r.map(function (x) { return '<button type="button" data-id="' + E(x.e.id) + '">' + E(x.e.q) + '</button>'; }).join(''); $('kSug').hidden = !r.length;
  });
  $('kQ').addEventListener('keydown', function (ev) { if (ev.key === 'Escape') $('kSug').hidden = true; });
  box.addEventListener('input', function (ev) { var t = ev.target; if (t.id === 'kMd') { S().m = t.value; models(); } if (t.id === 'kMsg') S().msg = t.value; if (t.id === 'kCd') S().c = t.value; if (t.id === 'kHn') S().n = t.value.replace(/\D/g, ''); if (t.id === 'kHl') S().l = t.value.replace(/\D/g, ''); });
  box.addEventListener('keydown', function (ev) { if (ev.key !== 'Enter') return; var i = ev.target.id; if (i === 'kMd') act('save'); if (i === 'kCd') act('code'); if (i === 'kHn' || i === 'kHl') act('count'); });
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
    if (v === 'codes') return ready.then(function () { codes(); }).catch(function () { go({ v: 'fail' }); });
    if (v === 'service') return service();
    if (v === 'to') return go({ v: 'hand', msg: letter() });
    if (v === 'count') { var z = S(); if (motor) { motor.n = z.n; motor.l = z.l; keep(); } draw(); if (!z.n) $('kHn').focus(); return; }
    if (v === 'code') { var w = S(), t = $('kCd').value.trim(); if (t && code(w.b, t, w.asked)) return; if (t) stat(w.b + ' код ' + t); $('kCe').textContent = t ? 'Такого кода ' + w.b + ' в базе нет. Проверьте цифры или напишите механику.' : 'Введите код, например ' + CODES.ex[w.b] + '.'; $('kCe').hidden = false; return; }
    if (v === 'forget') { save(); return back(); }
    if (v === 'save') {
      var s = S(), b = s.b === 'Другая' || s.b === '—' ? '' : s.b || '', m = $('kMd').value.trim();
      if (!b && !m || s.then && (!b || !m)) { $('kMe').textContent = s.then ? 'Нужны марка и модель.' : 'Выберите марку или впишите модель.'; $('kMe').hidden = false; return; }
      save(b, m); goal('kiber_motor', { b: b });
      if (s.then) { cur--; stack.length = cur + 1; return load(b).then(function () { var n = cur; showNext(b, m, s, n); }).catch(function () { put({ v: 'fail' }); }); }
      back();
    }
  }
  function showNext(b, m, s, n) { // экран выбора мотора заменяется деталями или ТО, чтобы «Назад» вёл дальше него
    if (s.then === 'service') { cur = n + 1; stack[cur] = svc(b, m); return draw(true); }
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
    else if (d.t) ready.then(function () { step(d.t, d.l || b.textContent); }).catch(function () { go({ v: 'fail' }); });
    else if (d.v) act(d.v);
    else if (d.cb) { S().b = d.cb; S().c = ''; S().root = eqroot(d.cb); draw(); box.querySelector('[data-cb="' + d.cb + '"]').focus(); }
    else if (d.sg) { var cs = S(); done = {}; goal('kiber_signal', { b: cs.b }); go({ v: 'code', b: cs.b, x: [CODES.sig[cs.b][+d.sg]], asked: cs.asked, root: eqroot(cs.b) }); }
    else if (d.pic) { $('kPi').src = '/images/kiber/' + d.pic + '.webp'; $('kPi').alt = $('kPt').textContent = PIC[d.pic][1]; $('kPic').showModal(); }
    else if (d.br) { S().b = d.br; draw(); box.querySelector('[data-br="' + d.br + '"]').focus(); }
    else if (d.md) { $('kMd').value = S().m = d.md; models(); }
    else if (d.copy) copy(d.copy).then(function (ok) { b.textContent = ok ? 'Скопировано' : 'Не вышло'; setTimeout(function () { b.textContent = 'Копировать'; }, 2000); });
    else if (d.y) {
      var s = S(), fix = s.v === 'tree' || s.v === 'code' ? s.v === 'tree' || s.x[0].f !== 'ok' : fx(byId(s.id)); goal('kiber_helped', { id: s.id, ok: d.y });
      if (d.y === '1') return go({ v: 'ok', fix: fix });
      if (s.v === 'tree' && TREE[s.id].n) return step(TREE[s.id].n);
      act('hand');
    }
  });
  function open() { var d = location.hash.length > 1 && $(decodeURIComponent(location.hash.slice(1))); if (d && d.tagName === 'DETAILS') d.open = true; }
  open(); addEventListener('hashchange', open);
  draw();
})();
