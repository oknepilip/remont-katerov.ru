# -*- coding: utf-8 -*-
"""Английская и китайская копии сайта: /en/… и /zh/… из готовых русских страниц.
Запуск: python3 tools/i18n/build.py (вызывается в конце tools/pages.py). Отчёт о непереведённом: --report.
Словарь фраз: tools/i18n/tm.json {русская фраза: [англ., кит.]}; детали моторов: parts.txt; строки скриптов: js.json.
Страница публикуется на языке, только если переведена целиком; ссылки на остальные ведут на русскую версию.
Магазин — одна обзорная страница (shop.py)."""
import re, os, sys, json, html, collections, hashlib, shutil, datetime
sys.path.insert(0, os.path.dirname(__file__))
from seg import *
from rules import RULES
import shop
SITE = "https://remontkaterov.ru"; D = os.path.dirname(__file__)
LANGS = {"en": 0, "zh": 1}; HL = {"ru": "ru", "en": "en", "zh": "zh-CN"}
TM = json.load(open(f"{D}/tm.json", encoding="utf-8")); JSD = json.load(open(f"{D}/js.json", encoding="utf-8"))
RX = [(re.compile(a + r"\Z"), (b, c)) for a, b, c in RULES]
TAG = re.compile(r"\{\d+\}")
def plain(s): return norm(TAG.sub("", s))
LOW, MASK, PLAIN, PREF = {}, {}, {}, []
def m2(k): return "".join(x if TAG.fullmatch(x) or x == "<br>" else mask_num(x)[0] for x in re.split(r"(\{\d+\}|<br>)", k))
def nums(k): return [v for x in re.split(r"(\{\d+\}|<br>)", k) if not (TAG.fullmatch(x) or x == "<br>") for v in mask_num(x)[1]]
for k, v in TM.items():
    LOW.setdefault(k.lower().rstrip("."), (k, v))
    if NUM.search(TAG.sub("", k)): MASK.setdefault(m2(k), (k, v))
    if "{" in k: PLAIN.setdefault(plain(k).lower().rstrip("."), (plain(k), [plain(v[0]), plain(v[1])]))
    if len(k) > 120: PREF.append((plain(k), [plain(v[0]), plain(v[1])]))
BRAND = re.compile(r"\b(?:Volvo Penta|Mercury|Yamaha|Suzuki|Tohatsu|Honda|Parsun|Yanmar|Nanni|MAN)\b")
BMASK = {}
def mb(k): return m2(BRAND.sub("@", k))
for k, v in TM.items():
    if BRAND.search(k) and CYR.search(k): BMASK.setdefault(mb(k), (k, v))
def clean(s): return s.replace(" #ru", "").replace("#ru", "").strip()
def cnum(s): return re.sub(r"(?<=\d),(?=\d)", ".", s)
PARTS = {}
for l in open(f"{D}/parts.txt", encoding="utf-8"):
    p = l.rstrip("\n").split("¦")
    if len(p) == 3: PARTS[p[0].lower()] = p[1:]
PRX = re.compile(r"(?<![А-Яа-яЁё])(?:" + "|".join(re.escape(x) for x in sorted(PARTS, key=len, reverse=True)) + r")(?![А-Яа-яЁё])", re.I)
def parts_tr(s, L):
    def f(m):
        w = m.group(0); r = PARTS[w.lower()][L]
        return r[:1].upper() + r[1:] if L == 0 and w[0].isupper() and (len(w) > 1 or m.start() == 0) else r
    s = re.sub(r"(\d+)[ \u00a0]-?тактный", lambda m: m.group(1) + ("-stroke" if L == 0 else "冲程"), s)
    r = PRX.sub(f, s)
    r = re.sub(r"(\d),(\d)", r"\1.\2", r)
    if L: r = re.sub(r"(?<=[\u4e00-\u9fff]) (?=[\u4e00-\u9fff])", "", r)
    return re.sub(r" +([,.;)])", r"\1", re.sub(r"  +", " ", r)).strip()

MISS = collections.OrderedDict(); CUR = None; CTX = ""
def match_case(src, k, t):
    a = TAG.sub("", src)
    if src != k and re.search("[А-ЯЁ]{2}", a) and a == a.upper(): return re.sub(r"[^{}]+", lambda m: m.group(0).upper(), t) if "{" not in t else re.sub(r"(\{\d+\})|([^{}]+)", lambda m: m.group(1) or m.group(2).upper(), t)
    if src[:1].islower() and k[:1].isupper() and t[:1].isupper() and not re.match(r"[A-Z]{2}|[A-Z][a-z]+ (Penta|Marine)|Mercury|Yamaha|Suzuki|Honda|Tohatsu|Volvo", t): return t[:1].lower() + t[1:]
    if src[:1].isupper() and k[:1].islower(): return t[:1].upper() + t[1:]
    return t
SPL = re.compile(r"(\{\d+\}|<br>| [·•|] | [—–] |; |: |\. |, | \(|\)|\[|\]| / |… | → )")
def tr0(k, L, deep=0):
    if not CYR.search(k): return cnum(k) if re.search(r"\d,\d{1,2}(?!\d)", k) else k
    if k in TM: return clean(TM[k][L])
    kk = k.lower().rstrip(".")
    if kk in LOW:
        o, v = LOW[kk]; t = clean(v[L])
        if k.endswith(".") and not re.search(r"[.。!?]$", t): t += "." if L == 0 else "。"
        elif not k.endswith(".") and o.endswith("."): t = t.rstrip(".。")
        return match_case(k, o, t)
    mk = m2(k)
    if mk in MASK:
        o, v = MASK[mk]; a, b = nums(o), nums(k); t = clean(v[L])
        r = t; ok = True; marks = []
        for i, (x, y) in enumerate(zip(a, b)):
            for f in (x, cnum(x), x.replace("\u00a0", " "), x.replace(" ", ",")):
                m = re.search(r"(?<![\d{])" + re.escape(f) + r"(?![\d}])", r)
                if m: r = r[:m.start()] + f"\x01{i}\x02" + r[m.end():]; break
            else: ok = ok and x == y
        if ok: return re.sub("\x01(\\d+)\x02", lambda m: cnum(b[int(m.group(1))]), r)
    if BRAND.search(k) and mb(k) in BMASK:
        o, v = BMASK[mb(k)]; a, b = BRAND.findall(o), BRAND.findall(k); t = clean(v[L])
        if len(a) == len(set(a)) and sorted(BRAND.findall(t)) == sorted(a):
            for i, x in enumerate(a): t = t.replace(x, f"\x03{i}\x04")
            c, d = nums(BRAND.sub("", o)), nums(BRAND.sub("", k)); ok = True
            for x, y in zip(c, d):
                if x != y: ok = ok and t.count(x) == 1; t = t.replace(x, y)
            if ok: return re.sub("\x03(\\d+)\x04", lambda m: b[int(m.group(1))], t)
    if kk in PLAIN: o, v = PLAIN[kk]; return match_case(k, o, clean(v[L]))
    for rx, t in RX:
        m = rx.match(k)
        if m:
            g = [tr0(x, L, deep + 1) for x in m.groups()]
            if None not in g: return re.sub(r"\\(\d)", lambda x: g[int(x.group(1)) - 1], t[L])
    if len(k) > 60 and not re.search(r"[.!?]$", k) or k.endswith("…"):
        b = k.rstrip("… .,;")
        for o, v in PREF:
            if o.startswith(b): t = clean(v[L]); n = int(len(t) * len(b) / len(o)); return (t[:n].rsplit(" ", 1)[0] if L == 0 else t[:n]).rstrip(" ,;，；") + "…"
    if deep < 4:
        ps = SPL.split(k)
        if len(ps) > 1:
            o = []
            for i, x in enumerate(ps):
                if i % 2 or not CYR.search(x): o.append(x); continue
                y = x.strip(); t = tr0(y, L, 9)
                if t is None: o = None; break
                o.append(x.replace(y, t))
            if o: return "".join(o)
        if deep < 9 and len(re.findall(r"\. (?=[А-ЯЁA-Z0-9])", k)):   # по предложениям
            ss = re.split(r"(?<=[.!?]) (?=[А-ЯЁA-Z0-9])", k); g = [tr0(x, L, 9) for x in ss]
            if None not in g: return (" " if L == 0 else "").join(g)
    if CTX == "boty":
        r = parts_tr(k, L)
        if not CYR.search(r): return r
    return None
CACHE = {}
def T(k, L):
    c = (k, L, CTX)
    if c not in CACHE: CACHE[c] = tr0(k, L)
    r = CACHE[c]
    if r is None:
        MISS.setdefault(k, set()).add(CUR); MC[L][CUR] += len(k); return k
    TC[L][CUR] += len(k)
    return r
MC, TC = [collections.Counter(), collections.Counter()], [collections.Counter(), collections.Counter()]
def bad(L): return {u for u in MC[L] if MC[L][u] > 0.1 * (MC[L][u] + TC[L][u])}   # больше 10% текста без перевода
BAD = [{"/boty/"}, {"/boty/"}]   # раздел «Инструменты»: в переводах вместо него сразу подбор

def esc(s, q=False): return html.escape(s, quote=q).replace("&#x27;", "'")
def t_attr(v, L):
    s = html.unescape(v); n = norm(s)
    if not CYR.search(n): return v
    a = s[:len(s) - len(s.lstrip())]; b = s[len(s.rstrip()):]
    return esc(a + T(n, L) + b, True)
def t_seg(parts, L):
    k, tags = key_of(parts)
    if not CYR.search(k): return "".join(cnum(p) if not p.startswith("<") else p for p in parts) if re.search(r"\d,\d", k) else "".join(parts)
    lead = " " if parts[0][:1].isspace() else ""; trail = " " if parts[-1][-1:].isspace() else ""
    t = T(k, L); o = []
    for x in re.split(r"(\{\d+\}|<br>)", t):
        if TAG.fullmatch(x): i = int(x[1:-1]); o.append(t_tag(tags[i], L) if i < len(tags) else "")
        elif x == "<br>": o.append(x)
        else: o.append(esc(x))
    return lead + "".join(o) + trail
RATTR = re.compile(r'\b([a-zA-Z-]+)="([^"]*)"')
def t_tag(t, L):
    def f(m):
        a, v = m.group(1).lower(), m.group(2)
        if a in ("href", "src", "poster", "action", "data-src", "data-href"): return f'{m.group(1)}="{link(v, L)}"'
        if a == "srcset": return f'{m.group(1)}="{", ".join(link(x.strip().split(" ")[0], L) + " " + " ".join(x.strip().split(" ")[1:]) for x in v.split(","))}"'
        if a == "style": return f'{m.group(1)}="{css(v)}"'
        if a in ATTRS and CYR.search(html.unescape(v)): return f'{m.group(1)}="{t_attr(v, L)}"'
        if a.startswith("on") and CYR.search(v): return f'{m.group(1)}="{t_js(v, L)}"'
        return m.group(0)
    return RATTR.sub(f, t)
def css(s): return re.sub(r"url\((['\"]?)(?!['\"]?(?:/|#|data:|https?:|%))", r"url(\1/", s)
OKP = [set(), set()]; NAME = ["en", "zh"]; FILES = set()
HUB, PICK = "/boty/", "/boty/podbor-zapchastej/"
def link(v, L):
    if v.startswith(SITE): r = link(v[len(SITE):] or "/", L); return SITE + r
    if v.startswith(("http", "tel:", "mailto:", "#", "data:", "javascript:", "//", "$")) or not v: return v
    p = v if v.startswith("/") else "/" + re.sub(r"^\./", "", v)
    base = re.split(r"[?#]", p)[0]; rest = p[len(base):]; base2 = "/" if base == "/index.html" else base
    if base2 == HUB: base2 = PICK   # в переводах из «Инструментов» есть только подбор
    if base2 in OKP[L]: return f"/{NAME[L]}{base2}{rest}"
    if base2.startswith("/magazin/"): return f"/{NAME[L]}/magazin/"
    if base in JSF: return f"/assets/{NAME[L]}/{os.path.basename(base)}?v={JSV[L].get(base, '1')}"
    return p
JSF = ("/assets/lead.js", "/assets/quiz.js", "/assets/site.js", "/assets/rashodniki/shop.js"); JSV = [{}, {}]
LIT = re.compile(r"'(?:[^'\\\n]|\\.)*'|\"(?:[^\"\\\n]|\\.)*\"|`(?:[^`\\]|\\.)*`|/\*.*?\*/|(?<![:\\'\"])//[^\n]*", re.S)
def t_js(s, L):
    """Строки скрипта: целиком из js.json, иначе по кускам между тегами и подстановками."""
    for k in sorted((k for k in JSD if k.startswith("RAW:")), key=len, reverse=True): s = s.replace(k[4:], JSD[k][L])
    def lit(m):
        x = m.group(0)
        if x[0] == "/": return "" if CYR.search(x) and x.startswith("//") else x if not x.startswith("/*") else ""
        q, b = x[0], x[1:-1]
        b2 = re.sub(r"^(images|assets|articles)/", r"/\1/", b)
        if re.match(r"/(dokumenty|marki|baza-znanij|raboty|service-|works|ceny|boty|biblioteka|magazin|hranenie)[^ ]*$", b) and not b.endswith(".json"): b2 = link(b, L)
        b2 = re.sub(r'((?:href|src)=\\?")([^"$\\<>]+)', lambda m: m.group(1) + link(m.group(2), L), b2)
        if b == "/raboty/": b2 = f"/{NAME[L]}/raboty/"   # адрес карточки собирается в скрипте: '/raboty/' + slug
        if not CYR.search(b2): return q + b2 + q
        if b2 in JSD: return q + JSD[b2][L] + q
        o = []
        for y in re.split(r"(<[^>]*>|\$\{[^}]*\}|\\n|&[a-z]+;)", b2):
            if not CYR.search(y): o.append(y); continue
            if y.startswith("<"): o.append(t_tag(y, L)); continue
            if y.startswith("${"): o.append(t_js(y[2:-1], L).join(["${", "}"])); continue
            n = norm(y); a = y[:len(y) - len(y.lstrip())]; z = y[len(y.rstrip()):]
            o.append(a + (JSD[n][L] if n in JSD else T(n, L)).replace(q, "\\" + q) + z)
        return q + "".join(o) + q
    return LIT.sub(lit, s)
SKIPLD = {"@type", "@context", "telephone", "inLanguage", "email", "vatID", "taxID"}
def t_ld(o, L, key=""):
    if isinstance(o, dict): return {k: (HL[NAME[L]] if k == "inLanguage" else t_ld(v, L, k)) for k, v in o.items()}
    if isinstance(o, list): return [t_ld(v, L, key) for v in o]
    if isinstance(o, str) and key not in SKIPLD:
        if o.startswith(SITE) and not re.search(r"\.(jpg|png|webp|svg|mp4)$", o): return link(o, L)
        if CYR.search(o): return T(norm(o), L)
    return o
def no_hub(o):
    """Хлебные крошки подбора в переводах — без промежуточного раздела «Инструменты»."""
    for x in (o.get("@graph", [o]) if isinstance(o, dict) else o):
        if x.get("@type") == "BreadcrumbList":
            x["itemListElement"] = [i for i in x["itemListElement"] if i.get("item") != SITE + HUB]
            for n, i in enumerate(x["itemListElement"]): i["position"] = n + 1
    return o
RUO = re.compile(r'<(\w+)\b[^>]*\bclass="[^"]*\bru-only\b[^"]*"[^>]*>')
def no_ru(t):
    """Куски с классом ru-only есть только на русском: из переводов убираем целиком."""
    while m := RUO.search(t):
        n = 1
        for x in re.finditer(rf"<(/?){m[1]}\b[^>]*>", t[m.end():]):
            n += -1 if x[1] else 1
            if not n: break
        assert not n, t[m.start():m.start() + 200]
        t = t[:m.start()] + t[m.end() + x.end():]
    return t
def text_fp(d):
    """Отпечаток текста страницы: заголовок и основная часть, как в tools/pages.py. Шапка, контакты и боковая колонка не считаются."""
    m, h = re.search(r"<main.*?</main>", d, re.S), re.search(r"<h1.*?</h1>", d, re.S)
    t = (h.group(0) if h else "") + (m.group(0) if m else LSW.sub("", d[max(d.find("<body"), 0):]))
    t = re.sub(r"<(script|style|noscript|nav|footer)\b.*?</\1>|<aside class=\"side\">.*?</aside>", " ", t, flags=re.S)
    return hashlib.md5(" ".join(html.unescape(re.sub("<[^>]+>", " ", t)).split()).encode()).hexdigest()[:12]
def path(u): return u.lstrip("/") + ("index.html" if u.endswith("/") else "")
WORD = {0: re.compile(r"[a-z0-9][a-z0-9.+-]*"), 1: re.compile(r"[a-z0-9][a-z0-9.+-]*|[\u4e00-\u9fff]+")}
def alts(u):
    a = [("ru", SITE + u)] + [(HL[NAME[L]], f"{SITE}/{NAME[L]}{u}") for L in (0, 1) if u in OKP[L]]
    return "<!--i18n-->" + "".join(f'<link rel="alternate" hreflang="{h}" href="{x}">' for h, x in a) + f'<link rel="alternate" hreflang="x-default" href="{SITE}{u}"><!--/i18n-->'
FL = [("ru", "ru", "Русский"), ("en", "en", "English"), ("zh", "zh-CN", "中文")]
def flags(u, cur):
    o = []
    for f, h, n in FL:
        if f != "ru" and u == HUB: u, back = PICK, u
        else: back = u
        ok = f == "ru" or u in OKP[LANGS[f]]
        x = u if f == "ru" else f"/{f}{u}" if ok else f"/{f}/magazin/" if u.startswith("/magazin/") else f"/{f}/"
        u = back; c = ' class="on" aria-current="true"' if f == cur else ""
        o.append(f'<a href="{x}"{c} lang="{h}" hreflang="{h}" aria-label="{n}" title="{n}"><img src="/assets/flags/{f}.svg" width="30" height="20" alt=""></a>')
    return f'<div class="lang-sw" role="group" aria-label="{dict(ru="Язык сайта / Language", en="Site language", zh="网站语言")[cur]}">\n    ' + "\n    ".join(o) + "\n  </div>"
LSW = re.compile(r'<div class="lang-sw".*?</div>', re.S)
def head(t, u, own):
    t = re.sub(r"<!--i18n-->.*?<!--/i18n-->\n?", "", t, flags=re.S); t = re.sub(r'<link rel="alternate" hreflang[^>]*>\n?', "", t)
    a = alts(u)
    i = t.find("</title>")
    return t[:i + 8] + "\n" + a + t[i + 8:] if i > 0 else t
NOTE = re.compile(r'<span class="mn" tabindex="0">([^<]*)<span class="mn-note"><b>[^<]*</b> — (.*?)</span></span>', re.S)
TOOLCR = f' <span>›</span> <a href="{HUB}">Инструменты</a>'
def page(u, L):
    global CUR, CTX
    CUR = u; CTX = "boty" if u.startswith("/boty/") else "dok" if u.startswith("/dokumenty/") and u != "/dokumenty/" else ""
    doc = SRC[u].replace(TOOLCR, "") if u == PICK else SRC[u]; out = []; td = 0; lg = NAME[L]; notes = []
    def note(m): notes.append(m.group(2)); return f'<i class="mn{len(notes) - 1}">{m.group(1)}</i>'
    if 'class="mn-note"' in doc: doc = NOTE.sub(note, doc)   # всплывающие пояснения терминов переводим отдельно
    for kind, s in split_html(doc):
        if kind == "js":
            if "ld+json" in s[:60]:
                a = re.match(r"<script[^>]*>", s).group(0)
                out.append(a + json.dumps(t_ld(no_hub(json.loads(s[len(a):-9])) if u == PICK else json.loads(s[len(a):-9]), L), ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/") + "</script>")
            else:
                a = re.match(r"<script[^>]*>", s).group(0); out.append(t_tag(a, L) + (t_js(s[len(a):-9], L) if len(s) > len(a) + 9 else "") + "</script>")
        elif kind == "raw":
            if s.startswith("<!--"): out.append("" if CYR.search(s) else s); continue
            if s.startswith("<style"): out.append(css(re.sub(r"/\*.*?\*/", "", s, flags=re.S))); continue
            n = s[:4].lower()
            if CTX == "dok": td = 1 if n.startswith("<td") else 0 if n.startswith("</td") else td
            out.append(t_tag(s, L))
        elif not s.strip(): out.append(s)
        elif td and CTX == "dok":   # названия документов — как в оригинале, переводим только пометки и кнопки
            def small(m):
                x = m.group(2)
                x = re.sub(r"(\d+)\s*стр\.", lambda q: q.group(1) + (" p." if L == 0 else " 页"), x); return m.group(1) + x + m.group(3)
            r = re.sub(r"(<small>)(.*?)(</small>)", small, s)
            for w in ("На сайте производителя", "Запросить"): r = r.replace(w, T(w, L))
            out.append("".join(t_tag(x, L) if x.startswith("<") else x for x in re.split(r"(<[^>]+>)", r)))
        else:
            for q, x in pieces(s): out.append(x if q == "raw" and not x.strip().startswith("<") else "".join(t_tag(y, L) if y.startswith("<") else y for y in re.split(r"(<[^>]+>)", x)) if q == "raw" else t_seg(x, L))
    t = "".join(out)
    if notes: t = re.sub(r'<i class="mn(\d+)">(.*?)</i>', lambda m: f'<span class="mn" tabindex="0">{m.group(2)}<span class="mn-note"><b>{m.group(2)}</b> — {esc(T(norm(html.unescape(notes[int(m.group(1))])), L))}</span></span>', t, flags=re.S)
    t = re.sub(r'<html\b[^>]*>', f'<html lang="{HL[lg]}">', t, count=1)
    t = re.sub(r'<meta property="og:locale"[^>]*>', f'<meta property="og:locale" content="{"en_US" if L == 0 else "zh_CN"}">', t)
    t = re.sub(r'(<link rel="canonical" href=")[^"]*', lambda m: m.group(1) + f"{SITE}/{lg}{u}", t)
    t = re.sub(r'(<meta property="og:url" content=")[^"]*', lambda m: m.group(1) + f"{SITE}/{lg}{u}", t)
    t = LSW.sub(lambda m: flags(u, lg), t, count=1); t = head(t, u, lg)
    t = t.replace("yandex.ru/map-widget/v1/?", "yandex.com/map-widget/v1/?lang=en_US&").replace("https://yandex.ru/maps/", "https://yandex.com/maps/")
    if u == "/biblioteka/": t = lib_index(t, L)
    if L == 0: t = t.replace("&nbsp;₽", " ₽")
    if "/assets/pages.css" in t or 1: t = t.replace("</head>", '<link rel="stylesheet" href="/assets/i18n.css?v=1"></head>', 1) if "</head>" in t else t.replace("<body", '<link rel="stylesheet" href="/assets/i18n.css?v=1">\n<body', 1)
    return t
STOP = set("that this with from have will when they then than there which what your more only must into also each does after before where some been were them their these those very over such about between other because".split())
def lib_index(t, L):
    """Слова для поиска по библиотеке — из переведённых карточек и самих статей."""
    def card(m):
        c = m.group(0); h = re.search(r'href="([^"]+)"', c).group(1); title = html.unescape(re.sub("<[^>]+>", "", re.search(r"<b>(.*?)</b>", c, re.S).group(1)))
        txt = html.unescape(re.sub("<[^>]+>", " ", c)); u = re.sub(r"^/(en|zh)", "", h)
        if u in BODY[L]: txt += " " + " ".join(html.unescape(re.sub("<[^>]+>", " ", x)) for x in re.findall(r"<h[23][^>]*>(.*?)</h[23]>", BODY[L][u], re.S))
        if u in BODY[L]:   # слова, которые встречаются в статье не раз
            b = re.search(r"<article.*?</article>", BODY[L][u], re.S); b = html.unescape(re.sub("<[^>]+>", " ", re.sub(r"<(script|style).*?</\1>", "", b.group(0), flags=re.S))).lower() if b else ""
            n = collections.Counter(re.findall("[a-z0-9]{4,}", b) if L == 0 else re.findall("[a-z0-9]{3,}", b)); txt += " " + " ".join(w for w, q in n.items() if q > 1 and w not in STOP)
            if L: txt += " " + " ".join(w for w in dict.fromkeys(re.findall("[\u4e00-\u9fff]{2,8}", b)))
        w = list(dict.fromkeys(WORD[L].findall(txt.lower())))
        c = re.sub(r'data-q="[^"]*"', lambda q: f'data-q="{esc(" ".join(w), True)}"', c, count=1)
        return re.sub(r'data-title="[^"]*"', lambda q: f'data-title="{esc(title.lower(), True)}"', c, count=1)
    return re.sub(r'<a class="lc[^>]*>.*?</a>', card, t, flags=re.S)
def t_json(o, L):
    if isinstance(o, dict): return {k: t_json(v, L) for k, v in o.items()}
    if isinstance(o, list): return [t_json(v, L) for v in o]
    if isinstance(o, str):
        if re.match(r"(images|assets|articles)/", o): return "/" + o
        if CYR.search(o) and not re.search(r"\.(jpe?g|png|webp|mp4)$", o): return T(norm(o), L)
    return o

urls = [u.replace(SITE, "") for u in re.findall("<loc>(.*?)</loc>", open("sitemap.xml", encoding="utf-8").read())]
RU = [u for u in urls if not re.match("/(en|zh)/", u)]
PAGES = [u for u in RU if not u.startswith(("/magazin/", "/kody-oshibok/"))]   # коды ошибок — только на русском
SRC = {u: open(path(u), encoding="utf-8").read() for u in PAGES}
for u in PAGES: SRC[u] = no_ru(re.sub(r"<!--i18n-->.*?<!--/i18n-->\n?", "", SRC[u], flags=re.S))
BODY = [{}, {}]
def main():
    global CUR
    # 1) проверка полноты
    for L in (0, 1):
        OKP[L] = set(PAGES) | {"/magazin/"}
        for u in PAGES: page(u, L)
    for L in (0, 1): BAD[L] |= bad(L); OKP[L] = (set(PAGES) - BAD[L]) | {"/magazin/"}
    left = {k: v for k, v in MISS.items() if v - BAD[0]}
    if "--report" in sys.argv:
        print("страниц", len(PAGES), "полных en", len(OKP[0]) - 1, "zh", len(OKP[1]) - 1, "| нет перевода:", len(MISS))
        c = collections.Counter(u.split("/")[1] for u in BAD[0]); print(dict(c))
        json.dump([[k, sorted(v)] for k, v in MISS.items()], open("/tmp/miss.json", "w"), ensure_ascii=False); return
    for lg in NAME: shutil.rmtree(lg, ignore_errors=True); os.makedirs(lg)
    # 2) скрипты и данные
    for L, lg in enumerate(NAME):
        shutil.rmtree(f"assets/{lg}", ignore_errors=True); os.makedirs(f"assets/{lg}")
        for f in JSF:
            CUR = f; s = open(f[1:], encoding="utf-8").read(); cat = re.search(r"var CAT = \[.*?\];", s)
            if cat: s = s.replace(cat.group(0), "/*CAT*/0;")
            s = t_js(s.replace("/*CAT*/0;", "`@CAT@`;"), L).replace("`@CAT@`;", cat.group(0) if cat else "")
            if f.endswith("shop.js"): s = boty_js(s, L)
            open(f"assets/{lg}/{os.path.basename(f)}", "w", encoding="utf-8").write(s); JSV[L][f] = hashlib.md5(s.encode()).hexdigest()[:6]
            if CYR.search(re.sub(r"[^\n]*(parts|PRX)[^\n]*", "", s)): print("кириллица в", lg, f, set(re.findall("[А-Яа-яЁё ]{3,}", s)) if "shop" not in f else "")
        for f in ("projects.json",):
            CUR = f; json.dump(t_json(json.load(open(f, encoding="utf-8")), L), open(f"{lg}/{f}", "w", encoding="utf-8"), ensure_ascii=False, indent=0)
    # 3) страницы
    for L, lg in enumerate(NAME):
        for u in sorted(OKP[L] - {"/magazin/"}, key=lambda x: x == "/biblioteka/"):
            t = page(u, L); BODY[L][u] = t; p = f"{lg}/{path(u)}"; os.makedirs(os.path.dirname(p), exist_ok=True); open(p, "w", encoding="utf-8").write(t)
        t = shop.build(BODY[L]["/ceny/"], L); t = LSW.sub(lambda m: flags("/magazin/", lg), t, count=1); t = head(t, "/magazin/", lg)
        os.makedirs(f"{lg}/magazin", exist_ok=True); open(f"{lg}/magazin/index.html", "w", encoding="utf-8").write(t)
        open(f"{lg}/boty/index.html", "w", encoding="utf-8").write(f'''<!DOCTYPE html>
<html lang="{HL[lg]}"><head><meta charset="UTF-8"><meta name="robots" content="noindex"><title>{T("Подбор запчастей", L)}</title><link rel="canonical" href="{SITE}/{lg}{PICK}">
<meta http-equiv="refresh" content="0; url=/{lg}{PICK}"><script>location.replace("/{lg}{PICK}" + location.hash)</script></head>
<body><p><a href="/{lg}{PICK}">{T("Подбор запчастей", L)}</a></p></body></html>
''')
    # 4) русские страницы: ссылки на переводы и флажки
    for u in RU:
        f = path(u); t = open(f, encoding="utf-8").read()
        n = head(LSW.sub(lambda m: flags(u, "ru"), t, count=1), u, "ru")
        if n != t: open(f, "w", encoding="utf-8").write(n)
    # 5) карта сайта
    s = open("sitemap.xml", encoding="utf-8").read(); s = re.sub(r"  <url><loc>" + SITE + r"/(en|zh)/.*?</url>\n", "", s)
    add = []
    # даты изменения текста переводов — в tools/dates.json: по ним .github/scripts/indexnow.py сообщает поисковикам о страницах
    DF = "tools/dates.json"; D8 = json.load(open(DF, encoding="utf-8")); today = datetime.date.today().isoformat(); live = set()
    def mod(u):
        fp = text_fp(open(path(u), encoding="utf-8").read()); old = D8.get(u); live.add(u)
        if not old or old[0] != fp: D8[u] = [fp, old[1] if old else today, today]
        return f"<lastmod>{D8[u][2]}</lastmod>"
    for m in re.finditer(r"  <url><loc>" + SITE + r"([^<]*)</loc>(<lastmod>[^<]*</lastmod>)", s):
        for L, lg in enumerate(NAME):
            if m.group(1) in OKP[L]: add.append(f"  <url><loc>{SITE}/{lg}{m.group(1)}</loc>{mod(f"/{lg}{m.group(1)}")}<priority>0.5</priority></url>\n")
    open("sitemap.xml", "w", encoding="utf-8").write(s.replace("</urlset>", "".join(add) + "</urlset>"))
    json.dump({k: D8[k] for k in sorted(D8) if k in live or not re.match("/(en|zh)/", k)}, open(DF, "w", encoding="utf-8"), ensure_ascii=False, indent=0)
    print("i18n: en", len(OKP[0]), "zh", len(OKP[1]), "| без перевода:", sorted(BAD[0] | BAD[1])[:20], "| фраз без перевода на опубликованных страницах:", len(left))
    for k in list(left): print("  нет в tm.json:", k)
def boty_js(s, L):
    """Подбор расходников: данные общие с русской версией, перевод деталей — словарём на странице."""
    d = {k: v[L] for k, v in PARTS.items()}
    j = "var PD=" + json.dumps(d, ensure_ascii=False, separators=(",", ":")) + ";\n" \
        "var PRX=new RegExp('(^|[^А-Яа-яЁё])('+Object.keys(PD).sort(function(a,b){return b.length-a.length}).map(function(x){return x.replace(/[.*+?^${}()|[\\]\\\\\\/]/g,'\\\\$&')}).join('|')+')(?![А-Яа-яЁё])','gi');\n" \
        "function PT(s){if(!/[А-Яа-яЁё]/.test(s))return s;var r=s;for(var i=0;i<2;i++)r=r.replace(PRX,function(m,a,w){var t=PD[w.toLowerCase()];if(t==null)return m;" + ("if(w.charAt(0)!==w.charAt(0).toLowerCase())t=t.charAt(0).toUpperCase()+t.slice(1);" if L == 0 else "") + "return a+t;});" + ("r=r.replace(/([\\u4e00-\\u9fff]) (?=[\\u4e00-\\u9fff])/g,'$1');" if L else "") + "return r.replace(/  +/g,' ').replace(/ ([,.;)])/g,'$1');}\n"
    j += "var PC={},PT0=PT;PT=function(s){s=s==null?'':String(s);return PC[s]||(PC[s]=PT0(s))};\n"
    for a, b in (("(function () {\n", "(function () {\n" + j), ("return String(s == null ? '' : s)", "return PT(s)"), ("sn: e.sn, date", "sn: PT(e.sn), date"), ("title: title, sn", "title: PT(title), sn"),
                 ("return p[0] + ' ' + p[1]; }),", "return PT(p[0]) + ' ' + p[1]; }),"), ("return src[i][0]; })", "return PT(src[i][0]); })")):
        if a not in s: print("ВНИМАНИЕ: shop.js изменился, нет строки", a[:50]); continue
        s = s.replace(a, b, 1)
    return s
if __name__ == "__main__": main()
