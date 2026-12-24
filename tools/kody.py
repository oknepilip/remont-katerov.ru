# -*- coding: utf-8 -*-
"""Коды ошибок по маркам: /kody-oshibok/ и страница на каждую марку.
Коды, сигналы и проверки — tools/kiber/codes.json, ответы под таблицей — tools/kiber/qa.json. Поиск по коду — assets/kody.js.
Страницы только на русском. Собираются из tools/pages.py."""
import json, os, re, html

e = html.escape
ROOT = "/kody-oshibok/"
CALLOUT = {"eng": ("/remont-lodochnyh-motorov/", "Ремонт лодочных моторов"), "inb": ("/service-mechanika.html", "Ремонт судовых двигателей"), "heat": ("/remont-webasto/", "Ремонт и установка отопителей"),
           "gen": ("/service-diagnostika.html", "Диагностика двигателя и систем"), "el": ("/service-elektrika.html", "Судовая электрика")}
# адрес, марки из codes.json, заголовок, title, примеры кодов для описания, вид, ответы целиком, ссылки на ответы, другие страницы сайта
PAGES = [
 ("yamaha", ["Yamaha"], "Коды ошибок моторов Yamaha", "Коды ошибок лодочных моторов Yamaha: расшифровка и проверка", ["13", "15", "28"], "eng", [], ["start", "stall", "rpm", "heat", "oil-lamp", "no-spark"], [("/marki/yamaha.html", "Yamaha: ремонт и ТО"), ("/boty/rashodniki-yamaha.html", "Расходники Yamaha")]),
 ("suzuki", ["Suzuki"], "Коды ошибок моторов Suzuki", "Коды ошибок лодочных моторов Suzuki: вспышки CHECK ENGINE", ["3-4", "4-2", "2-4"], "eng", ["reset"], ["start", "stall", "rpm", "heat", "oil-lamp", "charge"], [("/marki/suzuki.html", "Suzuki: ремонт и ТО"), ("/boty/rashodniki-suzuki.html", "Расходники Suzuki")]),
 ("mercury", ["Mercury", "MerCruiser"], "Коды ошибок Mercury и сигналы MerCruiser", "Коды ошибок Mercury: 521, 1051 и другие, сигналы MerCruiser", ["521", "511", "1051"], "eng", [], ["start", "rpm", "heat", "oil-lamp", "dz-start", "riser"], [("/marki/mercury.html", "Mercury: ремонт и ТО"), ("/boty/rashodniki-mercury.html", "Расходники Mercury"), ("/raboty/elektronnoe-upravlenie-mercury-dts.html", "Наша работа: электронное управление Mercury DTS")]),
 ("honda", ["Honda"], "Коды ошибок моторов Honda", "Коды ошибок лодочных моторов Honda: вспышки лампы MIL", ["3-1", "7-1", "10-1"], "eng", [], ["start", "stall", "rpm", "heat", "oil-lamp"], [("/marki/honda.html", "Honda: ремонт и ТО"), ("/boty/rashodniki-honda.html", "Расходники Honda")]),
 ("tohatsu", ["Tohatsu"], "Лампы и сигналы моторов Tohatsu", "Лампы и сигналы моторов Tohatsu: что значат A, B и C", [], "eng", [], ["oil-lamp", "start", "stall", "rpm", "heat"], [("/marki/tohatsu.html", "Tohatsu: ремонт и ТО"), ("/boty/rashodniki-tohatsu.html", "Расходники Tohatsu")]),
 ("parsun", ["Parsun"], "Коды ошибок моторов Parsun", "Коды ошибок моторов Parsun с впрыском: расшифровка", ["107", "117", "122"], "eng", [], ["start", "stall", "rpm", "china"], [("/marki/parsun.html", "Parsun: ремонт и ТО"), ("/boty/podbor-zapchastej/", "Подбор запчастей")]),
 ("hidea", ["Hidea"], "Коды ошибок моторов Hidea", "Коды ошибок моторов Hidea: расшифровка и проверка", ["15", "18", "28"], "eng", [], ["start", "stall", "rpm", "china"], [("/boty/rashodniki-hidea.html", "Расходники Hidea")]),
 ("evinrude", ["Evinrude"], "Коды ошибок Evinrude", "Коды ошибок Evinrude E-TEC: расшифровка и лампы", ["17", "31", "43"], "eng", [], ["start", "stall", "heat", "mix"], [("/boty/podbor-zapchastej/", "Подбор запчастей")]),
 ("volvo-penta", ["Volvo Penta"], "Коды ошибок Volvo Penta", "Коды ошибок Volvo Penta: PID, SID, PSID и сообщения EVC", ["PID 97", "PID 100", "PID 110"], "inb", [], ["dz-start", "dz-heat", "dz-power", "dz-oilp", "vp-qty", "vp-coolant"], [("/baza-znanij/volvo-penta-vodia-codes.html", "Как читать коды VODIA"), ("/marki/volvo-penta.html", "Volvo Penta: ремонт и ТО"), ("/boty/rashodniki-volvo-penta.html", "Расходники Volvo Penta")]),
 ("yanmar", ["Yanmar"], "Коды ошибок Yanmar", "Коды ошибок Yanmar: P0217, P0088 и другие", ["P0217", "P0088", "P0219"], "inb", [], ["dz-start", "dz-heat", "dz-power", "dz-oilp", "dz-service", "saildrive"], [("/marki/yanmar.html", "Yanmar: ремонт и ТО"), ("/boty/rashodniki-yanmar.html", "Расходники Yanmar")]),
 ("fpt-iveco", ["FPT (IVECO)"], "Коды ошибок FPT (IVECO)", "Коды ошибок FPT (IVECO): вспышки лампы EDC", ["1.4", "2.1", "8.1"], "inb", [], ["dz-start", "dz-heat", "dz-power", "dz-smoke", "dz-air"], [("/baza-znanij/mozgi-morskih-dvigatelej.html", "Системы управления двигателями")]),
 ("torqeedo", ["Torqeedo"], "Коды ошибок Torqeedo", "Коды ошибок Torqeedo: расшифровка E02–E85", ["E05", "E06", "E30"], "el", ["eout-dead"], ["emotor", "bat-check"], []),
 ("epropulsion", ["ePropulsion"], "Коды ошибок ePropulsion", "Коды ошибок ePropulsion Spirit и Navy: расшифровка", ["E01", "E10", "E30"], "el", ["eout-dead"], ["emotor", "bat-check"], []),
 ("webasto", ["Webasto"], "Коды ошибок Webasto", "Коды ошибок Webasto: F02, F10, 87 и другие, сброс блокировки", ["F01", "F02", "F08"], "heat", ["wb-reset", "wb-t12"], ["wb-start", "heat-stops", "wb-smoke", "wb-weak", "wb-service", "wb-manual"], []),
 ("planar", ["Планар"], "Коды ошибок Планара", "Коды ошибок Планар (Autoterm Air): экран и вспышки лампы", ["13", "08", "09"], "heat", ["planar"], ["pl-codes", "heat-stops", "wb-smoke", "heat-prime", "heat-plug", "wb-service", "wb-manual"], []),
 ("binar", ["Бинар"], "Коды ошибок Бинара", "Коды ошибок Бинар (Autoterm Flow): расшифровка, сброс кода 37", ["13", "37", "03"], "heat", ["bn-unlock"], ["bn-codes", "wb-coolant", "heat-prime", "heat-plug", "wb-manual"], []),
 ("kitajskaya-avtonomka", ["Китайская автономка"], "Коды ошибок китайской автономки", "Ошибки китайской автономки E01–E12: расшифровка и что делать", ["E08", "E10", "E07"], "heat", ["cn-start", "heat-prime", "cn-use"], ["heat-stops", "wb-smoke", "cn-boat", "wb-service"], []),
 ("eberspacher", ["Eberspächer"], "Коды ошибок Eberspächer", "Коды ошибок Eberspächer Airtronic: расшифровка 010–099", ["052", "050", "010"], "heat", ["heat-stops"], ["eb-codes", "heat-prime", "wb-smoke", "heat-plug", "wb-service", "wb-manual"], []),
 ("cummins-onan", ["Cummins Onan"], "Коды ошибок генератора Cummins Onan", "Коды ошибок генератора Cummins Onan: вспышки лампы", ["1", "2", "36"], "gen", ["gen-start", "gen-novolt"], ["gen-stop", "gen-hot", "gen-smoke", "gen-service", "gen-winter"], [("/raboty/dizel-generator-10-kvt.html", "Наша работа: дизель-генератор 10 кВт")]),
 ("sudovoj-kondicioner", ["Webasto BlueCool", "Webasto FCF", "Dometic"], "Коды ошибок судовых кондиционеров", "Коды ошибок судовых кондиционеров: Webasto BlueCool, FCF, Dometic", ["A01", "E1", "HPF"], "el", ["ac-press", "ac-cool"], ["ac-dead", "ac-ice", "ac-drip", "ac-service", "ac-winter"], []),
 ("holodilnik", ["Автохолодильник", "Secop, Danfoss BD"], "Коды ошибок автохолодильника", "Ошибки автохолодильника F1–F8 и вспышки компрессора Danfoss", ["F1", "F3", "F5"], "el", ["fr-dead", "fr-weak"], ["el-dead", "drainbat", "bat-check"], []),
]
URL = {b: f"{ROOT}{p[0]}/" for p in PAGES for b in p[1]}
TITLE = {b: p[2] for p in PAGES for b in p[1]}
NAME = {"Планар": "Планар, Autoterm Air", "Бинар": "Бинар, Autoterm Flow", "Автохолодильник": "Автохолодильник: Alpicool и похожие", "Secop, Danfoss BD": "Компрессор Secop, Danfoss BD", "Dometic": "Dometic, Cruisair"}
SHORT = {"sudovoj-kondicioner": "Кондиционеры", "holodilnik": "Холодильники", "mercury": "Mercury, MerCruiser", "cummins-onan": "Генератор Onan"}
GEN = {"Планар": "Планара", "Бинар": "Бинара", "Китайская автономка": "китайской автономки", "Автохолодильник": "автохолодильника", "Webasto BlueCool": "кондиционера Webasto BlueCool"}
LOOK = str.maketrans("ФАЕТНСВРКМХУ", "FAETHCBPKMXY")


def N(s): return re.sub(r"[^A-Z0-9]", "", s.upper().translate(LOOK))
def T(s): return re.sub(r"(\d) (?=\d{3}(\D|$))", "\\1\u00a0", e(s)).replace(" ₽", "\u00a0₽")
def anchor(b): return re.sub(r"[^a-z0-9]+", "-", b.lower()).strip("-") or "chast"
def many(n, a, b, c): return a if n % 10 == 1 and n % 100 != 11 else b if n % 10 in (2, 3, 4) and n % 100 not in (12, 13, 14) else c
def spin(n): return f"{n} вспыш" + many(n, "ка", "ки", "ек")
def alt(r): return f'<i>{spin(r["b"])}</i>' if r.get("b") else f'<i>или {e(r["h"].replace(" ", ", "))}</i>' if r.get("h") else ""
def label(p): return SHORT.get(p[0], p[1][0])
def low(s): return s[0].lower() + s[1:] if s[1:2].islower() or s[1:2] == " " else s   # «ЭБУ» и «MAP» не трогаем


def keys(r):
    """Как человек может набрать этот код: F02 → F02, F2, 02, 2; 101–104 → 101, 102…; у Webasto ещё шестнадцатеричный вид, у Планара число вспышек."""
    a = r["c"].split("–"); k = []
    if len(a) == 2:
        x, y = (re.match(r"([A-Z]*)(\d+)$", N(z)) for z in a)
        k = [x[1] + str(n).zfill(len(x[2])) for n in range(int(x[2]), int(y[2]) + 1)] if x and y else [N(z) for z in a]
    else: k = [N(r["c"])]
    for z in list(k):
        m = re.match(r"([A-Z]*)(0*)(\d+)$", z)
        if m: k += [m[2] + m[3], m[3], m[1] + m[3]]
    for h in r.get("h", "").split(): k += [h, "H" + h]
    if r.get("b"): k.append(str(r["b"]))
    return list(dict.fromkeys(x for x in k if x))


def rows(D, b, used):
    """Строки одной марки: [id, код, запись, ключи]."""
    o, l = [], D["codes"].get(b, [])
    if all(re.fullmatch(r"\d+(–\d+)?", r["c"]) for r in l): l = sorted(l, key=lambda r: int(r["c"].split("–")[0]))
    for r in l:
        i = re.sub(r"[^a-z0-9]+", "-", r["c"].lower().replace("–", "-")).strip("-"); i = "kod-" + i if i[0].isdigit() else i
        n = used.get(i, 0) + 1; used[i] = n
        o.append((i if n == 1 else f"{i}-{n}", r["c"], r, keys(r)))
    return o


def body(D, r):
    l = [x for k in r["f"].split("+") for x in D["fix"][k]]
    o = f'<p>{T(r["d"])}</p>' if r.get("d") else ""
    if re.search(r"hot|oil|cool", r["f"]): o += '<p class="kd-bad">Не ходите дальше с этим сигналом: двигатель может заклинить.</p>'
    if l: o += "<ul>" + "".join(f"<li>{T(x)}</li>" for x in l) + "</ul>"
    return o or "<p>Ничего делать не нужно.</p>"


def answer(x):
    """Ответ из базы кибермеханика целиком."""
    return (f'<h2>{e(x["q"])}</h2>' + (f'<p class="kd-bad">{T(x["w"])}</p>' if x["w"] else "") + f'<p>{T(x["s"])}</p>'
            + ("<ul>" + "".join(f"<li>{T(l)}</li>" for l in x["l"]) + "</ul>" if x["l"] else "") + (f'<p><b>К мастеру, если:</b> {T(low(x["m"]))}</p>' if x["m"] else ""))


def links(l): return '<ul class="kd-l">' + "".join(f'<li><a href="{u}">{e(t)}</a></li>' for u, t in l) + "</ul>"
def tiles(D, group=None):
    """Кнопки марок: одна страница — одна кнопка. Внутри группы показываем только её марки: MerCruiser ведёт на свою часть страницы Mercury."""
    o = ""
    for p in PAGES:
        l = [b for b in p[1] if not group or b in group]
        if not l: continue
        n = sum(len(D["codes"].get(b, [])) for b in l); s = sum(len(D["sig"][b]) for b in l); own = len(l) == len(p[1])
        o += f'<a href="{ROOT}{p[0]}/{"" if l[0] == p[1][0] else "#" + anchor(l[0])}"><b>{e(label(p) if own else l[0])}</b><small>{f"{n} {many(n, "код", "кода", "кодов")}" if n else f"{s} {many(s, "сигнал", "сигнала", "сигналов")}"}</small></a>'
    return f'<div class="kd-b">{o}</div>'
def load(): return json.load(open("tools/kiber/codes.json", encoding="utf-8"))
def block(D):
    """Ссылки на страницы марок: для «Инструментов» и кибермеханика."""
    n = sum(len(x) for x in D["codes"].values())
    return f'<section class="kd-all" id="kody"><h2>Коды ошибок по маркам</h2><p>{n} {many(n, "код", "кода", "кодов")} с расшифровкой и проверками. Выберите марку или <a href="{ROOT}">найдите код по всем маркам сразу</a>.</p>{tiles(D)}</section>'


def build(g):
    page, crumbs, sitemap = g["page"], g["crumbs"], g["SITEMAP"]
    D = load(); QA = {x["id"]: x for x in g["qa"]}
    assert set(URL) == set(D["sig"]), set(URL) ^ set(D["sig"])
    tail = '<script src="/assets/kody.js?v=1" defer></script>'; idx = []
    for slug, brands, h1, title, ex, kind, whole, ask, more in PAGES:
        used, out, faq, src, total = {}, "", {}, {}, 0
        def ask_(q, top, r): faq.setdefault(q, [not top, []])[1].append((r.get("m", ""), " ".join([r["t"] + "."] + ([r["d"]] if r.get("d") else []) + [x for f in r["f"].split("+") for x in D["fix"][f]])))
        for b in brands:
            rs = rows(D, b, used); ss = D["sig"][b]; total += len(rs)
            one = len(brands) == 1
            sec = ("" if one else f'<h2>{e(NAME.get(b, b))}</h2>') + '<div class="kd-how">' + (f'<h2>Где смотреть{" код" if rs else ""}</h2>' if one else "") + f'<p>{T(D["how"][b])}</p>' + ("<h2>Расшифровка</h2>" if one and rs else "") + "</div>"
            if rs:
                sec += '<div class="cds">' + "".join(
                    f'<details class="cd" id="{i}" data-c="{e(c)}" data-k="{" ".join(k)}"><summary><b>{e(c)}{alt(r)}</b><span>{T(r["t"])}{f"<small>{e(r["m"])}</small>" if r["m"] else ""}</span></summary><div class="cd-b">{body(D, r)}</div></details>'
                    for i, c, r, k in rs) + "</div>"
            sec += '<div class="kd-s">' + (f'<h2>{"Сигналы без кода" if rs else "Что значат сигналы"}</h2>' if one else "<h3>Сигналы без кода</h3>") + '<div class="cds">' + "".join(
                f'<details class="cd cd-w"><summary><span>{T(r["q"])}<small>{T(r["t"])}</small></span></summary><div class="cd-b">{body(D, r)}</div></details>' for r in ss) + "</div></div>"
            if b in D["suf"]:
                sec += '<h3>Число после дефиса</h3><p>У кода 521-24 второе число уточняет, что случилось с сигналом.</p><table><tbody>' + "".join(f"<tr><td><b>{k}</b></td><td>{e(v[0].upper() + v[1:])}</td></tr>" for k, v in D["suf"][b].items()) + "</tbody></table>"
            aid = f' id="{anchor(b)}"' if len(brands) > 1 and b.isascii() else ""
            out += f'<section class="kd-x"{aid}>{sec}</section>'
            for x in rs + [(0, 0, y, 0) for y in ss]: src.update({z: D["src"][z] for z in x[2]["s"].split()})
            for i, c, r, k in rs:
                idx.append([slug, b, i, c, r["t"], " ".join(x for x in k if x != str(r.get("b", "")) or x in N(c))])
                if c in ex or len(brands) == 1: ask_(f"Что значит код {c} {GEN.get(b, b)}?", c in ex, r)
            if not rs:
                for r in ss: ask_(f"{r['q']} — что это значит у {b}?", False, r)
        out += "".join(answer(QA[i]) for i in whole)
        su, st = CALLOUT[kind]; grp = next(x for x in D["grp"] if brands[0] in x[1])
        aside = (f'<h2>Не помогло?</h2><p>Напишите модель, код и что происходит. Ответим, с чего начать.</p><p><a class="btn" href="#kontakty">Написать мастеру</a></p>'
                 f'<h2>Частые вопросы</h2>' + links([(f"/boty/kibermehanik/#{i}", QA[i]["q"]) for i in ask]) + "<h2>Ещё на сайте</h2>" + links([(su, st)] + [x for x in more if os.path.exists(x[0].lstrip("/") + ("index.html" if x[0].endswith("/") else ""))])
                 + (f"<h2>{e(grp[0])}</h2>" + links([(f"{ROOT}{p[0]}/", label(p)) for p in PAGES if p[0] != slug and set(p[1]) & set(grp[1])])))
        cnt = f"{total} {many(total, 'код', 'кода', 'кодов')}" if total else f"{len(D['sig'][brands[0]])} сигналов"
        nav, cl = crumbs([("Инструменты", "/boty/"), ("Коды ошибок", ROOT), (label((slug, brands)), None)])
        lead = f"{cnt}: что значит каждый и что проверить самому. " + ("Введите код или найдите его в списке." if total else "Найдите свой сигнал и откройте его.")
        lamp = ' data-lamp="1"' if any(r.get("b") for b in brands for r in D["codes"].get(b, [])) else ""
        hint = D["ex"].get(brands[0]) or (ex or [""])[0]
        find = f'<div class="kd-f"><label for="kdq">{"Код или число вспышек" if lamp else "Код ошибки"}</label><input id="kdq" autocomplete="off" maxlength="12" enterkeyhint="search" placeholder="Например, {e(hint)}"{lamp}><p id="kdn" role="status"></p></div>' if total else ""
        first = {c: r["t"] for b in brands for i, c, r, k in rows(D, b, {})}
        some = [f"{c} — {low(first[c])}" for c in ex if c in first] if total else [f'{r["q"]}: {low(r["t"])}' for r in D["sig"][brands[0]][:2]]
        tell = lambda l: f"{h1}: {cnt}. {('; ' if total else '. ').join(l)}. Для каждого {'кода' if total else 'сигнала'} написано, что проверить самому."
        while len(tell(some)) > 200 and len(some) > 1: some.pop()
        desc = tell(some)
        html_ = f"""{nav}
<article class="text wide kd">
  <h1>{e(h1)}</h1>
  <p class="lead">{e(lead)}</p>
  <div class="kd-g"><div class="kd-m">{find}{out}<p class="kd-n kd-src">Составлено по документам: {e("; ".join(src.values()))}. У других моделей код может значить другое. Код показывает, где искать, а причину подтверждают замерами.</p></div>
  <aside class="kd-a">{aside}</aside></div>
</article>
{tail}"""
        fl = {"@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": " ".join(f"{m}: {t}" if m and len(a) > 1 else t for m, t in a)}} for q, (_, a) in sorted(faq.items(), key=lambda x: x[1][0])[:12]]}
        form = f'<div class="lead-form" data-type="code" data-topic="{e(h1)}" data-motor-label="Марка и модель" data-placeholder="Код и что происходит" data-no-vessel="1"></div>'
        page(f"{ROOT}{slug}/index.html", title, desc, html_, [cl, fl], priority="0.7", form=form); sitemap[-1] = (f"{ROOT}{slug}/", "0.7")
    n = sum(len(x) for x in D["codes"].values()); m = sum(1 for x in D["codes"].values() if x)
    nav, cl = crumbs([("Инструменты", "/boty/"), ("Коды ошибок", None)])
    data = json.dumps(idx, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    html_ = f"""{nav}
<article class="text wide kd">
  <h1>Коды ошибок</h1>
  <p class="lead">{n} {many(n, "код", "кода", "кодов")} по {m} {many(m, "марке", "маркам", "маркам")}: моторы, отопители, генераторы, кондиционеры и холодильники. Введите код или выберите марку.</p>
  <div class="kd-f"><label for="kdq">Код ошибки</label><input id="kdq" autocomplete="off" maxlength="12" enterkeyhint="search" placeholder="Например, F02"><p id="kdn" role="status"></p></div>
  <div id="kdr" class="kd-r" hidden></div>
  <div id="kdg">{"".join(f'<h2>{e(t)}</h2>' + tiles(D, l) for t, l in D["grp"])}</div>
  <p class="kd-n">Таблицы составлены по заводским руководствам, источник указан на каждой странице. Мигает лампа или пищит зуммер, а кода нет: сигналы описаны там же.</p>
</article>
<script type="application/json" id="kdj">{data}</script>
{tail}"""
    page(f"{ROOT}index.html", "Коды ошибок лодочных моторов, Webasto, Планар, генераторов", f"Расшифровка кодов ошибок по маркам: Yamaha, Suzuki, Mercury, Honda, Volvo Penta, Yanmar, Webasto, Планар, Бинар, китайские автономки, Onan. {n} кодов: что значит и что проверить.", html_,
         [cl, {"@type": "CollectionPage", "name": "Коды ошибок", "url": g["SITE"] + ROOT, "inLanguage": "ru", "hasPart": [{"@type": "WebPage", "name": p[2], "url": f'{g["SITE"]}{ROOT}{p[0]}/'} for p in PAGES]}], priority="0.8",
         form='<div class="lead-form" data-type="code" data-topic="Код ошибки" data-motor-label="Марка и модель" data-placeholder="Код и что происходит" data-no-vessel="1"></div>')
    sitemap[-1] = (ROOT, "0.8")
    print("коды ошибок: страниц", len(PAGES) + 1, "| кодов", n)
