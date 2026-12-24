/* Поиск по базе вопросов: без сервера и без ИИ. Работает в браузере и в node. */
(function (root) {
  // слово по началу → общее понятие: разные формы и синонимы сходятся в одно
  var SYN = [[/^(холодильн|морозилк|автохолод)/, 'холодильник'], [/^(volvo|вольв|penta|пент)/, 'volvo'], [/^(mercruis|меркруз)/, 'mercruiser'], [/^(yamah|ямах)/, 'yamaha'], [/^(suzuk|сузук|судзук)/, 'suzuki'], [/^(mercur|меркур)/, 'mercury'], [/^(yanmar|янмар)/, 'yanmar'], [/^(tohats|тохатс)/, 'tohatsu'], [/^(honda|хонд)/, 'honda'], [/^не(выключ|отключ|останавл|глуш|глохн)/, 'невыключается'], [/^(завод|завест|завед|завел|запус|запуст|пуск)/, 'старт'], [/^(стартер|крутит|прокруч)/, 'стартер'], [/^(глушител)/, 'глушитель'], [/^(глох|заглох|глуш|заглуш)/, 'глохнет'], [/^(масл)/, 'масло'],
    [/^(редуктор|ног[аеуио]?$|ногой$|сапог)/, 'редуктор'], [/^(крыльчат|импел|помп)/, 'крыльчатка'], [/^(свеч|свеша)/, 'свечи'], [/^(расконсерв)/, 'весна'], [/^(весн|после$)/, 'весна'],
    [/^(консерв|законсерв)/, 'консервация'], [/^(зим|зимн)/, 'зима'], [/^(хран|стоянк|остав)/, 'хранение'], [/^(обкат)/, 'обкатка'], [/^(перевоз|перевез|транспорт|везти|возить)/, 'перевозка'],
    [/^(перегре|гре[ею]|греет|кип[ия]|пар$)/, 'греется'], [/^(стру|контрольк|писа)/, 'струйка'], [/^(оборот)/, 'обороты'], [/^(троит|тройт|дерга|дерг|перебо|рывк)/, 'троит'],
    [/^(компресс)/, 'компрессия'], [/^(аккум|акум|акб|батаре)/, 'аккумулятор'], [/^(бензин|топлив|горюч)/, 'бензин'], [/^(слив|слит|слей|осталас|остает)/, 'слить'], [/^(промы|промо)/, 'промыть'],
    [/^(регистр|зарегистр|учет|гимс|оформ)/, 'регистрация'], [/^(документ|пошлин)/, 'документы'], [/^(стои|стоим|цен[аыеу]?$|прайс)/, 'цена'], [/^(адрес|находит|находя|добрат)/, 'адрес'],
    [/^(поменя|замен|менять|меня[юе]|меняют)/, 'менять'], [/^(заливат|залит|залив|лить$|льют)/, 'лить'], [/^(переда)/, 'передача'], [/^(скорост)/, 'скорость'], [/^(холост)/, 'холостые'], [/^(холод)/, 'холодный'], [/^(горяч|нагре|прогре)/, 'горячий'],
    [/^(пропорц|развод|разбав|развест|смеш|смес)/, 'смесь'], [/^(двухтакт|2т$|2х$|2тактн)/, 'двухтактный'], [/^(четырехтакт|4т$|4х$|4тактн)/, 'четырехтактный'], [/^вод[аыуеой]{1,3}$/, 'вода'], [/^(водомет)/, 'водомет'], [/^(эмульс|кофе|молок|молоч|майонез|сметан|мутн|белое|белая)/, 'эмульсия'],
    [/^(пленк|термоусад|обтян|упаков)/, 'пленка'], [/^(ремонт|почин|отремонт|чин[июя])/, 'ремонт'], [/^(выезж|выезд|приех|приед|вызв)/, 'выезд'], [/^(неориг|аналог)/, 'аналог'], [/^(китай)/, 'китайский'], [/^(год[а]?$|году)/, 'год'], [/^(серийн|номер)/, 'номер'],
    [/^(охлажд)/, 'охлаждение'], [/^(искр)/, 'искра'], [/^(ходу|едет|движен)/, 'ходу'], [/^(газ[аеуо]?)/, 'газ'], [/^(набира|развива|тянет|тяги|мощност)/, 'тянет'], [/^(сторон)/, 'сторона'], [/^(обслуж|то$|техобсл)/, 'то'], [/^(скольк)/, 'сколько'],
    [/^(винт|пропеллер)/, 'винт'], [/^(права$|прав$|удостоверен)/, 'права'], [/^(штраф)/, 'штраф'], [/^(раздуш|дефорс)/, 'раздушить'], [/^(расход|съеда|жрет|потребл)/, 'расход'], [/^(вес[аеу]?$|весит|весят|тяжел)/, 'вес'], [/^(купи|выбра|выбир|выбор|покупа|брать$|взять)/, 'купить'], [/^(подерж|бу$)/, 'бу'],
    [/^(постав|устанав|установ|монтаж|повесить|закреп|крепит)/, 'установить'], [/^(снять|снима|снят)/, 'снять'], [/^(утон|утоп|потон|затон)/, 'утонул'], [/^(удар|стукн|налет)/, 'удар'], [/^(анод|цинк)/, 'анод'], [/^(краск|крас[ия]т|покрас|окрас)/, 'красить'], [/^(необраст|антифоул|обраст|водоросл)/, 'необрастайка'], [/^(свар|завар|варит)/, 'сварка'], [/^(запчаст|детал|расходник)/, 'запчасти'], [/^(руководст|инструкц|мануал)/, 'руководство'], [/^(кран)/, 'кран'], [/^(подня|поднят|подъем|вытащ)/, 'поднять'], [/^(зарядк|заряжа)/, 'зарядка'], [/^(ошиб|коды|код$|чек$|диагност)/, 'ошибка'], [/^(смазк|смазы|шприц)/, 'смазка'], [/^(алюмин)/, 'алюминий'], [/^(выгодн|надежн|хорош)/, ''],
    [/^(пвх|надувн|резинов)/, 'пвх'], [/^(гидроцик)/, 'гидроцикл'], [/^(гидроподъ|гидропод|трим$|тримом$|трима$|птт$|ptt$)/, 'гидроподъем'], [/^(клеи|клеит|клей|клея|заклеи|приклеи|склеи|заплат|латк|прокол|порез)/, 'клеить'], [/^(сложи|склад|сверн|сворач)/, 'сложить'], [/^(накач|качат|надува|надут|накачива)/, 'накачать'],
    [/^(подключ|подсоед|присоед)/, 'подключить'], [/^(регулир|отрегул|настро|выстав)/, 'настроить'], [/^(дым)/, 'дым'], [/^(вибр|тряс)/, 'вибрация'], [/^(стуч|стук$|стука$|тарахт|гремит)/, 'стук'], [/^(чист|почист|прочист)/, 'чистить'], [/^(мороз|минус)/, 'мороз'], [/^(заправ)/, 'заправить'], [/^(привяз|пришварт|швартов)/, 'пришвартовать'], [/^(шумоизол|звукоизол)/, 'шумоизоляция'], [/^(тих|тише|шум|громк)/, 'шум'], [/^(якор)/, 'якорь'], [/^(эхолот|lowranc|лоуренс|лоуранс|garmin|гармин|raymarin|реймарин|simrad|симрад|humminb|хаминб)/, 'эхолот'], [/^(сайлдрайв|сейлдрайв)/, 'сейлдрайв'], [/^(триммер)/, 'триммер'], [/^(поддел|паленый)/, 'подделка'], [/^(ресурс|моторесурс)/, 'ресурс'], [/^(транц|транец)/, 'транец'], [/^(карбюр)/, 'карбюратор'], [/^(прицеп)/, 'прицеп'],
    [/^(вебаст|вэбаст|вибаст|вебост|webasto|отопит|отоплен|обогрев|печк|печь$|подогрев)/, 'отопитель'], [/^(кондиц|кондей|кондер|сплит)/, 'кондиционер'], [/^(катушк)/, 'катушка'], [/^(генерат|электростанц|онан$|онана$|onan)/, 'генератор'], [/^(брашпил|шпил|лебед|электролебед)/, 'лебедка'], [/^(туалет|унитаз|гальюн)/, 'туалет'], [/^(пробои|дыр[аыук])/, 'пробоина'], [/^(необрастай)/, 'необрастайка'], [/^(вон[яь]|пахн|запах)/, 'запах'], [/^(автоном|фен$|фена$)/, 'автономка'], [/^(руль|руля|рулем|руле$|рулев|штурвал)/, 'руль'], [/^(трос)/, 'трос'], [/^(трюм)/, 'трюм'], [/^(подрул)/, 'подруливающее'], [/^(антифриз|тосол)/, 'антифриз'], [/^(щелка|щелч)/, 'щелчок'], [/^(глисс)/, 'глиссер'], [/^(райзер|колено$|колена$|коллектор)/, 'коллектор'], [/^(сальник)/, 'сальник'], [/^(шину|шина|nmea|терминатор)/, 'nmea'], [/^(мига|морга|вспых|вспыш)/, 'мигает'], [/^(прокач|завоздуш|развоздуш)/, 'прокачать'], [/^(рация|рации|рацию|радиостанц|укв$|vhf$)/, 'рация'], [/^(берегов)/, 'берег'], [/^(литий|литиев|lifepo)/, 'литиевый']];
  var STOP = {}; ('лодочный лодочного лодочном лодочные лодочных лодочному мотор мотора моторе моторы моторов мотору двигатель двигателя двигателе лодка лодку лодки лодке катер катера катеру у в на с со и а но же ли не из от до по для при к о об это этот что чтобы как какой какое какая какие почему отчего зачем если то есть мне мой меня мои я вы вас вам ваш мы нужно нужен нужна нужны надо можно ли причина причины делать сделать лучше правильно самому когда его ее их или очень просто плохо использовать использую подходит посоветуйте подскажите скажите можете будет смотреть обратить внимание пожалуйста здравствуйте привет домашних условиях своими руками самостоятельно').split(' ').forEach(function (w) { STOP[w] = 1; });
  var KEEP = { 'то': 1 }, BRAND = { 'yamaha': 1, 'suzuki': 1, 'mercury': 1, 'honda': 1, 'tohatsu': 1 }, GEN = { 'отопитель': 1, 'автономка': 1, 'планар': 1, 'бинар': 1, 'кондиционер': 1, 'холодильник': 1, 'генератор': 1, 'лебедка': 1, 'дизел': 1, 'китайский': 1, 'volvo': 1, 'mercruiser': 1, 'yanmar': 1 };
  function norm(s) { return String(s).toLowerCase().replace(/ё/g, 'е'); }
  function stem(w) { return w.length < 5 ? w : w.replace(/(иями|ями|ием|иям|иях|ами|ого|его|ому|ему|ыми|ими|ется|ются|ится|ятся|ешь|ишь|ать|ять|еть|ить|ует|ает|яет|ов|ев|ей|ой|ый|ий|ая|яя|ое|ее|ые|ие|ия|ию|ии|ую|юю|ом|ем|ам|ям|ах|ях|ет|ит|ут|ют|а|я|о|е|ы|и|у|ю|ь)$/, ''); }
  function concept(w) { for (var i = 0; i < SYN.length; i++) if (SYN[i][0].test(w)) return SYN[i][1]; return stem(w); }
  function tokens(s, raw) {
    var out = [], neg = /(^|\s)(не|нет|без)\s/.test(norm(s));
    (norm(s).replace(/(^|\s)где( \S+)? сто(ит|ят)(?=\s|$)/, '$1где$2').replace(/(^|\s)не (выключ|отключ|останавл|глуш|глохн|прогре)/g, '$1не$2').match(/[a-zа-я0-9]+/g) || []).forEach(function (w, i, a) {
      if (w === 'то' && !/(делать|часто|первое|большое|сезон|цена|стоит)/.test(norm(s))) return;
      if (i < 4 && (w === 'как' || /^как(ой|ое|ая|ую|ие|им)$/.test(w))) { w = w === 'как' ? '?как' : '?какой'; if (out.indexOf(w) < 0) out.push(w); return; }
      if (STOP[w] && !KEEP[w] || w === 'после' && !/после (зим|хран|просто|долг|консерв|стоян)/.test(norm(s))) return;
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
    return { qa: qa, ex: ex, words: Object.keys(words), w: function (t) { return t[0] === '?' ? 0.35 : Math.log(1 + N / (df[t] || 1)); }, known: function (t) { return !!df[t]; } };
  }
  function object(t) { t = norm(t); return (/мотор|двигател/.test(t) ? 'м' : '') + (/катер|яхт|судн|судов|лодк(а|у|и|е|ой)(\s|$|\?|:)/.test(t) ? 'к' : ''); }
  function search(ix, text) {
    var fixed = norm(text).replace(/[а-я]{5,}/g, function (w) { // опечатки: ближайшее слово из базы
      if (STOP[w] || ix.known(concept(w))) return w; var best = w, bd = w.length > 7 ? 3 : 2;
      ix.words.forEach(function (v) { var d = lev(w, v); if (d < bd) { bd = d; best = v; } }); return best; });
    var q = tokens(fixed), sum = function (l) { return l.reduce(function (s, t) { return s + ix.w(t); }, 0); }, res = {}, own = {};
    if (!q.some(function (t) { return t[0] !== '?'; })) return [];
    ix.ex.forEach(function (x) { var c = q.filter(function (t) { return x[1].indexOf(t) > -1; }); if (!c.some(function (t) { return t[0] !== '?'; })) return; var s = 2 * sum(c) / (sum(q) + sum(x[1])), nc = c.filter(function (t) { return t[0] !== '?' && !GEN[t] && !BRAND[t]; }).length; if (nc > 1 && c.length === x[1].length) s = Math.max(s, Math.min(0.78, 0.5 + 0.018 * sum(c))); if (!(res[x[0]] >= s)) { res[x[0]] = s; own[x[0]] = c.some(function (t) { return t[0] !== '?' && !GEN[t]; }); } });
    var ob = object(text), other = function (e) { var o = object(e.q); return ob.length !== 1 || ob === o ? 1 : o.length === 1 ? 0.93 : 0.99; };
    return Object.keys(res).map(function (i) { return { e: ix.qa[i], s: Math.round(res[i] * other(ix.qa[i]) * 1e4) / 1e4, own: own[i] }; }).sort(function (a, b) { return b.s - a.s || (b.e.n || 0) - (a.e.n || 0); });
  }
  // «свечи Yamaha F150» → номера из каталога
  var BR = [[/qsd|кьюэсди|mercur\S* diesel|меркур\S* дизел|дизел\S* (mercur|меркур)/, 'Mercury Diesel'], [/yamah|ямах/, 'Yamaha'], [/suzuk|сузук|судзук/, 'Suzuki'], [/mercruis|меркруз/, 'MerCruiser'], [/mercur|меркур/, 'Mercury'], [/tohats|тохатс|тохатцу/, 'Tohatsu'], [/honda|хонд/, 'Honda'], [/parsun|парсун/, 'Parsun'], [/hidea|хайди|хидеа/, 'Hidea'], [/volvo|вольво|пента/, 'Volvo Penta'], [/yanmar|янмар/, 'Yanmar'], [/evinrud|эвинруд|эвенруд|johnson|джонсон/, 'Evinrude'], [/fpt|фпт|iveco|ивеко/, 'FPT (IVECO)'], [/torqeed|торкид|торквид/, 'Torqeedo'], [/epropuls|эпропульс/, 'ePropulsion']];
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
  var SICK = { 'старт': 1, 'стартер': 1, 'глохнет': 1, 'греется': 1, 'струйка': 1, 'троит': 1, 'вибрация': 1, 'стук': 1, 'дым': 1, 'обороты': 1, 'тянет': 1 };
  // судовые системы: слово в вопросе → раздел базы и корень ветки в tree.json; 1 — «мягкий» раздел: ответы ищутся по всей базе, но свой раздел важнее
  var SYS = [['Кондиционеры и холодильники', 'ac', /кондиц|кондей|кондер|bluecool|блюкул|(^|\s)fcf|dometic|дометик|cruisair|marine ?air|холодильн|морозилк|alpicool|алпикул|альпикул|isotherm|изотерм|secop|секоп|danfoss|данфос/],
    ['Отопление и Webasto', 'wb', /вебаст|вэбаст|вибаст|вебост|webasto|планар|planar|автотерм|autoterm|бинар|binar|эбершп|эберсп|eberspa|airtronic|айртроник|hydronic|гидроник|автономк|автономн\S* (отоп|обогр|печ)|автотепл|аэрокомф|(^|\s)пжд|отопит|отоплен|обогрев|печк|(^|\s)фен(а|ом)?(\s|$)|подогреват|угарн/],
    ['Генераторы', 'gen', /генератор|электростанц|онан(\s|$)|onan/], ['Помпы и вода', 'pw', /кингстон|цистерн|макератор|из крана|кран\S* .{0,12}вод|(^|\s)душ(а|е|ем)?(\s|$)|раковин|смесител|(напор|давлени)\S* воды|газов\S* (плит|баллон)|пахн\S* газ|трюмн|пресн|водопровод|гидроаккум|унитаз|туалет|гальюн|фекал|бойлер|водонагрев|горяч\S* вод|(насос|помп)\S* .{0,24}(не ?выключ|включается|крут|молч|щелка|кран|постоянно|само|шум|гудит|стуч)/],
    ['Брашпили и лебёдки', 'wl', /брашпил|лебедк|(^|\s)шпил(ь|я|ю|е|ем)(\s|$)|кабестан/],
    ['Стационарный двигатель', 'inb', /стационарн|колонк|реверс.?редукт|дейдвуд|гребн\S* вал|сальник\S* .{0,12}вал|райзер|с[еа]йлдрайв|гофр\S* .{0,12}(колонк|volvo|вольво|меркруз)|колен\S* выхлоп|выхлопн\S* (колен|коллект)/, 1],
    ['Электрика и приборы', 'elc', /эхолот|картплот|lowrance|лоур[еа]нс|garmin|гармин|raymarine|реймарин|simrad|симрад|humminb|хаминб|автопилот|магнитол|(^|\s)радар|(^|\s)gps(\s|$)|радиостанц|(^|\s)раци(я|и|ю|ей)(\s|$)|(^|\s)укв(\s|$)|nmea|берегов\S* питани|ходов\S* огн|блужда|(^|\s)узо(\s|$)/, 1],
    ['Руль и управление', 'str', /(^|\s)рул[ьяею]м?(\s|$)|рулев|штурвал|подрул|транцев\S* плит|рычаг\S* газа|трос\S* (газа|реверс)/, 1]];
  // стационарные двигатели: марка или слово «дизель» → вопрос о поломке ищем в своём разделе, а не среди подвесных моторов
  var INB = /дизел|volvo|вольво|пента|mercruis|меркруз|yanmar|янмар|qsd|iveco|ивеко|fpt|фпт|cummins|камминз|каминс|(^|\s)(man|ман)(\s|$)|яхт|судов|водомет|weichai|вейчай|steyr|штайер|штеер|nanni|нанни|lombardini|ломбардини|ямз|baudouin|бодуэн|doosan|дусан|vetus|ветус/, INBR = { 'Volvo Penta': 1, 'MerCruiser': 1, 'Mercury Diesel': 1, 'Yanmar': 1, 'FPT (IVECO)': 1, 'Lombardini Marine': 1, 'Crusader': 1, 'Indmar': 1, 'FNM Marine': 1, 'Marine Power': 1, 'PCM': 1, 'MAN': 1, 'ЯМЗ': 1 };
  var INBW = new RegExp(INB.source.replace('|водомет', ''), 'g'); // слова, которые убираем из вопроса перед поиском в разделе
  function sys(text) {
    var t = norm(text); if (/генератор/.test(t) && /заря[дж]|щетк|ремен|ремн|крон|на мотор|лодочн|подвесн/.test(t)) return null; // генератор на моторе — это зарядка
    return SYS.filter(function (x) { return x[2].test(t); })[0] || null;
  }
  function section(k) { return SYS.filter(function (x) { return x[1] === k; })[0] || (k === 'hull' || k === 'pnt' ? ['Корпус и покраска', k, /(?!)/] : null); }
  function hard(cat) { return SYS.some(function (y) { return y[0] === cat && !y[3]; }); } // разделы, ответы которых показываем только по своему слову
  function volts(text) { return norm(text).replace(/\d+\s*-?(в|вольт\S*|v)(?![а-яa-z])/g, ' '); }
  function sysfind(ix, text, sy) { // ответы только своего раздела; совпало одно название системы — не считается
    text = volts(text); var t = tokens(text); if (t.length < 2) return []; var all = t.every(function (x) { return x[0] === '?' || GEN[x]; });
    return search(ix, text).filter(function (x) { return (x.e.cat === sy[0] || sy[2].test(norm(x.e.q))) && (all || x.own); }); }
  var EQ = [[/bluecool|блюкул/, 'Webasto BlueCool'], [/(^|\s)fcf/, 'Webasto FCF'], [/dometic|дометик|cruisair|marine ?air/, 'Dometic'], [/alpicool|алпикул|альпикул|автохолодильн/, 'Автохолодильник'], [/secop|секоп|danfoss|данфос|isotherm|изотерм/, 'Secop, Danfoss BD'], [/бинар|binar/, 'Бинар'], [/планар|planar|автотерм|autoterm/, 'Планар'], [/эбершп|эберсп|eberspa|airtronic|айртроник|hydronic|гидроник/, 'Eberspächer'],
    [/китай\S* .{0,12}(вебаст|вибаст|webasto|отоп|печк|фен|автоном)|автономк|автотепл|аэрокомф|сух\S* фен/, 'Китайская автономка'], [/вебаст|вэбаст|вибаст|вебост|webasto/, 'Webasto'], [/онан(\s|$)|onan/, 'Cummins Onan']];
  function equip(text) { var t = norm(text), b = EQ.filter(function (x) { return x[0].test(t); })[0]; b = b ? b[1] : ''; return b === 'Webasto' && /кондиц/.test(t) ? 'Webasto BlueCool' : b; }
  var ERR = /(^|\s)(код|ошиб|неисправност|мига|морга|вспых|вспыш)/, BLINK = /мига|морга|вспыш|вспых|(^|\s)раза?(\s|$)/;
  function eqcode(text, b) { // «вебасто ошибка ф02», «вебасто h87», «bluecool a02», «онан 7 вспышек», «бинар 37»
    var t = norm(text), m = t.match(/(?:^|[^a-z])(asf|hpf|lac|lpf|plf)(?![a-z])/); if (m) return m[1].toUpperCase();
    m = t.match(/(?:^|[^a-zа-я0-9])([fфeеtт])\s?-?(\d{1,2}|\d[a-f]|[a-f]\d)(?![\dа-яa-z])/) || t.match(/(?:^|[^a-zа-я0-9])([aаhн])-?(\d{1,2}|\d[a-f]|[a-f]\d)(?![\dа-яa-z])/); if (m) return latin(m[1] + m[2]);
    t = t.replace(/\d+\s?(в|v|вольт\S*|квт|кв|литр\S*|л|мин\S*|час\S*|секунд\S*|лет|год\S*|градус\S*|м)(?![а-яa-z])/g, ' ').replace(/(air ?top|топ|top|thermo|термо|evo|эво|stc)\s?\S{0,4}\s?\d{2,4}/g, ' ').replace(/(^|\s)(2000|4000|[248]|44|9)\s?-?(д|d|дм|dm)\d?(\s?-?\s?(12|24))?(?=\s|$)/g, ' ').replace(/(^|\s)(2000|5\s?[scсcдdбb]|[dдbб][2-5])(?=\s|$)/g, ' ');
    var hex = b === 'Webasto' ? '\\d{1,2}|\\d[a-f]|[a-f]\\d' : '\\d{1,3}', n = t.match(new RegExp('(?:^|\\s)(' + hex + ')(?=\\s|$)', 'g')) || [];
    m = t.match(new RegExp('(?:код|ошибк\\S*|мига\\S*|морга\\S*|вспыш\\S*)\\s+(?:\\S+\\s+)?(' + hex + ')(?=\\s|$)'));
    return m ? latin(m[1]) : n.length === 1 && (ERR.test(t) || /Планар|Бинар|Eber/.test(b)) ? latin(n[0].trim()) : '';
  }
  var LOOK = { 'Ф': 'F', 'А': 'A', 'Е': 'E', 'Т': 'T', 'Н': 'H', 'С': 'C', 'В': 'B', 'Р': 'P', 'У': 'U', 'О': '0' };
  function latin(c) { return String(c).trim().toUpperCase().replace(/[ФАЕТНСВРУО]/g, function (x) { return LOOK[x]; }); }
  function CN(c) { return latin(c).replace(/[–—_.,/\s]/g, '-').replace(/[^A-Z0-9-]/g, '').replace(/^-+|-+$/g, ''); }
  function parted(c) { var m = CN(c).replace(/-/g, '').match(/^([A-Z]*?)0*(\d+)$/); return m ? [m[1], +m[2]] : null; }
  function same(rc, n) { // код строки таблицы равен введённому; «053–056» — диапазон
    var r = rc.split('–'), p; if (r.length < 2) return CN(rc) === n;
    p = parted(n); var lo = parted(r[0]), hi = parted(r[1]); return !!p && !!lo && !!hi && (p[0] === lo[0]) && p[1] >= lo[1] && p[1] <= hi[1];
  }
  // коды: D — codes.json, bl — человек считал вспышки. Возвращает { b, c, x: строки, suf } или null
  function findcode(D, b, c, bl) {
    var n = CN(c), l = D.codes[b] || [], x, p = parted(n), suf = '';
    if (!n) return null;
    if (b === 'Webasto' && /^E\d/.test(n) && D.codes['Китайская автономка']) return findcode(D, 'Китайская автономка', n);
    if (D.suf && D.suf[b]) { suf = D.suf[b][n.split('-')[1]] || ''; n = n.split('-')[0]; p = parted(n); }
    if (b === 'Parsun') { n = n.replace(/^P?0?(?=\d{3}$)/, ''); p = parted(n); }
    if (b === 'Eberspächer' && p) n = ('00' + p[1]).slice(-3);
    if (b === 'Планар' && p) { // номер на экране и число вспышек — разные вещи
      var a = l.filter(function (r) { return parted(r.c)[1] === p[1]; }).map(function (r) { return mark(r, 'Код на экране: ' + r.c); }), z = l.filter(function (r) { return +r.b === p[1]; }).map(function (r) { return mark(r, 'Лампа мигает ' + p[1] + ' раз' + (p[1] % 10 > 1 && p[1] % 10 < 5 && p[1] < 12 ? 'а' : '') + ', код ' + r.c); });
      x = bl ? z : /^0/.test(n) || p[1] > 16 ? a : a.concat(z); return x.length ? { b: b, c: n, x: x } : null;
    }
    x = /^H/.test(n) && b === 'Webasto' ? [] : l.filter(function (r) { return same(r.c, n); });
    if (!x.length && b === 'Suzuki' && /^\d\d$/.test(n)) x = l.filter(function (r) { return r.c.replace('-', '') === n; });
    if (!x.length && b === 'Volvo Penta') { var k = n.match(/^(PSID|PPID|SID|PID)-?(\d+)/) || [], q = k[2] || n; x = l.filter(function (r) { var w = r.c.split(' '); return w[1] === q && (!k[1] || w[0] === k[1]); }); }
    if (!x.length && D.eq[b] && p && !(b === 'Webasto' && p[0] === 'H')) x = l.filter(function (r) { var w = parted(r.c); return w && w[1] === p[1] && (p[0] ? w[0] === p[0] : w[0] !== 'T'); });
    if (!x.length && b === 'Webasto') { var h = n.replace(/^[FH](?=.{2}$)/, ''); if (h.length === 1) h = '0' + h; x = l.filter(function (r) { return r.h && (' ' + r.h + ' ').indexOf(' ' + h + ' ') > -1; }).map(function (r) { return mark(r, 'Код ' + h + ' — то же, что ' + r.c); }); if (x.length) return { b: b, c: h, x: x }; }
    return x.length ? { b: b, c: x.every(function (r) { return r.c === x[0].c && r.c.indexOf('–') < 0; }) ? x[0].c : n, x: x, suf: suf } : null;
  }
  function mark(r, k) { var o = {}; Object.keys(r).forEach(function (i) { o[i] = r[i]; }); o.k = k; return o; }
  function clean(text) { var t = norm(text), b = BR.filter(function (x) { return x[0].test(t); })[0]; return b ? strip(t, b).replace(/[a-zа-я]{0,4}-?\d+(?:[.,]\d+)?[a-zа-я]*/g, ' ') : text; }
  function sick(text) { // «как завести» и «какой мощности» — не жалоба
    if (/(^|\s)как (\S+ )?(завести|заводить|запустить|запускать|глушить|заглушить|включить|включать)|как(ой|ая|ую) мощност/.test(norm(text)) && !/(^|\s)не\s/.test(norm(text))) return false;
    return tokens(clean(text)).some(function (x) { return SICK[x]; }); }
  function model(text) { // «ямаха 40» → ['Yamaha', '40']
    var t = norm(text), b = BR.filter(function (x) { return x[0].test(t); })[0]; if (!b) return null;
    var m = (strip(t, b).replace(/[фдбесахтмнвклр](?=[фдбесахтмнвклр]?\s?\d)/g, function (c) { return LAT[c]; }).match(b[1] === 'Mercury Diesel' ? /(qsd\s*)?\d[.,]\d(\s*e[is])?(\s*\d{3})?/ : /[a-z]{0,4}-?\d+(?:[.,]\d+)?[a-z]*/) || [''])[0].trim().toUpperCase();
    return [b[1], /^[24][TX]$/.test(m) ? '' : m];
  }
  var OK = 0.585;
  // код мотора в вопросе: у каждой марки свой вид
  function motorcode(t, b) {
    var err = /код|ошибк|мига|вспыш/.test(t), m = null;
    function after(p) { return t.match(new RegExp('(?:код|ошибк\\S*|мига\\S*|вспыш\\S*)\\s+(?:\\S+\\s+)?(' + p + ')(?=\\s|$)')) || t.replace(/[a-zа-я]{1,4}-?\d{2,3}[a-z]*/g, ' ').match(new RegExp('(?:^|\\s)(' + p + ')(?=\\s|$)')); }
    if (b === 'Yanmar') m = t.match(/(?:^|[^a-z0-9])([puр][0-9a-f]{4})(?![0-9a-f])/);
    else if (b === 'Torqeedo' || b === 'ePropulsion') m = t.match(/(?:^|[^a-zа-я0-9])([eе]\s?-?\d{2})(?!\d)/);
    else if (b === 'FPT (IVECO)') m = t.match(/(?:^|[^\d])(\d[.,-]\d)(?!\d)/);
    else if (b === 'Mercury') m = t.match(/(?:^|[^\d])(\d{3,4}\s?-\s?\d{1,2})(?!\d)/) || (err ? after('\\d{3,4}') : null);
    else if (b === 'Parsun') m = t.match(/(?:^|[^a-z0-9])([pр]0?\d{3})(?!\d)/) || (err ? after('\\d{3}') : null);
    else if (/Yamaha|Hidea|Evinrude/.test(b)) m = err ? after('\\d{1,3}') : null;
    m = m || t.match(/(?:^|[^\d])(\d{1,2}\s?[-–]\s?\d)(?!\d)/) || t.match(/(p?s?id\s*\d+)/) || (err ? t.replace(/[a-zа-я]{1,4}-?\d{2,3}[a-z]*/g, ' ').match(/(?:^|\s)(\d{1,2})(?=\s|$)/) : null);
    return m ? m[1].replace(/\s/g, '') : '';
  }
  // слово, которое подразумевает человек, когда спрашивает внутри раздела
  var WORD = { wb: 'отопитель', gen: 'генератор', ac: 'кондиционер', pw: 'помпа', wl: 'брашпиль', hull: 'корпус', pnt: 'краска', inb: 'дизель', elc: 'катер', str: 'руль' };
  var WORK = /ремонт|почин|промы|почист|разобр|провер|(^|\s)не\s|тают|съеда|раствор|гудит|шум|свист|скрип|хруст|теч[её]т|резьб|затян|затяж|сорва|слома|прикип|закис|слетел|порвал|натян|натяг|лопнул|отвал|сепарат|racor|ракор|черн|бел(ая|ые|ый)|мокр|нагар|маслянист|грязн|забит|забил/; // это вопрос, а не поиск детали
  var PRICE = /сколько .{0,12}стои|почем(\s|$|\?)|цен[аыу](\s|$|\?)|стоимост|расценк/, UNLOCK = /сброс|сбит|снять|разблок|(^|\s)(как|почему|можно) /;
  function ids(l) { return l.map(function (x) { return x.e.id; }); }
  // отопитель, генератор, кондиционер, помпы, брашпиль: ищем только в своём разделе
  function system(q, sy, eq, word, c, inside) {
    var t = norm(q), D = c.codes, ec = eq || word || ERR.test(t) ? eqcode(q, eq) : '', bl = BLINK.test(t) && !/^[A-Z]/.test(ec), f;
    if (!eq && ec && sy && ERR.test(t) && /^(wb|gen|ac)$/.test(sy[1])) { eq = sy[1] === 'gen' ? 'Cummins Onan' : /^(ASF|HPF|LAC|LPF|PLF)$/.test(ec) ? 'Dometic' : sy[1] === 'ac' && /^A/.test(ec) ? 'Webasto BlueCool' : sy[1] === 'wb' && /^[FTHE]/.test(ec) ? 'Webasto' : ''; if (!eq) return { do: 'codes', b: '', at: sy[1], c: ec }; }
    if (eq === 'Webasto' && bl && +ec === 5) return { do: 'codes', b: eq }; // пять коротких — только начало кода
    if (ec && eq) { f = findcode(D, eq, ec, bl); if (f) return { do: 'code', b: f.b, c: f.c, x: f.x, suf: f.suf }; }
    if (eq && ERR.test(t) && !UNLOCK.test(t)) return { do: 'codes', b: eq, c: ec };
    var r = sy ? sysfind(c.ix, q, sy) : [], r2 = word ? sysfind(c.ix, word + ' ' + q, sy) : [], r3;
    if (r2[0] && (!r[0] || r2[0].s > r[0].s)) r = r2;
    if (r[0] && r[0].s >= 0.4) return { do: 'qa', id: r[0].e.id, more: ids(r.slice(1).filter(function (x) { return x.s > 0.4 && x.e.cat === sy[0]; }).slice(0, 2)) };
    if (inside) { r3 = search(c.ix, q)[0]; return r3 && r3.s >= OK ? { do: 'qa', id: r3.e.id } : { do: 'ask', near: ids(r.slice(0, 3)), sys: 1 }; }
    return sy ? { do: 'step', id: sy[1], log: q.split(/\s+/).length > 2 } : { do: 'codes', b: eq };
  }
  // Что ответить на вопрос своими словами. c: { ix, spec, codes, motor, at — раздел, в котором человек сейчас }
  // do: hi | qa | topic | step | code | codes | service | spec | motor | parts | ask
  function decide(text, c) {
    var q = text.trim(), t = norm(q), D = c.codes, m = c.motor, words = t.split(/\s+/).length;
    if (/^(привет|здрав|добр(ый|ое|ого)|хай|hello|hi|спасибо)[\s!.,а-я]{0,14}$/.test(t)) return { do: 'hi' };
    if (/^(у меня )?(все |всё )?(не работает|не фурычит|сломал\S*|сломано|помогите|помощь|поломка|проблема|беда|неисправность|катер|лодка|яхта|судно)[\s!.?]*$/.test(t)) return { do: 'hi', what: 1 };
    if (/^(у меня )?((проблем\S*|беда|вопрос|сломал\S*|не работает|неисправ\S*) )?((с|по|про|в) )?(лодочн\S* |подвесн\S* )?(мотор|двигател|движ[оку])\S*( не работает| сломал\S*)?[\s!.?]*$/.test(t)) return { do: 'step', id: 'mot' };
    if (/^ремонт\S*( (катер|лодк|яхт|судн|суд|мотор|двигател|лодочн)\S*){0,2}[\s!.?]*$/.test(t)) return { do: 'qa', id: 'what-fix' };
    if (!c.at && /^помп[аы]?$|^насос$/.test(t)) return { do: 'topic', near: ['impeller', 'bilge', 'pw-dry', 'pw-nostop', 'pw-pulse', 'bilge-choose'] };
    var sy = sys(q), eq = equip(q), at = c.at ? section(c.at) : null, br = brand(q), soft = !!(sy && sy[3]), f;
    var heat = (sy || at || [])[1] === 'wb';
    if ((sy || eq || at) && !br && PRICE.test(t)) return { do: 'qa', id: !heat ? 'price' : /ремонт|почин|диагност|провер|чистк|обслуж|замен/.test(t) ? 'wb-price' : /запчаст|свеч|насос|блок|датчик|горелк|камер|сетк|проклад|вентилят/.test(t) ? 'wb-parts' : sy ? 'wb-mount' : 'wb-price' };
    if (heat && /(^|\s)(вы|можете|сможете|возьмет\S*|берет\S*)(\s|$)/.test(t) && /устан[оа]в|(^|\s)(по)?став[иь]?|(^|\s)монт/.test(t)) return { do: 'qa', id: 'wb-mount' };
    if (/масл|бензин|смес|пропорц/.test(t) && /(^|\D)1\s?(к|:|\/)\s?(25|30|50|100)(\D|$)|(^|\D)(25|30|50|100)\s?(к|:|\/)\s?1(\D|$)/.test(t)) return { do: 'qa', id: 'mix' };
    if (/^(какой|какие|какую марку) (\S+ )?(мотор|двигател)\S* (лучше|выбрать|купить|взять|брать|посоветуе)/.test(t)) return { do: 'qa', id: 'choose' };
    if (/инструкци|руководств|мануал/.test(t) && !/масл|шаг/.test(t) && (br || /мотор|двигател/.test(t))) return { do: 'qa', id: 'manual' };
    if (/ или |лучше|сравн/.test(t) && !/фильтр|свеч|масл|редуктор/.test(t)) { var vs = BR.filter(function (x) { return x[0].test(t); }); if (vs.length > 1) return { do: 'qa', id: vs.every(function (x) { return /Hidea|Parsun/.test(x[1]); }) ? 'china' : 'brand-vs' }; }
    if (PRICE.test(t) && /ремонт|замен|обслуж|диагност|чистк|промыв|установ|монтаж|покрас|окрас|свар|завар|почин|постав/.test(t)) return { do: 'qa', id: 'price' };
    if (sy && !soft || eq) return system(q, sy, eq, '', c);
    if (at && !sy && !br && (at[1] === 'inb' || !/мотор|двигател/.test(t))) return system(q, at, '', WORD[at[1]], c, 1); // вопрос задан внутри раздела
    var cb = br && D.sig[br] ? br : !br && m && D.sig[m.b] ? m.b : '', cd = soft && !br ? '' : motorcode(t, cb);
    if (cd && cb) { f = findcode(D, cb, cd); if (f) return { do: 'code', b: f.b, c: f.c, x: f.x, suf: f.suf }; }
    if (!cb && !cd && /код|ошибк/.test(t) && !/пищ|зуммер|гуд(о|к)|раза?(\s|$)/.test(t)) { cd = t.match(/(?:^|[^a-zа-я0-9])([pр]\d[0-9a-f]{3})(?![0-9a-f])/); cd = cd ? latin(cd[1]) : eqcode(q, ''); } // марку не назвали, но код виден: спросим марку только из тех, у кого он есть
    if (!soft && /горит .{0,24}(ламп|индикатор|значок|лампочк|треугольник|символ)|(ламп|индикатор|значок|треугольник|символ)\S* .{0,14}(горит|загорел)|загорел\S* .{0,24}(ламп|индикатор|значок)/.test(t) && !/масл|давлен|перегр|температ|зарядк|ходов|не горит/.test(t)) return { do: 'codes', b: cb, c: cd };
    if (/^чек[\s!?.]*$/.test(t) || cb && br && /мига/.test(t)) return { do: 'codes', b: cb, c: cd };
    if (!soft && !/гре(е|л)|кип/.test(t) && (/пищ|зуммер|гуд(о|к)|сирен/.test(t) || /код|ошибк|чек|check/.test(t) && (cd || /мига|горит|вспых|check|ошибк/.test(t)) && !/как |чек[уаи]/.test(t))) return { do: 'codes', b: cb, c: cd };
    if (/моточас|(^|\s)(пора|что|когда).{0,18}(то|менять)(\s|$|\?)/.test(t) && /(^|\s)то(\s|$|\?)|моточас/.test(t) && m) return { do: 'service' };
    var mm = model(q), sk = sick(q), keep = mm && mm[1] && !m ? mm : null, inb = INB.test(t) || sy && sy[1] === 'inb' || !!(br ? INBR[br] : m && INBR[m.b] && !/подвесн|лодочн/.test(t));
    if (sk && inb) { f = system(clean(q).replace(INBW, ' '), section('inb'), '', WORD.inb, c); f.save = keep; return f; } // поломка стационарного двигателя
    var full = mm || !m || !/сколько|об[ъь]ем|(^|\s)вес/.test(t) ? q : q + ' ' + m.b + ' ' + (m.m || ''), kd = KIND.filter(function (x) { return x[0].test(t); })[0], how = /(^|\s)(как|почему|зачем|когда|чем|где|куда|можно|нужно|надо|какой|какие|какая|сколько (часов|ходит|служит|живет|надо|нужно))(\s|$)/.test(t) && !/(^|\s)где (\S+ )?(купить|взять|заказать|достать)/.test(t);
    var sp = sk ? null : spec(c.spec, full), g = [], gi = {};
    if (sp) {
      sp.hits.forEach(function (r) { var v = r[2][sp.want]; if (!v) return; if (gi[v] === undefined) { gi[v] = g.length; g.push([[], v]); } g[gi[v]][0].push(r[1]); });
      if (g.length) return { do: 'spec', b: sp.brand, want: sp.want, rows: g, save: keep };
    }
    if (mm && !mm[1] && !kd && !sk && !soft && words < 3) return { do: 'motor', b: mm[0] };
    if (!sk && !/масл/.test(t.replace(/масл\S* фильтр|фильтр\S* масл/, ''))) {
      var rest = !kd && mm && mm[1] ? tokens(clean(q).replace(INBW, ' ')).filter(function (x) { return x[0] !== '?'; }) : [], alt = rest.length ? search(c.ix, clean(q))[0] : null;
      if (alt && alt.own && alt.s >= OK && !hard(alt.e.cat)) return { do: 'qa', id: alt.e.id, save: keep };
      if (mm && (kd || mm[1] && !soft && !how) && !(how && !mm[1]) && !WORK.test(t)) return { do: 'parts', b: mm[0], m: mm[1] || (m && m.b === mm[0] ? m.m : ''), kind: kd ? kd[1] : '', save: keep };
      if (!mm && kd && !how && !soft && words < 5 && !WORK.test(t)) return { do: 'parts', b: m ? m.b : '', m: m ? m.m : '', kind: kd[1] };
    }
    var tk = tokens(q), tp = tk.length === 1 && tk[0][0] !== '?' && words < 3 && !sk && !mm ? c.ix.qa.filter(function (e) { return e.cat !== 'page' && e.st !== 'gap' && !hard(e.cat) && tokens(e.q).indexOf(tk[0]) > -1; }).sort(function (a, b) { return (b.n || 0) - (a.n || 0); }) : [];
    if (tp.length > 2) return { do: 'topic', near: tp.slice(0, 6).map(function (e) { return e.id; }) }; // одно слово: «масло», «винт» — спрашиваем, что именно
    if (inb && !sk && !soft) { var i1 = sysfind(c.ix, q, section('inb')), i2 = sysfind(c.ix, clean(q).replace(INBW, ' '), section('inb')), ib = i2[0] && (!i1[0] || i2[0].s > i1[0].s) ? i2 : i1; if (ib[0] && ib[0].s >= 0.62) return { do: 'qa', id: ib[0].e.id, save: keep, more: ids(ib.slice(1, 3).filter(function (x) { return x.s > 0.45; })) }; }
    var r = search(c.ix, sk ? clean(q) : q).filter(function (x) { return !hard(x.e.cat) && !/генератор/i.test(x.e.q) && !(sk && !inb && x.e.cat === 'Стационарный двигатель') && !(kd && kd[1] && x.e.cat === 'Мастерская'); });
    var w = function (x) { return x.s + (sk && x.e.cat === 'Ремонт и поломки' ? 0.12 : 0) + (soft && (x.e.cat === sy[0] || sy[2].test(norm(x.e.q))) ? 0.12 : 0) - (!inb && !soft && x.e.cat === 'Стационарный двигатель' ? 0.08 : 0); };
    r.sort(function (a, b) { return w(b) - w(a); });
    var top = r[0], good = top && top.s >= (sk ? 0.36 : soft ? 0.45 : OK);
    if (!good && br && !sk) { var cl = search(c.ix, clean(q)).filter(function (x) { return !hard(x.e.cat) && x.e.cat !== 'page' && !(x.e.cat === 'Стационарный двигатель' && !inb); }); if (cl[0] && cl[0].s >= OK) { r = cl; top = r[0]; good = true; } } // «какое масло лить в сузуки дф 9.9»
    if (!good && !mm && /мотор/.test(t) && (/лодк|пвх/.test(t) && /(^|\s)(какой|какую|можно|сколько|подойдет|поставить|ставить)(\s|$)/.test(t) || /\d\S* или \S*\d/.test(t)) && /\d/.test(t)) return { do: 'qa', id: 'choose' };
    if (good) return { do: 'qa', id: top.e.id, save: keep, more: ids(r.slice(1).filter(function (x) { return x.s > 0.45 && x.e.st !== 'gap' && x.e.cat === top.e.cat; }).slice(0, 2)) };
    if (soft) return { do: 'step', id: sy[1], log: words > 2 };
    return { do: 'ask', save: keep, near: ids(r.filter(function (x) { return x.s > 0.42 && x.e.st !== 'gap'; }).slice(0, 3)) };
  }
  var api = { SYS: SYS, INBR: INBR, section: section, decide: decide, findcode: findcode, sys: sys, sysfind: sysfind, equip: equip, eqcode: eqcode, spec: spec, brand: brand, clean: clean, sick: sick, model: model, build: build, search: search, parts: parts, tokens: tokens, KIND: KIND, WORD: WORD, OK: OK };
  if (typeof module !== 'undefined') module.exports = api; else root.Kiber = api;
})(this);
