# -*- coding: utf-8 -*-
"""Сборка поисковых страниц remontkaterov.ru:
  raboty/<slug>.html       — страница каждой работы из projects.json
  marki/<slug>.html        — ремонт и ТО по маркам (тексты в brands_content.py)
  baza-znanij/<slug>.html  — статьи (HTML из tools/articles/)
  dokumenty/...            — каталог документов из tools/docs_registry.json
  sitemap.xml
Запуск из корня репозитория:  python3 tools/pages.py
"""
import hashlib
import os, re, json, html, sys, datetime, collections, urllib.parse
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import brands_content as B
import works_text as WT
import kody

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = "https://remontkaterov.ru"
PHONE, PHONE_TXT = "+79217727177", "+7 921 772-71-77"
TODAY = datetime.date.today().isoformat()
e = html.escape
os.chdir(ROOT)

METRIKA = """<script>(function(m,e,t,r,i,k,a){m[i]=m[i]||function(){(m[i].a=m[i].a||[]).push(arguments)};m[i].l=1*new Date();for(var j=0;j<document.scripts.length;j++){if(document.scripts[j].src===r){return;}}k=e.createElement(t),a=e.getElementsByTagName(t)[0],k.async=1,k.src=r,a.parentNode.insertBefore(k,a)})(window,document,'script','https://mc.yandex.ru/metrika/tag.js?id=109135905','ym');ym(109135905,'init',{ssr:true,webvisor:true,clickmap:true,referrer:document.referrer,url:location.href,accurateTrackBounce:true,trackLinks:true});</script><noscript><div><img src="https://mc.yandex.ru/watch/109135905" style="position:absolute;left:-9999px" alt=""></div></noscript>"""

PHONE_SVG = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M6.6 10.8a15.1 15.1 0 0 0 6.6 6.6l2.2-2.2a1 1 0 0 1 1-.25 11.4 11.4 0 0 0 3.6.57 1 1 0 0 1 1 1V20a1 1 0 0 1-1 1A17 17 0 0 1 3 4a1 1 0 0 1 1-1h3.5a1 1 0 0 1 1 1c0 1.25.2 2.45.57 3.57a1 1 0 0 1-.25 1z"/></svg>'

ORG_ID = SITE + "/#business"   # то же описание, что на главной (index.html)
ORG = {"@type": "LocalBusiness", "@id": ORG_ID, "name": "Маньяна Менеджмент", "alternateName": "remontkaterov.ru",
       "legalName": "ООО «Маньяна Менеджмент»", "url": SITE + "/", "logo": SITE + "/logo.jpg", "image": SITE + "/images/v4/og.jpg",
       "telephone": PHONE_TXT, "email": "info@mmgmt.ru",
       "address": {"@type": "PostalAddress", "streetAddress": "проспект Крузенштерна, 18, пассажирский порт «Морской фасад»", "addressLocality": "Санкт-Петербург", "addressRegion": "Санкт-Петербург", "addressCountry": "RU"},
       "geo": {"@type": "GeoCoordinates", "latitude": 59.944534, "longitude": 30.178689}, "hasMap": "https://yandex.ru/maps/?pt=30.178689,59.944534&z=17&l=map",
       "department": {"@id": SITE + "/#primorskoe"}}   # второй филиал описан на главной

SITEMAP = []  # (path, priority)


# ─── Даты страниц ───
# tools/dates.json: адрес → [отпечаток текста, дата создания, дата последнего изменения текста].
# Дата меняется, только когда меняется сам текст, а не шапка, подвал или версии стилей.
DATES_FILE = "tools/dates.json"
DATES = json.load(open(DATES_FILE, encoding="utf-8")) if os.path.exists(DATES_FILE) else {}
def text_print(doc):
    m = re.search(r"<main.*?</main>", doc, re.S)
    t = m.group(0) if m else doc[doc.find("<body"):]
    h = re.search(r"<h1.*?</h1>", doc, re.S)
    t = (h.group(0) if h else "") + t
    t = re.sub(r"<(script|style|noscript|nav|footer)\b.*?</\1>|<aside class=\"side\">.*?</aside>", " ", t, flags=re.S)
    t = re.sub(r'<p class="updated[^"]*">.*?</p>', " ", t, flags=re.S)
    return hashlib.md5(re.sub(r"\s+", "", re.sub(r"<[^>]+>", "", t)).encode()).hexdigest()[:12]
def touch(path, doc):
    path = re.sub(r"index\.html$", "", path)
    fp, old = text_print(doc), DATES.get(path)
    if not old: DATES[path] = [fp, TODAY, TODAY]
    elif old[0] != fp: DATES[path] = [fp, old[1], TODAY]
    return DATES[path]
def art_dates(path):
    d = DATES.get(path, [None, TODAY, TODAY])
    return {"datePublished": d[1], "dateModified": d[2]}
def ru_date(iso): return datetime.date.fromisoformat(iso).strftime("%d.%m.%Y")


def ld(*objs):
    return "".join('<script type="application/ld+json">%s</script>' % json.dumps(dict({"@context": "https://schema.org"}, **o), ensure_ascii=False) for o in objs)


def crumbs(items):
    nav = '<div class="crumbs" role="navigation" aria-label="Навигация"><a href="/">Главная</a>' + "".join(
        f' <span>›</span> <a href="{p}">{e(n)}</a>' if p else f' <span>›</span> <span>{e(n)}</span>' for n, p in items) + '</div>'
    data = {"@type": "BreadcrumbList", "itemListElement": [{"@type": "ListItem", "position": 1, "name": "Главная", "item": SITE + "/"}] +
            [{"@type": "ListItem", "position": i + 2, "name": n, **({"item": SITE + p} if p else {})} for i, (n, p) in enumerate(items)]}
    return nav, data


SITE_NAV = open("tools/site_nav.html", encoding="utf-8").read()
SITE_FOOTER = open('tools/site_footer.html', encoding='utf-8').read()
SITE_MODALS = open("tools/site_modals.html", encoding="utf-8").read()
PARTNERS = SITE_FOOTER[SITE_FOOTER.index('<div class="partners-bar">'):]; SITE_FOOTER = SITE_FOOTER.replace(PARTNERS, "")
SECTIONS = [("/boty/", "Инструменты", "/boty/"), ("/raboty/", "Наши работы", "/works.html"), ("/biblioteka/", "Библиотека", "/biblioteka/"), ("/baza-znanij/", "Библиотека", "/biblioteka/"),
            ("/dokumenty/", "Документация", "/biblioteka/"), ("/magazin/", "Магазин", "/magazin/"), ("/marki/", "Марки", None), ("/ceny/", "Цены", "/ceny/"), ("/hranenie/", "Услуги", None), ("/termousadochnaya-plenka/", "Услуги", None), ("/poshiv-tentov-i-chehlov/", "Услуги", None), ("/podbor-personala/", "Услуги", None), ("/organizaciyam/", "Организациям", None), ("/politika/", "Документы", None), ("/soglasie/", "Документы", None), ("/remont-lodochnyh-motorov/", "Услуги", None), ("/obsluzhivanie-lodochnyh-motorov/", "Услуги", None), ("/svarka-alyuminievyh-katerov/", "Услуги", None), ("/pokraska-alyuminievyh-katerov/", "Услуги", None), ("/peskostruj-korpusa/", "Услуги", None), ("/remont-webasto/", "Услуги", None), ("/kody-oshibok/", "Инструменты", "/boty/")]
def hero_split(body):
    m = re.search(r"<h1>(.*?)</h1>", body, re.S)
    if not m: return None, None, None, body
    tag = None
    mt = None
    for mt in re.finditer(r'<(?:p|span) class="tag">(.*?)</(?:p|span)>', body[:m.start()], re.S): pass
    if mt and m.start() - mt.end() < 40:
        tag = mt.group(1); body = body[:mt.start()] + body[mt.end():]
        m = re.search(r"<h1>(.*?)</h1>", body, re.S)
    h1 = m.group(1); body = body[:m.start()] + body[m.end():]
    lead = None
    m2 = re.search(r'<p class="lead">(.*?)</p>', body, re.S)
    if m2 and m2.start() - m.start() < 400:
        lead = m2.group(1); body = body[:m2.start()] + body[m2.end():]
    return h1, lead, tag, body
def nt(tag): return tag if tag == "ТО" else tag.capitalize()   # «МЕХАНИКА» → «Механика»

# Фото под заголовком на страницах услуг: только снимки своих работ
PHOTO = {"/service-diagnostika.html": ("diag", "Замер компрессии на судовом двигателе"), "/service-mechanika.html": ("motor", "Маховик и ролики мотора Mercury Verado"),
         "/service-elektrika.html": ("elec", "Щит управления дизель-генератора"), "/service-korpus.html": ("hull", "Набор корпуса изнутри, вварены новые листы"),
         "/service-zapchasti.html": ("parts", "Топливные фильтры Volvo Penta"), "/remont-lodochnyh-motorov/": ("w2", "Головка блока Yamaha 300 на верстаке"),
         "/obsluzhivanie-lodochnyh-motorov/": ("motor", "Маховик и ролики мотора Mercury Verado"), "/svarka-alyuminievyh-katerov/": ("weld", "Вваренный лист в алюминиевом корпусе"),
         "/pokraska-alyuminievyh-katerov/": ("paint", "Алюминиевый катер после покраски в ангаре"), "/peskostruj-korpusa/": ("metal", "Алюминиевый катер до покраски, голый металл"),
         "/hranenie/": ("storage", "Катер на прицепе, упакованный в термоусадочную плёнку"), "/organizaciyam/": ("d6", "Два двигателя Volvo Penta D6 в моторном отсеке")}
CALL = f"""<section class="call" id="kontakty">
<img src="/images/v4/night.webp" alt="" loading="lazy" width="992" height="992">
<div class="wrap call-in"><div class="call-b">
  <h2 class="h-xl">Расскажите, что с&nbsp;судном</h2>
  <p>Напишите тип судна, марку мотора и что случилось. Фото и видео можно прикрепить прямо в чате.</p>
  <a class="call-phone" href="tel:{PHONE}">{PHONE_TXT}</a>
  <a class="call-mail" href="mailto:info@mmgmt.ru">info@mmgmt.ru</a>
  <!--form-->
  <div class="call-pl">
    <div><b>Порт «Морской фасад»</b><span>Проспект Крузенштерна, 18</span><span>Мастерская и хранение</span><span class="pl-l"><a href="https://yandex.ru/maps/?pt=30.178689,59.944534&z=17&l=map" target="_blank" rel="noopener">Яндекс Карты</a><a href="https://2gis.ru/spb/firm/70000001111131394" target="_blank" rel="noopener">2ГИС</a></span></div>
    <div><b>Посёлок Лисий Нос</b><span>Приморское шоссе, 140, лит. АХ</span><span>Хранение, подъём краном, все работы</span><span class="pl-l"><a href="https://yandex.ru/maps/org/remont_katerov_ru/192773985219/" target="_blank" rel="noopener">Яндекс Карты</a><a href="https://2gis.ru/spb/firm/70000001110960431" target="_blank" rel="noopener">2ГИС</a></span></div>
  </div>
  <p class="small">Работаем с 9:00 до 18:00. Часто бываем на выездах, поэтому звоните заранее.</p>
  <p class="small">Обслуживаем частных владельцев и <a href="/organizaciyam/">организации</a>, участвуем в закупках по 44&#8209;ФЗ и 223&#8209;ФЗ.</p>
</div></div>
</section>"""

def side_col(items, form):
    """Правая колонка: содержание и телефон. form — id формы на этой же странице, без неё ведём в контакты."""
    only = ' class="ru-only"'
    nav = "".join(f'<li{only if ru else ""}><a href="#{i}">{e(html.unescape(t))}</a></li>' for i, t, ru in items)
    return f'''<aside class="side">{f'<nav aria-label="Содержание"><b>На странице</b><ul>{nav}</ul></nav>' if len(items) > 2 else ""}
<div class="side-c"><b>Позвоните или напишите</b><a class="side-t" href="tel:{PHONE}">{PHONE_TXT}</a><span>с 9:00 до 18:00</span><a class="btn" href="#{form or "kontakty"}">Оставить заявку</a></div></aside>'''
def mark_h2(body):
    """Даёт разделам id и возвращает (страница, список разделов)."""
    items = []; ru = [m.span() for m in re.finditer(r'<section class="[^"]*ru-only[^"]*">.*?</section>', body, re.S)]   # эти разделы есть только на русском
    def mark(h):
        attrs, inner = h.group(1), h.group(2); t = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", inner)).strip()
        if not t: return h.group(0)
        i = re.search(r'id="([^"]+)"', attrs); i = i.group(1) if i else f"p{len(items) + 1}"
        items.append((i, t, any(a <= h.start() < b for a, b in ru))); return f"<h2{attrs if 'id=' in attrs else attrs + f' id=\"{i}\"'}>{inner}</h2>"
    return re.sub(r"<h2([^>]*)>(.*?)</h2>", mark, body, flags=re.S), items
def form_id(body):
    m = re.search(r'<div (?:id="([^"]+)" )?class="lead-form"', body)
    if not m: return body, None
    return (body, m.group(1)) if m.group(1) else (body.replace('<div class="lead-form"', '<div id="forma" class="lead-form"', 1), "forma")
def side(body):
    """Правая колонка на текстовых страницах. Не нужна там, где справа уже есть своё: таблицы, магазин, библиотека, коды."""
    m = re.search(r'<article class="text(?: [^"]*)?">', body)
    if not m or re.search(r'class="text[^"]*(?:wide|has-notes)|class="(?:rash|kb|shop-layout|shop-item|tl)\b', body): return body
    body, items = mark_h2(body)
    if len(items) < 3 and 'class="lead-form"' not in body: return body   # короткая страница без заявки — без колонки; с заявкой — только телефон и кнопка
    body, form = form_id(body); k = body.rindex("</article>") + 10
    return body[:m.start()] + '<div class="cols">' + body[m.start():k] + side_col(items, form) + "</div>" + body[k:]
def page(path, title, desc, body, jsonld=(), image=None, noindex=False, priority="0.6", home=False, head="", acts="", form="", adds=""):
    canon = SITE + re.sub(r"index\.html$", "", path)   # адрес раздела — без index.html, как в sitemap и ссылках
    og = f'<meta property="og:image" content="{SITE}/{image or "images/v4/og.jpg"}">'
    sec = next((x for x in SECTIONS if path.startswith(x[0])), ("", "", None))
    navh = SITE_NAV
    if path == "/works.html": sec = ("", "", "/works.html")
    if sec[2]: navh = navh.replace(f'<li><a href="{sec[2]}">', f'<li><a href="{sec[2]}" class="active">', 1)
    hero = ""
    if not home:
        h1, lead, tag, body = hero_split(body)
        cr = re.search(r'<div class="crumbs".*?</div>', body, re.S)
        if cr: body = body.replace(cr.group(0), "", 1)
        h1 = re.sub(r"</?(?:em|span)\b[^>]*>", "", h1 or e(title)); n = len(re.sub(r"<[^>]+>", "", h1))
        hero = f'''<div class="ph wrap{"" if n <= 34 else " ph-m" if n <= 62 else " ph-s"}">
  {cr.group(0) if cr else ""}
  <h1>{h1}</h1>
  {f'<p class="lead">{lead}</p>' if lead else ""}
  {f'<div class="ph-acts">{acts}</div>' if acts else ""}
</div>'''
        ph = PHOTO.get(re.sub(r"index\.html$", "", path))
        if ph: hero = f'<div class="ph2">{hero}<div class="ph-img"><img src="/images/v4/h-{ph[0]}.webp" alt="{ph[1]}"></div></div>'
        # цена без цифр («по договорённости», «по смете») — обычным начертанием, чтобы не спорила с настоящими ценами
        body = re.sub(r'<table class="price-tbl[^"]*">.*?</table>', lambda t: re.sub(r"<td>(?:<b>)?([^<\d]+)(?:</b>)?</td></tr>", r'<td class="pd">\1</td></tr>', t.group(0)), body, flags=re.S)
        body = side(body)
        body = f'<main id="main">\n{body}\n</main>'
    has_form = 'class="lead-form"' in body
    call = CALL.replace("<!--form-->", form or ("" if has_form else f'<div class="lead-form" data-type="page" data-topic="{e(re.sub("<[^>]+>", "", h1 if not home else "Главная"))}"></div>'))
    if adds: call = call.replace("<p>Напишите тип судна, марку мотора и что случилось. Фото и видео можно прикрепить прямо в чате.</p>", f"<p>{e(adds)}</p>")
    if home: call = call.replace('id="kontakty"', 'id="zayavka"')
    doc = f"""<!DOCTYPE html>
<html lang="ru">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
<link rel="canonical" href="{canon}">
{'<meta name="robots" content="noindex">' if noindex else ''}{head}
<meta property="og:type" content="website"><meta property="og:title" content="{e(title)}"><meta property="og:description" content="{e(desc)}"><meta property="og:url" content="{canon}">{og}
<link rel="icon" type="image/png" sizes="96x96" href="/favicon-96x96.png"><link rel="icon" type="image/svg+xml" href="/favicon.svg"><link rel="apple-touch-icon" href="/apple-touch-icon.png">
<link rel="preload" href="/assets/fonts/noto-serif-display-cyrillic-300-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="/assets/site.css?v=14">
<link rel="stylesheet" href="/assets/pages.css?v=67">
{ld(*jsonld)}
{METRIKA}
</head>
<body class="{"home" if home else "gen"}">
{navh}
{hero}
{body}
{PARTNERS}
{call}
{SITE_FOOTER}
{SITE_MODALS}
<script src="/assets/site.js?v=12"></script>
<script src="/assets/lead.js?v=10" defer></script>
</body>
</html>
"""
    if not noindex:
        was = DATES.get(re.sub(r"index\.html$", "", path), [None, TODAY, TODAY])[1:]
        now = touch(path, doc)[1:]
        if was != now:   # текст изменился — обновляем даты и в самой странице
            doc = doc.replace(f'"dateModified": "{was[1]}"', f'"dateModified": "{now[1]}"').replace(f"Обновлено {ru_date(was[1])}", f"Обновлено {ru_date(now[1])}")
    out = path.lstrip("/")
    os.makedirs(os.path.dirname(out) or ".", exist_ok=True)
    open(out, "w", encoding="utf-8").write(doc)
    if not noindex:
        SITEMAP.append(("/" if path == "/index.html" else path, priority))


def render_blocks(blocks):
    out = []
    for kind, val in blocks:
        if kind == "ul":
            out.append("<ul>" + "".join(f"<li>{e(x)}</li>" for x in val) + "</ul>")
        elif kind == "praw":
            out.append(f"<p>{val}</p>")
        else:
            out.append(f"<{kind}>{e(val)}</{kind}>")
    return "\n".join(out)


# ─── Транслитерация для адресов ───
TR = dict(zip("абвгдеёжзийклмнопрстуфхцчшщъыьэюя", ["a","b","v","g","d","e","e","zh","z","i","j","k","l","m","n","o","p","r","s","t","u","f","h","c","ch","sh","shch","","y","","e","yu","ya"]))
def slugify(s):
    s = "".join(TR.get(c, c) for c in s.lower())
    s = re.sub(r"[^a-z0-9]+", "-", s).strip("-")
    return re.sub(r"-{2,}", "-", s)[:70].strip("-")


PR = json.load(open("tools/prices.json", encoding="utf-8"))
PR_UPD = datetime.date.fromisoformat(PR["updated"]).strftime("%d.%m.%Y")
def money(n): return f"{n:,}".replace(",", " ") + " ₽"
def class_table():
    rows = "".join(f"<tr><td>{c['ru']}</td><td>от {money(c['to'])}</td><td>от {money(c['kons'])}</td><td>от {money(c['raskons'])}</td></tr>" for c in PR["classes"])
    return ('<div class="tbl"><table class="price-tbl price-cls"><tr><th>Мотор</th><th>ТО</th><th>Консервация</th><th>Расконсервация</th></tr>'
            + rows + f'</table></div><p class="muted">Цены за работу по одному мотору, на {PR_UPD}. Масла, фильтры, крыльчатки и другие запчасти — отдельно, по факту. Для двух моторов работа считается по каждому.</p>')

# отзывы: один список на все страницы — tools/reviews.json
RV = json.load(open("tools/reviews.json", encoding="utf-8"))
RV_CARDS = "".join(f'<a class="rv-card" href="{RV["url"]}" target="_blank" rel="noopener"><span class="rv-stars">★★★★★</span><span class="rv-q">{e(x["text"])}</span><span class="rv-by"><b>{e(x["name"])}</b> · Яндекс Карты</span></a>' for x in RV["items"])
RV_BLOCK = f'<section class="rv"><h2>Отзывы клиентов</h2><p class="rv-sum">Отзывы наших клиентов на Яндекс Картах. <a href="{RV["url"]}" target="_blank" rel="noopener">Все отзывы и оставить свой →</a></p><div class="rv-grid">{RV_CARDS}</div></section>\n'
REVIEWS = RV_BLOCK.replace('class="rv"', 'class="rv rv-inl"')
# ═══ 1. Работы ═══
def facts(p):
    if not p.get("term"): return ""
    return (f'<div class="work-facts"><div><span>Срок</span><b>{e(p["term"])}</b></div><div><span>Стоимость работ</span><b>{e(p["price"])}</b></div>'
            '<div><span>Запчасти</span><b>по факту, отдельно</b></div></div><p class="muted">Срок и цена — ориентир для похожей задачи. Точную смету даём после диагностики.</p>')
LB_JS = """<div class="lb" id="lb" hidden><button class="lb-x" aria-label="Закрыть">✕</button><button class="lb-p" aria-label="Назад">‹</button><div class="lb-stage"></div><button class="lb-n" aria-label="Вперёд">›</button><div class="lb-c"></div></div>
<script>
(function(){
  var items=[].slice.call(document.querySelectorAll('.gallery figure')); if(!items.length) return;
  var lb=document.getElementById('lb'), st=lb.querySelector('.lb-stage'), cnt=lb.querySelector('.lb-c'), i=0, x0=null;
  function show(k){ i=(k+items.length)%items.length; var src=items[i].querySelector('img,video'); st.innerHTML='';
    var el; if(src.tagName==='VIDEO'){ el=document.createElement('video'); el.src=src.currentSrc||src.src; el.controls=true; el.autoplay=true; el.playsInline=true; }
    else { el=document.createElement('img'); el.src=src.currentSrc||src.src; el.alt=src.alt; }
    st.appendChild(el); cnt.textContent=(i+1)+' / '+items.length; }
  function open(k){ items.forEach(function(f){var v=f.querySelector('video'); if(v) v.pause();}); lb.hidden=false; document.body.style.overflow='hidden'; show(k); }
  function close(){ lb.hidden=true; st.innerHTML=''; document.body.style.overflow=''; }
  items.forEach(function(f,k){ f.addEventListener('click',function(ev){ ev.preventDefault(); open(k); }); });
  lb.querySelector('.lb-x').onclick=close; lb.querySelector('.lb-p').onclick=function(){show(i-1)}; lb.querySelector('.lb-n').onclick=function(){show(i+1)};
  lb.addEventListener('click',function(ev){ if(ev.target===lb||ev.target===st) close(); });
  document.addEventListener('keydown',function(ev){ if(lb.hidden) return; if(ev.key==='Escape') close(); if(ev.key==='ArrowLeft') show(i-1); if(ev.key==='ArrowRight') show(i+1); });
  lb.addEventListener('touchstart',function(ev){x0=ev.touches[0].clientX},{passive:true});
  lb.addEventListener('touchend',function(ev){ if(x0===null) return; var dx=ev.changedTouches[0].clientX-x0; if(Math.abs(dx)>50) show(i+(dx<0?1:-1)); x0=null; });
  if(items.length<2){ lb.querySelector('.lb-p').style.display='none'; lb.querySelector('.lb-n').style.display='none'; }
})();
</script>"""

TAG_SERVICE = {"МЕХАНИКА": ("/service-mechanika.html", "Ремонт лодочных моторов и двигателей"), "ТО": ("/service-mechanika.html", "Техническое обслуживание двигателей"),
               "ЭЛЕКТРИКА": ("/service-elektrika.html", "Ремонт судовой электрики"), "КОРПУС": ("/service-korpus.html", "Ремонт корпуса катеров и яхт"),
               "ДИАГНОСТИКА": ("/service-diagnostika.html", "Диагностика катеров и яхт"), "ЗАПЧАСТИ": ("/service-zapchasti.html", "Запчасти для лодочных моторов"),
               "СИСТЕМЫ": ("/service-mechanika.html", "Ремонт судовых систем")}
VIDEO = re.compile(r"\.(mp4|webm|mov|ogg)$", re.I)

def thumb(q):
    """Обложка работы: снимок в общем тоне (tools/foto_ton.py), если его нет — обычная."""
    t = f"images/v4/t-{q['slug']}.webp"
    return "/" + (t if os.path.exists(t) else q.get("thumb") or q["cover"])

projects = json.load(open("projects.json", encoding="utf-8"))
used = set()
for p in projects:
    if not p.get("slug"):
        base = slugify(p["title"]) or "rabota"
        s, n = base, 2
        while s in used:
            s, n = f"{base}-{n}", n + 1
        p["slug"] = s
    used.add(p["slug"])
json.dump(projects, open("projects.json", "w", encoding="utf-8"), ensure_ascii=False, indent=2)
open("projects.json", "a").write("\n")

def work_text(p):
    """описание работы из tools/works_text.py → (html, разметка вопросов)"""
    t = WT.W.get(p["slug"])
    if not t: return "", []
    see = next((q for q in projects if q["slug"] == WT.SEE.get(p["slug"])), None)
    h = "<h2>Что сделали</h2><ul>" + "".join(f"<li>{e(x)}</li>" for x in t["did"]) + "</ul>"
    if see: h += f'<p>Другая страница об этой технике: <a href="/raboty/{see["slug"]}.html">{e(see["title"])}</a>.</p>'
    h += f'<h2>Когда это нужно</h2><p>{e(t["when"])}</p><h2>Как делаем и что проверяем</h2><p>{e(t["how"])}</p>'
    h += "".join(f"<h2>{e(q)}</h2><p>{e(a)}</p>" for q, a in t["qa"])
    faq = [{"@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in t["qa"]]}] if t["qa"] else []
    return h, faq

def brand_of(text):
    t = text.lower()
    for slug, b in B.BRANDS.items():
        if any(k in t for k in b["works_kw"]):
            return slug
    return None

for p in projects:
    path = f"/raboty/{p['slug']}.html"
    svc_url, svc_name = TAG_SERVICE.get(p["tag"], ("/#services", "Услуги"))
    title_txt = p["title"][0].upper() + p["title"][1:]
    full_title = f"{title_txt} — {p['tag'].lower()}, фото работы | ремонт катеров в СПб"
    desc = f"{p['sub'].rstrip('.')}. Выполненная работа remontkaterov.ru, Санкт-Петербург. Фото работы, +7 (921) 772-71-77."
    gallery = []
    for i, m in enumerate(p["media"], 1):
        u = m["dataUrl"]
        if VIDEO.search(u):
            gallery.append(f'<figure class="is-video"><video src="/{u}#t=0.1" muted playsinline preload="metadata"></video></figure>')
        else:
            gallery.append(f'<figure><img src="/{u}" alt="{e(title_txt)} — фото {i}" loading="{"eager" if i == 1 else "lazy"}"></figure>')
    same = [q for q in projects if q is not p and q["tag"] == p["tag"]][:3]
    others = same + [q for q in projects if q is not p and q not in same][:3 - len(same)]
    rel = "".join(f'<a class="card" href="/raboty/{q["slug"]}.html"><img src="{thumb(q)}" alt="" loading="lazy"><span>{e(nt(q["tag"]))}</span><b>{e(q["title"])}</b></a>' for q in others if not VIDEO.search(thumb(q)))
    b = brand_of(p["title"] + " " + p["sub"])
    brand_link = f'<p>Подробнее о ремонте и обслуживании: <a href="/marki/{b}.html">{B.BRANDS[b]["name"]}</a>.</p>' if b else ""
    nav, crumbs_ld = crumbs([("Работы", "/works.html"), (title_txt, None)]); wt, wh = mark_h2(work_text(p)[0])
    body = f"""{nav}
<article class="work">
    <h1>{e(title_txt)}</h1>
  <p class="lead">{e(p['sub'])}</p>
  {facts(p)}
  <div class="gallery">{''.join(gallery)}</div>
  <div class="cols"><div class="work-t">{wt}
  <div id="forma" class="lead-form" data-type="work" data-topic="Похожая работа: {e(title_txt)}" data-title="Нужна похожая работа?"></div>
  <p>Работу выполнили инженеры remontkaterov.ru в Санкт-Петербурге. Похожие задачи решаем в мастерской и с выездом на борт: <a href="{svc_url}">{svc_name.lower()}</a>.</p>
  {brand_link}</div>{side_col(wh, "forma")}</div>
</article>
<section class="related"><h2>Другие работы</h2><div class="cards">{rel}</div><p><a href="/works.html">Все выполненные работы →</a></p></section>{LB_JS}"""
    img = None if VIDEO.search(p["cover"]) else p["cover"]
    pics = [SITE + "/" + m["dataUrl"] for m in p["media"] if not VIDEO.search(m["dataUrl"])]
    work_ld = {"@type": "Article", "headline": title_txt, "description": p["sub"], "inLanguage": "ru", "author": ORG, "publisher": ORG,
               "mainEntityOfPage": SITE + path, "about": {"@type": "Service", "name": svc_name, "url": SITE + svc_url, "areaServed": "Санкт-Петербург"}, **({"image": pics} if pics else {})}
    page(path, full_title, desc, body, [crumbs_ld, work_ld] + work_text(p)[1], image=img, priority="0.6")


# старые адреса работ → новые
for old, new in {"remont-startera": "elektromotor-trima", "generator-podvesnogo-lodochnogo-motora": "elektromotor-trima"}.items():
    open(f"raboty/{old}.html", "w", encoding="utf-8").write(f"""<!DOCTYPE html>
<html lang="ru"><head><meta charset="UTF-8"><title>Страница переехала</title><link rel="canonical" href="{SITE}/raboty/{new}.html">
<meta http-equiv="refresh" content="0; url=/raboty/{new}.html"></head>
<body><p>Страница переехала: <a href="/raboty/{new}.html">электромотор трима</a>.</p></body></html>
""")

# ═══ 2. Статьи базы знаний ═══
META = json.load(open("tools/articles/_meta.json", encoding="utf-8"))
def related(slug, m):
    g = m.get("cat", "").split("·")[0].strip()
    rel = [(k, META[k]) for k in m.get("rel", [])] or [(k, x) for k, x in META.items() if k != slug and x.get("cat", "").split("·")[0].strip() == g and os.path.exists(f"tools/articles/{k}.html")][:6]
    if not rel: return ""
    return '<div class="box"><h2>Читайте также</h2><ul>' + "".join(f'<li><a href="/baza-znanij/{k}.html">{e(x["title"])}</a></li>' for k, x in rel) + '</ul><p><a href="/biblioteka/">Все статьи библиотеки →</a></p></div>'

MN_JS = """<script>
(function(){
  var art=document.querySelector('.text.has-notes'); if(!art) return;
  var notes=[].slice.call(art.querySelectorAll('.mn-note'));
  function layout(){
    var wide=window.matchMedia('(min-width:1280px)').matches;
    var base=art.getBoundingClientRect().top, prev=-1e9;
    notes.forEach(function(n){ n.style.top=''; });
    if(!wide) return;
    notes.forEach(function(n){
      var mk=n.parentNode.getBoundingClientRect().top-base;
      var top=Math.max(mk, prev+10); n.style.top=top+'px'; prev=top+n.offsetHeight;
    });
  }
  art.addEventListener('click',function(ev){
    if(window.matchMedia('(min-width:1280px)').matches) return;
    var m=ev.target.closest('.mn'); if(!m) return;
    var open=m.classList.contains('open');
    [].forEach.call(art.querySelectorAll('.mn.open'),function(x){x.classList.remove('open')});
    if(!open) m.classList.add('open');
  });
  [].forEach.call(art.querySelectorAll('.mn'),function(m){
    m.addEventListener('mouseenter',function(){m.querySelector('.mn-note').classList.add('hl')});
    m.addEventListener('mouseleave',function(){m.querySelector('.mn-note').classList.remove('hl')});
  });
  window.addEventListener('load',layout); window.addEventListener('resize',layout); layout();
})();
</script>"""

def margin_notes(html, gloss):
    """Оборачивает первое вхождение каждого термина в заметку на полях (вне заголовков, ссылок, кода и оглавления)."""
    parts = re.split(r"(<[^>]+>)", html)
    skip = 0; skip_tags = ("h2", "h3", "h4", "a", "pre", "code", "b")
    done = set(); n = 0
    # регулярка по всем терминам, длинные раньше коротких
    terms = sorted(gloss, key=lambda x: -len(x[0]))
    pat = re.compile("|".join(r"(?<![A-Za-zА-Яа-яЁё0-9\-])" + re.escape(t) + r"(?![A-Za-zА-Яа-яЁё0-9])" for t, _ in terms))
    expl = dict(gloss)
    in_toc = False
    out = []
    for part in parts:
        if part.startswith("<"):
            m = re.match(r"<(/?)([a-zA-Z0-9]+)", part)
            if m:
                tag = m.group(2).lower()
                if 'class="toc-box"' in part: in_toc = True
                if in_toc and tag == "div" and m.group(1): in_toc = False
                if tag in skip_tags and tag != "b":
                    skip += -1 if m.group(1) else 1
            out.append(part); continue
        if skip > 0 or in_toc or not part.strip():
            out.append(part); continue
        def rep(mo):
            nonlocal n
            t = mo.group(0)
            if t in done: return t
            done.add(t); n += 1
            return f'<span class="mn" tabindex="0">{t}<span class="mn-note"><b>{t}</b> — {e(expl[t])}</span></span>'
        out.append(pat.sub(rep, part))
    return "".join(out)

ART_CTA = ('<div class="svc-cta"><h2>Сделаем за вас</h2><p>Диагностика — от 10&nbsp;000&nbsp;₽, техническое обслуживание — от 15&nbsp;000&nbsp;₽, нормо-час — от 3&nbsp;000&nbsp;₽. '
           'Мастерская в Санкт-Петербурге, выезд к судну по городу и Ленинградской области, по договорённости — в других регионах и за рубежом.</p>'
           f'<p><a class="svc-btn" href="tel:{PHONE}">{PHONE_TXT}</a> <a class="svc-link" href="/ceny/">Все цены →</a></p></div>')
def quiz_block(slug):
    """Проверка в конце статьи: вопросы из tools/articles/<slug>.quiz.json, логика в assets/quiz.js."""
    qp = f"tools/articles/{slug}.quiz.json"
    if not os.path.exists(qp): return ""
    qs = json.load(open(qp, encoding="utf-8"))
    items = []
    for i, q in enumerate(qs, 1):
        opts = "".join(f'<label class="qz-o" data-ok="{int(o["ok"])}"><input type="checkbox"><span>{e(o["t"])}</span><em class="qz-m"></em></label>' for o in q["options"])
        items.append(f'<fieldset class="qz-q" id="vopros-{i}" data-ref="{q["ref"]}" data-title="{e(q["ref_title"])}"><legend><i>{i}</i>{e(q["q"])}</legend>{opts}'
                     f'<div class="qz-why" hidden><b class="qz-v"></b> {e(q["why"])} <a href="#{q["ref"]}">Раздел «{e(q["ref_title"])}»</a></div></fieldset>')
    return (f'<section class="quiz" id="test"><h2>Проверьте себя</h2><p>Отметьте галочками все ответы, которые считаете верными: их может быть один или несколько. В конце увидите результат и разделы, к которым стоит вернуться.</p>'
            f'<noscript><p>Чтобы увидеть результат, включите JavaScript.</p></noscript>'
            f'<div class="qz-result" tabindex="-1" hidden></div>{"".join(items)}'
            f'<div class="qz-bar" hidden><button type="button" class="qz-go">Показать результат</button><button type="button" class="qz-again" hidden>Пройти ещё раз</button><span class="qz-n" aria-live="polite"></span></div></section>')
def art_cta(m):
    if "cta" not in m: return ART_CTA
    return (f'<div class="svc-cta" id="pomoshch"><h2>{e(m["cta"][0])}</h2><p>{e(m["cta"][1])}</p>'
            f'<p><a class="svc-btn" href="tel:{PHONE}">{PHONE_TXT}</a> <a class="svc-link" href="/ceny/">Все цены →</a></p></div>')
def art_sources(m):
    if "sources" not in m: return ""
    return '<h2>Источники</h2><ul>' + "".join(f'<li><a href="{e(u)}" target="_blank" rel="noopener">{e(t)}</a></li>' for t, u in m["sources"]) + '</ul>'
QUIZ_JS = '<script src="/assets/quiz.js?v=1" defer></script>'
ART_NOTE = "Статья носит справочный характер. Интервалы и параметры для конкретного двигателя смотрите в руководстве производителя."
ARTICLES = []
for slug, m in META.items():
    src = f"tools/articles/{slug}.html"
    if not os.path.exists(src):
        continue
    content = open(src, encoding="utf-8").read()
    gp = f"tools/articles/{slug}.gloss.json"
    has_notes = os.path.exists(gp)
    if has_notes:
        content = margin_notes(content, json.load(open(gp, encoding="utf-8")))
    cat = m.get("cat", "").split("·")[0].strip().capitalize()
    nav, crumbs_ld = crumbs([("Библиотека", "/biblioteka/"), (m["title"], None)])
    art_ld = {"@type": "Article", "headline": m["title"], "description": m.get("lead", ""), "inLanguage": "ru", "author": ORG, "publisher": ORG, "mainEntityOfPage": SITE + f"/baza-znanij/{slug}.html", **art_dates(f"/baza-znanij/{slug}.html")}
    body = f"""{nav}
<article class="text{' has-notes' if has_notes else ''}">
  <span class="tag">{e(cat)}</span>
  <h1>{e(m['title'])}</h1>
  <p class="lead">{e(m.get('lead', ''))}</p>
  <p class="updated muted">Библиотека мастерской remontkaterov.ru · Обновлено {ru_date(art_dates(f"/baza-znanij/{slug}.html")["dateModified"])}</p>
  {content}
  {quiz_block(slug)}
  {art_sources(m)}
  {art_cta(m)}
  <div class="lead-form" data-type="article" data-topic="Статья: {e(m['title'])}" data-title="{e(m.get('form_title', 'Нужна помощь с этой неисправностью?'))}"{f' data-placeholder="{e(m["form_placeholder"])}"' if "form_placeholder" in m else ""}></div>
  {related(slug, m)}
  <p class="note">{e(m.get('note', ART_NOTE))}</p>
</article>{MN_JS if has_notes else ''}{QUIZ_JS if os.path.exists(f'tools/articles/{slug}.quiz.json') else ''}"""
    page(f"/baza-znanij/{slug}.html", f"{m['title']} — библиотека remontkaterov.ru", (m.get("lead") or m["title"])[:200], body, [crumbs_ld, art_ld], priority="0.6")
    ARTICLES.append((slug, m))


# ═══ 3. Каталог документов ═══
OFFICIAL = ("operatorsguides.brp.com", "pubs.volvopenta.com", "yamaha-motor.co.jp", "global.yamaha-motor.com", "tohatsu.com", "tohatsu.co.uk",
            "marine.suzuki.de", "hondappsv.com", "powerequipment.honda.com", "honda.co.jp", "torqeedo.com", "furuno.com", "vetus.com", "indmar.com",
            "aftermarket.zf.com", "epropulsion.com", "craftsmanmarine.com", "twindisc.com", "crusaderengines.com", "pcmengines.com",
            "marinepowerusa.com", "lombardini-marine.de", "parsunpower.com", "mercurymarine.com", "volvopenta.com", "suzukimarine.com",
            "yamahaoutboards.com", "raymarine.com", "garmin.com", "simrad-yachting.com", "lowrance.com", "standardhorizon.com", "icomamerica.com",
            "yanmar.com", "cummins.com", "nanni-diesel.com", "steyr-motors.com", "beta-marine.co.uk", "solediesel.com", "kodiakmarine.com")
def official(u):
    host = urllib.parse.urlparse(u or "").netloc.lower()
    return bool(host) and any(host == d or host.endswith("." + d) for d in OFFICIAL)

GROUP = {"Каталоги деталей": "Каталоги деталей", "Ремонт, монтаж и обслуживание": "Ремонт и обслуживание", "Бюллетени": "Сервисные бюллетени",
         "Электрика и приборы": "Электрика и приборы", "Технические данные": "Технические данные", "Установка и спецификации": "Установка и спецификации"}
GROUP_ORDER = ["Руководства по эксплуатации", "Ремонт и обслуживание", "Каталоги деталей", "Сервисные бюллетени", "Электрика и приборы", "Технические данные", "Установка и спецификации"]
GSLUG = {"Руководства по эксплуатации": "rukovodstva", "Ремонт и обслуживание": "remont", "Каталоги деталей": "katalogi", "Сервисные бюллетени": "byulleteni",
         "Электрика и приборы": "elektrika", "Технические данные": "tehdannye", "Установка и спецификации": "ustanovka"}
BRAND_NAME = {"mercury": "Mercury", "yamaha": "Yamaha", "suzuki": "Suzuki", "volvo penta": "Volvo Penta", "honda": "Honda", "tohatsu": "Tohatsu",
              "evinrude": "Evinrude", "johnson": "Johnson", "sea-doo": "Sea-Doo", "parsun": "Parsun", "torqeedo": "Torqeedo", "nissan marine": "Nissan Marine"}

def clean_title(fn):
    t = re.sub(r"\.(pdf|docx?|pptx|html?)$", "", fn, flags=re.I)
    t = re.sub(r"\s*—\s*JLM Marine, веб-каталог", "", t)
    t = re.sub(r"(\s*\[[A-Z]{2}(?:\s*/\s*[A-Z]{2})*\])+$", "", t)
    return re.sub(r"\s{2,}", " ", t).strip()

docs = json.load(open("tools/docs_registry.json", encoding="utf-8"))
by_brand = collections.defaultdict(list)
for brand, typ, cat, lang, pages_n, fn, url in docs:
    key = brand.strip().lower()
    by_brand[key].append({"t": clean_title(fn), "g": GROUP.get(typ, "Руководства по эксплуатации"), "c": cat, "l": lang or "", "p": pages_n or "", "u": url if official(url) else ""})

brands_sorted = sorted(by_brand, key=lambda k: -len(by_brand[k]))
big = [k for k in brands_sorted if len(by_brand[k]) >= 10]
small = [k for k in brands_sorted if len(by_brand[k]) < 10]
def bname(k):
    if k in BRAND_NAME: return BRAND_NAME[k]
    names = collections.Counter()
    return k.upper() if len(k) <= 4 else k.title()
def bslug(k): return slugify(k) or "prochie"

def rows(items):
    out = []
    for d in sorted(items, key=lambda x: x["t"].lower()):
        act = f'<a href="{e(d["u"])}" target="_blank" rel="noopener nofollow">На сайте производителя</a>' if d["u"] else f'<button type="button" data-ask>Запросить</button>'
        meta = " · ".join(x for x in [d["l"], f'{d["p"]} стр.' if d["p"] else ""] if x)
        out.append(f'<tr><td>{e(d["t"])}<small>{e(meta)}</small></td><td>{act}</td></tr>')
    return "<table class=\"docs\"><tbody>" + "".join(out) + "</tbody></table>"

ASK_JS = """<script>document.addEventListener('click',function(ev){var b=ev.target.closest('[data-ask]');if(!b)return;var t=b.closest('tr').querySelector('td').childNodes[0].textContent.trim();location.href='https://wa.me/79217727177?text='+encodeURIComponent('Здравствуйте! Нужен документ: '+t);});</script>"""
CHUNK = 600
DOC_PAGES = []  # (brand key, name, count, path)

def doc_intro(name):
    return (f"<p>Руководства по эксплуатации, руководства по ремонту, каталоги деталей и сервисные бюллетени {e(name)}. "
            "Где документ опубликован производителем, даём ссылку на его сайт. Остальные документы есть в нашей библиотеке — нажмите «Запросить», и мастер пришлёт нужный файл или ответит на вопрос по нему.</p>")

def build_brand_docs(key, items, name, slug):
    groups = collections.OrderedDict((g, []) for g in GROUP_ORDER)
    for d in items: groups.setdefault(d["g"], []).append(d)
    base = f"/dokumenty/{slug}.html"
    sections, toc = [], []
    for g, lst in groups.items():
        if not lst: continue
        if len(lst) > CHUNK:
            lst = sorted(lst, key=lambda x: x["t"].lower())
            parts = [lst[i:i + CHUNK] for i in range(0, len(lst), CHUNK)]
            links = []
            for n, part in enumerate(parts, 1):
                sub = f"/dokumenty/{slug}-{GSLUG[g]}-{n}.html"
                rng = f"{part[0]['t'][:28]} … {part[-1]['t'][:28]}"
                links.append(f'<li><a href="{sub}">{e(g)}, часть {n}</a> <small>{e(rng)}</small></li>')
                nav, cl = crumbs([("Библиотека", "/biblioteka/"), ("Документация", "/dokumenty/"), (name, base), (f"{g}, часть {n}", None)])
                body = f'{nav}<article class="text wide"><h1>{e(g)} {e(name)} — часть {n}</h1>{doc_intro(name)}<input class="filter" type="search" placeholder="Модель или год, например F150 2015" data-filter>{rows(part)}</article>{ASK_JS}{FILTER_JS}'
                page(sub, f"{g} {name} — часть {n} | документация", f"{g} {name}: {len(part)} документов. Модели и годы выпуска, ссылки на сайт производителя, запрос документа.", body, [cl], priority="0.4")
            sections.append(f'<h2 id="{GSLUG[g]}">{e(g)} <small>{len(lst)}</small></h2><ul class="parts">{"".join(links)}</ul>')
        else:
            sections.append(f'<h2 id="{GSLUG[g]}">{e(g)} <small>{len(lst)}</small></h2>{rows(lst)}')
        toc.append(f'<a href="#{GSLUG[g]}">{e(g)} · {len(lst)}</a>')
    nav, cl = crumbs([("Библиотека", "/biblioteka/"), ("Документация", "/dokumenty/"), (name, None)])
    bl = next((s for s, b in B.BRANDS.items() if b["doc_brand"] == key), None)
    svc = f'<p>Ремонт и обслуживание: <a href="/marki/{bl}.html">{e(name)} — регламент ТО и запчасти</a>.</p>' if bl else ""
    body = f'{nav}<article class="text wide"><h1>Документация {e(name)}</h1>{doc_intro(name)}{svc}<p class="toc">{"".join(toc)}</p><input class="filter" type="search" placeholder="Модель, например DF140 или F150" data-filter>{"".join(sections)}</article>{ASK_JS}{FILTER_JS}'
    page(base, f"Документация {name}: руководства, каталоги деталей — {len(items)} документов", f"Руководства по эксплуатации и ремонту, каталоги деталей {name}: {len(items)} документов. Ссылки на сайт производителя и запрос документа у мастера.", body, [cl], priority="0.5")
    DOC_PAGES.append((key, name, len(items), base))

FILTER_JS = """<script>(function(){var f=document.querySelector('[data-filter]');if(!f)return;f.addEventListener('input',function(){var q=f.value.trim().toLowerCase().split(/\\s+/);document.querySelectorAll('table.docs tr').forEach(function(r){var t=r.textContent.toLowerCase();r.hidden=!q.every(function(w){return t.indexOf(w)>-1;});});});})();</script>"""

for k in big:
    build_brand_docs(k, by_brand[k], bname(k), bslug(k))
if small:
    items = [dict(d, t=f"{bname(k)} — {d['t']}" if bname(k).lower() not in d["t"].lower() else d["t"]) for k in small for d in by_brand[k]]
    build_brand_docs("prochie", items, "других производителей", "prochie")

# поисковый индекс для knowledge.html (компактный)
index = [[d["t"], bslug(k) if k in big else "prochie", d["g"][:1], d["u"]] for k in by_brand for d in by_brand[k]]
json.dump(index, open("dokumenty/search.json", "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))

nav, cl = crumbs([("Библиотека", "/biblioteka/"), ("Документация", None)])
lst = "".join(f'<li><a href="{p}">{e(n if k != "prochie" else "Другие производители")}</a> <small>{c}</small></li>' for k, n, c, p in DOC_PAGES)
body = f"""{nav}<article class="text wide"><h1>Документация для лодочных моторов и судовых двигателей</h1>
<p>Библиотека мастерской: {len(docs)} документов — руководства по эксплуатации и ремонту, каталоги деталей, сервисные бюллетени. Найдите модель — откроем документ на сайте производителя. Не нашли нужный документ — <a href="#doc-request">запросите подбор</a>.</p>
<input class="filter" type="search" placeholder="Модель, например DF140, F150, D4" id="docq"><p id="docn" class="muted"></p><table class="docs" id="docres"><tbody></tbody></table>
<h2>Производители</h2><ul class="brands">{lst}</ul>
<p>Статьи механиков — в <a href="/biblioteka/">библиотеке</a>.</p>
<div id="doc-request" class="lead-form" data-type="docs" data-topic="Документация" data-title="Не нашли документ? Запросите подбор" data-no-vessel="1" data-motor-label="Марка, модель, серийный номер" data-placeholder="Какой документ нужен: руководство, каталог деталей, схема"></div></article>{ASK_JS}
<script>(function(){{var q=document.getElementById('docq'),out=document.querySelector('#docres tbody'),n=document.getElementById('docn'),data=null;
function run(){{var w=q.value.trim().toLowerCase().split(/\\s+/).filter(Boolean);out.innerHTML='';if(!w.length||!data){{n.textContent='';return;}}
var r=data.filter(function(d){{var t=d[0].toLowerCase();return w.every(function(x){{return t.indexOf(x)>-1;}});}});n.textContent='Найдено: '+r.length+(r.length>100?' (показаны первые 100)':'');
r.slice(0,100).forEach(function(d){{var tr=document.createElement('tr'),td=document.createElement('td');td.textContent=d[0];tr.appendChild(td);var a=document.createElement('td');
if(d[3]){{a.innerHTML='<a target="_blank" rel="noopener nofollow">На сайте производителя</a>';a.firstChild.href=d[3];}}else{{a.innerHTML='<button type="button" data-ask>Запросить</button>';}}tr.appendChild(a);out.appendChild(tr);}});}}
q.addEventListener('focus',function(){{if(!data)fetch('/dokumenty/search.json').then(function(r){{return r.json();}}).then(function(j){{data=j;run();}});}});q.addEventListener('input',run);
var qp=new URLSearchParams(location.search).get('q');if(qp){{q.value=qp;fetch('/dokumenty/search.json').then(function(r){{return r.json();}}).then(function(j){{data=j;run();q.scrollIntoView({{block:'center'}});}});}}}})();</script>"""
page("/dokumenty/index.html", "Документация для лодочных моторов: руководства и каталоги деталей", f"Библиотека: {len(docs)} руководств по эксплуатации и ремонту, каталогов деталей Yamaha, Mercury, Suzuki, Volvo Penta, Honda, Tohatsu и других.", body, [cl], priority="0.6")
SITEMAP[-1] = ("/dokumenty/", "0.6")


# ═══ 4. Страницы марок ═══
def brand_body(body):
    out, skip = [], False
    for kind, val in body:
        if kind == "h2" and val.startswith("Оригинальные и неоригинальные"): skip = True; continue
        if skip and kind == "h3" and val.startswith("Запчасти для"): skip = False
        if skip and kind == "h2": skip = False
        if not skip: out.append((kind, val))
    return out
INBOARD_BRANDS = {"volvo-penta", "yanmar", "nanni", "man"}
for slug, b in B.BRANDS.items():
    works = [p for p in projects if brand_of(p["title"] + " " + p["sub"]) == slug]
    wk = "".join(f'<a class="card" href="/raboty/{q["slug"]}.html"><img src="{thumb(q)}" alt="" loading="lazy"><span>{e(nt(q["tag"]))}</span><b>{e(q["title"])}</b></a>' for q in works if not VIDEO.search(thumb(q)))
    works_html = f'<section class="related"><h2>Наши работы с {e(b["name"])}</h2><div class="cards">{wk}</div></section>' if wk else ""
    dk = next((p for k, n, c, p in DOC_PAGES if k == b["doc_brand"]), None)
    dcount = next((c for k, n, c, p in DOC_PAGES if k == b["doc_brand"]), 0)
    docs_html = f'<div class="box"><h2>Документация {e(b["name"])}</h2><p>В библиотеке мастерской — {dcount} документов по {e(b["name"])}: руководства по эксплуатации и ремонту, каталоги деталей. <a href="{dk}">Найти документ по модели →</a></p></div>' if dk else ""
    if os.path.exists(f"boty/rashodniki-{slug}.html"):
        docs_html += f'<div class="box"><h2>Расходники {e(b["name"])}</h2><p>Номера фильтров, свечей и других деталей для ТО по каталогам производителя. <a href="/boty/rashodniki-{slug}.html">Таблица по моделям →</a></p></div>'
    if b["name"] in kody.URL:
        docs_html += f'<section class="box ru-only"><h2>{e(kody.TITLE[b["name"]])}</h2><p>Что значит каждый и что проверить самому. <a href="{kody.URL[b["name"]]}">Открыть таблицу →</a></p></section>'
    faq = "".join(f"<details><summary>{e(q)}</summary><p>{e(a)}</p></details>" for q, a in b["faq"])
    other = " · ".join(f'<a href="/marki/{s}.html">{e(x["name"])}</a>' for s, x in B.BRANDS.items() if s != slug)
    nav, cl = crumbs([("Марки", None), (b["name"], None)])
    body = f"""{nav}
<article class="text">
  <span class="tag">Ремонт и ТО</span>
  <h1>{b['h1']}</h1>
  <p class="lead">{e(b['lead'])}</p>
  {render_blocks(brand_body(b['body']))}
  <p>Как выбираем между оригиналом и аналогом и какие масла заливаем — в статье <a href="/baza-znanij/originalnye-i-neoriginalnye-zapchasti.html">оригинальные и неоригинальные запчасти</a>.</p>
  <h2>Цены на ТО</h2>
  {class_table()}
  {docs_html}
  <div class="lead-form" data-type="brand" data-topic="{b['name']}" data-title="Заявка на ремонт или ТО {b['name']}" data-motor="{b['name']} "></div>
  <h2>Вопросы и ответы</h2><div class="faq">{faq}</div>
  <p class="muted">Другие марки: {other}</p>
</article>
{works_html}"""
    faq_ld = {"@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in b["faq"]]}
    svc_ld = {"@type": "Service", "name": b["title"], "serviceType": "Ремонт и техническое обслуживание лодочных моторов и судовых двигателей", "brand": b["name"], "areaServed": "Санкт-Петербург", "provider": ORG}
    page(f"/marki/{slug}.html", b["title"], b["desc"], body, [cl, faq_ld, svc_ld], priority="0.8")



# ── Мотор: марки и модели для фильтра библиотеки ──
_REG = json.load(open("tools/docs_registry.json", encoding="utf-8"))
MODEL_RX = {
 "Yamaha": (r"\b(?:F|FT|FL|LF|VF|VZ|VX|E|T|L)?(\d{1,3}(?:\.\d)?)(?=\s?HP\b|[A-Z]{1,6}\b)", "{} л.с.", "{}"),
 "Mercury": (r"Mercury\s(?:\d\d\.\s)?(\d{1,3}(?:\.\d)?)\b", "{} л.с.", "{}"),
 "Suzuki": (r"\b(DF|DT)\s?(\d{1,3}(?:\.\d)?)", "{}{}", "{}{}"),
 "Honda": (r"\bBF\s?(\d{1,3}(?:\.\d)?)", "BF{}", "BF{}"),
 "Tohatsu": (r"\b(MFS|MD|M|TLDI)\s?(\d{1,3}(?:\.\d)?)", "{} {}", "{} {}"),
 "Evinrude": (r"\b(\d{1,3}(?:\.\d)?)\s?(?:HP|H\.O\.|E-TEC)", "{} л.с.", "{}"),
 "Parsun": (r"\b([FT])(\d{1,3}(?:\.\d)?)", "{}{}", "{}{}"),
 "Volvo Penta": (r"\b(D\d{1,2}|KAD\s?\d{2,3}|TAMD\s?\d{2,3}|AQ\s?\d{2,3}|MD\s?\d{2,4}|\d\.\d\s?G[A-Za-z]*)", "{}", "{}"),
}
MODEL_SKIP = {"Yamaha": {"0 л.с."}, "Tohatsu": {"M 1", "M 2", "M 3", "M 7"}, "Volvo Penta": {"D34", "D49", "D65", "D30", "D25"}}
CAT_KEY = {"Подвесные моторы": "outboard", "Стационарные двигатели": "inboard", "Гидроциклы": "pwc"}
def _num(lbl):
    m = re.search(r"(\d+(?:\.\d+)?)", lbl); return float(m.group(1)) if m else 0
MOTORS = {}
for k in big:
    rows_ = [x for x in _REG if x[0].lower() == k.lower()]
    if not rows_: continue
    K = rows_[0][0]
    cat = collections.Counter(CAT_KEY.get(x[2], "other") for x in rows_).most_common(1)[0][0]
    models = []
    if K in MODEL_RX:
        rx, lab, qf = MODEL_RX[K]; cnt = collections.Counter(); qmap = {}
        for x in rows_:
            for m in set(re.findall(rx, x[5])):
                g = [t.replace(" ", "") for t in (m if isinstance(m, tuple) else (m,))]
                L = lab.format(*g) if lab.count("{}") == len(g) else lab.format(g[-1])
                if K == "Tohatsu": L = f"{g[0]} {g[1]}"
                cnt[L] += 1; qmap[L] = (K + " " + (qf.format(*g) if qf.count("{}") == len(g) else g[-1])).replace("Tohatsu M ", "Tohatsu M")
        for L, c in cnt.items():
            if c < 3 or L in MODEL_SKIP.get(K, set()): continue
            if "л.с." in L and not (1 <= _num(L) <= 450): continue
            models.append([L, qmap[L], c])
        models.sort(key=lambda m: (re.sub(r"[\d. ]", "", m[0]), _num(m[0])))
    mk = next((s_ for s_, b_ in B.BRANDS.items() if b_["doc_brand"] == k.lower()), None)
    if K in ("Standard Horizon", "Furuno"): continue
    if K in ("Volvo Penta", "Vetus"): cat = "inboard"
    MOTORS[K] = {"cat": cat, "docs": len(rows_), "page": f"/dokumenty/{bslug(k)}.html" if k in big else "/dokumenty/prochie.html", "marki": f"/marki/{mk}.html" if mk else "", "models": models}

# ═══ 4b. Библиотека (хаб) ═══
SECS = [("НЕИСПРАВНОСТИ", "Неисправности"), ("ОБСЛУЖИВАНИЕ", "Обслуживание"), ("ВЫБОР", "Выбор мотора"), ("УСТАНОВКА", "Установка и оснащение"), ("МЕХАНИКА", "Механика"), ("ДИАГНОСТИКА", "Диагностика"), ("ЭЛЕКТРИКА", "Электрика"), ("КОРПУС", "Корпус"), ("РЕГИСТРАЦИЯ", "Регистрация и надзор"), ("ДОКУМЕНТАЦИЯ", "Документация"), ("МАРКИ", "Марки")]
SEC_ORDER = {k: i for i, (k, _) in enumerate(SECS)}
TOPICS = [("outboard", "Подвесные моторы"), ("inboard", "Стационарные двигатели"), ("season", "Сезонные работы"), ("welding", "Сварка"),
          ("painting", "Покраска и покрытия"), ("inspect", "Осмотр и контроль"), ("electric", "Электрика и генераторы"),
          ("reg", "Регистрация судна"), ("class", "Морской регистр и РКО")]
TOPIC_MAP = {
    "reg": ["reestry-sudov-rossii", "registraciya-katera-v-gims", "registraciya-sudna-v-portu", "prava-na-lodku"],
    "class": ["morskoj-registr-sudohodstva", "rossijskoe-klassifikacionnoe-obshchestvo-rko", "reestry-sudov-rossii", "registraciya-sudna-v-portu", "zamena-listov-obshivki"],
    "outboard": ["mozgi-morskih-dvigatelej", "motor-ne-zavoditsya", "motor-glohnet", "motor-ne-nabiraet-oboroty", "peregrev-lodochnogo-motora", "voda-v-reduktore", "maslo-v-reduktor", "svechi-lodochnogo-motora", "konservaciya-lodochnogo-motora", "raskonservaciya-lodochnogo-motora", "impeller-replacement", "maslo-dlya-lodochnogo-motora", "obkatka-lodochnogo-motora", "reduktor-lodochnogo-motora", "kompressiya-lodochnogo-motora", "zazhiganie-lodochnogo-motora", "grebnoj-vint-dlya-lodochnogo-motora", "vysota-tranca", "ustanovka-lodochnogo-motora", "akkumulyator-dlya-lodochnogo-motora", "rashod-topliva-lodochnogo-motora", "vodomet-na-lodochnyj-motor", "distancionnoe-upravlenie-lodochnym-motorom", "gidrokrylo-i-trancevye-plity", "transportirovka-lodochnogo-motora", "kakoj-lodochnyj-motor-vybrat", "dvuhtaktnyj-ili-chetyrekhtaktnyj-motor"],
    "inboard": ["mozgi-morskih-dvigatelej", "impeller-replacement", "oil-analysis", "shaft-alignment", "volvo-penta-vodia-codes"],
    "season": ["winterization-checklist", "konservaciya-lodochnogo-motora", "raskonservaciya-lodochnogo-motora", "maslo-v-reduktor", "transportirovka-lodochnogo-motora"],
    "welding": ["svarka-alyuminievogo-katera", "zamena-listov-obshivki"],
    "painting": ["pokraska-alyuminievogo-katera", "antifouling-dlya-alyuminiya", "kogda-mozhno-krasit", "aluminium-sandblasting", "gelkout-remont"],
    "inspect": ["mozgi-morskih-dvigatelej", "uzk-hull-survey", "oil-analysis", "thermal-imaging-electrics", "volvo-penta-vodia-codes", "zamena-listov-obshivki", "kompressiya-lodochnogo-motora"],
    "electric": ["mozgi-morskih-dvigatelej", "parallel-generators", "thermal-imaging-electrics", "akkumulyator-dlya-lodochnogo-motora", "zazhiganie-lodochnogo-motora", "ustanovka-ekholota-na-lodku"],
}
def topics_of(slug): return " ".join(t for t, lst in TOPIC_MAP.items() if slug in lst)
ART_BRANDS = {"kompressiya-lodochnogo-motora": ["Yamaha"], "maslo-v-reduktor": ["Yamaha", "Tohatsu", "Honda", "Mercury", "Suzuki"], "volvo-penta-vodia-codes": ["Volvo Penta"], "shaft-alignment": ["Volvo Penta", "MAN"]}
MARKI_BRAND = {s_: next((M for M in MOTORS if M.lower() == b_["doc_brand"]), b_["name"]) for s_, b_ in B.BRANDS.items()}
SEC_NAME = dict(SECS)
def q_words(s):   # строка для поиска: без разметки и знаков, ё → е, без повторов
    s = html.unescape(re.sub(r"<[^>]+>", " ", s)).lower().replace("ё", "е")
    return " ".join(dict.fromkeys(re.findall(r"[a-zа-я0-9]+", s)))
def art_keys(slug, m):   # поиск видит и подзаголовки статьи, и ключевые слова из _meta.json
    return m.get("keys", "") + " " + " ".join(re.findall(r"<h[23][^>]*>(.*?)</h[23]>", open(f"tools/articles/{slug}.html", encoding="utf-8").read(), re.S))
def lib_card(href, sec, title, lead, topics="", extra="", brands="", keys=""):
    q = e(q_words(" ".join([title, lead, SEC_NAME.get(sec, ""), " ".join(n for k, n in TOPICS if k in topics.split()), keys])))
    return (f'<a class="lc{extra}" href="{href}" data-sec="{sec}" data-topics="{topics}" data-brands="{e(brands)}" data-q="{q}" data-order="{SEC_ORDER.get(sec, 99)}" data-title="{e(title.lower())}">'
            f'<span class="lc-sec">{e(SEC_NAME.get(sec, sec))}</span><b>{e(title)}</b><span class="lc-lead">{e(lead)}</span><span class="lc-go">Читать →</span></a>')
cards = []
for s, m in sorted(ARTICLES, key=lambda x: SEC_ORDER.get(x[1].get("cat", "").split("·")[0].strip(), 99)):
    sec = m.get("cat", "").split("·")[0].strip()
    cards.append(lib_card(f"/baza-znanij/{s}.html", sec, m["title"], m.get("lead", ""), topics_of(s), brands="|".join(ART_BRANDS.get(s, [])), keys=art_keys(s, m)))
cards.append(lib_card("/dokumenty/", "ДОКУМЕНТАЦИЯ", f"Каталог документации — {len(docs)} документов", "Руководства по эксплуатации и ремонту, каталоги деталей, сервисные бюллетени. Поиск по модели.", "outboard inboard", " lc-dark lc-catalog").replace("Читать →", "Открыть каталог →"))
for s, b in B.BRANDS.items():
    cards.append(lib_card(f"/marki/{s}.html", "МАРКИ", f'{b["name"]}: ремонт и ТО', "Что делаем с моторами марки, регламент обслуживания, оригинальные и неоригинальные запчасти.", ("inboard" if s in ("yanmar", "nanni", "man") else "outboard inboard" if s == "volvo-penta" else "outboard"), brands=MARKI_BRAND[s]))
cards.append(lib_card("/kody-oshibok/", "ДИАГНОСТИКА", "Коды ошибок по маркам", "Что значит код на приборе или пульте и что проверить самому: моторы, отопители, генераторы, кондиционеры.", "outboard inboard electric", " ru-only", brands="|".join(k for k in MOTORS if k in kody.URL), keys="ошибка код неисправности лампа сигнал зуммер " + " ".join(kody.URL)).replace("Читать →", "Открыть →"))
present = {c.split('data-sec="')[1].split('"')[0] for c in cards}
cnt_sec = collections.Counter(c.split('data-sec="')[1].split('"')[0] for c in cards)
heads = "".join(f'<h2 class="lc-h" data-h="{k}" data-order="{SEC_ORDER[k]}">{n} <span>{cnt_sec[k]}</span></h2>' for k, n in SECS if k in present)
cards.sort(key=lambda c: int(c.split('data-order="')[1].split('"')[0]))
def chk(name, val, label): return f'<label class="fc"><input type="checkbox" name="{name}" value="{val}"><span>{label}</span></label>'
filters = f"""<aside class="filters" id="filters">
  <div class="f-head"><b>Фильтры</b><button type="button" class="f-reset" id="fReset">Сбросить</button></div>
  <input class="f-search" id="fQ" type="search" placeholder="Поиск, например «редуктор»">
  <fieldset><legend>Мотор</legend>
    <select class="f-select" id="fBrand"><option value="">Все марки</option>{"".join(f'<option value="{e(k)}">{e(k)}</option>' for k in MOTORS)}</select>
    <select class="f-select" id="fModel" disabled><option value="">Сначала выберите марку</option></select>
  </fieldset>
  <fieldset><legend>Раздел</legend>{"".join(chk("sec", k, n) for k, n in SECS if k in present)}</fieldset>
  <fieldset><legend>Тема</legend>{"".join(chk("topic", k, n) for k, n in TOPICS)}</fieldset>
</aside>"""
script = r"""<script>
(function(){
  var M=__MOTORS__,fb=document.getElementById('fBrand'),fm=document.getElementById('fModel'),dyn=null;
  var f=document.getElementById('filters'),grid=document.getElementById('grid'),heads=[].slice.call(grid.querySelectorAll('.lc-h')),cards=[].slice.call(grid.querySelectorAll('.lc')),cnt=document.getElementById('cnt'),q=document.getElementById('fQ'),sort=document.getElementById('sort'),empty=document.getElementById('empty');
  function vals(n){return [].slice.call(f.querySelectorAll('input[name='+n+']:checked')).map(function(i){return i.value})}
  // слова запроса без окончаний: «документов» находит «документы»; ищем с начала слова
  function words(t){return (t.toLowerCase().replace(/ё/g,'е').match(/[a-zа-я0-9]+/g)||[]).map(function(w){return w.length<5?w:w.replace(/(иями|ями|ами|ого|его|ому|ему|ыми|ими|ией|ии|ия|ию|ие|ов|ев|ей|ой|ий|ый|ая|яя|ое|ее|ые|ых|их|ую|ам|ям|ах|ях|ом|ем|а|я|ы|и|о|е|у|ю|ь)$/,'')})}
  function apply(){
    var sc=vals('sec'),tp=vals('topic'),s=words(q.value),n=0,b=fb.value,mb=b?M[b]:null;
    cards.forEach(function(el){var d=el.dataset,t=d.topics.split(' '),br=d.brands?d.brands.split('|'):[];
      var okb=!b||(br.length?br.indexOf(b)>=0:(el.classList.contains('lc-catalog')?false:(mb&&t.indexOf(mb.cat)>=0&&d.sec!=='МАРКИ')));
      var ok=okb&&(!sc.length||sc.indexOf(d.sec)>=0)&&(!tp.length||tp.some(function(x){return t.indexOf(x)>=0}))&&s.every(function(w){return (' '+d.q).indexOf(' '+w)>=0});el.hidden=!ok;if(ok)n++});
    if(dyn){dyn.remove();dyn=null}
    if(mb){var mv=fm.value,mm=null;mb.models.forEach(function(x){if(x[0]===mv)mm=x});
      dyn=document.createElement('a');dyn.className='lc lc-dark lc-dyn';dyn.dataset.order='-1';dyn.dataset.title='';
      dyn.href=mm?'/dokumenty/?q='+encodeURIComponent(mm[1]):mb.page;
      var t1=mm?('Документация '+b+' '+mm[0]):('Документация '+b),t2=mm?('Руководства, каталоги деталей и бюллетени по модели — около '+mm[2]+' док.'):('В библиотеке мастерской — '+mb.docs+' документов: руководства по эксплуатации и ремонту, каталоги деталей.');
      dyn.innerHTML='<span class="lc-sec">Документация</span><b></b><span class="lc-lead"></span><span class="lc-go">Открыть →</span>';dyn.querySelector('b').textContent=t1;dyn.querySelector('.lc-lead').textContent=t2;
      grid.insertBefore(dyn,grid.firstChild);n++}
    var m=sort.value;heads.forEach(function(h){var k=0;cards.forEach(function(el){if(!el.hidden&&el.dataset.sec===h.dataset.h)k++});h.hidden=!k||m==='az';h.lastElementChild.textContent=k});
    heads.concat(cards).sort(function(a,b){return m==='az'?(a.dataset.title||'').localeCompare(b.dataset.title||'','ru'):(a.dataset.order-b.dataset.order)}).forEach(function(el){grid.appendChild(el)});
    cnt.textContent=n;empty.hidden=n>0;
  }
  function fillModels(){var mb=M[fb.value];fm.innerHTML='';if(!mb){fm.disabled=true;fm.innerHTML='<option value="">Сначала выберите марку</option>';return}
    if(!mb.models.length){fm.disabled=true;fm.innerHTML='<option value="">Все модели</option>';return}
    fm.disabled=false;fm.innerHTML='<option value="">Все модели</option>'+mb.models.map(function(x){return '<option></option>'}).join('');
    [].forEach.call(fm.options,function(o,i){if(i){o.value=mb.models[i-1][0];o.textContent=mb.models[i-1][0]}})}
  fb.addEventListener('change',function(){fillModels();});
  f.addEventListener('change',apply);q.addEventListener('input',apply);sort.addEventListener('change',apply);
  document.getElementById('fReset').onclick=function(){[].forEach.call(f.querySelectorAll('input[type=checkbox]'),function(i){i.checked=false});q.value='';fb.value='';fillModels();apply()};
  document.getElementById('fToggle').onclick=function(){document.body.classList.toggle('f-open')};
  var h=location.hash.slice(1);if(h){var i=f.querySelector('input[value="'+h+'"]');if(i)i.checked=true;}
  apply();
})();
</script>"""
script = script.replace("__MOTORS__", json.dumps(MOTORS, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/"))
nav, cl = crumbs([("Библиотека", None)])
body = f"""{nav}
<article class="text wide">
  <h1>Библиотека <em>механика</em></h1>
  <p class="lead">Статьи инженеров мастерской о неисправностях и обслуживании лодочных моторов и судовых двигателей, сварке и покраске корпусов, о регистрации судов, Морском регистре и РКО, каталог технической документации и материалы по маркам.</p>
  <div class="shop-layout lib-layout">
    {filters}
    <div class="shop-main">
      <div class="shop-bar"><button type="button" class="f-toggle" id="fToggle">Фильтры</button><span>Найдено: <b id="cnt">{len(cards)}</b></span>
        <label class="sort">Сортировка <select id="sort"><option value="sec">по разделам</option><option value="az">по алфавиту</option></select></label></div>
      <div class="lc-grid" id="grid">{heads}{"".join(cards)}</div>
      <p class="shop-empty" id="empty" hidden>Ничего не найдено. Измените условия фильтра или поиск.</p>
    </div>
  </div>
</article>
{script}"""
coll = {"@type": "CollectionPage", "name": "Библиотека механика", "url": SITE + "/biblioteka/", "hasPart": [{"@type": "Article", "headline": m["title"], "url": SITE + f"/baza-znanij/{s}.html"} for s, m in ARTICLES]}
page("/biblioteka/index.html", "Библиотека: статьи о ремонте, обслуживании, сварке и покраске судов", "Почему лодочный мотор не заводится, глохнет, перегревается; масло в редуктор, консервация на зиму; сварка алюминия и покраска корпуса. Статьи механиков и каталог документации.", body, [cl, coll], priority="0.8")
SITEMAP[-1] = ("/biblioteka/", "0.8")

# ═══ 4c. Магазин ═══
SHOP = json.load(open("tools/shop/suzuki.json", encoding="utf-8"))
SP_LABELS = [("model", "Модель"), ("hp", "Мощность"), ("cc", "Рабочий объём"), ("cyl", "Цилиндров"), ("fuel", "Подача топлива"),
             ("control", "Управление"), ("start", "Запуск"), ("trim", "Подъём (трим)"), ("transom", "Транец, мм"), ("ratio", "Редукция"),
             ("rotation", "Вращение винта"), ("weight", "Сухой вес"), ("alt", "Генератор"), ("plug", "Свеча зажигания (NGK)"),
             ("oil", "Масло в картере"), ("gearoil", "Масло в редукторе"), ("tank", "Топливный бак"), ("prop", "Винт в комплекте"), ("dims", "Габариты")]
def sp_val(k, v):
    v = v.replace("дист-е", "дистанционное").replace("12V ", "12 В, ").replace("A", " А") if k == "alt" else v.replace("дист-е", "дистанционное")
    return v
def rub(n): return f"{n:,}".replace(",", " ") + " ₽"
UPD = datetime.date.fromisoformat(SHOP["updated"]).strftime("%d.%m.%Y")
ORDER = (f'<div class="shop-order"><a class="call-phone" href="tel:{PHONE}">{PHONE_SVG}<span>{PHONE_TXT}</span></a>'
         '<p>Позвоните или напишите в Telegram или MAX на этот номер, либо на <a href="mailto:info@mmgmt.ru">info@mmgmt.ru</a>. '
         'Подтвердим наличие, срок поставки и выставим счёт — оплата по счёту, возможна рассрочка. Гарантия 12 месяцев. <a href="/magazin/usloviya.html">Условия продажи</a>. Работаем с физическими и юридическими лицами, в том числе по 44&#8209;ФЗ и 223&#8209;ФЗ.</p></div>')
def hpnum(o):
    m = re.match(r"(\d+)", o["sp"].get("hp", "0")); return int(m.group(1)) if m else 0
def tr_letter(o):
    m = re.search(r"\((\w)\)", o["sp"].get("transom", "")); return m.group(1) if m else ""
def ctrl(o):
    c = o["sp"].get("control", ""); return "tiller" if "румп" in c else ("remote" if c else "")
def rot(o):
    r = o["sp"].get("rotation", ""); return {"правое": "right", "любое": "any", "контрвращение": "counter"}.get(r, "")
TR = {"S": "S · 381 мм", "L": "L · 508 мм", "X": "X · 635 мм"}
def card(o):
    sp = o["sp"]
    if o["kind"] == "motor":
        model = o["title"].replace("Лодочный мотор Suzuki ", "")
        chips = [x for x in [("Румпель" if ctrl(o) == "tiller" else "Дистанционное"), (f"Транец {tr_letter(o)}" if tr_letter(o) else ""),
                             (f'{sp["cyl"]} цил.' if sp.get("cyl") else ""), ("Любое вращение" if rot(o) == "any" else ("Контрвращение" if rot(o) == "counter" else ""))] if x]
        head = f'<span class="sc-brand">Suzuki · {e(sp.get("hp",""))}</span><b class="sc-model">{e(model)}</b>'
    else:
        m = re.search(r"\((комплект [^)]*)\)", o["title"]); short = m.group(1).capitalize() if m else o["title"]
        what = "Два двигателя" if "двух" in o["title"] else "Один двигатель"
        du = "постовой ДУ" if "постов" in o["title"] else "врезной ДУ"
        chips = [what, du, "с KSS" if " с KSS" in o["title"] else "без KSS"]
        head = f'<span class="sc-brand">Suzuki · комплект</span><b class="sc-kit">{e(short)}</b>'
    data = f'data-kind="{o["kind"]}" data-hp="{hpnum(o)}" data-tr="{tr_letter(o)}" data-ctrl="{ctrl(o)}" data-rot="{rot(o)}" data-price="{o["price"]}" data-q="{e((o["title"]+" "+o["code"]).lower())}"'
    return (f'<a class="sc" href="/magazin/{o["slug"]}.html" {data}><span class="sc-img"><img src="{e(o["img"])}" alt="{e(o["title"])}" loading="lazy"></span>'
            f'<span class="sc-body">{head}<span class="sc-chips">{"".join(f"<i>{e(c)}</i>" for c in chips)}</span>'
            f'<span class="sc-foot"><span class="sc-price">{rub(o["price"])}</span><span class="sc-go" aria-hidden="true">→</span></span></span></a>')
motors = [o for o in SHOP["items"] if o["kind"] == "motor"]
kits = [o for o in SHOP["items"] if o["kind"] == "kit"]
PERKS = ('<ul class="perks"><li><b>Гарантия 12 месяцев</b>на новые моторы и комплекты</li><li><b>Установка и настройка</b>в мастерской в Санкт-Петербурге</li>'
         '<li><b>Оплата по счёту</b>возможна рассрочка</li><li><b>Юрлица и госзакупки</b>44&#8209;ФЗ, 223&#8209;ФЗ, АСТ&nbsp;ГОЗ</li></ul>')
def chk(name, val, label): return f'<label class="fc"><input type="checkbox" name="{name}" value="{val}"><span>{label}</span></label>'
filters = f"""<aside class="filters" id="filters">
  <div class="f-head"><b>Фильтры</b><button type="button" class="f-reset" id="fReset">Сбросить</button></div>
  <input class="f-search" id="fQ" type="search" placeholder="Модель, например DF140">
  <fieldset><legend>Товар</legend>{chk("kind","motor","Моторы")}{chk("kind","kit","Комплекты подключения")}</fieldset>
  <fieldset><legend>Мощность</legend>{chk("hp","0-60","до 60 л.с.")}{chk("hp","61-100","70–100 л.с.")}{chk("hp","101-140","115–140 л.с.")}{chk("hp","141-200","150–200 л.с.")}{chk("hp","201-999","225–325 л.с.")}</fieldset>
  <fieldset><legend>Управление</legend>{chk("ctrl","tiller","Румпельное")}{chk("ctrl","remote","Дистанционное")}</fieldset>
  <fieldset><legend>Транец</legend>{"".join(chk("tr",k,v) for k,v in TR.items())}</fieldset>
  <fieldset><legend>Вращение винта</legend>{chk("rot","right","Правое")}{chk("rot","any","Любое (выбирается)")}{chk("rot","counter","Контрвращение")}</fieldset>
</aside>"""
script = r"""<script>
(function(){
  var f=document.getElementById('filters'),grid=document.getElementById('grid'),cards=[].slice.call(grid.children),cnt=document.getElementById('cnt'),q=document.getElementById('fQ'),sort=document.getElementById('sort'),empty=document.getElementById('empty');
  function vals(n){return [].slice.call(f.querySelectorAll('input[name='+n+']:checked')).map(function(i){return i.value})}
  function apply(){
    var k=vals('kind'),hp=vals('hp'),c=vals('ctrl'),t=vals('tr'),r=vals('rot'),s=q.value.trim().toLowerCase(),n=0;
    cards.forEach(function(el){var d=el.dataset,h=+d.hp,ok=(!k.length||k.indexOf(d.kind)>=0)
      &&(!hp.length||(d.kind==='motor'&&hp.some(function(x){var p=x.split('-');return h>=+p[0]&&h<=+p[1]})))
      &&(!c.length||c.indexOf(d.ctrl)>=0)&&(!t.length||t.indexOf(d.tr)>=0)&&(!r.length||r.indexOf(d.rot)>=0)&&(!s||d.q.indexOf(s)>=0);
      el.hidden=!ok;if(ok)n++});
    var m=sort.value;cards.slice().sort(function(a,b){return m==='desc'?b.dataset.price-a.dataset.price:(m==='hp'?((a.dataset.kind==='kit')-(b.dataset.kind==='kit'))||a.dataset.hp-b.dataset.hp||a.dataset.price-b.dataset.price:a.dataset.price-b.dataset.price)}).forEach(function(el){grid.appendChild(el)});
    cnt.textContent=n;empty.hidden=n>0;
  }
  f.addEventListener('change',apply);q.addEventListener('input',apply);sort.addEventListener('change',apply);
  document.getElementById('fReset').onclick=function(){[].forEach.call(f.querySelectorAll('input[type=checkbox]'),function(i){i.checked=false});q.value='';apply()};
  document.getElementById('fToggle').onclick=function(){document.body.classList.toggle('f-open')};
  apply();
})();
</script>"""
nav, cl = crumbs([("Магазин", None)])
body = f"""{nav}
<article class="text wide">
  <h1>Магазин: <em>лодочные моторы</em></h1>
  <p class="lead">В каталоге — новые четырёхтактные подвесные моторы Suzuki от 40 до 325 л.с. и комплекты подключения. Под заказ привозим стационарные и подвесные двигатели Volvo Penta, Mercury, Yamaha и Weichai, а также редукторы Mercury и Volvo Penta. Предпродажная подготовка, установка и обслуживание — в нашей мастерской.</p>
  {PERKS}
  <div class="order-brands"><div><b>Под заказ: Volvo Penta, Mercury, Yamaha, Weichai</b><span>Стационарные и подвесные двигатели, редукторы Mercury и Volvo Penta. Подберём под ваше судно, рассчитаем цену и срок поставки.</span><span class="ob-links"><a href="/magazin/pod-zakaz-volvo-penta.html">Volvo Penta</a><a href="/magazin/pod-zakaz-mercury.html">Mercury</a><a href="/magazin/pod-zakaz-yamaha.html">Yamaha</a><a href="/magazin/pod-zakaz-weichai.html">Weichai</a><a href="/magazin/pod-zakaz-reduktory.html">Редукторы</a><a href="/magazin/komplekty-to.html">Комплекты для ТО</a><a href="/boty/podbor-zapchastej/">Подбор расходников</a></span></div><a href="tel:{PHONE}">{PHONE_TXT}</a></div>
  <div class="shop-layout">
    {filters}
    <div class="shop-main">
      <div class="shop-bar"><button type="button" class="f-toggle" id="fToggle">Фильтры</button><span>Найдено: <b id="cnt">{len(SHOP["items"])}</b></span>
        <label class="sort">Сортировка <select id="sort"><option value="hp">по мощности</option><option value="asc">сначала дешевле</option><option value="desc">сначала дороже</option></select></label></div>
      <div class="sc-grid" id="grid">{"".join(card(o) for o in motors + kits)}</div>
      <p class="shop-empty" id="empty" hidden>Ничего не найдено. Измените условия фильтра.</p>
      <p class="shop-note">Цены указаны на {UPD}. Наличие и срок поставки уточняйте по телефону. Оплата по счёту, возможна рассрочка — <a href="/magazin/usloviya.html">условия продажи</a>.</p>
    </div>
  </div>
  {ORDER}
</article>
{script}"""
listld = {"@type": "ItemList", "name": "Лодочные моторы Suzuki", "itemListElement": [{"@type": "ListItem", "position": i + 1, "url": SITE + f"/magazin/{o['slug']}.html"} for i, o in enumerate(SHOP["items"])]}
page("/magazin/index.html", "Купить лодочный мотор в Санкт-Петербурге: Suzuki, Volvo Penta, Mercury, Yamaha, Weichai — гарантия 12 месяцев", "Лодочные моторы Suzuki 40–325 л.с. с ценами. Под заказ — стационарные и подвесные двигатели Volvo Penta, Mercury, Yamaha, Weichai, редукторы Mercury и Volvo Penta. Гарантия 12 месяцев, установка и обслуживание в Санкт-Петербурге.", body, [cl, listld], priority="0.8")
SITEMAP[-1] = ("/magazin/", "0.8")
for o in SHOP["items"]:
    sp = o["sp"]
    rows_ = "".join(f"<tr><th>{lab}</th><td>{e(sp_val(k, sp[k]))}</td></tr>" for k, lab in SP_LABELS if sp.get(k))
    if o["kind"] == "motor":
        intro = (f'Четырёхтактный подвесной мотор Suzuki {e(sp.get("model", ""))} мощностью {e(sp.get("hp", ""))}: '
                 f'{e(sp.get("cyl", ""))} цилиндра, рабочий объём {e(sp.get("cc", ""))}, впрыск топлива. '
                 f'Управление {e(sp_val("control", sp.get("control", "")))}, транец {e(sp.get("transom", ""))} мм.').replace("6 цилиндра", "6 цилиндров").replace("впрыск топлива", "электронный впрыск топлива")
        desc = f'{o["title"]}: {sp.get("hp","")}, {sp.get("cc","")}, транец {sp.get("transom","")}. Цена {rub(o["price"])}. Поставка, установка и обслуживание в Санкт-Петербурге.'
    else:
        intro = f'{e(o["title"])}. Подбираем комплект под конкретный мотор и пост управления, выполняем монтаж и настройку.'
        desc = f'{o["title"]}. Цена {rub(o["price"])}. Подбор, монтаж и настройка в Санкт-Петербурге.'
    spec = f'<h2>Характеристики</h2><div class="tbl"><table>{rows_}</table></div>' if rows_ else ""
    rel = [x for x in SHOP["items"] if x["kind"] == o["kind"] and x is not o and (o["kind"] == "kit" or abs(hpnum(x) - hpnum(o)) <= 20)][:4]
    relh = f'<h2>Похожие</h2><div class="sc-grid sc-grid-4">{"".join(card(x) for x in rel)}</div>' if rel else ""
    nav, cl = crumbs([("Магазин", "/magazin/"), (o["title"], None)])
    body = f"""{nav}
<article class="text wide">
  <div class="shop-item">
    <div class="shop-item-img"><img src="{e(o["img"])}" alt="{e(o["title"])}"></div>
    <div>
      <p class="tag">Артикул {e(o["code"])}</p>
      <h1>{e(o["title"])}</h1>
      <p class="shop-big-price">{rub(o["price"])}</p>
      <p class="shop-stock">{e(o.get("status") or SHOP.get("status_default", "Под заказ, от 3 дней"))}</p>
      <p class="shop-note">Цена на {UPD}.</p>
      <p class="warranty">Гарантия 12 месяцев</p>
      <p>{intro}</p>
      <a class="shop-order-btn" href="#order">Узнать наличие и заказать</a>
      {ORDER}
    </div>
  </div>
  {spec}
  <div id="order" class="lead-form" data-type="shop" data-topic="Магазин: {e(o['title'])}" data-title="Узнать наличие и заказать" data-motor="{e(o['title'])}, арт. {e(o['code'])}, цена {rub(o['price'])} на {UPD}" data-motor-label="Модель" data-placeholder="Транец, вращение винта, тип управления, нужна ли установка"></div>
  <h2>Установка и обслуживание</h2>
  <p>Выполняем предпродажную подготовку, установку на лодку, подключение управления и приборов, настройку и плановое обслуживание моторов Suzuki. Подробнее — на странице <a href="/marki/suzuki.html">ремонт и ТО Suzuki</a>.</p>
  {relh}
</article>"""
    prod = {"@type": "Product", "name": o["title"], "sku": o["code"], "brand": {"@type": "Brand", "name": "Suzuki"}, "image": SITE + o["img"],
            "offers": {"@type": "Offer", "price": o["price"], "priceCurrency": "RUB", "availability": "https://schema.org/PreOrder", "url": SITE + f"/magazin/{o['slug']}.html", "seller": ORG, "warranty": {"@type": "WarrantyPromise", "durationOfWarranty": {"@type": "QuantitativeValue", "value": 12, "unitCode": "MON"}}}}
    page(f"/magazin/{o['slug']}.html", f"{o['title']} — купить в Санкт-Петербурге, цена", desc, body, [cl, prod], priority="0.6")


CALC = ('<div class="calc" id="calc"><h2>Калькулятор хранения и сезона</h2>'
        '<div class="calc-grid"><label>Длина судна на прицепе, м<input type="number" id="cL" min="1" step="0.1" value="7"></label>'
        '<label>Ширина судна на прицепе, м<input type="number" id="cW" min="0.5" step="0.1" value="2.5"></label>'
        '<label>Месяцев хранения<input type="number" id="cM" min="1" max="12" step="1" value="6"></label>'
        '<label>Мотор<select id="cC">' + "".join(f'<option value="{c["id"]}">{c["ru"]}</option>' for c in PR["classes"]) + '</select></label></div>'
        '<label class="calc-pk"><input type="checkbox" id="cP" checked> Пакет «Сезон под ключ»: консервация, хранение, расконсервация и ТО одним заказом</label>'
        '<div class="calc-out" id="cOut"></div>'
        '<p class="muted">Расчёт для порта «Морской фасад». Площадь считается по габаритам судна вместе с прицепом. Расчёт ориентировочный: цены работ указаны «от», запчасти и масла — отдельно.</p></div>'
        '<script>(function(){var P=' + json.dumps({"m2": PR["storage_m2"], "c": {c["id"]: c for c in PR["classes"]}}, ensure_ascii=False) + ';'
        'function f(n){return Math.round(n).toLocaleString("ru-RU")+" ₽"}'
        'function g(id){return document.getElementById(id)}'
        'function run(){var L=+g("cL").value||0,W=+g("cW").value||0,M=Math.max(1,Math.round(+g("cM").value||1)),a=Math.round(L*W*100)/100,st=a*P.m2,c=P.c[g("cC").value];'
        'var h="<div><span>Площадь</span><b>"+a.toLocaleString("ru-RU")+" м²</b></div><div><span>Хранение в месяц</span><b>"+f(st)+"</b></div><div><span>Хранение за "+M+" мес.</span><b>"+f(st*M)+"</b></div>";'
        'if(g("cP").checked){var tot=c.kons+st*M+c.raskons+c.to;h+="<div><span>Консервация</span><b>от "+f(c.kons)+"</b></div><div><span>Расконсервация</span><b>от "+f(c.raskons)+"</b></div><div><span>ТО перед сезоном</span><b>от "+f(c.to)+"</b></div><div class=\\"tot\\"><span>Сезон под ключ</span><b>от "+f(tot)+"</b></div>";}'
        'g("cOut").innerHTML=h;}["cL","cW","cM","cC","cP"].forEach(function(i){g(i).addEventListener("input",run);g(i).addEventListener("change",run);});run();'
        'var once=false;g("calc").addEventListener("input",function(){if(!once&&window.leadGoal){once=true;leadGoal("calc_used");}});})();</script>')

# ═══ 4d. Информационные страницы: цены, хранение, организациям, документы ═══
REV = ('<p class="reviews-links">Отзывы о нас: <a href="https://yandex.ru/maps/org/remont_katerov_ru/139491783887/reviews/" target="_blank" rel="noopener">Яндекс Карты</a> · '
       '<a href="https://2gis.ru/spb/firm/70000001111131394" target="_blank" rel="noopener">2ГИС</a></p>')
HOURS = 'Работаем с 9:00 до 18:00. Мы часто на выездах — пожалуйста, звоните заранее.'
ADDR = 'Санкт-Петербург, проспект Крузенштерна, 18, пассажирский порт «Морской фасад»'
MAP_URL = 'https://yandex.ru/maps/?pt=30.178689,59.944534&z=17&l=map'
ADDR2 = 'Приморское шоссе, 140, лит. АХ, посёлок Лисий Нос'
MAP_URL2 = 'https://yandex.ru/maps/org/remont_katerov_ru/192773985219/'   # карточка второго филиала
MAP_FRAME = '<div class="map-wrap"><iframe src="https://yandex.ru/map-widget/v1/?ll=30.178689%2C59.944534&z=16&pt=30.178689%2C59.944534%2Cpm2rdm" loading="lazy" title="Мастерская и хранение на карте" allowfullscreen></iframe></div>'
PRICES_UPD = "24.12.2026"   # когда последний раз менялась эта таблица; цены ТО по мощности — в tools/prices.json, у них своя дата
PRICES = [("Нормо-час работы механика", "от 3 000 ₽"), ("Диагностика двигателя и систем судна", "от 10 000 ₽"), ("Проверка отопителя: Webasto, Планар и другие", "12 000 ₽"),
          ("Техническое обслуживание мотора или двигателя", "от 15 000 ₽"), ("Консервация на зиму (подготовка к хранению)", "от 15 000 ₽"),
          ("Хранение на берегу в порту «Морской фасад», на охраняемой территории (площадь с прицепом)", "600 ₽ за м² в месяц"), ("Хранение и подъём судна краном в посёлке Лисий Нос", "по договорённости"), ("Выезд мастера к судну по Санкт-Петербургу и Ленинградской области", "по договорённости"), ("Работа в других регионах и за рубежом", "по договорённости")]
def price_table(rows):
    return '<div class="tbl"><table class="price-tbl"><tr><th>Услуга</th><th>Цена</th></tr>' + "".join(f"<tr><td>{a}</td><td><b>{b}</b></td></tr>" for a, b in rows) + "</table></div>"
CONTACT_BOX = f'<div class="box map-box"><h2>Мастерская на карте</h2>{MAP_FRAME}{REV}</div>'   # телефон, адреса и часы — в блоке контактов под текстом

nav, cl = crumbs([("Цены", None)])
body = f"""{nav}
<article class="text">
  <h1>Цены на <em>ремонт и обслуживание</em></h1>
  <p class="lead">Базовые цены на работы мастерской. Точную стоимость называем после осмотра или диагностики и фиксируем в смете до начала работ.</p>
  {price_table(PRICES)}
  <p>Стоимость запчастей, масел и материалов не входит в цену работ и рассчитывается отдельно. Объём работ и итоговую сумму согласуем с вами до начала ремонта. Цены на {PRICES_UPD}.</p>
  <h2>ТО и сезонные работы по мощности мотора</h2>
  {class_table()}
  {CALC}
  <h2>Что входит</h2>
  <ul>
    <li><b>Диагностика</b> — осмотр, чтение кодов неисправностей блока управления, замеры (компрессия, давление топлива, электрика), письменный перечень неисправностей и рекомендаций. Подробнее — <a href="/service-diagnostika.html">диагностика</a>.</li>
    <li><b>Техническое обслуживание</b> — работы по регламенту производителя: масла, фильтры, крыльчатка помпы, свечи, аноды, проверка систем. Регламенты по маркам: <a href="/marki/mercury.html">Mercury</a>, <a href="/marki/yamaha.html">Yamaha</a>, <a href="/marki/suzuki.html">Suzuki</a>, <a href="/marki/volvo-penta.html">Volvo Penta</a>.</li>
    <li><b>Консервация</b> — подготовка мотора и систем к зимнему хранению. Подробнее — <a href="/baza-znanij/konservaciya-lodochnogo-motora.html">как мы консервируем мотор</a> и <a href="/hranenie/">хранение</a>.</li>
    <li><b>Отопители</b> — чиним Webasto, Планар и другие, ставим новые. Подробнее — <a href="/remont-webasto/">ремонт и установка отопителей</a>.</li>
  </ul>
  <h2>Гарантия</h2>
  <p>Даём письменную гарантию. Её срок зависит от вида работ и использованных материалов и указывается в договоре или акте выполненных работ. На новые моторы из <a href="/magazin/">магазина</a> — гарантия 12 месяцев.</p>
  <h2>Для организаций</h2>
  <p>Работаем по договору и безналичному расчёту, участвуем в закупках по 44&#8209;ФЗ и 223&#8209;ФЗ. Подробнее — на странице <a href="/organizaciyam/">для организаций</a>.</p>
  {REVIEWS}
  <div class="lead-form" data-type="prices" data-topic="Цены" data-title="Узнать точную стоимость"></div>
  {CONTACT_BOX}
</article>"""
offers = {"@type": "OfferCatalog", "name": "Цены на услуги", "itemListElement": [{"@type": "Offer", "itemOffered": {"@type": "Service", "name": a}, "description": b} for a, b in PRICES]}
page("/ceny/index.html", "Цены на ремонт и обслуживание катеров и лодочных моторов в Санкт-Петербурге", "Нормо-час от 3 000 ₽, диагностика от 10 000 ₽, ТО от 15 000 ₽, консервация от 15 000 ₽, хранение на берегу 600 ₽/м² в месяц. Санкт-Петербург и Ленинградская область.", body, [cl, offers], priority="0.9")
SITEMAP[-1] = ("/ceny/", "0.9")

nav, cl = crumbs([("Хранение", None)])
body = f"""{nav}
<article class="text">
  <h1>Хранение <em>катеров и лодок</em></h1>
  <p class="lead">Хранение на берегу, на охраняемой территории рядом с нашей мастерской в Санкт-Петербурге. Консервация, обслуживание и подготовка к сезону — на месте.</p>
  {price_table([("Хранение на берегу, порт «Морской фасад»", "600 ₽ за м² в месяц"), ("Хранение и подъём судна краном, посёлок Лисий Нос", "по договорённости"), ("Консервация на зиму", "от 15 000 ₽"), ("Техническое обслуживание", "от 15 000 ₽"), ("Нормо-час работы механика", "от 3 000 ₽")])}
  {CALC}
  <h2>Условия</h2>
  <ul>
    <li><b>Порт «Морской фасад»:</b> судно стоит на берегу, на охраняемой территории рядом с мастерской. Доставка — только на прицепе.</li>
    <li><b>Посёлок Лисий Нос:</b> судно можно поднять из воды краном с причальной стенки. Цена — по договорённости. Адрес: {ADDR2} — <a href="{MAP_URL2}" target="_blank" rel="noopener">Яндекс Карты</a> · <a href="https://2gis.ru/spb/firm/70000001110960431" target="_blank" rel="noopener">2ГИС</a>.</li>
    <li>В порту «Морской фасад» стоимость считается по площади, которую занимает судно вместе с прицепом, за каждый месяц хранения. Пример: судно с прицепом 7 × 2,5 м = 17,5 м² — 10 500 ₽ в месяц.</li>
    <li><b>Сезон под ключ:</b> консервация осенью, хранение, расконсервация и ТО весной одним заказом — сумма по прайсу, считается в калькуляторе выше.</li>
    <li>Пока судно стоит у нас, можно сделать консервацию, ремонт и обслуживание — без перевозок между стоянкой и мастерской.</li>
    <li>На зиму судно можно <a href="/termousadochnaya-plenka/">упаковать в термоусадочную плёнку</a>.</li>
    <li>Если нужна защита не на один сезон, <a href="/poshiv-tentov-i-chehlov/">сошьём чехол по размерам судна</a>.</li>
  </ul>
  <h2>Что сделать перед хранением</h2>
  <p>Мотор и системы судна нужно законсервировать: заменить масла, обработать цилиндры, слить воду из систем охлаждения и пресной воды, обслужить аккумуляторы. Подробно — в статье <a href="/baza-znanij/konservaciya-lodochnogo-motora.html">консервация лодочного мотора</a>. Мы можем сделать это сами, см. <a href="/ceny/">цены</a>.</p>
  <div class="lead-form" data-type="storage" data-topic="Хранение" data-title="Забронировать место на хранение" data-motor-label="Длина и ширина судна на прицепе" data-placeholder="С какого месяца и на сколько"></div>
  {CONTACT_BOX}
</article>"""
page("/hranenie/index.html", "Хранение катеров и лодок на берегу в Санкт-Петербурге — 600 ₽/м² в месяц", "Хранение катеров и лодок на охраняемой территории рядом с мастерской: 600 ₽ за м² в месяц, доставка на прицепе. В посёлке Лисий Нос — подъём краном с причальной стенки. Консервация и обслуживание на месте.", body, [cl], priority="0.8")
SITEMAP[-1] = ("/hranenie/", "0.8")

# ═══ Упаковка в термоусадочную плёнку ═══
def film_page():
    nav, cl = crumbs([("Услуги", None), ("Упаковка в плёнку", None)])
    fq_html, fq_ld = faq_block([
      ("Сколько стоит упаковка катера в плёнку?", "Стоимость зависит от длины, ширины и высоты судна: от них зависит расход плёнки и время работы. Пришлите модель катера и фото в чат — посчитаем."),
      ("Не появится ли под плёнкой конденсат?", "Влага появляется, если закрыть мокрое судно наглухо. Поэтому катер сначала просушивают, а под плёнкой оставляют вентиляцию."),
      ("Можно ли использовать плёнку повторно?", "Нет. Весной плёнку разрезают и снимают, на следующий сезон судно упаковывают заново."),
      ("Чем плёнка отличается от тента?", "Тент многоразовый, но его нужно подгонять и следить за креплением. Плёнка после нагрева садится по форме судна и не хлопает на ветру, зато служит один сезон. Тенты и чехлы мы тоже шьём: <a href=\"/poshiv-tentov-i-chehlov/\">подробнее</a>."),
    ])
    pics = "".join(f'<figure><img src="/images/plenka/plenka-{i}.webp" alt="Катер на трейлере, упакованный в термоусадочную плёнку — фото {i}" loading="{"eager" if i == 1 else "lazy"}" width="1400" height="1050"></figure>' for i in range(1, 5))
    body = f"""{nav}
<article class="text">
  <h1>Упаковка <span style="hyphens:none">катера</span> <em>в плёнку</em></h1>
  <p class="lead">Упаковываем катера и лодки в термоусадочную плёнку на зиму. Она плотно облегает судно и защищает его от снега, дождя и грязи до весны.</p>
  <h2>Наша работа</h2>
  <p>Катер на трейлере после упаковки: плёнка закрывает палубу, рубку и борта.</p>
  <div class="gallery">{pics}</div>
  <h2>Что это даёт</h2>
  <ul>
    <li>Снег и вода не попадают в кокпит и каюту.</li>
    <li>Плёнка натянута по форме судна, поэтому не хлопает на ветру и не трёт борта, как плохо закреплённый тент.</li>
    <li>Палуба, остекление и обивка меньше пачкаются за зиму, весной проще готовить катер к спуску.</li>
  </ul>
  <h2>Как проходит упаковка</h2>
  <ol>
    <li>Осматриваем судно, убираем или закрываем мягким материалом всё, что может проколоть плёнку: леера, антенны, крепления.</li>
    <li>Ставим опоры, чтобы на плёнке не собирались снег и вода.</li>
    <li>Накрываем судно, закрепляем плёнку по корпусу и прогреваем: она садится и натягивается.</li>
    <li>Проверяем швы и оставляем вентиляцию.</li>
  </ol>
  <h2>Что сделать до упаковки</h2>
  <p>Мотор и системы нужно законсервировать заранее: после упаковки доступа к ним не будет. Слить воду, снять аккумуляторы, убрать вещи и просушить каюту. Подробнее — в статье <a href="/baza-znanij/konservaciya-lodochnogo-motora.html">консервация лодочного мотора</a>. Консервацию можем сделать сами, а судно поставить на <a href="/hranenie/">хранение рядом с мастерской</a>.</p>
  {fq_html}
  <div class="lead-form" data-type="film" data-topic="Упаковка в термоусадочную плёнку" data-title="Узнать стоимость упаковки" data-motor-label="Модель, длина и ширина катера" data-placeholder="Где стоит судно и когда нужна упаковка"></div>
  {CONTACT_BOX}
</article>"""
    page("/termousadochnaya-plenka/index.html", "Упаковка катера в термоусадочную плёнку на зиму в Санкт-Петербурге", "Упаковываем катера и лодки в термоусадочную плёнку для зимнего хранения в Санкт-Петербурге. Фото работы, порядок упаковки, что подготовить, ответы на вопросы.", body, [cl, svc_ld("Упаковка катеров в термоусадочную плёнку", "/termousadochnaya-plenka/"), fq_ld], image="images/plenka/plenka-1.webp", priority="0.8")
    SITEMAP[-1] = ("/termousadochnaya-plenka/", "0.8")
FILM_PAGE = film_page   # вызывается ниже, когда определены faq_block и svc_ld

nav, cl = crumbs([("Организациям", None)])
body = f"""{nav}
<article class="text">
  <h1>Для <em>организаций</em></h1>
  <p class="lead">Ремонт, обслуживание и поставка двигателей для судовладельцев, яхт-клубов, прокатов, баз отдыха и государственных заказчиков. Работаем по договору и безналичному расчёту.</p>
  <h2>Как работаем</h2>
  <ul>
    <li>Договор, счёт, акт выполненных работ, закрывающие документы.</li>
    <li>Участвуем в закупках по 44&#8209;ФЗ и 223&#8209;ФЗ, в том числе на площадке АСТ&nbsp;ГОЗ.</li>
    <li>Смета до начала работ, письменная гарантия — срок зависит от вида работ и материалов и указывается в договоре.</li>
    <li>Поставка подвесных и стационарных двигателей Suzuki, Volvo Penta, Mercury, Yamaha, Weichai и редукторов Mercury и Volvo Penta — см. <a href="/magazin/">магазин</a>.</li>
  </ul>
  <h2>Что делаем</h2>
  <p><a href="/service-diagnostika.html">Диагностика</a>, <a href="/service-mechanika.html">ремонт моторов и двигателей</a>, <a href="/service-elektrika.html">электрика</a>, <a href="/service-korpus.html">корпусные работы</a> (алюминий, сталь, стеклопластик), <a href="/service-interer.html">интерьер</a>, <a href="/service-proektirovanie.html">проектирование</a>, <a href="/service-upravlenie.html">управление проектом ремонта</a>, <a href="/hranenie/">хранение</a>. Примеры — в разделе <a href="/works.html">наши работы</a>, цены — на странице <a href="/ceny/">цены</a>.</p>
  <h2>Где мы работаем</h2>
  <ul>
    <li><b>Пассажирский порт «Морской фасад»</b> — здесь базируется наша мастерская.</li>
    <li><b>Посёлок Лисий Нос, Приморское шоссе, 140, лит. АХ</b> — вторая площадка: хранение судов и весь комплекс работ.</li>
    <li><b>Яхтенный порт «Смоленка»</b> — поднимаем и обслуживаем лодки.</li>
    <li><b>Яхт-клуб Санкт-Петербурга</b> — работаем с судами клуба.</li>
  </ul>
  <p>Выезжаем к судну по Санкт-Петербургу и Ленинградской области. По договорённости работаем в других регионах и за рубежом.</p>
  <h2>Реквизиты</h2>
  <p>ООО «Маньяна Менеджмент» (ООО «ММ») · ИНН 7814833438 · ОГРН 1247800002890. Полные реквизиты — по кнопке «Реквизиты» внизу страницы. Коммерческое предложение и договор пришлём на почту — напишите на <a href="mailto:info@mmgmt.ru">info@mmgmt.ru</a>.</p>
  <div class="lead-form" data-type="b2b" data-topic="Организации" data-title="Запросить КП" data-motor-label="Организация, ИНН" data-placeholder="Что нужно сделать или поставить, сроки, нужна ли закупка по 44-ФЗ / 223-ФЗ"></div>
  {CONTACT_BOX}
</article>"""
page("/organizaciyam/index.html", "Ремонт и обслуживание судов для организаций: договор, 44-ФЗ, 223-ФЗ, АСТ ГОЗ — Санкт-Петербург", "Ремонт, обслуживание и поставка двигателей для организаций: договор, безналичный расчёт, закупки по 44-ФЗ и 223-ФЗ, АСТ ГОЗ. Санкт-Петербург и Ленинградская область.", body, [cl], priority="0.8")
SITEMAP[-1] = ("/organizaciyam/", "0.8")

LEGAL = "Общество с ограниченной ответственностью «Маньяна Менеджмент» (ООО «ММ»), ИНН 7814833438, ОГРН 1247800002890, юридический адрес: 197755, г. Санкт-Петербург, п. Лисий Нос, ул. Ивановская, д. 10, стр. 1, кв. 26"
nav, cl = crumbs([("Политика обработки персональных данных", None)])
body = f"""{nav}
<article class="text">
  <h1>Политика обработки <em>персональных данных</em></h1>
  <p class="lead">Редакция от 13.12.2026. Документ составлен в соответствии с Федеральным законом от 27.07.2006 № 152-ФЗ «О персональных данных».</p>
  <h2>1. Общие положения</h2>
  <p>1.1. Настоящая Политика определяет порядок обработки и меры по защите персональных данных пользователей сайта remontkaterov.ru (далее — Сайт).</p>
  <p>1.2. Оператор персональных данных: {LEGAL}. Контакт для обращений по вопросам персональных данных: <a href="mailto:info@mmgmt.ru">info@mmgmt.ru</a>, телефон {PHONE_TXT}.</p>
  <p>1.3. Политика опубликована в свободном доступе на Сайте и действует в отношении всех персональных данных, которые Оператор получает через Сайт.</p>
  <h2>2. Какие данные обрабатываются</h2>
  <p>2.1. Данные, которые пользователь сообщает сам в обращении по почте, телефону или в мессенджерах: имя, номер телефона, адрес электронной почты, сведения о судне и двигателе, содержание обращения.</p>
  <p>2.2. Технические данные, которые собираются автоматически сервисом веб-аналитики Яндекс Метрика: файлы cookie, IP-адрес, сведения о браузере и устройстве, адреса просмотренных страниц, дата и время посещения.</p>
  <p>2.3. Оператор не обрабатывает специальные категории персональных данных и биометрические персональные данные.</p>
  <h2>3. Цели обработки</h2>
  <p>Ответ на обращение и заявку; консультация; подготовка сметы, коммерческого предложения и счёта; заключение и исполнение договора; улучшение работы Сайта и анализ посещаемости.</p>
  <h2>4. Правовые основания</h2>
  <p>Согласие пользователя на обработку персональных данных; заключение и исполнение договора, стороной которого является пользователь; требования законодательства Российской Федерации.</p>
  <h2>5. Порядок и условия обработки</h2>
  <p>5.1. Обработка включает сбор, запись, систематизацию, накопление, хранение, уточнение, использование, удаление и уничтожение персональных данных, с использованием средств автоматизации и без них.</p>
  <p>5.2. Сайт не передаёт заявки через собственные формы: кнопки заявки открывают на устройстве пользователя выбранное им приложение — Telegram, WhatsApp, MAX, почтовую программу или телефон — с подготовленным текстом обращения. Сообщение отправляет сам пользователь, и оно поступает Оператору через выбранный сервис на условиях этого сервиса. Для работы Сайта используются услуги хостинга. Веб-аналитика осуществляется сервисом Яндекс Метрика.</p>
  <p>5.3. Оператор не продаёт и не передаёт персональные данные третьим лицам, кроме случаев, указанных в п. 5.2, и случаев, предусмотренных законодательством.</p>
  <p>5.4. Персональные данные хранятся не дольше, чем этого требуют цели обработки, если иной срок не установлен законом или договором. Данные, полученные по заявке, которая не привела к заключению договора, удаляются по истечении 3 лет или раньше — по требованию пользователя.</p>
  <h2>6. Права пользователя</h2>
  <p>Пользователь вправе получить сведения об обработке своих персональных данных, потребовать их уточнения, блокирования или уничтожения, отозвать согласие на обработку, обжаловать действия Оператора в Роскомнадзоре или в суде. Для этого достаточно написать на <a href="mailto:info@mmgmt.ru">info@mmgmt.ru</a>. Оператор отвечает в течение 10 рабочих дней.</p>
  <h2>7. Защита данных</h2>
  <p>Оператор принимает правовые, организационные и технические меры для защиты персональных данных от неправомерного доступа, уничтожения, изменения, блокирования, копирования и распространения: ограничивает круг лиц с доступом к данным, использует защищённые соединения (HTTPS) и пароли.</p>
  <h2>8. Файлы cookie</h2>
  <p>Сайт использует файлы cookie для корректной работы и веб-аналитики. Пользователь может отключить cookie в настройках браузера; некоторые функции Сайта при этом могут работать некорректно.</p>
  <h2>9. Заключительные положения</h2>
  <p>Оператор вправе изменять Политику. Новая редакция вступает в силу с момента публикации на Сайте. Текст согласия на обработку персональных данных — на странице <a href="/soglasie/">согласие на обработку персональных данных</a>.</p>
</article>"""
page("/politika/index.html", "Политика обработки персональных данных — ООО «Маньяна Менеджмент»", "Политика обработки персональных данных пользователей сайта remontkaterov.ru, ООО «Маньяна Менеджмент».", body, [cl], priority="0.3")
SITEMAP[-1] = ("/politika/", "0.3")

nav, cl = crumbs([("Согласие на обработку персональных данных", None)])
body = f"""{nav}
<article class="text">
  <h1>Согласие на обработку <em>персональных данных</em></h1>
  <p class="lead">Отправляя заявку на сайте remontkaterov.ru и отмечая согласие, пользователь даёт настоящее согласие.</p>
  <p>Я, свободно, своей волей и в своём интересе, даю согласие оператору — {LEGAL} — на обработку моих персональных данных на следующих условиях.</p>
  <p><b>Персональные данные:</b> имя, номер телефона, адрес электронной почты, сведения о судне и двигателе, содержание обращения.</p>
  <p><b>Цели:</b> ответ на заявку и обращение, консультация, подготовка сметы, коммерческого предложения и счёта, заключение и исполнение договора.</p>
  <p><b>Действия с данными:</b> сбор, запись, систематизация, накопление, хранение, уточнение, использование, передача (предоставление доступа) лицам, обеспечивающим доставку заявок и работу сайта, удаление, уничтожение — с использованием средств автоматизации и без них.</p>
  <p><b>Срок:</b> согласие действует до достижения целей обработки, но не дольше 3 лет, либо до его отзыва.</p>
  <p><b>Отзыв согласия:</b> согласие можно отозвать в любой момент, направив письмо на <a href="mailto:info@mmgmt.ru">info@mmgmt.ru</a>. После отзыва Оператор прекращает обработку и уничтожает данные в течение 30 дней, если иное не предусмотрено законом.</p>
  <p>Порядок обработки описан в <a href="/politika/">политике обработки персональных данных</a>.</p>
</article>"""
page("/soglasie/index.html", "Согласие на обработку персональных данных — remontkaterov.ru", "Согласие пользователя сайта remontkaterov.ru на обработку персональных данных.", body, [cl], priority="0.3")
SITEMAP[-1] = ("/soglasie/", "0.3")

nav, cl = crumbs([("Магазин", "/magazin/"), ("Условия продажи", None)])
body = f"""{nav}
<article class="text">
  <h1>Условия продажи <em>и гарантия</em></h1>
  <p class="lead">Как купить мотор, комплект или запчасти в нашем магазине.</p>
  <h2>Заказ и оплата</h2>
  <ul>
    <li>Позвоните или напишите в Telegram или MAX: <a href="tel:{PHONE}">{PHONE_TXT}</a>, или на <a href="mailto:info@mmgmt.ru">info@mmgmt.ru</a>. Назовите модель или пришлите ссылку на товар.</li>
    <li>Подтверждаем наличие, срок поставки и цену и выставляем счёт. Онлайн-оплаты на сайте нет — оплата по счёту.</li>
    <li>Возможна рассрочка — условия обсуждаем индивидуально.</li>
    <li>Работаем с физическими и юридическими лицами, в том числе по 44&#8209;ФЗ и 223&#8209;ФЗ.</li>
  </ul>
  <h2>Цены</h2>
  <p>Цены в каталоге указаны на дату обновления, отмеченную на странице магазина. Окончательная цена и срок поставки указываются в счёте.</p>
  <h2>Получение и установка</h2>
  <p>Товар можно забрать в мастерской ({ADDR}) или заказать доставку — условия согласуем при заказе. Установку, подключение управления и приборов, настройку и обслуживание выполняем в мастерской.</p>
  <h2>Гарантия</h2>
  <p>На новые моторы и комплекты подключения — гарантия 12 месяцев. На работы по установке и ремонту — письменная гарантия, срок которой зависит от вида работ и использованных материалов и указывается в договоре или акте.</p>
  <h2>Возврат и обмен</h2>
  <p>Права покупателей-граждан, в том числе на возврат и обмен, соблюдаются в соответствии с Законом РФ «О защите прав потребителей». Для юридических лиц условия определяются договором поставки.</p>
  <div class="lead-form" data-type="shop" data-topic="Магазин" data-title="Узнать наличие и заказать" data-no-vessel="1" data-motor-label="Модель мотора"></div>
  {CONTACT_BOX}
</article>"""
page("/magazin/usloviya.html", "Условия продажи и гарантия — магазин remontkaterov.ru", "Как купить лодочный мотор: счёт, рассрочка, получение в мастерской, установка, гарантия 12 месяцев.", body, [cl], priority="0.4")


# ═══ 4e. Услуги: ремонт и обслуживание лодочных моторов ═══
def faq_block(items):
    h = "<h2>Частые вопросы</h2>" + "".join(f"<h3>{q}</h3><p>{a}</p>" for q, a in items)
    ld_ = {"@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": re.sub(r"<[^>]+>", "", a)}} for q, a in items]}
    return h, ld_
def svc_ld(name, url):
    return {"@type": "Service", "name": name, "serviceType": name, "provider": ORG, "url": SITE + url,
            "areaServed": [{"@type": "City", "name": "Санкт-Петербург"}, {"@type": "AdministrativeArea", "name": "Ленинградская область"}]}
def work_links(slugs):
    byslug = {p["slug"]: p for p in projects}
    return "<ul>" + "".join(f'<li><a href="/raboty/{s}.html">{e(byslug[s]["title"])}</a> — {e(byslug[s]["sub"].rstrip("."))}</li>' for s in slugs if s in byslug) + "</ul>"

nav, cl = crumbs([("Услуги", None), ("Ремонт лодочных моторов", None)])
fq_html, fq_ld = faq_block([
  ("Сколько стоит ремонт лодочного мотора?", "Работа — от 3 000 ₽ за нормо-час, диагностика — от 10 000 ₽. Точную стоимость называем после диагностики и согласуем смету до начала ремонта. Запчасти оплачиваются отдельно. <a href=\"/ceny/\">Все цены</a>."),
  ("Сколько времени занимает ремонт?", "Диагностика и мелкий ремонт — от 1 дня. Ремонт редуктора или головки блока — обычно несколько дней, срок зависит от наличия запчастей. Сроки фиксируем при согласовании сметы."),
  ("Можно ли отремонтировать мотор без снятия с лодки?", "Многие работы — диагностику, замену крыльчатки, свечей, фильтров, ремонт электрики — делаем прямо на лодке, в том числе с выездом по Санкт-Петербургу и Ленинградской области. Для капитального ремонта мотор снимаем и везём в мастерскую."),
  ("Даёте ли гарантию?", "Да, письменную. Срок зависит от вида работ и использованных материалов и указывается в договоре или акте."),
  ("Работаете ли с организациями?", "Да, по договору и безналичному расчёту, в том числе по 44&#8209;ФЗ и 223&#8209;ФЗ. <a href=\"/organizaciyam/\">Подробнее</a>."),
])
body = f"""{nav}
<article class="text">
  <h1>Ремонт <em>лодочных моторов</em> в СПб</h1>
  <p class="lead">Ремонтируем подвесные лодочные моторы Yamaha, Mercury, Suzuki, Tohatsu, Honda, Parsun и других марок — от замены крыльчатки до капитального ремонта. Мастерская в пассажирском порту «Морской фасад», выезд к лодке по Санкт-Петербургу и Ленинградской области.</p>
  {price_table([("Диагностика мотора", "от 10 000 ₽"), ("Нормо-час работы механика", "от 3 000 ₽"), ("Техническое обслуживание", "от 15 000 ₽"), ("Выезд к лодке по СПб и ЛО", "по договорённости")])}
  <h2>Что ремонтируем</h2>
  <ul>
    <li><b>Двигатель:</b> замер компрессии, ремонт головки блока, притирка клапанов, замена поршневых колец, прокладок и сальников, капитальный ремонт.</li>
    <li><b>Редуктор (дейдвуд):</b> вода или эмульсия в масле, замена сальников и подшипников, ремонт шестерён и муфты переключения, опрессовка. Подробнее — <a href="/baza-znanij/voda-v-reduktore.html">вода в редукторе</a>.</li>
    <li><b>Система охлаждения:</b> замена крыльчатки помпы, термостатов, чистка каналов, перегрев. См. <a href="/baza-znanij/peregrev-lodochnogo-motora.html">перегрев лодочного мотора</a>.</li>
    <li><b>Топливная система:</b> карбюраторы и инжекторы, топливные насосы и фильтры, сепараторы воды.</li>
    <li><b>Электрика и электроника:</b> стартер, генератор, реле, датчики, чтение кодов ошибок блока управления, электронное управление газом и реверсом.</li>
    <li><b>Гидроподъём (трим):</b> утечки, замена уплотнений, электромотор насоса.</li>
    <li><b>Моторы после утопления:</b> срочная разборка, промывка и восстановление.</li>
  </ul>
  <h2>Как работаем</h2>
  <ol>
    <li>Вы звоните или пишете в Telegram или MAX: <a href="tel:{PHONE}">{PHONE_TXT}</a>. Описываете марку, мощность и симптомы.</li>
    <li>Проводим диагностику и даём письменный перечень неисправностей со сметой.</li>
    <li>Согласуем стоимость и срок, заказываем запчасти.</li>
    <li>Ремонтируем, проверяем мотор на воде или в баке, выдаём акт и гарантию.</li>
  </ol>
  <h2>Марки</h2>
  <p>Регламенты и типовые неисправности: <a href="/marki/yamaha.html">Yamaha</a>, <a href="/marki/mercury.html">Mercury</a>, <a href="/marki/suzuki.html">Suzuki</a>. Документация производителей — в <a href="/dokumenty/">каталоге документов</a>. Новые моторы Suzuki — в <a href="/magazin/">магазине</a>.</p>
  <h2>Наши работы по моторам</h2>
  {work_links(["yamaha-300-v6-golovki-bloka", "mercury-verado-i-tohatsu", "mercury-verado-remni-i-generator", "elektromotor-trima", "sezonnoe-to-podvesnyh-motorov", "zamer-kompressii", "elektronnoe-upravlenie-mercury-dts"])}
  <h2>Если мотор не работает</h2>
  <p>Статьи о частых неисправностях: <a href="/baza-znanij/motor-ne-zavoditsya.html">мотор не заводится</a>, <a href="/baza-znanij/motor-glohnet.html">мотор глохнет</a>, <a href="/baza-znanij/motor-ne-nabiraet-oboroty.html">не набирает обороты</a>, <a href="/baza-znanij/svechi-lodochnogo-motora.html">свечи</a>.<span class="ru-only"> Прибор показывает код — <a href="/kody-oshibok/">расшифровка по маркам</a>.</span></p>
  {fq_html}
  {REVIEWS}
  <div class="lead-form" data-type="motor_repair" data-topic="Ремонт лодочного мотора" data-title="Заявка на ремонт"></div>
  {CONTACT_BOX}
</article>"""
page("/remont-lodochnyh-motorov/index.html", "Ремонт лодочных моторов в СПб — Yamaha, Mercury, Suzuki, Tohatsu, Honda | цены", "Ремонт подвесных лодочных моторов в Санкт-Петербурге: двигатель, редуктор, охлаждение, топливная система, электрика. Диагностика от 10 000 ₽, нормо-час от 3 000 ₽. Выезд по СПб и ЛО, гарантия.", body, [cl, svc_ld("Ремонт лодочных моторов", "/remont-lodochnyh-motorov/"), fq_ld], priority="0.9")
SITEMAP[-1] = ("/remont-lodochnyh-motorov/", "0.9")

nav, cl = crumbs([("Услуги", None), ("Обслуживание лодочных моторов", None)])
fq_html, fq_ld = faq_block([
  ("Как часто нужно обслуживать лодочный мотор?", "Обычно каждые 100 моточасов или раз в сезон — что наступит раньше. Первое ТО нового мотора — после обкатки, как правило через 20 часов. Точные интервалы — в регламенте производителя."),
  ("Сколько стоит ТО?", "Техническое обслуживание — от 15 000 ₽ за работу, расходные материалы оплачиваются отдельно. Стоимость зависит от мощности и модели мотора. <a href=\"/ceny/\">Все цены</a>."),
  ("Что входит в консервацию на зиму?", "Замена масла в двигателе и редукторе, обработка цилиндров консервационным маслом, промывка системы охлаждения, стабилизатор в топливо, обслуживание аккумулятора. Подробно — в статье <a href=\"/baza-znanij/konservaciya-lodochnogo-motora.html\">консервация лодочного мотора</a>."),
  ("Можно ли сделать ТО на лодке?", "Да, большую часть работ выполняем на месте, с выездом по Санкт-Петербургу и Ленинградской области. Можно также оставить лодку у нас на <a href=\"/hranenie/\">хранение</a> и сделать обслуживание там."),
])
body = f"""{nav}
<article class="text">
  <h1>Обслуживание <em>лодочных моторов</em></h1>
  <p class="lead">Плановое техническое обслуживание подвесных моторов по регламенту производителя, консервация на зиму и подготовка к сезону. Yamaha, Mercury, Suzuki, Tohatsu, Honda и другие марки. Санкт-Петербург и Ленинградская область.</p>
  {price_table([("Техническое обслуживание", "от 15 000 ₽"), ("Консервация на зиму", "от 15 000 ₽"), ("Нормо-час работы механика", "от 3 000 ₽"), ("Хранение на берегу", "600 ₽ за м² в месяц")])}
  <h2>Цены по мощности мотора</h2>
  {class_table()}
  <h2>Что входит в ТО</h2>
  <ul>
    <li>Замена масла и масляного фильтра в двигателе (четырёхтактные моторы).</li>
    <li>Замена масла в редукторе с проверкой на воду и стружку — <a href="/baza-znanij/maslo-v-reduktor.html">какое масло в редуктор</a>.</li>
    <li>Замена топливных фильтров и фильтра-сепаратора.</li>
    <li>Замена крыльчатки помпы и термостатов — <a href="/baza-znanij/impeller-replacement.html">замена крыльчатки</a>.</li>
    <li>Проверка и замена свечей зажигания — <a href="/baza-znanij/svechi-lodochnogo-motora.html">свечи лодочного мотора</a>.</li>
    <li>Замена анодов, смазка шлицов вала, подвески и узлов по регламенту.</li>
    <li>Проверка ремня ГРМ и приводных ремней, регулировка тяги газа и реверса.</li>
    <li>Чтение кодов ошибок блока управления, проверка зарядки и аккумулятора.</li>
  </ul>
  <h2>Сезонные работы</h2>
  <ul>
    <li><b>Консервация осенью</b> — подготовка мотора к зимнему хранению. <a href="/baza-znanij/konservaciya-lodochnogo-motora.html">Как мы это делаем</a>.</li>
    <li><b>Расконсервация весной</b> — подготовка к сезону и пробный запуск. <a href="/baza-znanij/raskonservaciya-lodochnogo-motora.html">Подробнее</a>.</li>
    <li><b>Хранение</b> — на охраняемой территории рядом с мастерской. <a href="/hranenie/">Условия и цены</a>.</li>
    <li><b>Упаковка на зиму</b> — в термоусадочную плёнку. <a href="/termousadochnaya-plenka/">Подробнее</a>.</li>
  </ul>
  <h2>Регламенты по маркам</h2>
  <p><a href="/marki/yamaha.html">Yamaha</a>, <a href="/marki/mercury.html">Mercury</a>, <a href="/marki/suzuki.html">Suzuki</a>, <a href="/marki/volvo-penta.html">Volvo Penta</a>. Если мотор уже неисправен — см. <a href="/remont-lodochnyh-motorov/">ремонт лодочных моторов</a>.</p>
  <h2>Примеры работ</h2>
  {work_links(["sezonnoe-to-podvesnyh-motorov", "konservaciya-podvesnyh-motorov", "mercury-verado-remni-i-generator", "volvo-penta-d4", "to-volvo-penta-d6"])}
  {fq_html}
  {REVIEWS}
  <div class="lead-form" data-type="motor_service" data-topic="Обслуживание лодочного мотора" data-title="Записаться на ТО"></div>
  {CONTACT_BOX}
</article>"""
page("/obsluzhivanie-lodochnyh-motorov/index.html", "Обслуживание лодочных моторов в СПб — ТО, консервация, подготовка к сезону | цены", "Техническое обслуживание лодочных моторов в Санкт-Петербурге: масла, фильтры, крыльчатка, свечи, аноды, коды ошибок. ТО от 15 000 ₽, консервация от 15 000 ₽. Yamaha, Mercury, Suzuki, Tohatsu.", body, [cl, svc_ld("Обслуживание лодочных моторов", "/obsluzhivanie-lodochnyh-motorov/"), fq_ld], priority="0.9")
SITEMAP[-1] = ("/obsluzhivanie-lodochnyh-motorov/", "0.9")

# ═══ 4f. Посадочные по алюминию ═══
FILM_PAGE()

# ═══ Пошив тентов и чехлов ═══
def tent_page():
    nav, cl = crumbs([("Услуги", None), ("Тенты и чехлы", None)])
    fq_html, fq_ld = faq_block([
      ("Сколько стоит сшить тент или чехол?", "Цена зависит от размера, ткани, числа окон, молний и креплений. Пришлите модель судна и фото в чат, назовём стоимость."),
      ("Сколько времени занимает пошив?", "Обычно от 3 до 10 дней. Точный срок называем после замера и выбора ткани."),
      ("Можно ли сшить по старому тенту?", "Старый тент пригодится как образец, но размеры всё равно сверяем на судне: со временем ткань вытягивается или садится."),
      ("Что лучше на зиму: чехол или плёнка?", "Чехол служит несколько сезонов, его можно снять и надеть самому. Плёнка плотнее облегает судно, но рассчитана на один сезон. <a href=\"/termousadochnaya-plenka/\">Про упаковку в плёнку</a>."),
    ])
    body = f"""{nav}
<article class="text">
  <h1>Пошив <em>тентов и чехлов</em></h1>
  <p class="lead">Шьём тенты и чехлы для катеров, яхт и лодок по размерам вашего судна. Снимаем мерки, помогаем выбрать ткань, подгоняем готовое изделие на месте.</p>
  <h2>Что шьём</h2>
  <ul>
    <li><b>Ходовой тент</b> — закрывает кокпит от дождя, ветра и брызг на ходу.</li>
    <li><b>Стояночный тент</b> — укрывает кокпит или всю палубу, пока судно стоит у причала.</li>
    <li><b>Чехол для хранения и перевозки</b> — на всё судно, для стоянки на берегу или дороги на прицепе.</li>
    <li><b>Чехлы на мотор, консоль и кресла</b> — защищают от солнца, воды и грязи.</li>
  </ul>
  <p>Шторки, матрасы и обивку мебели тоже делаем, они на странице <a href="/service-interer.html">интерьера</a>.</p>
  <h2>Какую ткань выбрать</h2>
  <ul>
    <li><b>Акриловая ткань, например Sunbrella</b> — пропускает воздух, отталкивает воду и медленно выгорает. Подходит для тентов, которые долго стоят на солнце.</li>
    <li><b>Ткань с покрытием ПВХ</b> — не пропускает воду, но и не дышит. Под таким чехлом нужна вентиляция, иначе соберётся конденсат.</li>
  </ul>
  <h2>Как работаем</h2>
  <ol>
    <li>Смотрим фото и модель судна, уточняем, где и как вы пользуетесь тентом.</li>
    <li>Снимаем размеры на судне: по дугам, поручням и точкам крепления.</li>
    <li>Согласуем ткань, цвет, окна, молнии, крепления, срок и цену.</li>
    <li>Шьём, примеряем на судне и подгоняем.</li>
  </ol>
  {fq_html}
  <div class="lead-form" data-type="tent" data-topic="Пошив тентов и чехлов" data-title="Узнать стоимость пошива" data-motor-label="Модель, длина и ширина судна" data-placeholder="Что нужно сшить и где стоит судно"></div>
  {CONTACT_BOX}
</article>"""
    page("/poshiv-tentov-i-chehlov/index.html", "Пошив тентов и чехлов для катеров, яхт и лодок в Санкт-Петербурге", "Шьём ходовые и стояночные тенты, чехлы для хранения и перевозки, чехлы на мотор и консоль по размерам судна. Замер, выбор ткани, подгонка на месте. Санкт-Петербург.", body, [cl, svc_ld("Пошив тентов и чехлов для катеров и яхт", "/poshiv-tentov-i-chehlov/"), fq_ld], priority="0.8")
    SITEMAP[-1] = ("/poshiv-tentov-i-chehlov/", "0.8")
tent_page()

# ═══ Отопители: ремонт и установка ═══
HEAT_CHECK = "12 000 ₽"   # проверка отопителя, цена от 24.12.2026; она же в ответах кибермеханика wb-price и price
def heat_page():
    nav, cl = crumbs([("Услуги", None), ("Отопители", None)])
    fq_html, fq_ld = faq_block([
      ("Сколько стоит ремонт Webasto?", f"Проверка стоит {HEAT_CHECK}, работа от 3 000 ₽ за нормо-час, запчасти отдельно. Точную сумму называем, когда нашли причину, до начала ремонта."),
      ("Сколько стоит установка отопителя?", "Цену называем после осмотра судна: она зависит от модели, места для отопителя и длины труб. Сам отопитель и материалы считаем отдельно."),
      ("Можно ли починить отопитель, не снимая его с катера?", "Питание, топливо, пульт и выхлоп проверяем на месте. Чтобы почистить камеру сгорания, отопитель снимают."),
      ("Стоит ли чинить старый отопитель?", "Свечу, сетку, прокладки, насос и вентилятор меняют по отдельности. Если прогорел теплообменник или вышел из строя блок управления, сравним цену ремонта с ценой нового отопителя. Новый тоже поставим."),
      ("Как часто обслуживать отопитель?", "Раз в месяц, даже летом, включайте его на 10 минут. Перед сезоном проверяйте топливо, трубы и разъёмы. Webasto Thermo Top Evo и Thermo Pro 90 полностью проверяют раз в 2 года."),
      ("Можно ли спать с включённым отопителем?", "Можно, если выхлоп герметичен по всей длине, а в каюте висит исправный датчик угарного газа."),
    ])
    own = "".join(f'<li><a href="/boty/kibermehanik/#{i}">{t}</a></li>' for i, t in (("wb-start", "Webasto не запускается"), ("cn-start", "Китайская автономка не запускается"), ("wb-smoke", "Отопитель дымит"), ("wb-weak", "Отопитель плохо греет"), ("wb-reset", "Как сбросить блокировку Webasto"), ("wb-remove", "Как снять отопитель с катера")))
    body = f"""{nav}
<article class="text">
  <h1>Ремонт и&nbsp;установка Webasto и&nbsp;других отопителей</h1>
  <p class="lead">Чиним воздушные и жидкостные отопители на катерах и яхтах: Webasto, Eberspächer, Планар, Бинар и китайские автономки. Ставим новые.</p>
  {price_table([("Проверка отопителя", HEAT_CHECK), ("Нормо-час работы механика", "от 3 000 ₽"), ("Свеча, сетка, прокладки, насос и другие детали", "отдельно, по смете"), ("Установка нового отопителя", "по смете после осмотра"), ("Выезд к судну по Санкт-Петербургу и Ленинградской области", "по договорённости")])}
  <h2>С чем обращаются</h2>
  <ul>
    <li><b>Не запускается или гаснет.</b> Чаще всего дело в топливе, просевшем напряжении, свече или забитом выхлопе.</li>
    <li><b>Дымит или пахнет выхлопом.</b> Выключите отопитель и не включайте до проверки: в выхлопе есть угарный газ.</li>
    <li><b>Греет слабо.</b> Закрыты решётки, в контуре воздух или камера сгорания заросла сажей.</li>
    <li><b>Показывает ошибку или заблокировался.</b> Блокировку снимаем после того, как нашли причину, иначе отопитель остановится снова.</li>
  </ul>
  <p class="ru-only">На пульте код? Посмотрите, что он значит: <a href="/kody-oshibok/webasto/">Webasto</a>, <a href="/kody-oshibok/eberspacher/">Eberspächer</a>, <a href="/kody-oshibok/planar/">Планар</a>, <a href="/kody-oshibok/binar/">Бинар</a>, <a href="/kody-oshibok/kitajskaya-avtonomka/">китайская автономка</a>.</p>
  <h2>Что делаем при ремонте</h2>
  <ul>
    <li>Читаем код и измеряем напряжение у отопителя в момент запуска.</li>
    <li>Проверяем свечу накала, вентилятор, топливный насос и датчики, неисправное меняем.</li>
    <li>Чистим камеру сгорания и теплообменник от сажи, ставим новую сетку и прокладки.</li>
    <li>Проверяем топливо от бака до отопителя: заборник, фильтр, шланги, хомуты.</li>
    <li>Осматриваем выхлоп по всей длине: стыки, хомуты, теплоизоляцию, выход через борт.</li>
    <li>У жидкостных отопителей проверяем антифриз и циркуляционный насос, выпускаем воздух из контура.</li>
  </ul>
  <h2>Как проходит ремонт</h2>
  <ol>
    <li>Вы пишете модель отопителя, код на пульте и что происходит. Модель указана на табличке на корпусе.</li>
    <li>Проверяем отопитель на судне или снимаем и везём в мастерскую.</li>
    <li>Называем причину, цену и срок. Ремонтируем после вашего согласия.</li>
    <li>Ставим отопитель на место, запускаем и проверяем в работе. Выдаём акт и письменную гарантию.</li>
  </ol>
  <h2>Ставим новые отопители</h2>
  <p>Сначала помогаем выбрать. Для одной-двух кают проще воздушный отопитель. Для нескольких кают, горячей воды и радиаторов нужен жидкостный. Мощность считаем по объёму кают и утеплению: слишком мощный отопитель быстро зарастает сажей.</p>
  <ul>
    <li><b>Выхлоп.</b> Выводим через борт выше волны, трубу ведём петлёй вверх и закрываем теплоизоляцией.</li>
    <li><b>Воздух для горения.</b> Берём не из каюты и подальше от выхлопа.</li>
    <li><b>Топливо.</b> Ставим заборник в баке, фильтр и насос.</li>
    <li><b>Питание.</b> Ведём отдельный провод с предохранителем у аккумулятора.</li>
    <li><b>Тепло.</b> Прокладываем шланги тёплого воздуха или подключаем радиаторы.</li>
    <li><b>Запуск.</b> Проверяем отопитель в работе и показываем, как им пользоваться.</li>
  </ul>
  <p>Чтобы мы подобрали отопитель, напишите тип судна, сколько на нём кают и нужна ли горячая вода.</p>
  <section class="ru-only"><h2>Проверьте сами</h2>
  <p>Часть неисправностей можно найти за десять минут без разборки. Кибермеханик подскажет, с чего начать:</p>
  <ul>{own}</ul></section>
  {fq_html}
  <div class="lead-form" data-type="heater" data-topic="Отопитель" data-title="Заявка на ремонт или установку" data-motor-label="Марка и модель отопителя" data-placeholder="Код на пульте и что происходит, а для установки число кают"></div>
  {CONTACT_BOX}
</article>"""
    page("/remont-webasto/index.html", "Ремонт и установка Webasto и других отопителей на катерах в СПб",
         f"Ремонт и установка отопителей на катерах и яхтах: Webasto, Eberspächer, Планар, Бинар, китайские автономки. Проверка {HEAT_CHECK}, нормо-час от 3 000 ₽. Санкт-Петербург и область.",
         body, [cl, svc_ld("Ремонт и установка отопителей на катерах и яхтах", "/remont-webasto/"), fq_ld], priority="0.8")
    SITEMAP[-1] = ("/remont-webasto/", "0.8")
heat_page()

def landing(slug, crumb, h1, lead, prices, sections, works, arts, faq, title, desc, topic):
    nav, cl = crumbs([("Услуги", "/service-korpus.html"), (crumb, None)])
    fq_html, fq_ld = faq_block(faq)
    arts_html = " · ".join(f'<a href="/baza-znanij/{a}.html">{e(META[a]["title"])}</a>' for a in arts if a in META)
    body = f"""{nav}
<article class="text">
  <h1>{h1}</h1>
  <p class="lead">{lead}</p>
  {price_table(prices)}
  <p class="muted">Цены на {PR_UPD}, указаны «от». Точную стоимость считаем после осмотра корпуса; материалы — отдельно.</p>
  {sections}
  <h2>Наши работы</h2>
  {work_links(works)}
  <p>Подробнее в библиотеке: {arts_html}.</p>
  {fq_html}
  <div class="lead-form" data-type="hull" data-topic="{topic}" data-title="Оценить работы по корпусу" data-motor-label="Модель и длина катера" data-placeholder="Что нужно сделать"></div>
  {CONTACT_BOX}
</article>"""
    page(f"/{slug}/index.html", title, desc, body, [cl, svc_ld(crumb, f"/{slug}/"), fq_ld], priority="0.8")
    SITEMAP[-1] = (f"/{slug}/", "0.8")

landing("svarka-alyuminievyh-katerov", "Сварка алюминиевых катеров", "Сварка <em>алюминиевых катеров</em>",
  "Аргонодуговая сварка алюминиевых корпусов: трещины, пробоины, реданы, замена листов обшивки и элементов набора. Варим в мастерской, в доке и по месту нахождения судна в Санкт-Петербурге и Ленинградской области.",
  [("Сварочные работы, нормо-час", "от 3 000 ₽"), ("Заварка трещины с подготовкой", "от 8 000 ₽"), ("Замена участка обшивки", "от 40 000 ₽"), ("Изготовление и установка редана", "от 25 000 ₽")],
  """<h2>Что делаем</h2>
  <ul><li>Заварка трещин по корпусу, транцу, реданам и килю — с засверловкой концов трещины и разделкой кромок.</li>
  <li>Заплаты и вварка новых листов вместо повреждённых и истончённых коррозией.</li>
  <li>Изготовление и замена реданов, проварка и усиление набора.</li>
  <li>Кронштейны, рымы, площадки и другие доработки корпуса.</li>
  <li>Проверка герметичности швов после сварки.</li></ul>
  <h2>Как работаем</h2>
  <ol><li>Осматриваем корпус, при необходимости снимаем старое покрытие в зоне ремонта.</li>
  <li>Согласуем объём и смету.</li>
  <li>Готовим кромки, варим аргоном присадкой под марку сплава корпуса.</li>
  <li>Зачищаем швы, проверяем герметичность, восстанавливаем покрытие — см. <a href="/pokraska-alyuminievyh-katerov/">покраска алюминия</a>.</li></ol>""",
  ["remont-alyuminievogo-korpusa-i-redanov", "zamena-uchastkov-obshivki"], ["svarka-alyuminievogo-katera", "zamena-listov-obshivki"],
  [("Можно ли варить алюминиевый катер на воде?", "Мелкий ремонт надводной части — иногда да. Подводную часть варим на берегу или в доке: шов должен быть сухим и чистым."),
   ("Нужно ли красить после сварки?", "Да, зону сварки зачищаем и восстанавливаем систему покрытия, иначе начнётся коррозия.")],
  "Сварка алюминиевых катеров в СПб — трещины, пробоины, реданы | цены", "Аргонодуговая сварка алюминиевых катеров в Санкт-Петербурге: трещины, пробоины, реданы, замена листов обшивки. В мастерской, в доке и по месту нахождения судна. От 3 000 ₽/ч.", "Сварка алюминия")

landing("pokraska-alyuminievyh-katerov", "Покраска алюминиевых катеров", "Покраска <em>алюминиевых катеров</em>",
  "Покраска алюминиевых катеров по системе покрытия: подготовка поверхности, грунт, эпоксидные слои, финишная краска и необрастающее покрытие без меди, безопасное для алюминия.",
  [("Покраска днища с необрастающим покрытием", "от 10 000 ₽ за метр длины"), ("Покраска бортов", "от 8 000 ₽ за метр длины"), ("Локальная покраска после ремонта", "от 15 000 ₽")],
  """<h2>Система покрытия</h2>
  <ul><li>Подготовка: удаление старого покрытия, пескоструй, обезжиривание.</li>
  <li>Адгезионный грунт для алюминия.</li>
  <li>Эпоксидные барьерные слои — защита от воды и коррозии.</li>
  <li>Финишная краска для бортов или необрастающее покрытие для днища.</li></ul>
  <p>Для алюминия не используем необрастающие краски на основе оксида меди: медь вызывает гальваническую коррозию корпуса. Подробно — в статье <a href="/baza-znanij/antifouling-dlya-alyuminiya.html">необрастающая краска для алюминия</a>.</p>
  <h2>Условия покраски</h2>
  <p>Красим в мастерской с контролем температуры и влажности: важно, чтобы температура поверхности была выше точки росы. Подробнее — <a href="/baza-znanij/kogda-mozhno-krasit.html">когда можно красить судно</a>. Подготовку поверхности делаем пескоструем — см. <a href="/peskostruj-korpusa/">пескоструйная обработка</a>.</p>""",
  ["gruntovka-i-pokraska-alyuminiya", "north-silver-1440", "udalenie-starogo-lkp"], ["pokraska-alyuminievogo-katera", "antifouling-dlya-alyuminiya", "kogda-mozhno-krasit"],
  [("Сколько держится покрытие?", "Зависит от подготовки и системы покрытия. Правильно нанесённая система служит несколько сезонов; необрастающий слой обновляют по рекомендации производителя краски."),
   ("Можно ли покрасить поверх старой краски?", "Если старое покрытие держится и совместимо с новым — да, после подготовки. Если отслаивается — снимаем до металла.")],
  "Покраска алюминиевого катера в СПб — грунт, эпоксид, необрастающее покрытие | цены", "Покраска алюминиевых катеров в Санкт-Петербурге по системе покрытия: подготовка, грунт, эпоксид, необрастающее покрытие без меди. От 10 000 ₽ за метр длины.", "Покраска алюминия")

landing("peskostruj-korpusa", "Пескоструйная обработка корпуса", "Пескоструйная <em>обработка корпуса</em>",
  "Пескоструйная очистка алюминиевых и стальных корпусов от старой краски, коррозии и обрастания перед покраской или ремонтом. Подбираем абразив и давление под металл, чтобы не повредить тонкий алюминий.",
  [("Пескоструй корпуса", "от 6 000 ₽ за метр длины"), ("Локальная очистка зоны ремонта", "от 8 000 ₽")],
  """<h2>Что делаем</h2>
  <ul><li>Удаляем старое лакокрасочное покрытие, коррозию и обрастание.</li>
  <li>Создаём шероховатость поверхности под грунт — от неё зависит, как будет держаться покрытие.</li>
  <li>Для алюминия используем неметаллический абразив и щадящий режим: металлический абразив и высокое давление повреждают тонкий лист.</li>
  <li>После очистки сразу грунтуем — алюминий быстро окисляется.</li></ul>
  <p>Подробно о тонкостях — в статье <a href="/baza-znanij/aluminium-sandblasting.html">пескоструйная очистка алюминия</a>. Дальше — <a href="/pokraska-alyuminievyh-katerov/">покраска</a> или <a href="/svarka-alyuminievyh-katerov/">сварка</a>.</p>""",
  ["udalenie-starogo-lkp", "gruntovka-i-pokraska-alyuminiya"], ["aluminium-sandblasting", "pokraska-alyuminievogo-katera"],
  [("Не повредит ли пескоструй алюминий?", "При правильном абразиве и давлении — нет. Режим подбираем под толщину листа."),
   ("Сколько времени занимает?", "Корпус катера — обычно 1–2 дня вместе с грунтованием.")],
  "Пескоструйная обработка корпуса катера в СПб — алюминий и сталь | цены", "Пескоструйная очистка корпусов катеров в Санкт-Петербурге: удаление краски, коррозии и обрастания, подготовка под покраску. От 6 000 ₽ за метр длины.", "Пескоструй корпуса")

# ═══ 4g. Магазин: под заказ и комплекты ТО ═══
UNDER = [
  ("volvo-penta", "Volvo Penta", "Стационарные дизельные и бензиновые двигатели, поворотно-откидные колонки Aquamatic, системы IPS и запчасти.", ["Дизели серий D1–D2 для парусных яхт", "Дизели D3, D4, D6, D8, D11, D13 для катеров и рабочих судов", "Бензиновые V6 и V8 с колонками", "Колонки DPS, DPH, SX и их узлы"]),
  ("mercury", "Mercury", "Подвесные моторы FourStroke и Verado, стационарные MerCruiser, дизели Mercury Diesel, электронное управление DTS.", ["Подвесные моторы 2,5–600 л.с.", "Стационарные MerCruiser с колонками Alpha и Bravo", "Дизели Mercury Diesel", "Электронное управление и приборы SmartCraft"]),
  ("yamaha", "Yamaha", "Четырёхтактные подвесные моторы Yamaha малой и большой мощности, электронное управление и приборы.", ["Подвесные моторы 2,5–450 л.с.", "Моторы с румпельным и дистанционным управлением", "Электронное управление и приборы"]),
  ("weichai", "Weichai", "Судовые дизельные двигатели и дизель-генераторы Weichai для катеров, рабочих и коммерческих судов.", ["Судовые дизели разной мощности", "Дизель-генераторы", "Поставка с документами для регистрации"]),
  ("reduktory", "Редукторы Mercury и Volvo Penta", "Редукторы подвесных моторов Mercury и редукторы колонок Volvo Penta — в сборе и по узлам.", ["Редукторы в сборе", "Шестерни, валы, подшипники и уплотнения", "Подбор по серийному номеру мотора или колонки"]),
]
for slug, name, lead, items in UNDER:
    nav, cl = crumbs([("Магазин", "/magazin/"), (f"{name} под заказ", None)])
    body = f"""{nav}
<article class="text">
  <h1>{e(name)} <em>под заказ</em></h1>
  <p class="lead">{e(lead)} Подбираем под ваше судно, поставляем, устанавливаем и обслуживаем.</p>
  <h2>Что привозим</h2>
  <ul>{"".join(f"<li>{e(x)}</li>" for x in items)}</ul>
  <h2>Как заказать</h2>
  <ol><li>Расскажите о судне: тип, длина и водоизмещение, нужная мощность, тип управления; для редукторов — модель и серийный номер.</li>
  <li>Подбираем модель и комплектацию, называем цену и срок поставки — от 3 дней для позиций со склада дистрибьютора.</li>
  <li>Выставляем счёт; возможна рассрочка. Работаем с физическими и юридическими лицами, в том числе по 44&#8209;ФЗ и 223&#8209;ФЗ.</li>
  <li>Устанавливаем в мастерской и выполняем первое ТО.</li></ol>
  <p>Гарантия на новые моторы — 12 месяцев. <a href="/magazin/usloviya.html">Условия продажи</a>.</p>
  <div class="lead-form" data-type="shop_order" data-topic="Под заказ: {e(name)}" data-title="Запросить цену и срок" data-motor="{e(name)} " data-motor-label="Марка, мощность или модель" data-placeholder="Судно, нужная мощность, тип управления, сроки"></div>
  {CONTACT_BOX}
</article>"""
    page(f"/magazin/pod-zakaz-{slug}.html", f"{name} под заказ — купить в Санкт-Петербурге", f"{name}: поставка под заказ, подбор под судно, установка и обслуживание в Санкт-Петербурге. Цена и срок — по запросу. Гарантия 12 месяцев.", body, [cl, svc_ld(f"Поставка {name}", f"/magazin/pod-zakaz-{slug}.html")], priority="0.6")

KITS = [
  ("Suzuki DF9.9–DF20", "масло 4T FC-W, масляный фильтр, масло в редуктор, крыльчатка помпы, свеча, топливный фильтр, аноды"),
  ("Suzuki DF40–DF60", "масло 4T FC-W, масляный фильтр, масло в редуктор, крыльчатка помпы с ремкомплектом, свечи, топливные фильтры, аноды"),
  ("Suzuki DF90–DF140", "масло 4T FC-W, масляный фильтр, масло в редуктор, ремкомплект помпы, свечи, фильтр-водоотделитель, термостат, аноды"),
  ("Suzuki DF150–DF300", "масло 4T FC-W, масляный фильтр, масло в редуктор, ремкомплект помпы, свечи, фильтры топливные, термостаты, аноды"),
  ("Yamaha F9.9–F20", "масло 4T FC-W, масляный фильтр, масло в редуктор, крыльчатка помпы, свеча, топливный фильтр, аноды"),
  ("Yamaha F40–F70", "масло 4T FC-W, масляный фильтр, масло в редуктор, ремкомплект помпы, свечи, топливные фильтры, аноды"),
  ("Yamaha F150–F300", "масло 4T FC-W, масляный фильтр, масло в редуктор, ремкомплект помпы, свечи, фильтр-водоотделитель, термостаты, аноды"),
  ("Mercury FourStroke 40–115", "масло 4T FC-W, масляный фильтр, масло в редуктор, ремкомплект помпы, свечи, топливные фильтры, аноды"),
  ("Mercury Verado", "масло, масляный фильтр, масло в редуктор, ремкомплект помпы, свечи, топливный фильтр-водоотделитель, приводной ремень, аноды"),
  ("Volvo Penta D4 / D6", "масло, масляный и топливные фильтры, воздушный фильтр, крыльчатка насоса забортной воды, приводные ремни, аноды"),
  ("Tohatsu MFS 9.8–30", "масло 4T FC-W, масляный фильтр, масло в редуктор, крыльчатка помпы, свечи, топливный фильтр, аноды"),
  ("Honda BF40–BF100", "масло 4T FC-W, масляный фильтр, масло в редуктор, ремкомплект помпы, свечи, топливный фильтр, аноды"),
]
nav, cl = crumbs([("Магазин", "/magazin/"), ("Комплекты для ТО", None)])
kit_rows = "".join(f"<tr><td><b>{e(m)}</b></td><td>{e(c)}</td></tr>" for m, c in KITS)
body = f"""{nav}
<article class="text">
  <h1>Комплекты <em>для ТО</em></h1>
  <p class="lead">Всё для планового обслуживания на 100 часов или сезон одним заказом. Состав уточняем по серийному номеру мотора — у одной модели разных лет детали могут отличаться. Номера деталей для своей модели можно посмотреть в <a href="/magazin/rashodniki/">подборе расходников</a>.</p>
  <div class="tbl"><table class="kit-tbl"><tr><th>Мотор</th><th>Состав комплекта</th></tr>{kit_rows}</table></div>
  <p>Номера фильтров, свечей, крыльчаток и анодов для своей модели можно найти в <a href="/boty/podbor-zapchastej/">подборе расходников</a> (раздел «Инструменты»).</p>
  <p>Стоимость комплекта называем после подбора по серийному номеру. Можно заказать <b>ТО под ключ</b> — комплект и работу: <a href="/obsluzhivanie-lodochnyh-motorov/">обслуживание лодочных моторов</a>, цены работ — на странице <a href="/ceny/">цены</a>.</p>
  <div class="lead-form" data-type="kit" data-topic="Комплект ТО" data-title="Заказать комплект для ТО" data-no-vessel="1" data-motor-label="Марка, модель и серийный номер мотора" data-placeholder="Только комплект или ТО под ключ"></div>
  {CONTACT_BOX}
</article>"""
page("/magazin/komplekty-to.html", "Комплекты для ТО лодочных моторов Suzuki, Yamaha, Mercury, Volvo Penta — СПб", "Комплекты для ТО лодочных моторов на 100 часов: масло, фильтры, крыльчатка, свечи, аноды. Подбор по серийному номеру, ТО под ключ в Санкт-Петербурге.", body, [cl], priority="0.6")

CANLAB_TEMPLATE = r"""
<article class="text wide">
  <h1>Лаборатория <em>CAN</em></h1>
  <p class="lead">Наша программа для диагностики: читает данные мотора напрямую с шины CAN — обороты, температуры, давления, напряжение и ошибки — на телефоне, планшете или компьютере. Блок мотора только читается, в него ничего не пишется.</p>
<style>
.cl-head{display:flex;gap:30px;align-items:flex-start;margin:30px 0 10px}
.cl-icon{flex:0 0 auto;width:112px;height:112px;border-radius:24px;box-shadow:0 12px 32px rgba(10,20,44,.18)}
.cl-head>div{flex:1;min-width:0}
.cl-btn{display:inline-flex;flex-direction:column;align-items:flex-start;min-height:54px;padding:12px 30px;margin:16px 0 8px;background:var(--orange);color:#fff;font:600 19px/1.15 var(--sans);text-decoration:none}
.cl-btn:hover{background:var(--orange-d)}
.cl-btn span{font-weight:400;font-size:14px;opacity:.9;margin-top:4px}
.cl-need{list-style:none;padding:0;margin:20px 0 10px}
.cl-need li{padding:14px 0;border-top:1px solid var(--line)}
.cl-need li:last-child{border-bottom:1px solid var(--line)}
@media(max-width:640px){.cl-head{flex-direction:column;gap:18px}.cl-icon{width:96px;height:96px}.cl-btn{display:flex}}
</style>
  <div class="cl-head">
    <img class="cl-icon" src="/boty/canlab/canlab.webp" width="112" height="112" alt="Лаборатория CAN">
    <div>
      <p>Мы сделали её для своей работы и открываем для механиков и владельцев. Подключаете адаптер к шине мотора — программа сама определяет скорость шины, подбирает мотор и показывает живые приборы, ведёт запись выезда и разбирает её: где проседают обороты, какие ошибки в блоке, что проверить.</p>
      <a class="cl-btn" href="/boty/canlab/CanLab.apk" download>Скачать для Android<span>APK · версия {VER} · {MB} МБ</span></a>
      <p class="muted">Только Android — телефон или планшет. iPhone не поддерживается. Для компьютера (Mac) программа ставится отдельно — напишите нам.</p>
    </div>
  </div>

  <h2>Что показывает</h2>
  <ul>
    <li>Живые приборы: обороты, температура охлаждающей жидкости и воздуха на впуске, давления, напряжение, положение дросселя, расход — то, что отдаёт блок мотора.</li>
    <li>Ошибки и параметры из блока по OBD — там, где мотор это поддерживает.</li>
    <li>Запись выезда и её разбор: провалы оборотов, тренды, вероятные причины и чем их проверить.</li>
  </ul>

  <h2>Для каких моторов</h2>
  <ul>
    <li>Бензиновые GM и Marine Power (блок E38 и похожие).</li>
    <li>Mercury SmartCraft.</li>
    <li>Дизели по стандарту J1939: FPT / IVECO, Cummins, Volvo Penta, Yanmar и другие.</li>
    <li>Моторы, выведенные в NMEA 2000 через шлюз (Yamaha, Mercury, Honda).</li>
    <li>Незнакомый мотор — режим «Новый мотор»: программа помогает найти обороты и другие датчики по показаниям штатных приборов.</li>
  </ul>

  <section class="bot-card">
    <h2>Что нужно: переходник и подключение</h2>
    <p class="bot-lead">Сама программа шину не «видит» — ей нужен адаптер, который снимает шину CAN мотора и отдаёт её на телефон или компьютер.</p>
    <ul class="cl-need">
      <li><b>Адаптер CANalyst-II</b> — USB-анализатор шины CAN (два канала). Это и есть переходник между мотором и телефоном.</li>
      <li><b>Кабель-переходник USB-OTG</b> для телефона или планшета Android: с USB-C или micro-USB на USB-A, чтобы подключить адаптер к телефону. При подключении Android спросит разрешение на USB — нажмите «Разрешить».</li>
      <li><b>Подключение к мотору</b> — к диагностическому разъёму или шине CAN. На адаптере канал CAN1: контакт&nbsp;1 — CAN-H, контакт&nbsp;2 — масса (GND), контакт&nbsp;3 — CAN-L. Скорость шины 250 или 500 кбит/с программа подбирает сама.</li>
      <li><b>Компьютер</b> (Mac или Windows): адаптер подключается в USB напрямую, программа ставится отдельно.</li>
    </ul>
    <p class="muted">Где взять адаптер и как подключиться именно к вашему мотору — подскажем. Для некоторых моторов нужен ещё переходник с диагностического разъёма мотора на клеммы CAN; он зависит от марки.</p>
  </section>

  <h2>Безопасно для мотора</h2>
  <p>Программа блок мотора только читает: ничего не пишет в память, не меняет настройки и не сбрасывает ошибки. Для моторов Mercury есть отдельная кнопка обмена с блоком, чтобы он начал отдавать данные, — она отправляет только известную последовательность Mercury, в память блока не пишет и останавливается на первом непонятном ответе.</p>

  <p class="bot-disclaimer"><b>Инструмент для специалистов, носит справочный характер.</b> Расшифровка данных и определение моторов могут содержать неточности; на разных моторах одной марки раскладка данных может отличаться. Показания программы — не основание для ремонта без проверки. Подключайтесь к мотору аккуратно и не отвлекайтесь на управление судном на ходу. ООО «Маньяна Менеджмент» не несёт ответственности за последствия использования программы и подключения к мотору.</p>

  <p class="muted">Нужна диагностика руками наших механиков? <a href="/service-diagnostika.html">Диагностика</a> · <a href="/ceny/">цены</a>.</p>
</article>"""

# ═══ Общий блок подбора расходников (магазин и «Инструменты») ═══
sys.path.insert(0, "tools/rashodniki"); import extra_brands; extra_brands.main()   # марки, которых нет в базе sqlite (Mercury Diesel QSD)
RASH = json.load(open("assets/rashodniki/index.json", encoding="utf-8"))
RASH_V = hashlib.md5(open("assets/rashodniki/index.json", "rb").read() + open("assets/rashodniki/shop.js", "rb").read()).hexdigest()[:8]
RASH_ORDER = ["Suzuki", "Yamaha", "Mercury", "Mercury Diesel", "Tohatsu", "Honda", "Parsun", "Volvo Penta", "MerCruiser", "Yanmar"]
RASH["brands"].sort(key=lambda b: (RASH_ORDER.index(b["b"]) if b["b"] in RASH_ORDER else 99, b["b"]))
RASH_TOTAL = sum(b["k"] for b in RASH["brands"])
RASH_MODELS = sum(b["n"] for b in RASH["brands"])
rash_opts = "".join(f'<option value="{b["f"]}">{e(b["b"])} — {b["n"]} мод.</option>' for b in RASH["brands"])
RASH_BLOCK = f"""  <div class="rash-ctl">
    <label>Марка<select id="rB"><option value="">— выберите —</option>{rash_opts}</select></label>
    <label>Поиск модели<input id="rQ" type="search" placeholder="DF140, F150, D4…" disabled></label>
    <label>Модель<select id="rM" disabled></select></label>
    <label>Какое ТО<select id="rH" disabled><option>—</option></select></label>
  </div>
  <div id="rRes"></div>
  <p class="muted rs-foot">Данные — по каталогам и руководствам производителей на {RASH["upd"]}. Номер сверяйте по серийному номеру мотора: у одной модели разных лет детали могут отличаться.</p>
"""
RASH_JS = f'<script>window.RASH_V="{RASH_V}"</script><script src="/assets/rashodniki/shop.js?v={RASH_V}" defer></script>'

# ═══ Таблицы расходников по маркам — тот же подбор текстом, чтобы его видели поисковики и ИИ ═══
# Источник тот же, что у интерактивного подбора (assets/rashodniki/<марка>.json). Строки «по аналогии» сюда не берём.
RD_TYPES = [("oil", "Масляный фильтр"), ("fuel", "Топливный фильтр"), ("fuel_element", "Вставка топливного фильтра"), ("separator", "Фильтр-сепаратор"), ("separator_element", "Вставка сепаратора"),
            ("spark", "Свеча зажигания"), ("glow", "Свеча накаливания"), ("impeller", "Крыльчатка"), ("belt", "Ремень"), ("thermostat", "Термостат"), ("anode", "Анод")]
RD_OPS = {"replace": "замена", "inspect": "осмотр", "inspect_condition": "осмотр, замена по состоянию", "inspect_adjust": "проверка и регулировка", "drain": "слив воды", "clean": "очистка"}
RD_TN = dict(RD_TYPES)
def rd_uniq(xs): return list(dict.fromkeys(x for x in xs if x))
def natkey(x): return [int(c) if c.isdigit() else c.lower() for c in re.split(r"(\d+)", x)]
def rd_model(b, m): return m[len(b) + 1:] if m.upper().startswith(b.upper() + " ") else m
def rd_period(r):
    t = " или ".join(x for x in [(f"{r[3]}–" if r[3] and r[3] != r[4] else "") + f"{r[4]} мч" if r[4] else "", f"{r[5]} мес." if r[5] else "", f"{r[6]} дн." if r[6] else ""] if x)
    return {"initial": "первое ТО через ", "milestone": "на отметке "}.get(r[2], "каждые ") + t if t else ""
def rd_years(y, lim):
    y = re.sub(r"^(\d{4})–\1$", r"\1", str(y or ""))
    return "" if not y or all(c in lim for c in re.findall(r"\d{4}", y)) else f"годы: {y}"
def rd_rows(m):
    """узел → (номера с применимостью, периодичность из последней редакции); только прямые данные источников"""
    parts, rules, newest = collections.OrderedDict(), collections.OrderedDict(), {}
    for p in m["p"]:
        if p[11]: continue
        lim = p[4] if p[4] and not p[4].startswith("Редакция ") else ""
        k = (RD_TN.get(p[10]) or p[0], p[1], p[2])
        parts.setdefault(k, []).append("; ".join(rd_uniq([lim, rd_years(p[5], lim)])))
    direct = [r for r in m["r"] if not r[11]]
    for r in direct:
        if r[8] and r[8] > newest.get(r[0], ""): newest[r[0]] = r[8]
    for r in direct:
        if (r[8] and r[8] != newest[r[0]]) or not rd_period(r): continue
        note = f" ({r[7]})" if r[7] and re.search("[а-яё]", r[7]) and len(r[7]) < 90 and r[7].lower().rstrip("ы") != RD_TN.get(r[0], "").lower() else ""
        rules.setdefault(RD_TN.get(r[0], r[0]), []).append(f"{RD_OPS.get(r[1], r[1])}{note} — {rd_period(r)}")
    order = [n for _, n in RD_TYPES]
    nodes = sorted({k[0] for k in parts} | set(rules), key=lambda n: (order.index(n) if n in order else 99, n))
    return tuple((n, tuple((k[1], k[2], "; ".join(rd_uniq(v)[:3])) for k, v in parts.items() if k[0] == n), tuple(rd_uniq(rules.get(n, [])))) for n in nodes)
RD_PAGES = []
RD_MIN = 9   # марки с меньшим числом моделей остаются только в интерактивном подборе
for br in RASH["brands"]:
    bname, bslug = br["b"], br["f"]
    data = json.load(open(f"assets/rashodniki/{bslug}.json", encoding="utf-8"))
    groups, nmod = collections.OrderedDict(), 0
    for m in sorted(data["e"], key=lambda m: natkey(rd_model(bname, m["m"]))):
        rows = rd_rows(m)
        if not any(r[1] for r in rows): continue   # без подтверждённых номеров таблица не нужна
        nmod += 1
        groups.setdefault(rows, []).append(m)
    if nmod < RD_MIN: continue
    secs, toc, ids, ncat = [], [], set(), collections.Counter()
    for rows, ms in groups.items():
        names = rd_uniq([rd_model(bname, m["m"]) + (f" (№ {m['sn']})" if m["sn"] else "") for m in ms])
        aid = base = slugify(names[0]) or "m"
        n = 2
        while aid in ids: aid, n = f"{base}-{n}", n + 1
        ids.add(aid)
        head = ", ".join(names[:6]) + (f" и ещё {len(names) - 6}" if len(names) > 6 else "")
        toc.append(f'<a href="#{aid}">{e(names[0])}{f" +{len(names)-1}" if len(names) > 1 else ""}</a>')
        srcs = rd_uniq([data["src"][p[8]][0] for m in ms for p in m["p"] if not p[11] and p[8] is not None and p[8] >= 0])
        for r in rows:
            if r[1]: ncat[r[0]] += len(ms)
        tr = "".join(f"<tr><td>{e(nd)}</td><td>" + ("<br>".join(f"<b>{e(num)}</b> {e(mk)}" + (f' <span class="muted">— {e(lim)}</span>' if lim else "") for num, mk, lim in ps) or "—")
                     + "</td><td>" + ("<br>".join(e(x) for x in rl) or "—") + "</td></tr>" for nd, ps, rl in rows)
        secs.append(f'<section id="{aid}"><h2 style="overflow-wrap:anywhere">{e(bname)} {e(head)}</h2>'
                    + (f'<p class="muted">Все модели группы: {e(", ".join(names))}.</p>' if len(names) > 6 else "")
                    + f'<div class="tbl"><table><tr><th>Узел</th><th>Номер детали</th><th>Периодичность по руководству</th></tr>{tr}</table></div>'
                    + (f'<p class="muted">Источник: {e("; ".join(srcs[:3]))}{" и другие" if len(srcs) > 3 else ""}.</p>' if srcs else "") + "</section>")
    path = f"/boty/rashodniki-{bslug}.html"
    what = ", ".join(c.lower() for c, _ in ncat.most_common(5))
    nav, cl = crumbs([("Инструменты", "/boty/"), (f"Расходники {bname}", None)])
    mk_link = f' Ремонт и обслуживание — на странице <a href="/marki/{bslug}.html">{e(bname)}</a>.' if bslug in B.BRANDS else ""
    if bname in kody.URL: mk_link += f'<span class="ru-only"> Мотор показывает код или мигает лампой — <a href="{kody.URL[bname]}">{e(kody.TITLE[bname][0].lower() + kody.TITLE[bname][1:])}</a>.</span>'
    body = f"""{nav}
<article class="text wide">
  <h1>Расходники <em>{e(bname)}</em></h1>
  <p class="lead">Номера деталей для ТО и периодичность обслуживания, моделей в таблицах: {nmod}. Узлы: {e(what)}. По каталогам и руководствам производителей, база от {RASH["upd"]}.</p>
  <p>Модели с одинаковым набором деталей собраны в одну таблицу. Ссылки на страницы источников и другие модели — в <a href="/boty/podbor-zapchastej/">интерактивном подборе</a>.{mk_link}</p>
  <details><summary>Модели ({nmod})</summary><p>{" · ".join(toc)}</p></details>
  {"".join(secs)}
  <p class="muted">Если указаны и моточасы, и календарный срок, обслуживание выполняют по тому пределу, который наступит первым.</p>
  <p class="bot-disclaimer"><b>Сведения справочные.</b> У одной модели разных лет и исполнений детали могут отличаться. Перед покупкой и установкой сверяйте номер по серийному номеру мотора с механиком, который выполняет работы. ООО «Маньяна Менеджмент» не несёт ответственности за последствия использования этих данных.</p>
</article>"""
    page(path, f"Расходники {bname} для ТО: номера деталей по моделям", f"Номера расходников {bname} по моделям и периодичность ТО: {what}. По каталогам и руководствам производителей.", body, [cl], priority="0.7")
    RD_PAGES.append((bname, path, nmod, len(groups)))
RD_LINKS = " · ".join(f'<a href="{p_}">{e(n)}</a>' for n, p_, _, _ in RD_PAGES)
print("расходники:", [(n, m, g, os.path.getsize(p_.lstrip("/")) // 1024) for n, p_, m, g in RD_PAGES])

# ═══ 4b. Инструменты: /boty/ — страница выбора из трёх сервисов, /boty/podbor-zapchastej/ — сам подбор
#      (данные подбора: tools/rashodniki/export.py → assets/rashodniki/) ═══
# В английской и китайской версиях есть только подбор, поэтому /en/boty/ и /zh/boty/ ведут сразу на него (tools/i18n/build.py).
PICK = "/boty/podbor-zapchastej/"
RM = json.load(open("tools/rashodniki/meta.json", encoding="utf-8"))
RV = f'{RM["snapshot"]}-{RM["fits"]}-{RM.get("rules", 0)}-ui4'
rm_brands = ", ".join(b["name"] for b in RM["brands"])
def cnt(n, a, b, c): return f"{n} " + (a if n % 10 == 1 and n % 100 != 11 else b if n % 10 in (2, 3, 4) and n % 100 not in (12, 13, 14) else c)
def tool(icon, name, text, note, btn, url): return f'<section>{icon}<h2>{name}</h2><p>{text}</p><p class="tl-n">{note}</p><a class="btn" href="{url}">{btn}</a></section>'
IMPELLER = '<svg viewBox="0 0 72 72" fill="none" stroke="currentColor" stroke-width="2.6" stroke-linecap="round" aria-hidden="true"><circle cx="36" cy="36" r="34.5" stroke-width="1.6"/>' + "".join(f'<path transform="rotate({a} 36 36)" d="M36 26C36 20 39 15 44 11.5"/>' for a in range(0, 360, 45)) + '<circle cx="36" cy="36" r="10"/><path d="M33 31.5h6v4h-6z" stroke-width="2"/></svg>'
nav, cl = crumbs([("Инструменты", None)])
body = f"""{nav}
<article class="text wide">
  <h1><em>Инструменты</em></h1>
  <p class="lead">Три бесплатных сервиса мастерской: найти деталь, разобраться с поломкой, посмотреть данные мотора.</p>
  <div class="tl">{tool(IMPELLER, "Подбор запчастей", "Номера фильтров, свечей, крыльчаток, анодов и&nbsp;ремней для вашего мотора и&nbsp;регламент ТО: что и&nbsp;когда менять.", cnt(len(RASH["brands"]), "марка", "марки", "марок") + ", " + cnt(RASH_MODELS, "модель", "модели", "моделей"), "Подобрать детали", PICK)}
  {tool('<img src="/assets/kiber/meh-orange.webp" width="72" height="72" alt="">', "Кибермеханик", "Проведёт по&nbsp;шагам до&nbsp;причины поломки и&nbsp;расшифрует код ошибки: мотор, колонка, Webasto, генератор, электрика, руль, корпус.", "Без регистрации, работает и&nbsp;без связи", "Спросить кибермеханика", "/boty/kibermehanik/#chat")}
  {tool('<img src="/boty/canlab/canlab.webp" width="72" height="72" alt="">', "Лаборатория CAN", "Показывает на&nbsp;телефоне обороты, температуру, давление и&nbsp;ошибки прямо с&nbsp;мотора, записывает выезд и&nbsp;разбирает его.", "Только Android, нужен адаптер к&nbsp;шине CAN", "Подробнее и скачать", "/boty/canlab/")}</div>
  {kody.block(kody.load())}
</article>"""
# старые ссылки вида /boty/#podbor-rashodnikov и /boty/#Марка|Модель ведут на новую страницу подбора
page("/boty/index.html", "Инструменты для владельца катера: подбор запчастей, диагностика мотора",
     "Бесплатные сервисы мастерской: номера деталей и регламент ТО по модели мотора, кибермеханик для поиска причины поломки, программа диагностики по шине CAN.",
     body, [cl], priority="0.7", head='<script>if (/^#(podbor-rashodnikov$|.*(\\||%7C))/i.test(location.hash)) location.replace("/boty/podbor-zapchastej/" + location.hash);</script>')
SITEMAP[-1] = ("/boty/", "0.7")

nav, cl = crumbs([("Инструменты", "/boty/"), ("Подбор запчастей", None)])
body = f"""{nav}
<article class="text wide">
  <h1><em>Подбор запчастей</em></h1>
  <p class="lead">Выберите марку и модель мотора — покажем номера расходников по каталогам производителей и регламент ТО: операции и периодичность.</p>
  <section class="bot-card rash" id="podbor-rashodnikov">
{RASH_BLOCK}  </section>
  <p class="muted">Таблицы по маркам: {RD_LINKS}</p>
  <p class="bot-disclaimer"><b>Сервис носит справочный характер.</b> Номера и интервалы обслуживания собраны из каталогов и руководств производителей и дилеров и могут содержать неточности или устареть; у одной модели разных лет и исполнений детали могут отличаться. Перед покупкой и установкой сверяйте детали по серийному номеру мотора с механиком, который выполняет работы. ООО «Маньяна Менеджмент» не несёт ответственности за последствия использования этих данных.</p>
</article>
{RASH_JS}"""
os.makedirs("boty/podbor-zapchastej", exist_ok=True)
page(PICK + "index.html", "Подбор расходников для лодочных моторов по марке и модели — инструменты мастерской",
     f"Подбор расходников для лодочных моторов {rm_brands}: номера масляных и топливных фильтров, свечей, крыльчаток, ремкомплектов помпы и анодов, регламент и периодичность ТО по марке и модели.",
     body, [cl], priority="0.8")
SITEMAP[-1] = (PICK, "0.8")
# старый адрес подбора — перенаправление
os.makedirs("magazin", exist_ok=True)
open("magazin/podbor-rashodnikov.html", "w", encoding="utf-8").write(f"""<!DOCTYPE html>
<html lang="ru"><head><meta charset="UTF-8"><meta name="robots" content="noindex"><link rel="canonical" href="{SITE}{PICK}">
<meta http-equiv="refresh" content="0; url={PICK}"><title>Подбор запчастей переехал в раздел «Инструменты»</title>
<script>location.replace("{PICK}" + location.hash)</script></head>
<body><p>Подбор запчастей теперь в разделе <a href="{PICK}">«Инструменты»</a>.</p></body></html>
""")

# ═══ 4g. Лаборатория CAN (адрес /boty/canlab/): приложение диагностики по шине CAN ═══
CANLAB_VER = "1.0.14"
CANLAB_MB = os.path.getsize("boty/canlab/CanLab.apk") // (1024 * 1024)
nav, cl = crumbs([("Инструменты", "/boty/"), ("Лаборатория CAN", None)])
body = nav + CANLAB_TEMPLATE.replace("{VER}", CANLAB_VER).replace("{MB}", str(CANLAB_MB))
CANLAB_LD = {"@type": "SoftwareApplication", "name": "Лаборатория CAN", "operatingSystem": "Android",
             "applicationCategory": "UtilitiesApplication", "offers": {"@type": "Offer", "price": "0", "priceCurrency": "RUB"},
             "publisher": {"@id": ORG_ID}, "downloadUrl": SITE + "/boty/canlab/CanLab.apk", "softwareVersion": CANLAB_VER}
page("/boty/canlab/index.html", "Лаборатория CAN — программа диагностики лодочных моторов по шине CAN (Android)",
     "Программа мастерской remontkaterov.ru: читает данные лодочного мотора с шины CAN — обороты, температуры, давления, ошибки — на Android через адаптер CANalyst-II. Для GM, Marine Power, Mercury SmartCraft, дизелей J1939 и NMEA 2000.",
     body, [cl, CANLAB_LD], image="boty/canlab/canlab.webp", priority="0.6")
SITEMAP[-1] = ("/boty/canlab/", "0.6")

# ═══ 4h. Подбор расходников по модели мотора ═══
nav, cl = crumbs([("Магазин", "/magazin/"), ("Подбор расходников", None)])
body = f"""{nav}
<article class="text wide rash">
  <h1>Подбор <em>расходников</em></h1>
  <p class="lead">Номера фильтров, крыльчаток, свечей, анодов, ремней, термостатов и комплектов ТО для {RASH_MODELS} моделей подвесных и стационарных моторов — {RASH_TOTAL:,} позиций по каталогам производителей. Для каждого узла — номер детали и периодичность обслуживания по руководству производителя со ссылкой на источник и страницу. Выберите марку и модель, отметьте нужное и отправьте заявку — назовём цену и срок.</p>
{RASH_BLOCK}  <p>Нужна работа, а не только детали? <a href="/obsluzhivanie-lodochnyh-motorov/">ТО под ключ</a> · <a href="/magazin/komplekty-to.html">комплекты для ТО</a> · <a href="/ceny/">цены</a>.</p>
</article>
{RASH_JS}"""
page("/magazin/rashodniki/index.html", "Подбор расходников для лодочных моторов по модели — фильтры, крыльчатки, свечи, аноды", f"Номера расходников для {RASH_MODELS} моделей лодочных моторов Suzuki, Yamaha, Mercury, Tohatsu, Honda, Volvo Penta и других: фильтры, крыльчатки, свечи, аноды, ремни, комплекты ТО. Заказ в Санкт-Петербурге.", body, [cl], priority="0.8")
SITEMAP[-1] = ("/magazin/rashodniki/", "0.8")

# ═══ 4i. Разметка страниц, которые правятся вручную (услуги, «Наши работы») ═══
import site_pages
site_pages.build(globals())

# ═══ Подбор персонала ═══
CREW = [("Капитан", "Управляет судном, отвечает за людей на борту, маршрут и документы."),
        ("Механик", "Следит за двигателями и системами судна, проводит обслуживание и мелкий ремонт."),
        ("Матрос", "Швартует судно, следит за палубой и корпусом, помогает капитану."),
        ("Стюард", "Встречает гостей, накрывает на стол, держит в порядке каюты и салон.")]
CREW_FAQ = [("Можно ли найти сразу весь экипаж?", "Да. Опишите судно и задачу, подберём и капитана, и команду."),
            ("Сколько стоит подбор?", "Стоимость зависит от того, кто нужен и на какой срок. Назовём её после заявки, до начала поиска."),
            ("Какие документы нужны капитану?", "Это зависит от судна. Для маломерного нужно удостоверение ГИМС с подходящим типом судна и районом плавания. Для остальных судов нужны диплом и документы, которые требует порт. Напишите, какое у вас судно, и мы уточним требования.")]
nav, cl = crumbs([("Подбор персонала", None)])
body = f"""{nav}
<article class="text">
  <h1>Подбор <em>персонала</em></h1>
  <p class="lead">Найдём капитана, механика, матроса или стюарда на ваш катер, яхту или рабочее судно в Санкт-Петербурге и Ленинградской области.</p>
  <h2>Кого подбираем</h2>
  <div class="crew">{"".join(f"<div><h3>{a}</h3><p>{b}</p></div>" for a, b in CREW)}</div>
  <p>Мы сами ремонтируем и обслуживаем суда, поэтому понимаем, что должен уметь механик и как устроена работа на борту.</p>
  <h2>Что написать в заявке</h2>
  <ul>
    <li>Судно: тип, длина, двигатели, где стоит.</li>
    <li>Кто нужен и сколько человек.</li>
    <li>Срок: один выход, сезон или постоянная работа.</li>
    <li>Условия: график, оплата, проживание и питание на борту.</li>
    <li>Требования к опыту и документам.</li>
  </ul>
  <div class="lead-form" data-type="crew" data-topic="Подбор персонала" data-title="Найти человека на судно" data-motor-label="Кто нужен" data-placeholder="Судно, срок работы и условия"></div>
  <h2>Ищете работу на судне?</h2>
  <p>Пришлите резюме на <a href="mailto:info@mmgmt.ru?subject=%D0%A0%D0%B5%D0%B7%D1%8E%D0%BC%D0%B5">info@mmgmt.ru</a>. Укажите должность, опыт, документы и когда готовы выйти на работу.</p>
  <h2>Вопросы и ответы</h2>
  {"".join(f"<h3>{q}</h3><p>{a}</p>" for q, a in CREW_FAQ)}
  {{CONTACT_BOX}}
</article>""".replace("{CONTACT_BOX}", CONTACT_BOX)
page("/podbor-personala/index.html", "Подбор персонала на катера и яхты в Санкт-Петербурге: капитаны, механики, матросы, стюарды", "Подбираем капитанов, механиков, матросов и стюардов на катера, яхты и рабочие суда в Санкт-Петербурге и Ленинградской области.", body,
     [cl, {"@type": "Service", "name": "Подбор персонала на суда", "serviceType": "Подбор капитанов, механиков, матросов и стюардов", "provider": {"@id": ORG_ID}, "url": SITE + "/podbor-personala/", "areaServed": ["Санкт-Петербург", "Ленинградская область"]},
      {"@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in CREW_FAQ]}], priority="0.8")
SITEMAP[-1] = ("/podbor-personala/", "0.8")

# ═══ Кибермеханик: чат и ответы (база — tools/kiber/qa.json) ═══
sys.path.insert(0, "tools"); sys.dont_write_bytecode = True
from kiber import make as kiber
KB, KB_LD, KB_N, KB_P = kiber.build(SITE)
nav, cl = crumbs([("Инструменты", "/boty/"), ("Кибермеханик", None)])
body = f"""{nav}
<h1><em>Кибермеханик</em></h1>
<p class="lead">Спросите своими словами про мотор, колонку, Webasto, генератор, кондиционер, электрику, руль, помпы или корпус. Подскажет причину, расшифрует код ошибки, а если не знает, предложит написать механику.</p>
{KB}"""
page("/boty/kibermehanik/index.html", "Кибермеханик: поломки лодочных моторов, коды ошибок, Webasto, электрика", f"Почему не заводится лодочный мотор, дизель или Webasto, что значит код ошибки, отчего садится аккумулятор и молчит эхолот. {cnt(KB_N, 'ответ', 'ответа', 'ответов')} мастерской, диагностика по шагам, номера деталей и сроки ТО.", body, [cl, KB_LD], priority="0.8", head='<link rel="manifest" href="/boty/kibermehanik/app.webmanifest">')
SITEMAP[-1] = ("/boty/kibermehanik/", "0.8")
print("кибермеханик: ответов", KB_N, "| со страниц сайта", KB_P)

# ═══ Коды ошибок по маркам: /kody-oshibok/ (таблицы — tools/kiber/codes.json) ═══
kody.build({**globals(), "qa": kiber.load()})

# ═══ 4j. Страница 404 ═══
page("/404.html", "Страница не найдена — remontkaterov.ru", "Такой страницы нет. Перейдите к услугам, ценам или выполненным работам.", """<article class="text">
  <h1>Страница <em>не найдена</em></h1>
  <p class="lead">Адрес изменился или в нём опечатка. Вот основные разделы сайта.</p>
  <ul><li><a href="/">Главная</a></li><li><a href="/remont-lodochnyh-motorov/">Ремонт лодочных моторов</a></li><li><a href="/obsluzhivanie-lodochnyh-motorov/">Обслуживание и консервация</a></li><li><a href="/ceny/">Цены</a></li><li><a href="/works.html">Наши работы</a></li><li><a href="/biblioteka/">Библиотека</a></li><li><a href="/boty/podbor-zapchastej/">Подбор расходников</a></li></ul>
</article>""", noindex=True)

# ═══ 5. sitemap.xml ═══
STATIC = [("/", "1.0"), ("/works.html", "0.8"), ("/biblioteka/", "0.8")] + [(f"/{f}", "0.9") for f in sorted(os.listdir(".")) if f.startswith("service-") and f.endswith(".html")]
def lastmod(p):
    f = p.lstrip("/") or "index.html"
    if f.endswith("/"): f += "index.html"
    return touch(p, open(f, encoding="utf-8").read())[2]
seen, urls = set(), []
for p, pr in STATIC + SITEMAP:
    if p in seen: continue
    seen.add(p)
    urls.append(f"  <url><loc>{SITE}{p}</loc><lastmod>{lastmod(p)}</lastmod><priority>{pr}</priority></url>")
open("sitemap.xml", "w", encoding="utf-8").write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + "\n".join(urls) + "\n</urlset>\n")
print("pages:", len(SITEMAP), "| works:", len(projects), "| articles:", len(ARTICLES), "| doc pages:", len(DOC_PAGES), "| sitemap urls:", len(urls))
live = {p for p, _ in STATIC + SITEMAP}
json.dump({k: DATES[k] for k in sorted(DATES) if k in live or k.startswith(("/en/", "/zh/"))}, open(DATES_FILE, "w", encoding="utf-8"), ensure_ascii=False, indent=0)

# ═══ 6. Английская и китайская копии (/en/, /zh/) — словарь и правила в tools/i18n ═══
import subprocess, sys
subprocess.run([sys.executable, "-B", "tools/i18n/build.py"], check=True)

# прежний адрес работы (до 23.12.2026) → новый, в английской и китайской копиях
for lg, w in (("en", "This page has moved"), ("zh", "页面已迁移")):
    old, new = "generator-podvesnogo-lodochnogo-motora", "elektromotor-trima"
    open(f"{lg}/raboty/{old}.html", "w", encoding="utf-8").write(f'''<!DOCTYPE html>
<html lang="{lg}"><head><meta charset="UTF-8"><title>{w}</title><link rel="canonical" href="{SITE}/{lg}/raboty/{new}.html">
<meta http-equiv="refresh" content="0; url=/{lg}/raboty/{new}.html"></head>
<body><p><a href="/{lg}/raboty/{new}.html">{w}</a></p></body></html>
''')
