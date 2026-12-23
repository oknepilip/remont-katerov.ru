"""Кибермеханик: из базы tools/kiber/qa.json собирает данные для чата (assets/kiber) и текст страницы /boty/kibermehanik/.
Вызывается из tools/pages.py. Как пополнять базу — tools/kiber/README.md."""
import glob, hashlib, html, json, os, re
e = html.escape
OUT = "assets/kiber"
CATS = ["Ремонт и поломки", "Обслуживание", "Стационарный двигатель", "Отопление и Webasto", "Генераторы", "Кондиционеры и холодильники", "Помпы и вода", "Электрика и приборы", "Руль и управление", "Брашпили и лебёдки", "Корпус и покраска", "Выбор и установка", "Зима", "Документы", "Лодки ПВХ", "Мастерская"]
TITLE = {"Ремонт и поломки": "Подвесной мотор: поломки", "Обслуживание": "Подвесной мотор: обслуживание"}   # как раздел называется в списке ответов
# первый экран: ветка и подпись
TILES = [("inb", "Стационарный двигатель, колонка"), ("gen", "Генератор"), ("wb", "Отопление, Webasto"), ("ac", "Кондиционер, холодильник"), ("pw", "Помпы, вода, туалет"), ("elc", "Электрика, приборы"), ("str", "Руль, винт, подруливающее"), ("wl", "Брашпиль, лебёдки"), ("hull", "Корпус, покраска")]
# вопросы со страниц сайта, на которые в базе уже есть свой ответ
SKIP = ["Как часто нужно обслуживать", "Сколько стоит ТО?", "Что входит в консервацию", "Сколько стоит упаковка", "Сколько стоит ремонт лодочного", "Какое масло заливать в Yamaha",
        "Выезжаете ли вы на судно", "Что показывает масло", "Что делать сразу после подъёма", "Как понять, что виноват не аккумулятор", "Когда пора менять аноды", "Можно ли варить алюминиевый",
        "Можно ли сделать ТО на лодке", "Можно ли обслужить мотор на лодке", "Работаете ли с организациями", "Даёте ли гарантию?", "Почему двигатель запускают", "Зачем подписывать", "Можно ли поставить более мощный", "Что делать, если в масле колонки"]
RENAME = {"Сколько времени занимает?": "Сколько времени занимает пескоструйная очистка корпуса?", "Сколько держится покрытие?": "Сколько держится краска на алюминиевом катере?",
          "Можно ли просто заменить сальники?": "Можно ли просто заменить сальники в колонке?", "Сколько времени занимает ремонт?": "Сколько времени занимает ремонт мотора?",
          "Можно ли наложить заплату сверху?": "Можно ли наложить заплату на обшивку?", "Как происходит оплата за судоремонт?": "Как оплатить ремонт?"}


def from_pages(have):
    """Вопросы и ответы, которые уже есть на страницах сайта (разметка FAQPage)."""
    out, seen = [], set(have)
    for f in sorted(glob.glob("**/*.html", recursive=True)):
        if f.startswith(("en/", "zh/", "boty/kibermehanik")): continue
        for m in re.findall(r'<script type="application/ld\+json">(.*?)</script>', open(f, encoding="utf-8").read(), re.S):
            if '"Question"' not in m: continue
            stack = [json.loads(m)]
            while stack:
                o = stack.pop()
                if isinstance(o, list): stack += o; continue
                if not isinstance(o, dict): continue
                if o.get("@type") == "Question":
                    q = RENAME.get(o["name"], o["name"])
                    if q in seen or any(s in o["name"] for s in SKIP): continue
                    seen.add(q)
                    s = re.sub(r"\s*(Все цены\.|Подробно — в статье[^.]*\.)", "", o["acceptedAnswer"]["text"]).strip()
                    u = "/" + re.sub(r"index\.html$", "", f)
                    out.append({"id": "p" + hashlib.md5(q.encode()).hexdigest()[:8], "cat": "page", "q": q, "p": [], "s": s, "u": u + ("#faq" if u == "/" else ""), "ut": "страница сайта", "st": "site"})
                stack += list(o.values())
    return out


def specs():
    """Масло и вес по моделям: Suzuki — характеристики магазина, Yamaha и Tohatsu — руководства."""
    ml = lambda s: (("%.2f" % (int(re.sub(r"\D", "", s)) / 1000)).rstrip("0").rstrip(".").replace(".", ",") + " л") if s else ""
    r, seen = [], set()
    for i in json.load(open("tools/shop/suzuki.json", encoding="utf-8"))["items"]:
        s = i["sp"]
        if i["kind"] == "kit" or not s.get("model") or s["model"] in seen: continue
        seen.add(s["model"]); r.append(["Suzuki", s["model"], {"o": ml(s.get("oil")), "g": ml(s.get("gearoil")), "w": s.get("weight", "")}])
    for m, w in (("F9.9H", "от 51 кг"), ("F15C", ""), ("F20B", "")): r.append(["Yamaha", m, {"o": "1,6 л, с заменой фильтра 1,8 л", "g": "0,25 л", "w": w}])
    for m, g in (("F8", "0,15 л"), ("F15B", "0,25 л"), ("F30A", "0,43 л"), ("40X", "0,43 л"), ("E60", "0,61 л"), ("F115A", "0,76 л, обратного вращения 0,715 л"), ("F150A", "0,98 л"), ("F200G", "0,98 л"), ("F225A", "1,15 л")): r.append(["Yamaha", m, {"g": g}])
    for x in json.load(open("assets/rashodniki/mercury-diesel.json", encoding="utf-8"))["e"]: r.append(["Mercury Diesel", x["m"], {"o": {"2.0": "6 л", "2.8": "8,9 л", "4.2": "13,8 л"}[x["m"].split()[1]] + ", с заменой фильтра"}])
    for m in ("MFS4", "MFS5", "MFS6"): r.append(["Tohatsu", m, {"g": "0,195 л"}])
    return r


def service(m):
    """Регламент ТО коротко: узел → [замена: часы, месяцы, осмотр: часы, месяцы, первое ТО: часы, название]. Редакции руководств разные — берём меньший интервал."""
    o = {}
    for k, act, typ, h0, h1, mon, _, note, *rest in m["r"]:
        if "яжёлые условия" in note or not (h1 or mon): continue
        x = o.setdefault(k, [0, 0, 0, 0, 0, ""]); low = lambda i, v: x.__setitem__(i, min(x[i] or v, v)) if v else None
        if typ == "initial": low(4, h1); continue
        if typ != "repeat": continue
        i = 0 if act in ("replace",) else 2
        low(i, h1); low(i + 1, mon)
        if k == "belt" and "ГРМ" in note: x[5] = "Ремень ГРМ"
        if k == "oil" and "оторное масло" in note: x[5] = "Моторное масло и фильтр"
    return {k: v for k, v in o.items() if v[0] or v[1] or v[2] or v[3]}


def parts():
    """Номера деталей по моделям, коротко — по файлу на марку."""
    os.makedirs(f"{OUT}/parts", exist_ok=True)
    for f in glob.glob("assets/rashodniki/*.json"):
        d = json.load(open(f, encoding="utf-8")); n = os.path.basename(f)
        if not isinstance(d, dict) or "e" not in d: continue
        rows = []
        for m in d["e"]:
            c = {}; kits = {p[1] for p in m["p"] if not p[10] and p[0] == "Комплект ТО"}
            for p in m["p"]:
                k = p[10] or ("kit" if p[0] == "Комплект ТО" else "")
                if not k or (p[10] and p[1] in kits): continue
                l = c.setdefault(k, [])
                if p[1] not in l and len(l) < 4: l.append(p[1])
            s = service(m)
            if c or s: rows.append([m["m"], c] + ([s] if s else []))
        open(f"{OUT}/parts/{n}", "w", encoding="utf-8").write("[\n" + ",\n".join(json.dumps(x, ensure_ascii=False, separators=(",", ":")) for x in rows) + "\n]\n")


def spin(n):
    return f"{n} вспыш" + ("ка" if n % 10 == 1 and n != 11 else "ки" if 1 < n % 10 < 5 and not 11 < n < 15 else "ек")


def codes_html(c):
    """Таблицы кодов и сигналов под помощником: их находят через поиск."""
    o = f'<details class="kb-sec" id="kody"><summary><h2>Коды ошибок и сигналы</h2><small>{sum(len(x) for x in c["codes"].values())}</small></summary>'
    for b in c["sig"]:
        cs, ss = c["codes"].get(b, []), c["sig"][b]
        o += f'<details><summary><h3>{e(b)}: {"коды ошибок и сигналы" if cs else "сигналы"}</h3></summary><p>{e(c["how"][b])}</p>'
        def alt(x): return f'<small>{spin(x["b"])}</small>' if x.get("b") else f'<small>или {e(x["h"].replace(" ", ", "))}</small>' if x.get("h") else ""
        if cs: o += '<div class="kb-tb"><table><thead><tr><th>Код</th><th>Что значит</th></tr></thead><tbody>' + "".join(f'<tr><td>{e(x["c"])}{alt(x)}</td><td>{e(x["t"])}{"<small>" + e(". ".join(y.rstrip(".") for y in (x["m"], x.get("d", "")) if y)) + "</small>" if x["m"] or x.get("d") else ""}</td></tr>' for x in cs) + "</tbody></table></div>"
        o += '<div class="kb-tb"><table><thead><tr><th>Сигнал</th><th>Что значит</th></tr></thead><tbody>' + "".join(f'<tr><td>{e(x["q"])}</td><td>{e((x["t"] + ". " + x["d"]).strip())}</td></tr>' for x in ss) + "</tbody></table></div>"
        src = dict.fromkeys(z for x in cs + ss for z in x["s"].split())
        o += '<p class="kb-src">Источник: ' + "; ".join(e(c["src"][z]) for z in src) + ".</p></details>"
    return o + "</details>"


def offline(ver):
    """Работа без связи: после первого визита страница, база и скрипты лежат в браузере. Сначала сеть, без неё — копия."""
    v = dict(re.findall(r"(site|pages)\.css\?v=(\d+)", open("tools/pages.py", encoding="utf-8").read())); js = re.search(r"site\.js\?v=(\d+)", open("tools/pages.py", encoding="utf-8").read())[1]
    core = ["/boty/kibermehanik/", f"/assets/site.css?v={v['site']}", f"/assets/pages.css?v={v['pages']}", f"/assets/site.js?v={js}", "/assets/kiber/meh-orange.webp", "/images/logo-head.webp"] + [f"/assets/kiber/{f}?v={ver}" for f in ("qa.json", "engine.js", "kiber.js", "kiber.css", *sorted("parts/" + os.path.basename(x) for x in glob.glob(f"{OUT}/parts/*.json")))] + ["/assets/fonts/" + f for f in ("golos-text-cyrillic-wght-normal.woff2", "golos-text-latin-wght-normal.woff2", "noto-serif-display-cyrillic-300-normal.woff2", "noto-serif-display-latin-300-normal.woff2")]
    for f in core[1:]: assert os.path.exists(f.split("?")[0].lstrip("/")), f
    open("boty/kibermehanik/sw.js", "w", encoding="utf-8").write("""/* Кибермеханик без связи. Файл собирает tools/kiber/make.py, руками не править. */
var NAME = 'kiber-%s', PAGE = '/boty/kibermehanik/', CORE = %s;
self.addEventListener('install', function (e) { e.waitUntil(caches.open(NAME).then(function (c) { return c.addAll(CORE); }).then(function () { return self.skipWaiting(); })); });
self.addEventListener('activate', function (e) { e.waitUntil(caches.keys().then(function (k) { return Promise.all(k.filter(function (x) { return x.indexOf('kiber-') === 0 && x !== NAME; }).map(function (x) { return caches.delete(x); })); }).then(function () { return self.clients.claim(); })); });
function keep(key, r) { if (r.ok && r.type === 'basic') { var c = r.clone(); caches.open(NAME).then(function (x) { x.put(key, c); }); } return r; }
function page(q) { // связь есть, но слабая: четыре секунды ждём сеть, потом открываем сохранённую копию
  return new Promise(function (ok, no) {
    var copy = function (last) { caches.match(PAGE).then(function (h) { if (h) ok(h); else if (last) no(new Error('нет связи')); }); }, t = setTimeout(copy, 4000);
    fetch(q).then(function (r) { clearTimeout(t); ok(keep(PAGE, r)); }, function () { clearTimeout(t); copy(true); });
  });
}
self.addEventListener('fetch', function (e) {
  var u = new URL(e.request.url); if (e.request.method !== 'GET' || u.origin !== location.origin || e.request.headers.get('range')) return;
  if (e.request.mode === 'navigate') { if (u.pathname === PAGE) e.respondWith(page(e.request)); return; }
  if (!/^\\/(assets|images)\\//.test(u.pathname)) return;
  e.respondWith(caches.match(e.request).then(function (h) { return h || fetch(e.request).then(function (r) { return keep(e.request, r); }); }));
});
""" % (ver, json.dumps(core)))
    json.dump({"name": "Кибермеханик", "short_name": "Кибермеханик", "description": "Поломки, коды ошибок и обслуживание судна. Работает без связи.", "start_url": "/boty/kibermehanik/", "scope": "/boty/kibermehanik/", "display": "minimal-ui", "lang": "ru", "theme_color": "#05070d", "background_color": "#ffffff",
               "icons": [{"src": f"/web-app-manifest-{z}x{z}.png", "sizes": f"{z}x{z}", "type": "image/png", "purpose": "any"} for z in (192, 512)]}, open("boty/kibermehanik/app.webmanifest", "w", encoding="utf-8"), ensure_ascii=False, indent=1)


def load():
    """База с подставленными ценами: {to:u30} — поле to класса u30 из tools/prices.json."""
    pr = {c["id"]: c for c in json.load(open("tools/prices.json", encoding="utf-8"))["classes"]}
    return json.loads(re.sub(r"\{(to|kons|raskons):(\w+)\}", lambda m: f"{pr[m[2]][m[1]]:,}".replace(",", "\u00a0"), open("tools/kiber/qa.json", encoding="utf-8").read()))


def build(site):
    qa = load(); parts()
    pg = from_pages([x["q"] for x in qa])
    pub = [{k: v for k, v in x.items() if v not in ("", [], None)} for x in qa] + pg
    for x in pub:
        if x.get("u", "").startswith(site): x["u"] = x["u"][len(site):]
    tree = json.load(open("tools/kiber/tree.json", encoding="utf-8")); codes = json.load(open("tools/kiber/codes.json", encoding="utf-8"))
    pics = sorted(os.path.basename(f)[:-5] for f in glob.glob("images/kiber/*.webp"))   # фото «где это»: имя файла — ключ из PIC в kiber.js
    data = json.dumps({"qa": pub, "specs": specs(), "tree": tree, "codes": codes, "pics": pics}, ensure_ascii=False, separators=(",", ":"))
    open(f"{OUT}/qa.json", "w", encoding="utf-8").write(data)
    ver = hashlib.md5(b"".join(open(f"{OUT}/{f}", "rb").read() for f in ("qa.json", "engine.js", "kiber.js", "kiber.css"))).hexdigest()[:8]
    ans = [x for x in qa if x["st"] != "gap"]
    def item(x):
        u = x["u"].replace(site, "")
        src = "".join(f' <a href="{e(l)}" target="_blank" rel="noopener">{e(t)}</a>;' if l else f" {e(t)};" for t, l in x["src"]).rstrip(";")
        return (f'<details id="a-{x["id"]}"><summary><h3>{e(x["q"])}</h3></summary><p>{e(x["s"])}</p>' + (f'<p class="kb-bad">{e(x["w"])}</p>' if x["w"] else "")
                + ("<ul>" + "".join(f"<li>{e(l)}</li>" for l in x["l"]) + "</ul>" if x["l"] else "") + (f'<p><b>К мастеру, если:</b> {e(x["m"][0].lower() + x["m"][1:])}</p>' if x["m"] else "")
                + (f'<p><a href="{e(u)}">Подробнее: {e(x["ut"])}</a></p>' if u else "") + (f'<p class="kb-src">{e(x.get("sl", "Источник"))}:{src}</p>' if src else "") + "</details>")
    offline(ver)
    of = lambda c: sorted((y for y in ans if y["cat"] == c), key=lambda y: -(y["n"] or 0))
    lists = codes_html(codes) + "".join(f'<details class="kb-sec" id="r{i}"><summary><h2>{e(TITLE.get(c, c))}</h2><small>{len(of(c))}</small></summary>' + "".join(item(x) for x in of(c)) + "</details>" for i, c in enumerate(CATS))
    assert not {x["cat"] for x in ans} - set(CATS)
    pop = "".join(f'<button type="button" data-id="{x["id"]}">{e(x["q"])}</button>' for i in ("oil", "gear-oil", "choose", "breakin", "stall", "winter", "wb-start", "snr-depth", "el-batt", "boat-buy") for x in ans if x["id"] == i)
    tiles = "".join(f'<button type="button" data-t="{k}"><b>{t}</b></button>' for k, t in TILES)
    page = f"""<link rel="stylesheet" href="/assets/kiber/kiber.css?v={ver}">
<div class="kb" id="chat">
  <section class="kb-app" aria-label="Кибермеханик">
    <div class="kb-bar"><button type="button" id="kBack" hidden><svg width="20" height="20" viewBox="0 0 20 20" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><path d="M12.5 4 6.5 10l6 6"/></svg>Назад</button><span id="kName">Кибермеханик</span><button type="button" id="kMot" data-v="motor">Указать мотор</button></div>
    <div id="kScr" class="kb-scr"><div class="kb-hi"><h2 tabindex="-1">О&nbsp;чём вопрос?</h2><img src="/assets/kiber/meh-orange.webp" width="60" height="60" alt=""></div><div class="kb-sys"><button type="button" class="kb-big" data-t="mot"><b>Лодочный мотор</b><small>Не заводится, глохнет, греется, детали, масло, ТО</small></button>{tiles}<button type="button" data-v="codes"><b>Код ошибки</b></button></div><button type="button" class="kb-l kb-fast" data-v="hand">Сразу написать механику</button></div>
    <div class="kb-dock"><form id="kForm"><div id="kSug" hidden></div><input id="kQ" autocomplete="off" maxlength="300" enterkeyhint="search" placeholder="Или своими словами" aria-label="Ваш вопрос"><button aria-label="Спросить"><svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><path d="M12 20V5M5.5 11.5 12 5l6.5 6.5"/></svg></button></form></div>
  </section>
  <dialog id="kPic"><img id="kPi" alt=""><form method="dialog"><span id="kPt"></span><button class="kb-b">Закрыть</button></form></dialog>
  <aside class="kb-pop"><h2>Чаще всего спрашивают</h2>{pop}</aside>
</div>
<p class="muted kb-note">Ответы готовые, из базы мастерской, статей сайта и руководств производителей. Они справочные: перед ремонтом и покупкой деталей сверьтесь с руководством своего мотора. Вопросы, на которые ответа нет, попадают в статистику без имени и контактов, чтобы мы дополнили базу. Откройте кибермеханика один раз на берегу, и он будет работать без связи.</p>
<div class="kb-all"><h2 class="kb-t">Все ответы</h2>{lists}</div>
<script>window.KIBER_V="{ver}"</script><script src="/assets/kiber/engine.js?v={ver}" defer></script><script src="/assets/kiber/kiber.js?v={ver}" defer></script>"""
    ld = {"@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": x["q"], "acceptedAnswer": {"@type": "Answer", "text": " ".join([x["s"]] + ([x["w"]] if x["w"] else []) + x["l"])}} for x in sorted(ans, key=lambda x: -(x["n"] or 0))[:50]]}   # разметка — для самых частых вопросов: со всеми страница тяжелее на треть
    return page, ld, len(ans), len(pg)
