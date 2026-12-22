# Английская и китайская посадочные страницы: python3 tools/intl.py
import os, json
PR = json.load(open("tools/prices.json", encoding="utf-8"))
COLS = {"en": ("Engine", "Maintenance", "Winterization", "Spring recommissioning", "from ", " RUB"), "zh": ("发动机", "定期保养", "越冬保养", "开春启封", "", " 卢布起")}
SITE = "https://remontkaterov.ru"
T = {
 "en": dict(
  lang="en", title="Boat, Yacht and Outboard Engine Service in St Petersburg, Russia — remontkaterov.ru",
  desc="Boat and yacht repair, outboard and inboard engine service, diagnostics, winterization and storage in St Petersburg and the Leningrad Region. Workshop in the Marine Facade passenger port.",
  eyebrow="St Petersburg · Leningrad Region", h1="Boat &amp; yacht <em>service</em>",
  lead="Diagnostics, repair and maintenance of boats, yachts, outboard and inboard engines. Our workshop is in the Marine Facade passenger port, and we come to your boat anywhere in St Petersburg and the Leningrad Region.",
  call="Call or message us on Telegram or MAX", svc_h="What we do",
  svc=[("Diagnostics","Engine fault codes, compression, fuel and electrical checks, written findings and recommendations."),
       ("Engine repair","Outboards: Mercury, Yamaha, Suzuki, Tohatsu. Inboards and sterndrives: Volvo Penta, Mercruiser, Yanmar."),
       ("Maintenance","Scheduled service to the manufacturer's schedule: oils, filters, impellers, spark plugs, anodes."),
       ("Electrical","Boat electrical systems, batteries, switches, chargers, CAN/J1939 and NMEA 2000 networks."),
       ("Hull work","Aluminium, steel and fibreglass hull repair, sandblasting, priming and antifouling."),
       ("Storage","On-shore storage in a guarded area next to the workshop. Trailer delivery only.")],
  price_h="Prices", prices=[("Labour, per hour","from 3,000 RUB"),("Diagnostics","from 10,000 RUB"),("Maintenance","from 15,000 RUB"),("Winterization","from 15,000 RUB"),("On-shore storage (area incl. trailer)","600 RUB per m² per month"),("Call-out in St Petersburg and Leningrad Region","by agreement")],
  price_note="Parts and materials are charged separately. The final price is agreed before work starts. We give a written warranty; its term depends on the type of work and materials and is stated in the contract.",
  where_h="Where we work", where="Workshop: 18 Kruzenshterna Avenue, Marine Facade passenger port, Vasilyevsky Island, St Petersburg. We also lift and service boats at the Smolenka yacht port and work with boats of the St Petersburg Yacht Club. Work in other regions and abroad is possible by agreement.",
  hours="Open 9:00–18:00 (Moscow time). We are often out on jobs, so please call ahead.",
  shop="We also supply new Suzuki outboard engines and, to order, Volvo Penta, Mercury, Yamaha and Weichai engines and Mercury and Volvo Penta drives.",
  legal="Manyana Management LLC (ООО «Маньяна Менеджмент»), INN 7814833438. Payments in roubles under a contract.", ru="Русская версия"),
 "zh": dict(
  lang="zh-CN", title="圣彼得堡游艇、快艇及舷外机维修保养 — remontkaterov.ru",
  desc="在圣彼得堡及列宁格勒州提供快艇和游艇维修、舷外机与内置发动机保养、故障诊断、越冬保养及岸上存放。维修车间位于“海洋立面”客运港。",
  eyebrow="圣彼得堡 · 列宁格勒州", h1="快艇与游艇<em>维修服务</em>",
  lead="快艇、游艇、舷外机和内置发动机的诊断、维修与保养。我们的维修车间位于“海洋立面”客运港，可上门服务圣彼得堡及列宁格勒州全境的船只。",
  call="请致电或通过 Telegram、MAX 联系我们", svc_h="服务项目",
  svc=[("故障诊断","读取发动机故障码，检测气缸压力、燃油与电气系统，提供书面诊断结果及建议。"),
       ("发动机维修","舷外机：Mercury、Yamaha、Suzuki、Tohatsu。内置机及尾机：Volvo Penta、Mercruiser、Yanmar。"),
       ("定期保养","按厂家规定保养：机油、滤清器、叶轮、火花塞、阳极。"),
       ("电气系统","船舶电气、蓄电池、开关、充电器，CAN/J1939 及 NMEA 2000 网络。"),
       ("船体维修","铝、钢及玻璃钢船体维修，喷砂、底漆及防污涂层。"),
       ("船只存放","维修车间旁的有人看守岸上场地存放，仅接受拖车运送。")],
  price_h="价格", prices=[("工时费（每小时）","3,000 卢布起"),("故障诊断","10,000 卢布起"),("定期保养","15,000 卢布起"),("越冬保养","15,000 卢布起"),("岸上存放（含拖车面积）","每平方米每月 600 卢布"),("圣彼得堡及列宁格勒州上门服务","面议")],
  price_note="零件和材料费用另计。最终价格在开工前确认。我们提供书面保修，保修期视工作类型和所用材料而定，并在合同中注明。",
  where_h="服务地点", where="维修车间：圣彼得堡瓦西里岛克鲁森施滕大街18号，“海洋立面”客运港。我们还在“斯摩棱卡”游艇港吊装和保养船只，并为圣彼得堡游艇俱乐部的船只提供服务。经协商，也可在其他地区及国外作业。",
  hours="营业时间 9:00–18:00（莫斯科时间）。我们经常外出作业，请提前致电。",
  shop="我们还供应全新 Suzuki 舷外机，并可订购 Volvo Penta、Mercury、Yamaha、潍柴发动机以及 Mercury 和 Volvo Penta 齿轮箱。",
  legal="Manyana Management 有限责任公司（ООО «Маньяна Менеджмент»），税号 7814833438。按合同以卢布结算。", ru="俄文版"),
}
PH = "+7 921 772-71-77"
def build(k):
    t = T[k]
    svc = "".join(f"<div class='i-card'><h3>{a}</h3><p>{b}</p></div>" for a, b in t["svc"])
    pr = "".join(f"<tr><td>{a}</td><td><b>{b}</b></td></tr>" for a, b in t["prices"])
    c = COLS[k]; fm = lambda n: c[4] + f"{n:,}" + c[5]
    pr2 = f"<tr><th style='text-align:left'>{c[0]}</th><th>{c[1]}</th><th>{c[2]}</th><th>{c[3]}</th></tr>" + "".join(f"<tr><td>{x[k]}</td><td>{fm(x['to'])}</td><td>{fm(x['kons'])}</td><td>{fm(x['raskons'])}</td></tr>" for x in PR["classes"])
    alt = "".join(f'<link rel="alternate" hreflang="{T[x]["lang"]}" href="{SITE}/{x}/">' for x in T) + f'<link rel="alternate" hreflang="ru" href="{SITE}/">'
    other = [x for x in T if x != k][0]
    return f"""<!DOCTYPE html>
<html lang="{t['lang']}">
<head>
<meta charset="UTF-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{t['title']}</title>
<meta name="description" content="{t['desc']}">
<link rel="canonical" href="{SITE}/{k}/">{alt}
<meta property="og:type" content="website"><meta property="og:title" content="{t['title']}"><meta property="og:description" content="{t['desc']}"><meta property="og:url" content="{SITE}/{k}/"><meta property="og:image" content="{SITE}/hero-photo.png">
<link rel="icon" type="image/jpeg" href="/logo.jpg">
<style>
:root{{--navy:#0d1b2a;--orange:#d45a00;--ink:#1a2535;--muted:#5a6a7e}}
*{{box-sizing:border-box}}body{{margin:0;font-family:'Helvetica Neue',Helvetica,Arial,'PingFang SC','Microsoft YaHei',sans-serif;color:var(--ink);background:#f4f6f8;line-height:1.6}}
a{{color:var(--orange)}}
.i-top{{display:flex;justify-content:space-between;align-items:center;padding:14px 5vw;background:var(--navy);color:#fff;gap:12px;flex-wrap:wrap}}
.i-top a{{color:#fff;text-decoration:none}}.i-logo{{display:flex;align-items:center;gap:10px;font-weight:800;letter-spacing:2px}}.i-logo img{{width:40px;height:40px;border-radius:50%}}
.i-langs a{{margin-left:14px;font-size:14px;opacity:.85}}.i-langs a.on{{opacity:1;border-bottom:2px solid var(--orange)}}
.i-langs img{{display:inline-block;width:24px;height:16px;border-radius:2px;vertical-align:-2px;margin-right:7px;box-shadow:0 0 0 1px rgba(255,255,255,.35)}}
.i-hero{{position:relative;min-height:70svh;display:flex;align-items:center;padding:60px 5vw;color:#fff;background:linear-gradient(90deg,rgba(13,27,42,.92),rgba(13,27,42,.55)),url(/hero-bg.webp) center/cover}}
.i-hero div{{max-width:760px}}.i-eb{{text-transform:uppercase;letter-spacing:3px;font-size:13px;color:#f0a060}}
.i-hero h1{{font-size:clamp(36px,6vw,72px);line-height:1;text-transform:uppercase;margin:14px 0 20px;font-weight:900}}.i-hero h1 em{{font-style:normal;color:#ff8a3d}}
.i-hero p{{font-size:19px;color:#d6dee8}}
.i-btn{{display:inline-block;background:var(--orange);color:#fff!important;font-weight:700;font-size:22px;padding:12px 22px;text-decoration:none;margin-top:10px}}
main{{max-width:1100px;margin:0 auto;padding:40px 5vw}}h2{{font-size:28px;margin:40px 0 16px}}
.i-grid{{display:grid;grid-template-columns:repeat(auto-fill,minmax(300px,1fr));gap:16px}}
.i-card{{background:#fff;border-left:4px solid var(--orange);padding:6px 20px 12px}}.i-card h3{{margin:12px 0 6px}}.i-card p{{margin:0;color:var(--muted)}}
table{{border-collapse:collapse;width:100%;background:#fff}}td{{border:1px solid #dde3ea;padding:10px 12px}}td:last-child{{text-align:right;white-space:nowrap}}
@media(max-width:600px){{.i-langs{{display:flex;flex-wrap:wrap;gap:6px 14px;width:100%}}.i-langs a{{margin-left:0!important;white-space:nowrap}}}}
.i-call{{background:var(--navy);color:#fff;text-align:center;padding:48px 16px}}.i-call p{{color:#c4cdd8}}
footer{{text-align:center;font-size:13px;color:var(--muted);padding:20px}}
@media(max-width:600px){{td,th{{white-space:normal!important;font-size:13px}}}}
</style>
</head>
<body>
<header class="i-top"><a class="i-logo" href="/{k}/"><img src="/logo-128.webp" alt="">REMONTKATEROV.RU</a>
<nav class="i-langs"><a href="/" lang="ru" hreflang="ru"><img src="/assets/flags/ru.svg" width="24" height="16" alt="">Русский</a><a href="/en/" class="{'on' if k=='en' else ''}" lang="en" hreflang="en"><img src="/assets/flags/en.svg" width="24" height="16" alt="">English</a><a href="/zh/" class="{'on' if k=='zh' else ''}" lang="zh-CN" hreflang="zh-CN"><img src="/assets/flags/zh.svg" width="24" height="16" alt="">中文</a><a href="tel:+79217727177">{PH}</a></nav></header>
<section class="i-hero"><div><div class="i-eb">{t['eyebrow']}</div><h1>{t['h1']}</h1><p>{t['lead']}</p><a class="i-btn" href="tel:+79217727177">{PH}</a></div></section>
<main>
<h2>{t['svc_h']}</h2><div class="i-grid">{svc}</div>
<p>{t['shop']}</p>
<h2>{t['price_h']}</h2><table>{pr}</table><div style='overflow-x:auto;margin-top:14px'><table>{pr2}</table></div><p>{t['price_note']}</p>
<h2>{t['where_h']}</h2><p>{t['where']} <a href="https://yandex.ru/maps/?pt=30.178689,59.944534&z=17&l=map" target="_blank" rel="noopener">Map</a></p><div style="height:360px"><iframe src="https://yandex.ru/map-widget/v1/?ll=30.178689%2C59.944534&z=16&pt=30.178689%2C59.944534%2Cpm2rdm" loading="lazy" style="width:100%;height:100%;border:0" allowfullscreen></iframe></div><p>{t['hours']}</p>
</main>
<section class="i-call"><p>{t['call']}</p><a class="i-btn" href="tel:+79217727177">{PH}</a><p><a href="mailto:info@mmgmt.ru" style="color:#fff">info@mmgmt.ru</a></p></section>
<footer>{t['legal']}</footer>
</body>
</html>
"""
for k in T:
    os.makedirs(k, exist_ok=True)
    open(f"{k}/index.html", "w", encoding="utf-8").write(build(k))
print("intl ok")
