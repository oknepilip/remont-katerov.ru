# -*- coding: utf-8 -*-
"""Марки, которых нет в базе Расходники_лодочных_моторов.sqlite. Дописывает их в готовые выгрузки
(data.json, <марка>.json, index.json, meta.json). Запускается из tools/pages.py при каждой сборке, поэтому
после новой выгрузки export.py марки не теряются. Повторный запуск ничего не меняет: старые строки сначала убираются."""
import json, os
A = "assets/rashodniki/"
BRAND, SLUG = "Mercury Diesel", "mercury-diesel"

SRC = [["Mercury MerCruiser — каталог деталей: применяемость масляного фильтра 895207", "https://www.mercruiserparts.com/895207-filter-oil"],
       ["Quicksilver — масляный фильтр 879312041", "https://www.quicksilver-products.com/en/product/879312041-oil-filter-element-mercruiser-diesel-115-170hp"],
       ["Mercury MerCruiser — каталог деталей: применяемость топливного фильтра 879172104", "https://www.mercruiserparts.com/879172104-fuel-filter"],
       ["Mercury MerCruiser — каталог узлов: крыльчатка 879312025", "https://www.perfprotech.com/impeller-879312025/product/193128"],
       ["Mercury MerCruiser — каталог деталей: применяемость крыльчатки 8M0056956", "https://www.mercruiserparts.com/8m0056956-impeller"],
       ["Quicksilver — воздушный фильтр 879172143, применяемость", "https://www.marineparts.eu/spare-parts/va-inboards/varaosatv-sisape-mercruiser/serviceparts/products/air-filter-for-mercruiser-diesel-engines-original-mercury-quicksilver-879172143/"],
       ["Ремень Mercury 898101579 для QSD 4.2 EI/ES 270, 320, 350", "https://marineengineeringservices.co.uk/product/mercury-belt-57-898101579/"],
       ["Marine Petrol Parts — детали для MerCruiser QSD 2.0 Diesel", "https://marinepetrolparts.com.au/collections/mercruiser-qsd-2-0-diesel"],
       ["QSD 2.0 Diesel Engine, Inboard Models — руководство 90-866936060, график ТО", "http://download.brunswick-marine.com/filereader/file/pdf/4/enen/mercruiser/2008/diesel/inboard/866936r60.pdf"],
       ["QSD 2.8 and 4.2 Diesel Engine, Inboard Models — руководство 90-866934060, график ТО", "https://www.junkermarine.no/users/junkermarineas_mystore_no/images/VM_4_2_servicemanual.pdf"]]
OILCAT, FUEL, AIR, IMP, BELT, TH, OIL, COOL = "Масляный фильтр", "Топливный фильтр", "Воздушный фильтр", "Крыльчатка", "Ремень", "Термостат", "Моторное масло", "Охлаждающая жидкость"
TYPE = {OILCAT: "oil", FUEL: "fuel", IMP: "impeller", BELT: "belt", TH: "thermostat"}
early, late = "ранние моторы, элемент Ø 83 мм", "элемент Ø 67 мм"
# модель → (серийные номера по каталогу, номера ранних моторов с фильтром 895207)
M20 = {"EI 115": "88200000–88200999", "EI 130": "88205000–88205098", "EI 150": "88220000–88220298", "EI 170": "", "ES 130": "88206000–88206398", "ES 150": "88221000–88221798", "ES 170": ""}
M28 = ["EI 170", "EI 210", "EI 220", "EI 230", "ES 170", "ES 210", "ES 220", "ES 230"]
M42 = ["EI 270", "EI 320", "EI 350", "ES 270", "ES 320", "ES 350"]
def kind(n): return "стационарный с валом" if n.startswith("EI") else "с колонкой"
def models():
    for n, sn in M20.items():
        p = ([(OILCAT, "895207", early, f"№ {sn}", 0)] if sn else []) + [(OILCAT, "879312041", late, "с 2008 г.; перед заказом сверить диаметр фильтра", 1)]
        p += [(FUEL, "879172104", "", "", 2), (AIR, "879172143", "", "", 5), (IMP, "879312025", "", "помпа Sherwood", 3), (IMP, "896332063", "", "помпа Jabsco", 7),
              (BELT, "879172120", "", "приводной ремень навесных агрегатов, не ГРМ", 7), (TH, "879150054", "", "", 7), (OIL, "92-877695K1", "15W-40, 6,0 л с фильтром", "", 8)]
        yield "QSD 2.0 " + n, n, p, 8
    for n in M28:
        yield "QSD 2.8 " + n, n, [(OILCAT, "895207", "элемент Ø 83 мм", "", 0), (FUEL, "879172104", "", "", 2), (IMP, "879312025", "", "помпа Sherwood", 3), (IMP, "896332063", "", "помпа Jabsco", 7),
              (OIL, "92-877695K1", "15W-40, 8,9 л с фильтром", "", 9)], 9
    for n in M42:
        yield "QSD 4.2 " + n, n, [(OILCAT, "895207", "элемент Ø 83 мм", "", 0), (FUEL, "879172104", "", "", 2), (IMP, "8M0056956", "", "", 4), (BELT, "898101579", "", "приводной ремень навесных агрегатов", 6),
              (OIL, "92-877695K1", "15W-40, 13,8 л с фильтром", "", 9)], 9
def rules(src):   # узел, операция, этап, мч от, мч до, мес, дн, пояснение
    r = [("oil", "replace", "initial", 25, 30, 0, 0, "Моторное масло и масляный фильтр, после обкатки"), ("oil", "replace", "repeat", 0, 100, 12, 0, "Моторное масло и масляный фильтр"),
         ("fuel", "replace", "repeat", 0, 100, 12, 0, "Топливные фильтры"), ("impeller", "inspect_condition", "repeat", 0, 100, 12, 0, "Разобрать помпу забортной воды, изношенные детали заменить"),
         ("anode", "inspect_condition", "repeat", 0, 100, 12, 0, "Аноды двигателя: менять при износе 50 %"), ("belt", "inspect", "repeat", 0, 100, 12, 0, "Состояние и натяжение приводных ремней")]
    if src == 8: r.append(("belt", "replace", "repeat", 0, 1000, 48, 0, "Ремень ГРМ"))
    return r

def load(f): return json.load(open(f, encoding="utf-8"))
def dump(f, d, **k): open(f, "w", encoding="utf-8").write(json.dumps(d, ensure_ascii=False, **k))

def main():
    ms = list(models()); page = lambda s: 43 if s == 8 else 0
    # 1. файл марки + index.json (подбор в магазине и страницы с таблицами)
    E = [{"m": m, "s": "inboard", "a": ["CMD " + m, "Mercury " + m, "MerCruiser " + m, "Cummins MerCruiser " + m], "sn": "",
          "p": [[c, num, "Mercury", d, lim, "", "", "", s, 0, TYPE.get(c, ""), ""] for c, num, d, lim, s in ps],
          "r": [[t, op, ph, a, b, mo, dy, q, "", rs, page(rs), ""] for t, op, ph, a, b, mo, dy, q in rules(rs)]} for m, n, ps, rs in ms]
    dump(A + SLUG + ".json", {"src": SRC, "e": E}, separators=(",", ":"))
    ix = load(A + "index.json"); ix["brands"] = [b for b in ix["brands"] if b["f"] != SLUG]
    at = next(i for i, b in enumerate(ix["brands"]) if b["f"] == "mercury") + 1
    ix["brands"].insert(at, {"b": BRAND, "f": SLUG, "n": len(E), "k": sum(len(e["p"]) for e in E), "sc": ["inboard"]}); dump(A + "index.json", ix, separators=(",", ":"))
    # 2. data.json (раздел «Инструменты»): строки марки всегда в конце списков
    D = load(A + "data.json")
    if BRAND in D["brands"]:
        b = D["brands"].index(BRAND); cut = min(i for i, e in enumerate(D["engines"]) if e[0] == b)
        x = D.pop("x"); D["brands"].pop(b); D["engines"] = [[e[0] - (e[0] > b), *e[1:]] for e in D["engines"][:cut]]
        D["fits"] = D["fits"][:x[0]]; D["rules"] = D["rules"][:x[1]]; D["parts"] = D["parts"][:x[2]]; D["sources"] = D["sources"][:x[3]]; D["rquals"] = D["rquals"][:x[4]]
    x = [len(D["fits"]), len(D["rules"]), len(D["parts"]), len(D["sources"]), len(D["rquals"])]
    b = D["brands"].index("Mercury") + 1; D["brands"].insert(b, BRAND); D["engines"] = [[e[0] + (e[0] >= b), *e[1:]] for e in D["engines"]]
    s0 = x[3]; D["sources"] += [[t, u, "manufacturer" if i >= 8 or i == 1 else "dealer"] for i, (t, u) in enumerate(SRC)]
    pi, OPS = {}, ["replace", "inspect_condition", "inspect", "inspect_adjust", "clean", "drain"]
    RT = {"oil": "Масляный фильтр", "fuel": "Топливный фильтр", "impeller": "Крыльчатка и комплект крыльчатки", "anode": "Анод", "belt": "Ремень"}
    for m, n, ps, rs in ms:
        ei = len(D["engines"]); D["engines"].append([b, 1, m, "", "", "", "", ["CMD " + m, "Mercury " + m, "MerCruiser " + m]])
        for c, num, d, lim, s in ps:
            if num not in pi: pi[num] = len(D["parts"]); D["parts"].append(["Mercury", num])
            D["fits"].append([ei, pi[num], D["cats"].index(c), d, lim, "", 0, 0, "", s0 + s, 0, [], []])
        for t, op, ph, a, bb, mo, dy, q in rules(rs):
            if q not in D["rquals"]: D["rquals"].append(q)
            D["rules"].append([ei, D["rtypes"].index(RT[t]), OPS.index(op), 0 if ph == "initial" else 2, a, bb, mo, dy, D["rquals"].index(q), D["reds"].index("") if "" in D["reds"] else 0, s0 + rs, page(rs)])
    D["x"] = x; dump(A + "data.json", D, separators=(",", ":"))
    # 3. счётчики
    M = load("tools/rashodniki/meta.json"); M["brands"] = [z for z in M["brands"] if z["name"] != BRAND]
    M["brands"].append({"name": BRAND, "models": len(ms), "fits": len(D["fits"]) - x[0], "scope": [1]}); M["brands"].sort(key=lambda z: -z["fits"])
    M.update(models=len(D["engines"]), parts=len(D["parts"]), fits=len(D["fits"]), rules=len(D["rules"]), models_rules=len({r[0] for r in D["rules"]}))
    dump("tools/rashodniki/meta.json", M, indent=1)
if __name__ == "__main__": main()
