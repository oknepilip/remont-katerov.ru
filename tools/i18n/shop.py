# -*- coding: utf-8 -*-
"""Обзорная страница магазина для /en/ и /zh/: что можем привезти, без карточек товаров (так решил владелец)."""
import re, json, html
SITE = "https://remontkaterov.ru"
X = {
0: dict(lg="en", name="Shop", home="Home", crumbs_l="Breadcrumbs", see="See what we supply",
  title="Marine engines, gearboxes and parts to order — St Petersburg", desc="We supply Suzuki, Volvo Penta, Mercury, Yamaha and Weichai marine engines, Mercury and Volvo Penta gearboxes and service parts to order. Installation in St Petersburg, 12-month warranty.",
  h1="Shop: {0}what we can bring in{1}", lead="We supply new outboard and inboard engines, gearboxes, rigging and service parts to order. Tell us about your boat, and we will suggest a model, give the price and lead time, and install it in our workshop.",
  h2="What we can supply", rows=[
   ("Suzuki", "Four-stroke outboards from 40 to 325 hp, tiller or remote control, short, long and extra-long transoms, standard and counter rotation. Control and gauge kits for one or two engines."),
   ("Volvo Penta", "D1–D2 diesels for sailing yachts; D3, D4, D6, D8, D11 and D13 for motor boats and workboats; V6 and V8 petrol engines with drives; Aquamatic DPS, DPH and SX sterndrives and IPS systems."),
   ("Mercury", "FourStroke and Verado outboards from 2.5 to 600 hp, MerCruiser inboards with Alpha and Bravo drives, Mercury Diesel engines, DTS electronic controls and SmartCraft gauges."),
   ("Yamaha", "Four-stroke outboards of low and high power, tiller or remote control, electronic controls and gauges."),
   ("Weichai", "Marine diesels of various power and generator sets for motor boats, workboats and commercial vessels, supplied with documents for registration."),
   ("Gearboxes", "Mercury outboard gearcases and Volvo Penta drive units, complete or as separate gears, shafts, bearings and seals, matched by serial number."),
   ("Service parts", "100-hour service kits for Suzuki, Yamaha, Mercury and Volvo Penta: oil, filters, impeller, plugs, anodes. Part numbers for your model are in the {0}consumables finder{1}.")],
  brand="Make", what="What we supply", how="How to order", steps=[
   "Tell us about the vessel: type, length, displacement, the power you need and the type of control. For gearboxes and parts we need the model and serial number.",
   "We select a model and specification and give the price and lead time: from 3 days for items in the distributor’s stock.",
   "We issue an invoice. There is no online payment on the site; payment by instalments is possible by individual agreement.",
   "Collect the goods at our workshop in St Petersburg or agree delivery with us. We install the engine, connect controls and gauges, set everything up and do the first service."],
  terms="Terms", tl=["New engines and rigging kits have a 12-month warranty. Installation has a written warranty; its term is stated in the contract.", "We work with private customers and companies, including under Russian public procurement laws 44-FZ and 223-FZ.", "The final price and lead time are stated in the invoice."],
  ru="Prices and individual models are listed in the {0}Russian version of the shop{1}.", form="Ask for a price and lead time", ml="Engine make, power or model", ph="The vessel, power needed, type of control and timing", topic="Shop"),
1: dict(lg="zh", name="商店", home="首页", crumbs_l="导航", see="查看可供产品",
  title="订购船用发动机、齿轮箱和配件——圣彼得堡", desc="可订购 Suzuki、Volvo Penta、Mercury、Yamaha、Weichai 船用发动机，Mercury 和 Volvo Penta 齿轮箱及保养配件。圣彼得堡安装，保修 12 个月。",
  h1="商店：{0}我们可以供应什么{1}", lead="我们按订单供应全新舷外机和内置发动机、齿轮箱、操控套件和保养配件。告诉我们您的船舶情况，我们推荐型号、报价和交货期，并在车间安装。",
  h2="可供产品", rows=[
   ("Suzuki", "40 至 325 马力四冲程舷外机，舵柄或远程操控，短轴、长轴和加长轴，标准及反向旋转。单机或双机的操控和仪表套件。"),
   ("Volvo Penta", "帆船用 D1–D2 柴油机；快艇和工作船用 D3、D4、D6、D8、D11、D13；带尾机的 V6 和 V8 汽油机；Aquamatic DPS、DPH、SX 尾机和 IPS 系统。"),
   ("Mercury", "2.5 至 600 马力 FourStroke 和 Verado 舷外机、配 Alpha 和 Bravo 尾机的 MerCruiser 内置发动机、Mercury Diesel 柴油机、DTS 电子操控和 SmartCraft 仪表。"),
   ("Yamaha", "大小功率四冲程舷外机，舵柄或远程操控，电子操控和仪表。"),
   ("Weichai（潍柴）", "用于快艇、工作船和商用船的各种功率船用柴油机和柴油发电机组，附登记所需文件。"),
   ("齿轮箱", "Mercury 舷外机齿轮箱和 Volvo Penta 尾机齿轮箱，整套或单独的齿轮、轴、轴承和油封，按序列号选配。"),
   ("保养配件", "Suzuki、Yamaha、Mercury 和 Volvo Penta 的 100 小时保养套件：机油、滤清器、叶轮、火花塞、阳极。您所用型号的零件编号见{0}耗材查询{1}。")],
  brand="品牌", what="供应范围", how="如何订购", steps=[
   "告诉我们船舶情况：船型、长度、排水量、所需功率和操控方式。齿轮箱和配件需提供型号和序列号。",
   "我们选定型号和配置，告知价格和交货期：经销商库存产品 3 天起。",
   "我们开具账单。网站不提供在线支付；分期付款可单独商定。",
   "可在圣彼得堡车间自提，或与我们商定送货。我们安装发动机、连接操控和仪表、进行调试并做首次保养。"],
  terms="条件", tl=["新发动机和操控套件保修 12 个月。安装工作提供书面保修，期限写入合同。", "服务个人和企业客户，包括按俄罗斯 44-FZ 和 223-FZ 法律的政府采购。", "最终价格和交货期以账单为准。"],
  ru="价格和具体型号见{0}俄文版商店{1}。", form="询问价格和交货期", ml="发动机品牌、功率或型号", ph="船型、所需功率、操控方式和期限", topic="商店"),
}
def build(t, L):
    x = X[L]; e = lambda s: html.escape(s, quote=True).replace("&#x27;", "'")
    a = lambda s, u: s.replace("{0}", u).replace("{1}", "</a>" if u.startswith("<a") else "</em>")
    u = f"{SITE}/{x['lg']}/magazin/"
    t = re.sub(r'<script type="application/ld\+json">.*?</script>', "", t, flags=re.S)
    ld = {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [{"@type": "ListItem", "position": 1, "name": x["home"], "item": f"{SITE}/{x['lg']}/"}, {"@type": "ListItem", "position": 2, "name": x["name"]}]}
    t = re.sub(r"<title>.*?</title>", f"<title>{e(x['title'])}</title>", t, count=1, flags=re.S)
    for k, v in (("description", x["desc"]),): t = re.sub(rf'(<meta name="{k}" content=")[^"]*', lambda m: m.group(1) + e(v), t)
    for k, v in (("og:title", x["title"]), ("og:description", x["desc"]), ("og:url", u)): t = re.sub(rf'(<meta property="{k}" content=")[^"]*', lambda m: m.group(1) + e(v), t)
    t = re.sub(r'(<link rel="canonical" href=")[^"]*', lambda m: m.group(1) + u, t)
    t = t.replace("</head>", '<script type="application/ld+json">' + json.dumps(ld, ensure_ascii=False) + "</script></head>", 1)
    t = re.sub(r'(<h1>).*?(</h1>)', lambda m: m.group(1) + re.sub("</?em[^>]*>", "", a(x["h1"], "<em>")) + m.group(2), t, count=1, flags=re.S)
    t = re.sub(r'(<div class="crumbs".*?<span>›</span> <span>)[^<]*', lambda m: m.group(1) + e(x["name"]), t, count=1, flags=re.S)
    t = re.sub(r'(<p class="lead">).*?(</p>)', lambda m: m.group(1) + e(x["lead"]) + m.group(2), t, count=1, flags=re.S)
    t = t.replace(f'<a href="/{x["lg"]}/ceny/" class="active">', f'<a href="/{x["lg"]}/ceny/">').replace(f'<li><a href="/{x["lg"]}/magazin/">', f'<li><a href="/{x["lg"]}/magazin/" class="active">')
    boty = f'<a href="/{x["lg"]}/boty/podbor-zapchastej/">'
    box = re.search(r'<div class="box map-box"><h2[^>]*>.*?</div>\s*</article>', t, re.S).group(0)
    rows = "".join(f"<tr><td><b>{b}</b></td><td>{a(e(s), boty)}</td></tr>" for b, s in x["rows"])
    # правая колонка: та же карточка связи, что на странице цен, и содержание этой страницы
    side = re.search(r'<aside class="side"><nav aria-label="([^"]*)"><b>([^<]*)</b>.*?(<div class="side-c">.*?</div>)</aside>', t, re.S)
    here = [("p1", x["h2"]), ("p2", x["how"]), ("p3", x["terms"]), re.search(r'<h2[^>]*id="([^"]+)"[^>]*>(.*?)</h2>', box, re.S).groups()]
    aside = f'''<aside class="side"><nav aria-label="{side[1]}"><b>{side[2]}</b><ul>{"".join(f'<li><a href="#{i}">{h}</a></li>' for i, h in here)}</ul></nav>\n{side[3]}</aside>'''
    main = f'''<main id="main">
<div class="cols"><article class="text">
  <h2 id="p1">{x["h2"]}</h2>
  <div class="tbl"><table><tr><th>{x["brand"]}</th><th>{x["what"]}</th></tr>{rows}</table></div>
  <h2 id="p2">{x["how"]}</h2>
  <ol>{"".join(f"<li>{e(s)}</li>" for s in x["steps"])}</ol>
  <h2 id="p3">{x["terms"]}</h2>
  <ul>{"".join(f"<li>{e(s)}</li>" for s in x["tl"])}</ul>
  <p>{a(x["ru"], '<a href="/magazin/" hreflang="ru">')}</p>
  <div id="forma" class="lead-form" data-type="shop" data-topic="{x["topic"]}" data-title="{x["form"]}" data-motor-label="{x["ml"]}" data-placeholder="{x["ph"]}"></div>
  {box}{aside}</div>
</main>'''
    return re.sub(r'<main id="main">.*?</main>', lambda m: main, t, count=1, flags=re.S)
