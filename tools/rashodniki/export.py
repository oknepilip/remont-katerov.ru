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

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ru import ru  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT_DATA = os.path.join(ROOT, "assets", "rashodniki", "data.json")
OUT_META = os.path.join(ROOT, "tools", "rashodniki", "meta.json")
EXTRA = json.load(open(os.path.join(ROOT, "tools", "rashodniki", "extra_parts.json"), encoding="utf-8"))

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


# Служебные пометки базы, которые на сайте читаются неверно, — переписываем по-человечески.
_YAMZ = re.compile(r"Базовый двигатель с корпусом тонкой очистки (\S+?)\.\s*Проверить комплектацию судового двигателя\.\s*"
                   r"(?:Корпус введён с ([^.]+)\.\s*)?(При потере мощности заменить досрочно\.?)?")


def humanize(t):
    def yamz(m):
        out = "Для двигателей с корпусом фильтра тонкой очистки топлива " + m.group(1)
        if m.group(2):
            out += " (ставится с " + m.group(2) + ")"
        out += ". На судовых двигателях комплектацию фильтра сверяем."
        if m.group(3):
            out += " При падении мощности фильтр меняют раньше срока."
        return out
    return _YAMZ.sub(yamz, t or "").strip()


def clean_qualifier(q):
    """Пояснение к правилу регламента: убираем японский текст таблиц и служебные значки (○, *)."""
    q = humanize(q)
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
            r["description"] or "", humanize(r["restrictions"]),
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

    write_shop(con, meta_rows.get("source_snapshot", ""))
    size = os.path.getsize(OUT_DATA)
    print(f"База от {data['v']}: моделей с расходниками {len(engines)} из {meta['models_total']}, "
          f"номеров {len(parts)}, привязок {len(fit_out)}, правил ТО {len(rules)}, источников {len(sources)}. "
          f"data.json {size / 1024:.0f} КБ")
    for p in problems:
        print("  ВНИМАНИЕ:", p)


# Марки с кодовыми названиями моделей, где буква поколения стоит сразу после мощности.
FAMILY_BRANDS = {"Yamaha", "Suzuki", "Honda", "Tohatsu", "Parsun", "Hidea", "Volvo Penta", "Yanmar", "Selva"}


def family_key(brand, model):
    """Ключ семейства для моделей с кодовым названием (F115BETL → F115B, DF140AZ → DF140A, MD2030C → MD2030C).
    Длинные названия с пробелами и скобками в семейства не объединяем."""
    if brand not in FAMILY_BRANDS:
        return None
    m = model.upper().strip()
    if m.startswith(brand.upper() + " "):
        m = m[len(brand) + 1:]
    if not re.fullmatch(r"[A-Z0-9.\-]+", m):
        return None
    if m.startswith("FL"):
        m = "F" + m[2:]
    elif re.match(r"L[A-Z]", m):
        m = m[1:]
    r = re.match(r"^([A-Z]*)(\d+(?:\.\d+)?)([A-Z]?)", m)
    if not r or not r.group(2):
        return None
    return (brand, r.group(1) + r.group(2) + r.group(3))


def common_prefix(a, b):
    n = 0
    for x, y in zip(a.upper(), b.upper()):
        if x != y:
            break
        n += 1
    return n


def write_shop(con, snapshot):
    """Файлы подбора в магазине (/magazin/rashodniki/): index.json и по файлу на марку.

    Для каждой модели: номера расходников с источником и страницей и регламент ТО (операция, периодичность,
    источник). Если у модели нет данных по какому-то узлу, берём их у соседней модели:
      1) регламент — у модели, описанной в том же руководстве (общий источник);
      2) номера и регламент — у модели того же семейства (F115BETL ← F115BETX), ближайшей по названию.
    Такие строки помечены «по аналогии с …» — перед заказом сверяем по серийному номеру.
    """
    out_dir = os.path.dirname(OUT_DATA)
    q = lambda s_, a=(): con.execute(s_, a).fetchall()
    eng = {r["id"]: dict(r) for r in q("SELECT * FROM engine_applications")}
    aliases = {}
    for r in q("SELECT engine_id, alias FROM engine_aliases"):
        aliases.setdefault(r["engine_id"], []).append(r["alias"])
    src_all = {r["id"]: r for r in q("SELECT * FROM sources")}
    eng_src = {}
    for r in q("SELECT engine_id, source_id FROM engine_sources"):
        eng_src.setdefault(r["engine_id"], set()).add(r["source_id"])
    refs = {}
    for r in q("SELECT fitment_id, reference_kind, number FROM number_references WHERE reference_kind='previous'"):
        refs.setdefault(r["fitment_id"], []).append(r["number"])
    ftype = {r["fitment_id"]: r["service_type"] for r in q("SELECT fitment_id, service_type FROM fitment_audit")}
    fit = {r["id"]: dict(r) for r in q("SELECT f.*, p.part_number, p.catalogue_issuer FROM fitments f JOIN parts p ON p.id=f.part_id")}

    # Номера по моделям: собственные привязки + привязки, общие для синонимов модели (из базы).
    own_parts = {}
    for f in fit.values():
        own_parts.setdefault(f["engine_id"], []).append(f["id"])
    # Точка в названии значима: DF2.5 и DF25 — разные моторы, но в базе их ключи совпадают (DF25),
    # и детали DF25 попадали к DF2.5. Такие привязки пропускаем.
    def names_of(e_):
        cut = eng[e_]["brand"].upper()
        return [re.sub(r"[^0-9A-ZА-Я.]", "", n_.upper().removeprefix(cut)) for n_ in [eng[e_]["model"], *aliases.get(e_, [])]]
    def dot_clash(to_, from_):
        if to_ == from_:
            return False
        A, B_ = set(names_of(to_)), set(names_of(from_))
        return not (A & B_) and bool({x.replace(".", "") for x in A} & {x.replace(".", "") for x in B_})
    for r in q("SELECT engine_id, fitment_id FROM model_maintenance_fitments"):
        lst = own_parts.setdefault(r["engine_id"], [])
        if dot_clash(r["engine_id"], fit[r["fitment_id"]]["engine_id"]):
            continue
        if r["fitment_id"] not in lst:
            lst.append(r["fitment_id"])
    # Групповые записи («DF250AP/300AP/250SS») раскладываем по моделям: их номера добавляем каждой модели
    # из списка синонимов, у которой есть своя запись. Групповую запись потом не показываем,
    # если все её модели есть отдельно.
    by_name = {}
    for e_, r_ in eng.items():
        by_name.setdefault((r_["brand"], r_["model_key"]), []).append(e_)
    group_of, hide = {}, set()
    for e_, als in aliases.items():
        targets = []
        for a_ in als:
            key_ = re.sub(r"[^0-9A-ZА-Я]", "", a_.upper())
            # точка в названии значима: DF2.5 и DF25 — разные моторы
            dotted = lambda n_: re.sub(r"[^0-9A-ZА-Я.]", "", n_.upper())
            same = lambda x: dotted(eng[x]["model"].upper().removeprefix(eng[x]["brand"].upper())) == dotted(a_.upper().removeprefix(eng[e_]["brand"].upper()))
            t_ = [x for x in by_name.get((eng[e_]["brand"], key_), []) if x != e_ and same(x)]
            if not t_:
                t_ = [x for x in eng if x != e_ and eng[x]["brand"] == eng[e_]["brand"]
                      and re.sub(r"[^0-9A-ZА-Я]", "", eng[x]["model"].upper()) == key_ and same(x)]
            targets.append(t_)
            for x in t_:
                group_of.setdefault(x, []).append(e_)
        if als and all(targets):
            hide.add(e_)
    for x, groups in group_of.items():
        lst = own_parts.setdefault(x, [])
        for g in groups:
            for fid in own_parts.get(g, []):
                if fid not in lst:
                    lst.append(fid)
    rules_by = {}
    for r in q("SELECT * FROM maintenance_schedule ORDER BY engine_id, service_type, edition, phase, hours_to, months, id"):
        rules_by.setdefault(r["engine_id"], []).append(dict(r))
    TYPES = [r["code"] for r in q("SELECT code FROM maintenance_types")]

    def ptypes(e):
        return {ftype.get(fid) for fid in own_parts.get(e, [])} - {None}

    def rtypes(e):
        return {r["service_type"] for r in rules_by.get(e, [])}

    fam = {}
    for e, r in eng.items():
        k = family_key(r["brand"], r["model"])
        if k:
            fam.setdefault((k, r["scope"]), []).append(e)

    def pick(e, cands):
        m = eng[e]["model"]
        return max(cands, key=lambda d: (common_prefix(m, eng[d]["model"]), -abs(len(eng[d]["model"]) - len(m)), -d))

    # Доноры по общему руководству: источник → модели, у которых по нему есть правила регламента.
    rule_src = {}
    for e, rs in rules_by.items():
        for r in rs:
            rule_src.setdefault((r["source_id"], r["service_type"]), set()).add(e)

    stats = {"extra": 0, "own_p": 0, "own_r": 0, "fam_p": 0, "fam_r": 0, "man_r": 0}
    by_brand = {}
    for e, r in sorted(eng.items(), key=lambda x: (x[1]["brand"].lower(), x[1]["model"])):
        pt, rt = ptypes(e), rtypes(e)
        parts_rows = [(fid, "") for fid in own_parts.get(e, [])]
        rule_rows = [(x, "") for x in rules_by.get(e, [])]
        stats["own_p"] += len(pt); stats["own_r"] += len(rt)
        key = family_key(r["brand"], r["model"])
        sibs = [d for d in fam.get((key, r["scope"]), []) if d != e] if key else []
        for t in TYPES:
            if t not in rt:
                # 1) то же руководство
                donors = set()
                for sid in eng_src.get(e, ()):
                    donors |= rule_src.get((sid, t), set())
                donors.discard(e)
                donors = [d for d in donors if eng[d]["scope"] == r["scope"]]
                if donors:
                    d = pick(e, donors)
                    shared = eng_src.get(e, set())
                    rule_rows += [(x, eng[d]["model"]) for x in rules_by[d] if x["service_type"] == t and x["source_id"] in shared]
                    stats["man_r"] += 1
                else:
                    ds = [d for d in sibs if t in rtypes(d)]
                    if ds:
                        d = pick(e, ds)
                        rule_rows += [(x, eng[d]["model"]) for x in rules_by[d] if x["service_type"] == t]
                        stats["fam_r"] += 1
            if t not in pt:
                ds = [d for d in sibs if t in ptypes(d)]
                if ds:
                    d = pick(e, ds)
                    parts_rows += [(fid, eng[d]["model"]) for fid in own_parts[d] if ftype.get(fid) == t]
                    stats["fam_p"] += 1
        if not parts_rows and not rule_rows:
            continue
        if e in hide and not rules_by.get(e):
            continue
        b = r["brand"]
        bd = by_brand.setdefault(b, {"src": [], "si": {}, "e": []})

        def sref(sid):
            if sid not in bd["si"]:
                s_ = src_all[sid]
                url = s_["url"] if (s_["url"] or "").startswith("http") else ""
                bd["si"][sid] = len(bd["src"])
                bd["src"].append([clean_source_title(s_["title"] or os.path.basename(s_["library_path"])), url])
            return bd["si"][sid]

        P, seen = [], set()
        for fid, an in parts_rows:
            f = fit[fid]
            k_ = (f["category"], f["part_number"], f["restrictions"], an)
            if k_ in seen:
                continue
            seen.add(k_)
            yf, yt = f["model_year_from"], f["model_year_to"]
            years = f"{yf}–{yt}" if yf and yt else (f"с {yf}" if yf else (f"до {yt}" if yt else ""))
            P.append([f["category"], f["part_number"], f["catalogue_issuer"], ru(f["description"] or ""), ru(humanize(f["restrictions"])),
                      years, ", ".join(dict.fromkeys(refs.get(fid, []))), f["supersedes_as_printed"] or "",
                      sref(f["source_id"]), f["source_page"] or 0, ftype.get(fid) or "", an])
        # Номера из официальных таблиц производителя (tools/rashodniki/extra_parts.json)
        mkey = re.sub(r"\s+", "", r["model"].upper()).replace("–", "-")
        if mkey.startswith(b.upper()):
            mkey = mkey[len(b):]
        nk = lambda n_: re.sub(r"[^0-9A-Z]", "", n_.upper()).rstrip("0")
        have = {(nk(x[1]), x[10]) for x in P}
        for blk in EXTRA["blocks"]:
            if blk["brand"] != b or not any(re.fullmatch(m_, mkey) for m_ in blk["models"]):
                continue
            sk = "x:" + blk["src"]
            if sk not in bd["si"]:
                bd["si"][sk] = len(bd["src"]); bd["src"].append(EXTRA["sources"][blk["src"]])
            kit_note = ("входит в комплект ТО " + blk["kit"]) if blk.get("kit") and blk["brand"] == "Suzuki" else ""
            rows_ = []
            if blk.get("kit"):
                kdesc = "Комплект для планового ТО" if blk["brand"] == "Suzuki" else "Сервисный комплект на 100 ч: крыльчатка, термостат, анод, топливный фильтр, свечи, прокладки"
                rows_.append(["Комплект ТО", blk["kit"], b, kdesc, blk["note"], "", "", "", bd["si"][sk], 0, "", ""])
                if blk["brand"] == "Yamaha":
                    for cat_, typ_ in (("Комплект крыльчатки", "impeller"), ("Анод", "anode"), ("Термостат", "thermostat"), ("Топливный фильтр", "fuel")):
                        rows_.append([cat_, blk["kit"], b, "в составе сервисного комплекта на 100 ч", blk["note"], "", "", "", bd["si"][sk], 0, typ_, ""])
            for cat_, num_, typ_, desc_ in blk["parts"]:
                rows_.append([cat_, num_, b, "; ".join(x for x in (desc_, kit_note) if x), blk["note"], "", "", "", bd["si"][sk], 0, typ_, ""])
            for row_ in rows_:
                k_ = (nk(row_[1]), row_[10])
                if k_ not in have:
                    have.add(k_); P.append(row_); stats["extra"] += 1
        R, seen = [], set()
        for x, an in rule_rows:
            row = [x["service_type"], x["operation"], x["phase"], x["hours_from"] or 0, x["hours_to"] or 0,
                   x["months"] or 0, x["days"] or 0, ru(clean_qualifier(x["qualifier"])), re.sub(r"_web$", "", x["edition"] or ""),
                   sref(x["source_id"]), x["source_page"] or 0, an]
            k_ = tuple(row[:9]) + (an,)
            if k_ in seen:
                continue
            seen.add(k_)
            R.append(row)
        # Регламент из руководств, которых нет в базе (extra_parts.json → rules), — только для узлов без своего регламента
        have_r = {x[0] for x in R}
        for blk in EXTRA["blocks"]:
            if blk["brand"] != b or not blk.get("rules") or not any(re.fullmatch(m_, mkey) for m_ in blk["models"]):
                continue
            sk = "x:" + blk["src"]
            if sk not in bd["si"]:
                bd["si"][sk] = len(bd["src"]); bd["src"].append(EXTRA["sources"][blk["src"]])
            for t_, op_, ph_, hf_, ht_, mo_, dy_, q_, ed_, pg_ in blk["rules"]:
                if t_ not in have_r:
                    R.append([t_, op_, ph_, hf_, ht_, mo_, dy_, q_, ed_, bd["si"][sk], pg_, ""]); stats["extra_r"] = stats.get("extra_r", 0) + 1
        sf, sl, rule = r["serial_first"], r["serial_last"], r["serial_rule"]
        sn = {"range": f"{sf} – {sl}", "from": f"с {sf}", "through": f"до {sl or sf}"}.get(rule, "") if sf or sl else ""
        bd["e"].append({"m": r["model"], "s": r["scope"], "a": aliases.get(e, []), "sn": sn, "p": P, "r": R})

    index, keep = [], {"index.json", "data.json"}
    for b in sorted(by_brand, key=str.lower):
        bd = by_brand[b]
        slug = SLUG.get(b) or re.sub(r"[^a-z0-9]+", "-", b.lower()).strip("-")
        keep.add(slug + ".json")
        with open(os.path.join(out_dir, slug + ".json"), "w", encoding="utf-8") as fh:
            json.dump({"src": bd["src"], "e": bd["e"]}, fh, ensure_ascii=False, separators=(",", ":"))
        index.append({"b": b, "f": slug, "n": len(bd["e"]), "k": sum(len(x["p"]) for x in bd["e"]),
                      "sc": sorted({x["s"] for x in bd["e"]})})
    with open(os.path.join(out_dir, "index.json"), "w", encoding="utf-8") as fh:
        json.dump({"upd": snapshot, "brands": index}, fh, ensure_ascii=False, separators=(",", ":"))
    for fn in os.listdir(out_dir):
        if fn.endswith(".json") and fn not in keep:
            os.remove(os.path.join(out_dir, fn))
    n = sum(len(bd["e"]) for bd in by_brand.values())
    print(f"Магазин: моделей {n} из {len(eng)}; узлов своих — номера {stats['own_p']}, регламент {stats['own_r']}; "
          f"из официальных таблиц {stats['extra']} номеров, {stats.get('extra_r', 0)} правил регламента; дополнено: регламент по общему руководству {stats['man_r']}, по семейству — регламент {stats['fam_r']}, номера {stats['fam_p']}")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    main(sys.argv[1])
