# -*- coding: utf-8 -*-
"""Выгрузка базы расходников (SQLite) в данные страницы «Подбор расходников».

Запуск из корня репозитория:
    python3 tools/rashodniki/export.py путь/к/Расходники_лодочных_моторов.sqlite
    python3 tools/pages.py            # пересобрать страницу (счётчики, дата базы)

Пишет:
    assets/rashodniki/data.json   — данные для интерфейса подбора (грузятся в браузере)
    tools/rashodniki/meta.json    — сводка для текста страницы (марки, число моделей и позиций, дата)
    assets/rashodniki/index.json + <марка>.json — данные подбора в магазине (/magazin/rashodniki/)

Скрипт ничего не придумывает: выгружает привязки «мотор → номер» из таблицы fitments
и правила регламента ТО из maintenance_schedule вместе с источником и страницей.
Модели без привязок и без регламента на страницу не попадают.
"""
import json
import os
import re
import sqlite3
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT_DATA = os.path.join(ROOT, "assets", "rashodniki", "data.json")
OUT_META = os.path.join(ROOT, "tools", "rashodniki", "meta.json")

# Порядок разделов в карточке мотора: сначала то, что меняют на каждом ТО.
CAT_ORDER = ["Комплект ТО", "Деталь комплекта ТО", "Комплект замены масла", "Моторное масло", "Масляный фильтр",
             "Прокладка сливной пробки моторного масла", "Прокладка сливной пробки", "Топливный фильтр",
             "Вставка топливного фильтра", "Фильтр-сепаратор", "Вставка сепаратора",
             "Воздушный фильтр", "Пламегаситель", "Фильтр вентиляции картера", "Свеча зажигания", "Свеча накаливания",
             "Провода зажигания", "Крышка распределителя зажигания", "Бегунок распределителя зажигания",
             "Противозадирный состав для резьбы свечей", "Крыльчатка", "Комплект крыльчатки",
             "Комплект помпы", "Ремкомплект насоса", "Ремень", "Термостат", "Охлаждающая жидкость",
             "Антифриз Extended Life", "Трансмиссионное масло", "ГУР и Power Trim", "Анод", "Уплотнение анода",
             "Прокладка", "Уплотнение", "Сопутствующая деталь или инструмент"]
SLUG = {"ЯМЗ": "yamz"}
SCOPE = {"outboard": 0, "inboard": 1}
CJK = re.compile(r"[\u3000-\u9fff\uff00-\uffef]")


def clean_qualifier(q):
    """Пояснение к правилу регламента: убираем японский текст таблиц и служебные значки (○, *)."""
    out = []
    for seg in (q or "").split(" · "):
        seg = re.sub(r"^[ŻZ]\s*\*\s*", "", seg.strip())
        if not seg or CJK.search(seg) or re.fullmatch(r"[○●◎*()\d\s]+", seg) or seg == "Таблица технического обслуживания":
            continue
        out.append(seg)
    return " · ".join(dict.fromkeys(out))


def clean_source_title(t):
    t = re.sub(r"\.pdf$", "", t or "", flags=re.I)
    t = re.sub(r"\s*\[(EN|RU|DE|FR|EN-FR)\]\s*", " ", t).strip()
    t = re.sub(r"_web\b", "", t)
    return t


def main(db_path):
    con = sqlite3.connect(f"file:{db_path}?mode=ro", uri=True)
    con.row_factory = sqlite3.Row
    q = lambda s, a=(): con.execute(s, a).fetchall()

    meta_rows = {r["key"]: r["value"] for r in q("SELECT key, value FROM metadata")}

    # Проверки целостности: битые ссылки не выгружаем, а сообщаем.
    problems = []
    for name, sql in [
        ("привязка без мотора", "SELECT COUNT(*) FROM fitments f LEFT JOIN engine_applications e ON e.id=f.engine_id WHERE e.id IS NULL"),
        ("привязка без детали", "SELECT COUNT(*) FROM fitments f LEFT JOIN parts p ON p.id=f.part_id WHERE p.id IS NULL"),
        ("привязка без источника", "SELECT COUNT(*) FROM fitments f LEFT JOIN sources s ON s.id=f.source_id WHERE s.id IS NULL"),
    ]:
        n = con.execute(sql).fetchone()[0]
        if n:
            problems.append(f"{name}: {n}")

    fits = q("""SELECT f.id, f.engine_id, f.part_id, f.category, f.description, f.restrictions,
                       f.published_number, f.model_year_from, f.model_year_to, f.supersedes_as_printed,
                       f.source_id, f.source_page
                FROM fitments f
                JOIN engine_applications e ON e.id=f.engine_id
                JOIN parts p ON p.id=f.part_id
                JOIN sources s ON s.id=f.source_id
                ORDER BY f.id""")
    sched = q("""SELECT m.* FROM maintenance_schedule m
                 JOIN engine_applications e ON e.id=m.engine_id JOIN sources s ON s.id=m.source_id
                 JOIN maintenance_types t ON t.code=m.service_type
                 ORDER BY m.engine_id, m.service_type, m.edition, m.phase, m.hours_to, m.months, m.id""")
    engine_ids = sorted({r["engine_id"] for r in fits} | {r["engine_id"] for r in sched})
    part_ids = sorted({r["part_id"] for r in fits})
    source_ids = sorted({r["source_id"] for r in fits} | {r["source_id"] for r in sched})

    aliases = {}
    for r in q("SELECT engine_id, alias FROM engine_aliases"):
        aliases.setdefault(r["engine_id"], []).append(r["alias"])

    refs = {}
    for r in q("SELECT fitment_id, reference_kind, number FROM number_references ORDER BY fitment_id, reference_kind, number"):
        d = refs.setdefault(r["fitment_id"], {"designation": [], "previous": []})
        d[r["reference_kind"]].append(r["number"])

    brands = sorted({r["brand"] for r in q(f"SELECT brand FROM engine_applications WHERE id IN ({','.join('?' * len(engine_ids))})", engine_ids)},
                    key=str.lower)
    b_idx = {b: i for i, b in enumerate(brands)}

    cats_seen = sorted({r["category"] for r in fits}, key=lambda c: (CAT_ORDER.index(c) if c in CAT_ORDER else 99, c))
    c_idx = {c: i for i, c in enumerate(cats_seen)}

    eng_rows = q(f"SELECT * FROM engine_applications WHERE id IN ({','.join('?' * len(engine_ids))}) ORDER BY brand, model", engine_ids)
    e_pos = {}
    engines = []
    for r in eng_rows:
        e_pos[r["id"]] = len(engines)
        engines.append([b_idx[r["brand"]], SCOPE.get(r["scope"], 0), r["model"], r["document_years"] or "",
                        r["serial_first"] or "", r["serial_last"] or "", r["serial_rule"] or "",
                        aliases.get(r["id"], [])])

    p_pos, parts = {}, []
    for r in q(f"SELECT * FROM parts WHERE id IN ({','.join('?' * len(part_ids))}) ORDER BY id", part_ids):
        p_pos[r["id"]] = len(parts)
        parts.append([r["catalogue_issuer"], r["part_number"]])

    s_pos, sources = {}, []
    for r in q(f"SELECT * FROM sources WHERE id IN ({','.join('?' * len(source_ids))}) ORDER BY id", source_ids):
        s_pos[r["id"]] = len(sources)
        url = r["url"] if (r["url"] or "").startswith("https://") or (r["url"] or "").startswith("http://") else ""
        sources.append([clean_source_title(r["title"] or os.path.basename(r["library_path"])), url, r["source_type"]])

    fit_out = []
    for r in fits:
        rf = refs.get(r["id"], {"designation": [], "previous": []})
        prev = list(dict.fromkeys(rf["previous"]))
        fit_out.append([
            e_pos[r["engine_id"]], p_pos[r["part_id"]], c_idx[r["category"]],
            r["description"] or "", r["restrictions"] or "",
            r["published_number"] if r["published_number"] != parts[p_pos[r["part_id"]]][1] else "",
            r["model_year_from"] or 0, r["model_year_to"] or 0,
            r["supersedes_as_printed"] or "", s_pos[r["source_id"]], r["source_page"] or 0,
            prev, rf["designation"],
        ])

    # Регламент ТО: справочники + правила
    mtypes = [(r["code"], r["label"]) for r in q("SELECT code, label FROM maintenance_types")]
    t_idx = {c: i for i, (c, _) in enumerate(mtypes)}
    OPS = ["replace", "inspect_condition", "inspect", "inspect_adjust", "clean", "drain"]
    PH = ["initial", "milestone", "repeat"]
    eds, quals, ed_idx, q_idx, rules = [], [], {}, {}, []
    seen = set()
    for r in sched:
        ed = re.sub(r"_web$", "", r["edition"] or "")
        qu = clean_qualifier(r["qualifier"])
        if ed not in ed_idx: ed_idx[ed] = len(eds); eds.append(ed)
        if qu not in q_idx: q_idx[qu] = len(quals); quals.append(qu)
        row = [e_pos[r["engine_id"]], t_idx[r["service_type"]],
               OPS.index(r["operation"]) if r["operation"] in OPS else 0, PH.index(r["phase"]) if r["phase"] in PH else 2,
               r["hours_from"] or 0, r["hours_to"] or 0, r["months"] or 0, r["days"] or 0,
               q_idx[qu], ed_idx[ed], s_pos[r["source_id"]], r["source_page"] or 0]
        k = tuple(row)
        if k in seen: continue
        seen.add(k); rules.append(row)

    data = {
        "v": meta_rows.get("source_snapshot", ""),
        "note": meta_rows.get("number_references", ""),
        "brands": brands,
        "cats": cats_seen,
        "engines": engines,     # [марка, 0 подвесной/1 стационарный, модель, годы документа, серийный от, до, правило, синонимы]
        "parts": parts,         # [каталог, номер]
        "sources": sources,     # [название, ссылка, тип]
        "fits": fit_out,        # [мотор, деталь, раздел, описание, ограничения, номер как в источнике, год от, год до,
                                #  заменяет (как напечатано), источник, страница, прежние номера, обозначения]
        "rtypes": [l for _, l in mtypes],
        "rops": ["Замена", "Осмотр, замена по состоянию", "Осмотр", "Проверка и регулировка", "Очистка", "Слив воды"],
        "reds": eds,            # редакции регламента
        "rquals": quals,        # пояснения как в источнике (без японского текста)
        "rules": rules,         # [мотор, узел, операция, 0 первое ТО/1 на отметке/2 периодически, мч от, мч до, мес., дн.,
                                #  пояснение, редакция, источник, страница]
    }
    os.makedirs(os.path.dirname(OUT_DATA), exist_ok=True)
    with open(OUT_DATA, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, separators=(",", ":"))

    per_brand = {}
    for e_ in engines:
        b = brands[e_[0]]
        per_brand.setdefault(b, {"models": 0, "fits": 0, "scope": set()})
        per_brand[b]["models"] += 1
        per_brand[b]["scope"].add(e_[1])
    for f_ in fit_out:
        per_brand[brands[engines[f_[0]][0]]]["fits"] += 1
    meta = {
        "snapshot": data["v"],
        "models": len(engines), "parts": len(parts), "fits": len(fit_out), "rules": len(rules),
        "models_rules": len({r_[0] for r_ in rules}),
        "models_total": con.execute("SELECT COUNT(*) FROM engine_applications").fetchone()[0],
        "brands": [{"name": b, "models": v["models"], "fits": v["fits"],
                    "scope": sorted(v["scope"])} for b, v in sorted(per_brand.items(), key=lambda x: -x[1]["fits"])],
        "cats": [{"name": c, "fits": sum(1 for f_ in fit_out if f_[2] == i)} for i, c in enumerate(cats_seen)],
        "problems": problems,
    }
    with open(OUT_META, "w", encoding="utf-8") as f:
        json.dump(meta, f, ensure_ascii=False, indent=1)

    write_shop(data, meta_rows.get("source_snapshot", ""))
    size = os.path.getsize(OUT_DATA)
    print(f"База от {data['v']}: моделей с расходниками {len(engines)} из {meta['models_total']}, "
          f"номеров {len(parts)}, привязок {len(fit_out)}, правил ТО {len(rules)}, источников {len(sources)}. "
          f"data.json {size / 1024:.0f} КБ")
    for p in problems:
        print("  ВНИМАНИЕ:", p)


def write_shop(data, snapshot):
    """Файлы подбора в магазине: index.json и по файлу на марку (формат страницы /magazin/rashodniki/)."""
    out_dir = os.path.dirname(OUT_DATA)
    by_brand = {}
    for ei, en in enumerate(data["engines"]):
        sf, sl, rule = en[4], en[5], en[6]
        sn = {"range": f"{sf} – {sl}", "from": f"с {sf}", "through": f"до {sl or sf}"}.get(rule, "") if sf or sl else ""
        by_brand.setdefault(data["brands"][en[0]], []).append(
            {"m": en[2], "s": "inboard" if en[1] else "outboard", "a": en[7], "sn": sn, "p": [], "_i": ei})
    rows = {}
    for f in data["fits"]:
        yf, yt = f[6], f[7]
        years = f"{yf}–{yt}" if yf and yt else (f"с {yf}" if yf else (f"до {yt}" if yt else ""))
        issuer, number = data["parts"][f[1]]
        rows.setdefault(f[0], []).append([data["cats"][f[2]], number, issuer, f[3], f[4], years,
                                          ", ".join(f[11]), f[8]])
    index = []
    keep = {"index.json", "data.json"}
    for b in sorted(by_brand, key=str.lower):
        engs = by_brand[b]
        for e_ in engs:
            e_["p"] = rows.get(e_.pop("_i"), [])
        engs = [e_ for e_ in engs if e_["p"]]   # в магазине — только модели с номерами
        if not engs:
            continue
        slug = SLUG.get(b) or re.sub(r"[^a-z0-9]+", "-", b.lower()).strip("-")
        keep.add(slug + ".json")
        with open(os.path.join(out_dir, slug + ".json"), "w", encoding="utf-8") as fh:
            json.dump(engs, fh, ensure_ascii=False, separators=(",", ":"))
        index.append({"b": b, "f": slug, "n": len(engs), "k": sum(len(e_["p"]) for e_ in engs),
                      "sc": sorted({e_["s"] for e_ in engs})})
    with open(os.path.join(out_dir, "index.json"), "w", encoding="utf-8") as fh:
        json.dump({"upd": snapshot, "brands": index}, fh, ensure_ascii=False, separators=(",", ":"))
    for fn in os.listdir(out_dir):   # марки, которых больше нет в базе
        if fn.endswith(".json") and fn not in keep:
            os.remove(os.path.join(out_dir, fn))


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    main(sys.argv[1])
