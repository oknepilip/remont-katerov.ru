/* Поиск по базе вопросов: без сервера и без ИИ. Работает в браузере и в node. */
(function (root) {
  // слово по началу → общее понятие: разные формы и синонимы сходятся в одно
  var SYN = [[/^(завод|завест|завед|завел|запус|запуст|пуск)/, 'старт'], [/^(стартер|крутит|прокруч)/, 'стартер'], [/^(глох|заглох|глуш|заглуш)/, 'глохнет'], [/^(масл)/, 'масло'],
    [/^(редуктор|ног[аеуио]?$|ногой$|сапог)/, 'редуктор'], [/^(крыльчат|импел|помп)/, 'крыльчатка'], [/^(свеч|свеша)/, 'свечи'], [/^(расконсерв)/, 'весна'], [/^(весн|после$)/, 'весна'],
    [/^(консерв|законсерв)/, 'консервация'], [/^(зим|зимн)/, 'зима'], [/^(хран|стоянк|остав)/, 'хранение'], [/^(обкат)/, 'обкатка'], [/^(перевоз|перевез|транспорт|везти|возить)/, 'перевозка'],
    [/^(перегр|гре[ею]|греет|кип[ия]|пар$)/, 'греется'], [/^(стру|контрольк|писа)/, 'струйка'], [/^(оборот)/, 'обороты'], [/^(троит|тройт|дерга|дерг|перебо|рывк)/, 'троит'],
    [/^(компресс)/, 'компрессия'], [/^(аккум|акум|акб|батаре)/, 'аккумулятор'], [/^(бензин|топлив|горюч)/, 'бензин'], [/^(слив|слит|слей|осталас|остает)/, 'слить'], [/^(промы|промо)/, 'промыть'],
    [/^(регистр|зарегистр|учет|гимс|оформ)/, 'регистрация'], [/^(документ|пошлин)/, 'документы'], [/^(стои|стоим|цен[аыеу]?$|прайс)/, 'цена'], [/^(адрес|находит|находя|добрат)/, 'адрес'],
    [/^(поменя|замен|менять|меня[юе]|меняют)/, 'менять'], [/^(заливат|залит|залив|лить$|льют)/, 'лить'], [/^(переда)/, 'передача'], [/^(скорост)/, 'скорость'], [/^(холост)/, 'холостые'], [/^(холод)/, 'холодный'], [/^(горяч|нагре|прогре)/, 'горячий'],
    [/^(пропорц|развод|разбав|развест|смеш|смес)/, 'смесь'], [/^(двухтакт|2т$|2х$|2тактн)/, 'двухтактный'], [/^(четырехтакт|4т$|4х$|4тактн)/, 'четырехтактный'], [/^вод[аыуеой]{1,3}$/, 'вода'], [/^(водомет)/, 'водомет'], [/^(эмульс|кофе|молок|молоч|мутн|белое|белая)/, 'эмульсия'],
    [/^(пленк|термоусад|обтян|упаков)/, 'пленка'], [/^(ремонт|почин|отремонт)/, 'ремонт'], [/^(выезж|выезд|приех|приед|вызв)/, 'выезд'], [/^(неориг|аналог)/, 'аналог'], [/^(китай)/, 'китайский'], [/^(год[а]?$|году)/, 'год'], [/^(серийн|номер)/, 'номер'],
    [/^(охлажд)/, 'охлаждение'], [/^(искр)/, 'искра'], [/^(ходу|едет|движен)/, 'ходу'], [/^(газ[аеуо]?)/, 'газ'], [/^(набира|развива|тянет|тяги|мощност)/, 'тяга'], [/^(сторон)/, 'сторона'], [/^(обслуж|то$|техобсл)/, 'то'], [/^(скольк)/, 'сколько'],
    [/^(винт|пропеллер)/, 'винт'], [/^(права$|прав$|удостоверен)/, 'права'], [/^(штраф)/, 'штраф'], [/^(раздуш|дефорс)/, 'раздушить'], [/^(расход|съеда|жрет|потребл)/, 'расход'], [/^(вес[аеу]?$|весит|весят|тяжел)/, 'вес'], [/^(купи|выбра|выбир|выбор|покупа|брать$|взять)/, 'купить'], [/^(подерж|бу$)/, 'бу'],
    [/^(постав|устанав|установ|монтаж|повесить|закреп|крепит)/, 'установить'], [/^(снять|снима|снят)/, 'снять'], [/^(утон|утоп|потон|затон)/, 'утонул'], [/^(удар|стукн|налет)/, 'удар'], [/^(анод|цинк)/, 'анод'], [/^(краск|крас[ия]т|покрас|окрас)/, 'красить'], [/^(необраст|антифоул|обраст|водоросл)/, 'необрастайка'], [/^(свар|завар|варит)/, 'сварка'], [/^(запчаст|детал|расходник)/, 'запчасти'], [/^(руководст|инструкц|мануал)/, 'руководство'], [/^(кран)/, 'кран'], [/^(подня|поднят|подъем|вытащ)/, 'поднять'], [/^(зарядк|заряжа)/, 'зарядка'], [/^(ошиб|коды|код$|чек$|диагност)/, 'ошибка'], [/^(смазк|смазы|шприц)/, 'смазка'], [/^(алюмин)/, 'алюминий'], [/^(выгодн|надежн|хорош)/, ''],
    [/^(пвх|надувн|резинов)/, 'пвх'], [/^(гидроцик)/, 'гидроцикл'], [/^(гидроподъ|гидропод|трим$|тримом$|трима$|птт$|ptt$)/, 'гидроподъем'], [/^(клеи|клеит|клей|клея|заклеи|приклеи|склеи|заплат|латк|прокол|порез)/, 'клеить'], [/^(сложи|склад|сверн|сворач)/, 'сложить'], [/^(накач|качат|надува|надут|накачива)/, 'накачать'],
    [/^(подключ|подсоед|присоед)/, 'подключить'], [/^(регулир|отрегул|настро|выстав)/, 'настроить'], [/^(дым)/, 'дым'], [/^(вибр|тряс)/, 'вибрация'], [/^(стуч|стук$|стука$)/, 'стук'], [/^(чист|почист|прочист)/, 'чистить'], [/^(мороз|минус)/, 'мороз'], [/^(заправ)/, 'заправить'], [/^(привяз|пришварт|швартов)/, 'пришвартовать'], [/^(тих|тише|шум|громк)/, 'шум'], [/^(якор)/, 'якорь'], [/^(эхолот)/, 'эхолот'], [/^(триммер)/, 'триммер'], [/^(поддел|паленый)/, 'подделка'], [/^(ресурс|моторесурс)/, 'ресурс'], [/^(транц|транец)/, 'транец'], [/^(карбюр)/, 'карбюратор'], [/^(прицеп)/, 'прицеп'],
    [/^(вебаст|вэбаст|вибаст|вебост|webasto|отопит|отоплен|обогрев|печк|печь$|подогрев)/, 'отопитель'], [/^(кондиц|кондей|кондер|сплит)/, 'кондиционер'], [/^(генерат|электростанц|онан$|онана$|onan)/, 'генератор'], [/^(брашпил|шпил|лебед|электролебед)/, 'лебедка'], [/^(туалет|унитаз|гальюн)/, 'туалет'], [/^(пробои|дыр[аыук])/, 'пробоина'], [/^(необрастай)/, 'необрастайка'], [/^(вон[яь]|пахн|запах)/, 'запах']];
  var STOP = {}; ('лодочный лодочного лодочном лодочные лодочных лодочному мотор мотора моторе моторы моторов мотору двигатель двигателя двигателе лодка лодку лодки лодке катер катера катеру у в на с со и а но же ли не из от до по для при к о об это этот что чтобы как какой какое какая какие какую почему отчего зачем если то есть мне мой меня мои я вы вас вам ваш мы нужно нужен нужна нужны надо можно ли причина причины делать сделать лучше правильно самому когда его ее их или очень просто плохо использовать использую подходит посоветуйте подскажите скажите можете будет смотреть обратить внимание пожалуйста здравствуйте привет').split(' ').forEach(function (w) { STOP[w] = 1; });
  var KEEP = { 'то': 1 };
  function norm(s) { return String(s).toLowerCase().replace(/ё/g, 'е'); }
  function stem(w) { return w.length < 5 ? w : w.replace(/(иями|ями|ами|ого|его|ому|ему|ыми|ими|ется|ются|ится|ятся|ешь|ишь|ать|ять|еть|ить|ует|ает|яет|ов|ев|ей|ой|ый|ий|ая|яя|ое|ее|ые|ие|ую|юю|ом|ем|ам|ям|ах|ях|ет|ит|ут|ют|а|я|о|е|ы|и|у|ю|ь)$/, ''); }
  function concept(w) { for (var i = 0; i < SYN.length; i++) if (SYN[i][0].test(w)) return SYN[i][1]; return stem(w); }
  function tokens(s, raw) {
    var out = [], neg = /(^|\s)(не|нет|без)\s/.test(norm(s));
    (norm(s).match(/[a-zа-я0-9]+/g) || []).forEach(function (w, i, a) {
      if (w === 'то' && !/(делать|часто|первое|большое|сезон|цена|стоит)/.test(norm(s))) return;
      if (i < 4 && (w === 'как' || /^как(ой|ое|ая|ие|им)$/.test(w))) { w = w === 'как' ? '?как' : '?какой'; if (out.indexOf(w) < 0) out.push(w); return; }
      if (STOP[w] && !KEEP[w]) return;
      if (/^\d+$/.test(w)) return;
      var c = concept(w); if (c && out.indexOf(c) < 0) out.push(c);
    });
    return out;
  }
  function lev(a, b) { if (Math.abs(a.length - b.length) > 2) return 9; var p = [], i, j; for (j = 0; j <= b.length; j++) p[j] = j; for (i = 1; i <= a.length; i++) { var d = p[0]; p[0] = i; for (j = 1; j <= b.length; j++) { var t = p[j]; p[j] = Math.min(p[j] + 1, p[j - 1] + 1, d + (a[i - 1] === b[j - 1] ? 0 : 1)); d = t; } } return p[b.length]; }
  function build(qa) {
    var df = {}, ex = [];
    qa.forEach(function (e, i) { var all = {}; [e.q].concat(e.p).forEach(function (p) { var t = tokens(p); if (t.length) ex.push([i, t]); t.forEach(function (x) { all[x] = 1; }); }); Object.keys(all).forEach(function (x) { df[x] = (df[x] || 0) + 1; }); });
    var N = qa.length, words = {};
    [].concat.apply([], qa.map(function (e) { return [e.q].concat(e.p); })).forEach(function (p) { (norm(p).match(/[а-я]{5,}/g) || []).forEach(function (w) { words[w] = 1; }); });
    return { qa: qa, ex: ex, words: Object.keys(words), w: function (t) { return t[0] === '?' ? 0.35 : df[t] ? Math.log(1 + N / df[t]) : 5; }, known: function (t) { return !!df[t]; } };
  }
  function search(ix, text) {
    var fixed = norm(text).replace(/[а-я]{5,}/g, function (w) { // опечатки: ближайшее слово из базы
      if (STOP[w] || ix.known(concept(w))) return w; var best = w, bd = w.length > 7 ? 3 : 2;
      ix.words.forEach(function (v) { var d = lev(w, v); if (d < bd) { bd = d; best = v; } }); return best; });
    var q = tokens(fixed), sum = function (l) { return l.reduce(function (s, t) { return s + ix.w(t); }, 0); }, res = {};
    if (!q.some(function (t) { return t[0] !== '?'; })) return [];
    ix.ex.forEach(function (x) { var c = q.filter(function (t) { return x[1].indexOf(t) > -1; }); if (!c.some(function (t) { return t[0] !== '?'; })) return; var s = 2 * sum(c) / (sum(q) + sum(x[1])); if (!(res[x[0]] >= s)) res[x[0]] = s; });
    return Object.keys(res).map(function (i) { return { e: ix.qa[i], s: res[i] }; }).sort(function (a, b) { return b.s - a.s || (b.e.n || 0) - (a.e.n || 0); });
  }
  // «свечи Yamaha F150» → номера из каталога
  var BR = [[/qsd|кьюэсди|mercur\S* diesel|меркур\S* дизел|дизел\S* (mercur|меркур)/, 'Mercury Diesel'], [/yamah|ямах/, 'Yamaha'], [/suzuk|сузук|судзук/, 'Suzuki'], [/mercruis|меркруз/, 'MerCruiser'], [/mercur|меркур/, 'Mercury'], [/tohats|тохатс|тохатцу/, 'Tohatsu'], [/honda|хонд/, 'Honda'], [/parsun|парсун/, 'Parsun'], [/hidea|хайди|хидеа/, 'Hidea'], [/volvo|вольво|пента/, 'Volvo Penta'], [/yanmar|янмар/, 'Yanmar']];
  var KIND = [[/масл\S* фильтр|фильтр\S* масл/, 'oil', 'Масляный фильтр'], [/топливн\S* фильтр|фильтр\S* топлив/, 'fuel', 'Топливный фильтр'], [/свеч/, 'spark', 'Свечи зажигания'], [/крыльчат|импел|помп/, 'impeller', 'Крыльчатка помпы'], [/анод/, 'anode', 'Аноды'], [/термостат/, 'thermostat', 'Термостат'], [/ремен|ремн/, 'belt', 'Ремень'], [/комплект/, 'kit', 'Комплект ТО'], [/расходник|запчаст|детал|фильтр/, '', '']];
  var LAT = { 'ф': 'f', 'д': 'd', 'б': 'b', 'е': 'e', 'с': 'c', 'а': 'a', 'х': 'x', 'т': 't', 'м': 'm', 'н': 'h', 'в': 'b', 'к': 'k', 'л': 'l', 'р': 'p' };
  var WG = /(^|[^а-я])вес(а|у|ом)?($|[^а-я])|весит|весят|тяжел/;
  function key(s) { return norm(s).replace(/[^a-z0-9]/g, ''); }
  function strip(t, b) { return t.replace(new RegExp('[a-zа-я]*(' + b[0].source + ')[a-zа-я]*', 'g'), ' ').replace(/\bpenta\b/g, ' '); }
  function models(rows, t) {
    var toks = (t.replace(/[фдбесахтмнвклр](?=[фдбесахтмнвклр]?\s?\d)/g, function (c) { return LAT[c]; }).match(/[a-z]{0,4}[\s-]?\d+(?:[.,]\d+)?[a-z]*/g) || []).map(key).filter(function (x) { return x && !/^(4x|2x|4t|2t)$/.test(x); });
    if (!toks.length) return { asked: '', hits: [] };
    var m = toks.sort(function (a, c) { return c.length - a.length; })[0], hit;
    var ex = rows.filter(function (r) { return key(r[1]) === m; }), st = rows.filter(function (r) { return key(r[1]).indexOf(m) === 0; }), has = rows.filter(function (r) { var q = key(r[1]), i = q.indexOf(m); return i > 0 && !/\d/.test(q[i - 1]) && !/\d/.test(q[i + m.length] || ''); });
    st = st.filter(function (r) { return !/^\d/.test(key(r[1]).slice(m.length)) || /[a-z]$/.test(m); });
    var dg = m.replace(/\D/g, ''); if (!ex.length && !st.length && !has.length && dg.length > 1) st = rows.filter(function (r) { return new RegExp('(^|\\D)' + dg + '(\\D|$)').test(key(r[1])); }); // «F60» → модели с числом 60
    hit = ex.length ? ex.concat(st.filter(function (r) { return ex.indexOf(r) < 0; })) : st.concat(has);
    return { asked: m, hits: hit };
  }
  // дизели QSD: «QSD 4.2 320», «qsd 2.0 ES 150» — объём, исполнение и мощность ищем по отдельности
  function diesel(rows, t) {
    var v = (t.match(/(?:^|[^\d.,])([24])[.,]([028])(?!\d)/) || []).slice(1).join('.'), hp = (t.match(/(?:^|\D)(\d{3})(?!\d)/) || [])[1] || '', k = (t.match(/(?:^|[^a-z])(e[is])(?![a-z])/) || [])[1] || '';
    if (!v && !hp) return { asked: '', hits: [] };
    return { asked: 'qsd' + v + hp, hits: rows.filter(function (r) { var m = r[1].toLowerCase(); return (!v || m.indexOf(' ' + v + ' ') > 0) && (!hp || m.slice(-3) === hp) && (!k || m.indexOf(' ' + k + ' ') > 0); }) };
  }
  function find(rows, t, b) { return b[1] === 'Mercury Diesel' ? diesel(rows, t) : models(rows, strip(t, b)); }
  function parts(db, text) {
    var t = norm(text), b = BR.filter(function (x) { return x[0].test(t); })[0], k = KIND.filter(function (x) { return x[0].test(t); })[0];
    if (!b || (/масл/.test(t) && !/фильтр/.test(t)) || WG.test(t)) return null; var D = b[1] === 'Mercury Diesel';
    if (!D && !k && !/\d/.test(strip(t, b))) return null;
    var mm = find(db.filter(function (r) { return r[0] === b[1]; }), t, b), hit = mm.hits, toks = [mm.asked];
    if (!D && !k && !mm.asked) return null;
    if (k && k[1]) { var w = hit.filter(function (r) { return r[2][k[1]]; }); if (w.length) hit = w; }
    return { brand: b[1], kind: k ? k[1] : '', kindName: k ? k[2] : '', asked: toks[0] || '', hits: hit };
  }
  // «сколько масла Suzuki DF60», «вес Yamaha F20» → характеристики модели
  function spec(db, text) {
    var t = norm(text), b = BR.filter(function (x) { return x[0].test(t); })[0]; if (!b || !(/масл/.test(t) || WG.test(t)) || /фильтр/.test(t)) return null;
    var m = find(db.filter(function (r) { return r[0] === b[1]; }), t, b); if (!m.asked || !m.hits.length) return null;
    return { brand: b[1], hits: m.hits, want: WG.test(t) ? 'w' : /редуктор|ног/.test(t) ? 'g' : 'o' };
  }
  function brand(text) { var t = norm(text), b = BR.filter(function (x) { return x[0].test(t); })[0]; return b ? b[1] : ''; }
  // вопрос о поломке: «глохнет на ходу ямаха 40» — ищем причину, а не детали
  var SICK = { 'старт': 1, 'стартер': 1, 'глохнет': 1, 'греется': 1, 'струйка': 1, 'троит': 1, 'вибрация': 1, 'стук': 1, 'дым': 1, 'обороты': 1, 'тяга': 1 };
  // судовые системы: слово в вопросе → раздел базы и корень ветки в tree.json
  var SYS = [['Кондиционеры', 'ac', /кондиц|кондей|кондер|bluecool|блюкул|(^|\s)fcf/], ['Отопление и Webasto', 'wb', /вебаст|вэбаст|вибаст|вебост|webasto|планар|planar|автотерм|autoterm|эбершп|eberspa|отопит|отоплен|обогрев|печк|сух(ой|ого) фен|подогреват|угарн/],
    ['Генераторы', 'gen', /генератор|электростанц|онан(\s|$)|onan/], ['Помпы и вода', 'pw', /трюмн|пресн|водопровод|гидроаккум|унитаз|туалет|гальюн|фекал|бойлер|(насос|помп)\S* .{0,24}(не ?выключ|включается|крут|молч|щелка|кран|постоянно|само)/],
    ['Брашпили и лебёдки', 'wl', /брашпил|лебедк|шпил[ья]|кабестан/]];
  function sys(text) {
    var t = norm(text); if (/генератор/.test(t) && /заря[дж]|щетк|ремен|ремн|крон|на мотор|лодочн|подвесн/.test(t)) return null; // генератор на моторе — это зарядка
    return SYS.filter(function (x) { return x[2].test(t); })[0] || null;
  }
  function sysfind(ix, text, sy) { text = norm(text).replace(/\d+\s*-?(в|вольт\S*|v)(?![а-яa-z])/g, ' '); if (tokens(text).length < 2) return []; return search(ix, text).filter(function (x) { return x.e.cat === sy[0] || sy[2].test(norm(x.e.q)); }); } // ответы только своего раздела
  var EQ = [[/bluecool|блюкул/, 'Webasto BlueCool'], [/(^|\s)fcf/, 'Webasto FCF'], [/вебаст|вэбаст|вибаст|вебост|webasto/, 'Webasto'], [/планар|planar|автотерм|autoterm/, 'Планар'], [/онан(\s|$)|onan/, 'Cummins Onan']];
  function equip(text) { var t = norm(text), b = EQ.filter(function (x) { return x[0].test(t); })[0]; b = b ? b[1] : ''; return b === 'Webasto' && /кондиц/.test(t) ? 'Webasto BlueCool' : b; }
  function eqcode(text) { // «вебасто ошибка ф02», «bluecool a02», «онан 7 вспышек»
    var t = norm(text), m = t.match(/(?:^|[^a-zа-я0-9])([fфaаeе])\s?-?(\d{1,2})(?![\dа-яa-z])/); if (m) return ({ 'ф': 'F', f: 'F', 'а': 'A', a: 'A', 'е': 'E', e: 'E' })[m[1]] + m[2];
    m = /код|ошибк|мига|вспыш/.test(t) && t.replace(/\d+\s?(в|v|вольт|квт|дм\d?|д|dm\d?|d)(?![а-яa-z])/g, ' ').match(/(?:^|\s)(\d{1,2})(?=\s|$)/); return m ? m[1] : '';
  }
  function clean(text) { var t = norm(text), b = BR.filter(function (x) { return x[0].test(t); })[0]; return b ? strip(t, b).replace(/[a-zа-я]{0,4}-?\d+(?:[.,]\d+)?[a-zа-я]*/g, ' ') : text; }
  function sick(text) { return tokens(clean(text)).some(function (x) { return SICK[x]; }); }
  function model(text) { // «ямаха 40» → ['Yamaha', '40']
    var t = norm(text), b = BR.filter(function (x) { return x[0].test(t); })[0]; if (!b) return null;
    var m = (strip(t, b).replace(/[фдбесахтмнвклр](?=[фдбесахтмнвклр]?\s?\d)/g, function (c) { return LAT[c]; }).match(b[1] === 'Mercury Diesel' ? /(qsd\s*)?\d[.,]\d(\s*e[is])?(\s*\d{3})?/ : /[a-z]{0,4}-?\d+(?:[.,]\d+)?[a-z]*/) || [''])[0].trim().toUpperCase();
    return [b[1], /^[24][TX]$/.test(m) ? '' : m];
  }
  var api = { SYS: SYS, sys: sys, sysfind: sysfind, equip: equip, eqcode: eqcode, spec: spec, brand: brand, clean: clean, sick: sick, model: model, build: build, search: search, parts: parts, tokens: tokens, KIND: KIND, OK: 0.585 };
  if (typeof module !== 'undefined') module.exports = api; else root.Kiber = api;
})(this);
