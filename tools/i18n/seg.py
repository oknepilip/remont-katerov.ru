# -*- coding: utf-8 -*-
"""Разбор HTML на переводимые фразы без изменения разметки. Используется tools/i18n/build.py."""
import re, html, json
CYR = re.compile("[А-Яа-яЁё]")
INLINE = {"a", "b", "strong", "em", "i", "small", "sup", "sub", "code", "u", "nobr", "span", "br"}
ATTRS = ("title", "alt", "placeholder", "aria-label", "content", "data-title", "data-topic", "data-placeholder", "data-message", "data-motor-label", "label", "data-name", "data-label")
TOK = re.compile(r"<!--.*?-->|<script\b.*?</script>|<style\b.*?</style>|<[^>]+>", re.S | re.I)
NUM = re.compile(r"\+7[\d\s\u00a0()‑-]{9,}\d|\d{1,3}(?:[\u00a0\u202f ]\d{3})+(?![\d])|\d+(?:[.,]\d+)*")
LAT = re.compile(r"[A-Za-z][A-Za-z0-9#./+&’'\-]*(?:[ \u00a0]+[A-Za-z#][A-Za-z0-9#./+&’'\-]*)*")

def norm(s): return re.sub(r"[ \t\r\n]+", " ", s.replace("\u00a0", " ").replace("&nbsp;", " ").replace("‑", "-").replace("&#8209;", "-")).strip()
def mask_num(s):
    vals = []
    def r(m): vals.append(m.group(0)); return "#"
    return NUM.sub(r, s), vals
def mask_lat(s):
    vals = []
    def r(m): vals.append(m.group(0)); return "@"
    return LAT.sub(r, s), vals
def tagname(t):
    m = re.match(r"</?\s*([a-zA-Z0-9]+)", t); return m.group(1).lower() if m else ""

def split_html(doc):
    """→ список ('raw', текст) | ('txt', сырой сегмент) | ('js', script)"""
    out, buf, pos = [], [], 0
    def flush():
        if buf: out.append(("txt", "".join(buf))); buf.clear()
    for m in TOK.finditer(doc):
        if m.start() > pos: buf.append(doc[pos:m.start()])
        t = m.group(0); pos = m.end()
        low = t[:8].lower()
        if low.startswith("<script"): flush(); out.append(("js", t))
        elif low.startswith("<style") or t.startswith("<!--"): flush(); out.append(("raw", t))
        elif tagname(t) in INLINE: buf.append(t)
        else: flush(); out.append(("raw", t))
    if pos < len(doc): buf.append(doc[pos:])
    flush(); return out

def core(seg):
    """Отрезает крайние теги и пробелы: (до, список частей ядра, после)."""
    parts = re.split(r"(<[^>]+>)", seg)
    ix = [i for i, p in enumerate(parts) if not p.startswith("<") and p.strip()]
    if not ix: return seg, [], ""
    a, b = ix[0], ix[-1]
    # расширяем до баланса тегов
    def depth(ps):
        d = lo = 0
        for p in ps:
            if p.startswith("</"): d -= 1; lo = min(lo, d)
            elif p.startswith("<") and tagname(p) != "br": d += 1
        return lo, d
    lo, d = depth(parts[a:b + 1])
    while lo < 0 and a > 0:
        a -= 1; lo, d = depth(parts[a:b + 1])
    while d > 0 and b < len(parts) - 1:
        b += 1; lo, d = depth(parts[a:b + 1])
    return "".join(parts[:a]), parts[a:b + 1], "".join(parts[b + 1:])

def pieces(seg):
    """Если фраза — ряд самостоятельных элементов (меню, карточка), делит её на части."""
    pre, parts, post = core(seg)
    if not parts: return [("raw", seg)]
    top, d, cur, loose = [], 0, [], False
    for p in parts:
        if p.startswith("</"): cur.append(p); d -= 1
        elif p.startswith("<") and tagname(p) != "br":
            if d == 0 and cur: top.append("".join(cur)); cur = []
            cur.append(p); d += 1
        else:
            if d == 0 and p.strip() and not re.fullmatch(r"[\s·|›→/✓✕—,.]+", html.unescape(p)): loose = True
            cur.append(p)
        if d == 0 and cur and p.startswith("</"): top.append("".join(cur)); cur = []
    if cur: top.append("".join(cur))
    if loose or len([t for t in top if t.strip()]) < 2: return [("raw", pre), ("seg", parts), ("raw", post)]
    r = [("raw", pre)]
    for t in top: r += pieces(t) if CYR.search(t) else [("raw", t)]
    return r + [("raw", post)]

def key_of(parts):
    """Ядро → ключ с {0}{1} вместо тегов + сами теги."""
    tags, s = [], ""
    for p in parts:
        if p.startswith("<") and tagname(p) != "br": s += "{%d}" % len(tags); tags.append(p)
        elif p.startswith("<"): s += "<br>"
        else: s += html.unescape(p)
    return norm(s), tags
