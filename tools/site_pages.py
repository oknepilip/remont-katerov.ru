# -*- coding: utf-8 -*-
"""Главная, страницы услуг и «Наши работы». Тексты: tools/home.json, tools/services.json, projects.json, prices.json."""
import json, os, re, html

NAMES = {"diagnostika": ("Диагностика", "Диагностика катеров и яхт"), "mechanika": ("Механика", "Ремонт моторов и двигателей"),
         "elektrika": ("Электрика", "Ремонт судовой электрики"), "korpus": ("Корпусные работы", "Ремонт корпуса катеров и яхт"),
         "interer": ("Интерьер", "Отделка интерьера яхт"), "proektirovanie": ("Проектирование", "Проектирование и документация"),
         "upravlenie": ("Управление проектом", "Ремонт судна под ключ"), "zapchasti": ("Оборудование и поставки", "Запчасти для лодочных моторов")}
LDN = {"diagnostika": "Диагностика катеров и яхт", "mechanika": "Ремонт лодочных моторов и судовых двигателей", "elektrika": "Ремонт судовой электрики",
       "korpus": "Ремонт корпуса катеров и яхт", "interer": "Ремонт интерьера катеров и яхт", "proektirovanie": "Проектирование и документация для судов",
       "upravlenie": "Управление проектом ремонта судна", "zapchasti": "Подбор и поставка запчастей и оборудования"}
H2 = {"diagnostika": ("Виды диагностики", "Как проходит диагностика"), "mechanika": ("Виды работ", "Как проходит ремонт"), "elektrika": ("Виды работ", "Как проходит работа"),
      "korpus": ("Виды работ", "Как проходит работа"), "interer": ("Виды работ", "Как проходит работа"), "proektirovanie": ("Виды документации", "Как проходит работа"),
      "upravlenie": ("Состав услуги", "Этапы проекта")}
INTRO = {"mechanika", "korpus"}   # на остальных страницах вступление повторяет текст под заголовком
SVC_TAGS = {"diagnostika": ["ДИАГНОСТИКА"], "mechanika": ["МЕХАНИКА", "ТО"], "elektrika": ["ЭЛЕКТРИКА"], "korpus": ["КОРПУС"], "zapchasti": ["ЗАПЧАСТИ"]}
SVC_PICK = {"mechanika": ["kapremont-povorotno-otkidnoj-kolonki", "yamaha-300-v6-golovki-bloka", "nanni-z6-300"], "korpus": ["zamena-uchastkov-obshivki", "remont-alyuminievogo-korpusa-i-redanov", "osmotr-i-zachistka-cisterny"]}
VID = re.compile(r"\.(mp4|webm|mov|ogg)$", re.I)

def build(g):
    e, nt, page, crumbs, svc_ld, SITE = (g[k] for k in ("e", "nt", "page", "crumbs", "svc_ld", "SITE"))
    P = g["projects"]; BY = {p["slug"]: p for p in P}
    PR = json.load(open("tools/prices.json", encoding="utf-8")); rub = lambda n: f"{n:,}".replace(",", "&nbsp;") + "&nbsp;₽"
    upd = ".".join(reversed(PR["updated"].split("-")))
    rev = g["RV_BLOCK"]
    pic = lambda p: next((x for x in ([p["cover"]] + [m["dataUrl"] for m in p["media"]]) if not VID.search(x)), None)
    def job(p, src=None, sub=False, full=False):
        pr = ", ".join(x for x in (p.get("term"), p.get("price")) if x)
        t4 = f"images/v4/t-{p['slug']}.webp"   # обложка в общем тоне: tools/foto_ton.py
        im = src or (t4 if os.path.exists(t4) else p.get("thumb") if p.get("thumb") and not VID.search(p["thumb"]) and not full else pic(p))
        if im and im[0] != "/": im = "/" + im
        d = f'<p class="d">{e(p["sub"].rstrip("."))}</p>' if sub else ""
        m = f'<img src="{im}" alt="" loading="lazy">' if im else f'<video src="/{p["media"][0]["dataUrl"]}#t=0.1" muted playsinline preload="metadata"></video>'
        return f'<a href="/raboty/{p["slug"]}.html" data-f="{e(nt(p["tag"]))}">{m}<h3>{e(p["title"])}</h3><p>{e(pr)}</p>{d}</a>'
    # ── услуги
    for k, d in json.load(open("tools/services.json", encoding="utf-8")).items():
        crumb, h1 = NAMES[k]; path = f"/service-{k}.html"
        nav, cl = crumbs([(LDN[k], None)])
        nav = nav.replace(f"<span>{e(LDN[k])}</span>", f"<span>{e(crumb)}</span>")
        lead = d["sub"] or "Подбираем и поставляем запчасти и оборудование для лодочных моторов, стационарных двигателей и колонок."
        if k == "zapchasti":
            b = re.sub(r'\s*<a href="/#services"[^>]*>.*?</a>', "", d["zp"])
            b = re.sub(r'^<div class="zp">|</div>\s*$', "", b.strip()); b = f'<article class="text">{b}</article>'
        else:
            a, c = H2[k]
            b = ""
            if k in INTRO: b += f'<p class="intro">{e(d["intro"])}</p>\n'
            b += '<ul class="feats">' + "".join(f"<li><b>{e(x)}</b><span>{e(y)}</span></li>" for x, y in d["feats"]) + "</ul>\n"
            rows = "".join(f'<tr class="g"><td colspan="3">{e(r[0])}</td></tr>' if len(r) == 1 else f'<tr><td>{e(r[0])}</td><td>{", ".join(f"<span>{e(x)}</span>" for x in r[1])}</td><td>{e(r[2])}</td></tr>' for r in d["rows"])
            b += f'<h2 class="h-l">{a}</h2>\n<table class="wt"><thead><tr>{"".join(f"<th>{e(x)}</th>" for x in d["th"])}</tr></thead><tbody>{rows}</tbody></table>\n'
            b += f'<h2 class="h-l">{c}</h2>\n<ol class="prc">' + "".join(f"<li><b>{e(x)}</b><span>{e(y)}</span><em>{e(z)}</em></li>" for x, y, z in d["steps"]) + "</ol>\n"
            if d["eq"]:
                b += '<h2 class="h-l">Оборудование</h2>\n<div class="eq">' + "".join(f'<div><b>{e(x)}</b><p>{e(y)}</p><span>{", ".join(f"<i>{e(s)}</i>" for s in z)}</span></div>' for x, y, z in d["eq"]) + "</div>\n"
        if k in ("diagnostika", "mechanika"): b += '<p class="ru-only">Прибор уже показывает код? Посмотрите, что он значит: <a href="/kody-oshibok/">коды ошибок по маркам</a>.</p>\n'
        ps = [BY[s] for s in SVC_PICK.get(k, [])] or [p for p in P if p["tag"] in SVC_TAGS.get(k, []) and pic(p)][:3]
        if ps: b += '<div class="sec-h sec-g"><h2 class="h-l">Наши работы</h2><a class="ln" href="/works.html">Все работы с ценами</a></div>\n<div class="jobs all">' + "".join(job(p) for p in ps) + "</div>\n"
        for x in d["extra"]: b += re.sub(r"</?section>", "", x).replace("<h2>", '<h2 class="h-l">').replace(" · ", ", ") + "\n"
        b += rev.replace('class="rv"', 'class="rv rv-inl"')
        body = f"{nav}\n<h1>{h1}</h1>\n<p class=\"lead\">{e(lead)}</p>\n" + b
        page(path, d["title"], d["desc"], body, [cl, dict(svc_ld(LDN[k], path), description=d["desc"])], priority="0.8",
             acts='<a class="btn" href="#kontakty">Оставить заявку</a><a class="ln" href="/ceny/">Цены</a>', form=d["form"] if k != "zapchasti" else "",
             image={"diagnostika": "images/v3/diag.webp", "mechanika": "images/v3/motor.webp", "elektrika": "images/v3/elec.webp", "korpus": "images/v3/hull.webp"}.get(k), adds=d.get("cta") if k != "zapchasti" else "")
    # ── наши работы: сначала самые наглядные, дальше остальные
    BEST = ["yamaha-300-v6-golovki-bloka", "mercury-verado-remni-i-generator", "tnvd-dizel-generatora", "kapremont-povorotno-otkidnoj-kolonki", "to-sudovogo-dizelya", "zamena-uchastkov-obshivki", "volvo-penta-d4", "yamz-238-nd4-4", "ks110-rulevoe-ustrojstvo", "chervyachnyj-reduktor", "to-volvo-penta-d6", "remont-alyuminievogo-korpusa-i-redanov", "generator-whisper-power", "zamer-kompressii", "dizel-generator-10-kvt", "nanni-z6-300", "gruntovka-i-pokraska-alyuminiya", "elektromotor-trima", "osmotr-i-zachistka-cisterny"]
    LAST = ["smesiteli-kambuz-sanuzel", "sezonnoe-to-podvesnyh-motorov", "volvo-penta-dph-c", "mercury-verado-i-tohatsu", "udalenie-starogo-lkp"]
    rank = lambda p: BEST.index(p["slug"]) if p["slug"] in BEST else 200 + LAST.index(p["slug"]) if p["slug"] in LAST else 100
    PW = sorted(P, key=rank); BIG = {"yamaha-300-v6-golovki-bloka": "golovka", "mercury-verado-remni-i-generator": "verado"}
    nav, cl = crumbs([("Наши работы", None)]); tags = list(dict.fromkeys(nt(p["tag"]) for p in P))
    wf = '<div class="wf" id="worksFilter" role="group" aria-label="Вид работ"><button type="button" data-f="all" aria-pressed="true">Все</button>' + "".join(f'<button type="button" data-f="{e(t)}" aria-pressed="false">{e(t)}</button>' for t in tags) + "</div>"
    wd = json.load(open("tools/home.json", encoding="utf-8"))["works"]
    page("/works.html", wd["title"], wd["desc"], f'{nav}\n<h1>Выполненные работы</h1>\n<p class="lead">Реализованные проекты по ремонту и обслуживанию катеров, яхт и маломерных судов.</p>\n{wf}\n<div class="jobs all big2">' + "".join(job(p, f"/images/v4/{BIG[p['slug']]}.webp" if p["slug"] in BIG else None, sub=True) for p in PW) +
         "</div>\n" + '<button type="button" class="btn works-more" id="worksMore">Показать ещё</button>\n<p class="fine">Сроки и цены даны для похожей задачи. Точную смету составляем после диагностики.</p>\n' + rev.replace('class="rv"', 'class="rv rv-inl"'),
         [cl, {"@type": "CollectionPage", "name": wd["title"], "url": SITE + "/works.html", "inLanguage": "ru",
               "mainEntity": {"@type": "ItemList", "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": p["title"], "url": SITE + f"/raboty/{p['slug']}.html"} for i, p in enumerate(PW)]}}], priority="0.8")
    # ── главная
    H = json.load(open("tools/home.json", encoding="utf-8")); W4 = [("yamaha-300-v6-golovki-bloka", "golovka"), ("mercury-verado-remni-i-generator", "verado"), ("kapremont-povorotno-otkidnoj-kolonki", "kolonka"), ("zamena-uchastkov-obshivki", "list"), ("tnvd-dizel-generatora", "tnvd")]
    paint = BY["gruntovka-i-pokraska-alyuminiya"]
    faq = "".join(f"<details{' open' if i == 0 else ''}><summary>{q}</summary><p>{a}</p></details>" for i, (q, a) in enumerate(H["faq"]))
    R = json.load(open("tools/reviews.json", encoding="utf-8"))
    qs = g["RV_CARDS"]
    st = [("До покраски", "Голый алюминий в пятнах", "Катер до покраски, голый металл в пятнах"), ("Грунт", "Лишнее закрыли, борт загрунтовали", "Борт в сером грунте, остальное закрыто бумагой"),
          ("Цвет", "Покрасили борт в ангаре", "Борт окрашен в синий, катер в ангаре"), ("Готово", "Катер снова на прицепе", "Готовый катер на прицепе")]
    # Блок «Один катер, четыре снимка» скрыт 24.12.2026 до новых фотографий. Вернуть: заменить images/v3/b1.webp … b4.webp, поправить подписи в st и поставить BOAT = True
    BOAT = False
    boat = f'''<section class="boat" data-stage>
  <div class="wrap">
    <div class="boat-h"><h2 class="h-xl">Один катер, четыре&nbsp;снимка</h2><div class="boat-p"><p>Грунтовка и покраска алюминиевого катера.</p><p>{e(paint["term"])}, {e(paint["price"])}</p><a class="ln" href="/raboty/{paint["slug"]}.html">Смотреть работу</a></div></div>
    <div class="stage">{"".join(f'<img src="/images/v3/b{i+1}.webp" alt="{e(x[2])}"{" class=on" if i == 0 else ""} loading="lazy">' for i, x in enumerate(st))}</div>
    <div class="steps">{"".join(f'<button type="button" aria-pressed="{"true" if i == 0 else "false"}"><b>{e(x[0])}</b><span>{e(x[1])}</span></button>' for i, x in enumerate(st))}</div>
  </div>
</section>
''' if BOAT else ""
    body = f'''<main id="main">
<section class="hero">
  <picture><source media="(max-width:600px)" srcset="/images/v3/yacht-p.webp"><img src="/images/v3/yacht.webp" alt="" width="2200" height="1238" fetchpriority="high"></picture>
  <div class="hero-t">
    <h1>Ремонт катеров и&nbsp;яхт в&nbsp;Петербурге</h1>
    <p>Моторы, корпус, электрика и хранение. Мастерская в порту «Морской фасад» и площадка в Лисьем Носу.</p>
    <div class="hero-a"><a class="btn" href="#zayavka">Оставить заявку</a><a class="ln" href="/works.html">Наши работы и цены</a></div>
  </div>
  <div class="hero-b"><a href="/boty/podbor-zapchastej/"><span>Подобрать запчасти</span></a><a class="ru-only" href="/boty/kibermehanik/#chat"><img src="/assets/kiber/meh-orange.webp" width="40" height="40" alt=""><span>Спросить кибермеханика</span></a></div>
</section>
{boat}<section class="sec wrap" id="services">
  <h2 class="h-xl">Что мы ремонтируем</h2>
  <div class="dirs">
    <a href="/service-mechanika.html"><img src="/images/v4/motor.webp" alt="" loading="lazy"><h3>Моторы</h3><p>Ремонт двигателей, редукторов, валовых линий, водомётов и вспомогательного оборудования.</p></a>
    <a href="/service-korpus.html"><picture><source media="(max-width:900px)" srcset="/images/v4/t-remont-alyuminievogo-korpusa-i-redanov.webp"><img src="/images/v4/hull.webp" alt="" loading="lazy"></picture><h3>Корпус</h3><p>Восстановление конструкций, антикоррозионная защита, правка деформаций, замена листов обшивки.</p></a>
    <a href="/service-elektrika.html"><img src="/images/v4/elec.webp" alt="" loading="lazy"><h3>Электрика</h3><p>Диагностика и ремонт электросистем, генераторов, распределительных щитов, навигационного оборудования.</p></a>
  </div>
  <div class="more2"><h3>Ещё делаем</h3><ul><li><a href="/service-diagnostika.html">Диагностика</a></li><li><a href="/obsluzhivanie-lodochnyh-motorov/">Обслуживание моторов</a></li><li><a href="/remont-webasto/">Отопители</a></li><li><a href="/service-interer.html">Интерьер</a></li><li><a href="/service-proektirovanie.html">Проектирование</a></li><li><a href="/service-upravlenie.html">Управление проектом</a></li><li><a href="/service-zapchasti.html">Оборудование и поставки</a></li><li><a href="/hranenie/">Хранение</a></li><li><a href="/termousadochnaya-plenka/">Упаковка в плёнку</a></li><li><a href="/poshiv-tentov-i-chehlov/">Тенты и чехлы</a></li><li><a href="/podbor-personala/">Подбор персонала</a></li><li><a href="/organizaciyam/">Организациям</a></li></ul></div>
</section>
<section class="hod"><picture><source media="(max-width:699px)" srcset="/images/v4/hod-p.webp"><img src="/images/v4/hod.webp" alt="" loading="lazy" width="2560" height="1350"></picture><div class="wrap"><div class="hod-t"><h2 class="h-xl">Сначала смета, потом&nbsp;ремонт</h2><p>Проводим диагностику и даём письменную смету: что нужно сделать, сколько это стоит и сколько займёт. Начинаем только после вашего согласия.</p></div></div></section>
<section class="sec wrap" id="raboty">
  <div class="sec-h"><h2 class="h-xl">Наши работы</h2><a class="ln" href="/works.html">Все работы с ценами</a></div>
  <div class="jobs row mos">{"".join(job(BY[s], f"/images/v4/{i}.webp") for s, i in W4)}</div>
  <p class="fine">Сроки и цены даны для похожей задачи. Точную смету составляем после диагностики.</p>
</section>
<section class="prices" id="ceny"><div class="wrap">
  <div class="l"><h2 class="h-xl">Цены</h2><p>Запчасти, масла и материалы считаем отдельно, по факту.</p><a class="ln" href="/ceny/">Все цены и расчёт сезона</a></div>
  <dl class="plist">
    <div><dt>Работа механика, час</dt><dd>от {rub(PR["labor"])}</dd></div>
    <div><dt>Диагностика двигателя и систем</dt><dd>от {rub(PR["diag"])}</dd></div>
    <div><dt>Техническое обслуживание мотора</dt><dd>от {rub(min(c["to"] for c in PR["classes"]))}</dd></div>
    <div><dt>Консервация на зиму</dt><dd>от {rub(min(c["kons"] for c in PR["classes"]))}</dd></div>
    <div><dt>Хранение в порту «Морской фасад», м² в месяц</dt><dd>{rub(PR["storage_m2"])}</dd></div>
  </dl>
</div></section>
<section class="sec wrap trio">
  <div><a class="pic pic-m" href="/magazin/" tabindex="-1" aria-hidden="true"><img src="/assets/shop/suzuki-df140btl.jpg" alt="" loading="lazy"><img src="/assets/shop/suzuki-df325atx.jpg" alt="" loading="lazy"><img src="/assets/shop/suzuki-df200apx-white.jpg" alt="" loading="lazy"></a><h2>Новые моторы</h2><p>Подвесные Suzuki от 40 до 325 л.с. в магазине. Volvo Penta, Mercury, Yamaha и Weichai привозим под заказ. Гарантия 12 месяцев.</p><a class="ln" href="/magazin/">Открыть магазин</a></div>
  <div><a class="pic" href="/boty/podbor-zapchastej/" tabindex="-1" aria-hidden="true"><img src="/images/v4/filtry.webp" alt="" loading="lazy"></a><h2>Расходники</h2><p>Номера фильтров, свечей и крыльчаток по марке и модели мотора, с регламентом ТО. Данные справочные, сверяйте с механиком.</p><a class="ln" href="/boty/podbor-zapchastej/">Подобрать запчасти</a></div>
  <div class="ru-only"><a class="pic pic-k" href="/boty/kibermehanik/#chat" tabindex="-1" aria-hidden="true"><span class="k-q">Мотор не заводится на горячую</span><span class="k-a"><img src="/assets/kiber/meh-orange.webp" width="44" height="44" alt=""><span>Скорее всего, мотор залит топливом или сработала защита от перегрева.</span></span></a><h2>Кибермеханик</h2><p>Задайте вопрос о моторе, коде ошибки или обслуживании. Отвечает сразу, без звонка.</p><a class="ln" href="/boty/kibermehanik/#chat">Спросить кибермеханика</a></div>
</section>
<section class="crewb" id="personal"><div class="wrap crew2">
  <div><h2 class="h-l">Подбор персонала</h2><p>Найдём человека на катер, яхту или рабочее судно: на один выход, на сезон или на постоянную работу.</p><a class="ln" href="/podbor-personala/">Подобрать персонал</a></div>
  <ul><li><b>Капитаны</b><span>Управление судном и безопасность на борту</span></li><li><b>Механики</b><span>Двигатели, системы и мелкий ремонт</span></li><li><b>Матросы</b><span>Швартовка, палуба и порядок на судне</span></li><li><b>Стюарды</b><span>Гости, питание, каюты и салон</span></li></ul>
</div></section>
<section class="soft" id="faq"><div class="sec wrap qa">
  <div class="qa-l"><h2 class="h-l">Что обычно спрашивают</h2><div class="acc">{faq}</div></div>
  <div class="qa-r"><h2 class="h-l">Отзывы клиентов</h2><div class="rv-row">{qs}</div><p class="rv-sum">Отзывы наших клиентов на Яндекс Картах. <a href="{R["url"]}" target="_blank" rel="noopener">Все отзывы и оставить свой</a></p></div>
</div></section>
<section class="sec wrap about" id="about">
  <img src="/images/v3/mayak.webp" alt="Корабль у красного маяка" width="1280" height="852" loading="lazy">
  <div><h2 class="h-l">О компании</h2>
  <p>Компания основана в 2024 году командой профессионалов с большим практическим опытом работы с коммерческими и прогулочными судами.</p>
  <p>Мы базируемся в Санкт-Петербурге, в пассажирском порту «Морской фасад», поднимаем и обслуживаем лодки в яхтенном порту «Смоленка» и работаем с судами Яхт-клуба Санкт-Петербурга. Вторая площадка — в посёлке Лисий Нос: там храним суда и делаем весь комплекс работ. Выезжаем к судну по Санкт-Петербургу и Ленинградской области. По договорённости работаем в других регионах и за рубежом.</p></div>
</section>
</main>'''
    page("/index.html", H["title"], H["desc"], body, [dict(x) for x in H["ld"]], home=True, priority="1.0", head=f'\n<meta name="keywords" content="{e(H["keywords"])}">')
