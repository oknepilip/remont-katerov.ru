/* Подбор расходников для лодочных моторов. Данные: /assets/rashodniki/data.json
   (выгружаются из базы скриптом tools/rashodniki/export.py). */
(function () {
  "use strict";
  var root = document.getElementById("podbor");
  if (!root) return;
  var D = null, ENG = [], BYENG = [], NUMIDX = {};
  var state = { mode: "motor", brand: -1, q: "", eng: -1, num: "", picked: {} };
  var LIMIT = 60;

  function $(s, el) { return (el || root).querySelector(s); }
  function esc(s) { return String(s == null ? "" : s).replace(/[&<>"']/g, function (c) { return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]; }); }
  function title(e) { var b = D.brands[e.brand]; return e.model.toUpperCase().indexOf(b.toUpperCase()) === 0 ? e.model : b + " " + e.model; }
  function key(s) { return String(s || "").toUpperCase().replace(/[^0-9A-ZА-ЯЁ]/g, ""); }
  function plural(n, a, b, c) { var m = n % 10, h = n % 100; return n + " " + (m === 1 && h !== 11 ? a : m >= 2 && m <= 4 && (h < 10 || h >= 20) ? b : c); }

  // ---------- загрузка ----------
  root.innerHTML = '<div class="pr-loading">Загружаю базу расходников…</div>';
  fetch(root.getAttribute("data-src"), { cache: "no-cache" })
    .then(function (r) { if (!r.ok) throw new Error(r.status); return r.json(); })
    .then(function (d) { D = d; prepare(); fromHash(); render(); })
    .catch(function () {
      root.innerHTML = '<div class="pr-empty">Не удалось загрузить базу. Обновите страницу или позвоните — подберём по телефону.</div>';
    });

  function prepare() {
    ENG = D.engines.map(function (e, i) {
      var k = key(e[2]) + " " + (e[7] || []).map(key).join(" ");
      return { i: i, brand: e[0], scope: e[1], model: e[2], years: e[3], sf: e[4], sl: e[5], rule: e[6], aliases: e[7] || [], key: k, n: 0 };
    });
    BYENG = ENG.map(function () { return []; });
    D.fits.forEach(function (f, fi) {
      BYENG[f[0]].push(fi);
      var add = function (num, how) {
        var k = key(num); if (k.length < 3) return;
        (NUMIDX[k] = NUMIDX[k] || []).push([fi, how]);
      };
      add(D.parts[f[1]][1], "");
      if (f[5]) add(f[5], "как в источнике");
      (f[11] || []).forEach(function (n) { add(n, "прежний номер"); });
      (f[12] || []).forEach(function (n) { add(n, "обозначение"); });
      String(f[8] || "").split(/[,;]\s*/).forEach(function (n) { if (n) add(n, "заменяет"); });
      (String(f[3] || "").match(/[A-Z0-9]*[0-9][A-Z0-9]*(?:-[A-Z0-9]+)+|[A-Z]{2,}[0-9][A-Z0-9]{2,}/gi) || []).forEach(function (n) { if (key(n).length >= 5) add(n, "в описании"); });
    });
    ENG.forEach(function (e) { e.n = BYENG[e.i].length; });
  }

  // ---------- адрес страницы ----------
  function toHash() {
    var h = "";
    if (state.mode === "num" && state.num) h = "#n=" + encodeURIComponent(state.num);
    else if (state.eng >= 0) h = "#m=" + encodeURIComponent(D.brands[ENG[state.eng].brand] + "|" + ENG[state.eng].model);
    else if (state.brand >= 0) h = "#b=" + encodeURIComponent(D.brands[state.brand]);
    if (location.hash !== h) history.replaceState(null, "", h || location.pathname + location.search);
  }
  function fromHash() {
    var h = decodeURIComponent(location.hash.slice(1));
    if (h.indexOf("n=") === 0) { state.mode = "num"; state.num = h.slice(2); }
    else if (h.indexOf("m=") === 0) {
      var p = h.slice(2).split("|"), bi = D.brands.indexOf(p[0]);
      var e = ENG.filter(function (x) { return x.brand === bi && x.model === p.slice(1).join("|"); })[0];
      if (e) { state.brand = bi; state.eng = e.i; }
    } else if (h.indexOf("b=") === 0) state.brand = D.brands.indexOf(h.slice(2));
  }

  // ---------- поиск моделей ----------
  /* Серийный номер внутри диапазона. Номера сравниваем только одного вида (одинаковая длина,
     цифры на тех же местах) и, если диапазон открытый, — той же серии (одинаковые первые два знака). */
  function shape(s) { return s.replace(/[0-9]/g, "9").replace(/[A-Z]/g, "A"); }
  function serialHit(e, qk) {
    if (!e.sf || !/[0-9]{4}/.test(qk)) return false;
    var sf = key(e.sf), sl = key(e.sl);
    if (qk.length !== sf.length || shape(qk) !== shape(sf)) return false;
    if (e.rule === "range" && sl.length === sf.length) return qk >= sf && qk <= sl;
    if (e.rule === "from") return qk.slice(0, 2) === sf.slice(0, 2) && qk >= sf;
    if (e.rule === "through") { var t = sl || sf; return qk.slice(0, 2) === t.slice(0, 2) && qk <= t; }
    return false;
  }
  function findModels() {
    var toks = state.q.split(/[\s,;/]+/).map(key).filter(Boolean);
    var res = ENG.filter(function (e) { return state.brand < 0 || e.brand === state.brand; });
    if (!toks.length) return res;
    return res.filter(function (e) {
      return toks.every(function (t) { return e.key.indexOf(t) >= 0 || serialHit(e, t); });
    });
  }

  // ---------- отрисовка ----------
  function render() {
    toHash();
    var html = '<div class="pr-tabs" role="tablist">' +
      '<button type="button" role="tab" class="pr-tab' + (state.mode === "motor" ? " on" : "") + '" data-mode="motor">По мотору</button>' +
      '<button type="button" role="tab" class="pr-tab' + (state.mode === "num" ? " on" : "") + '" data-mode="num">По номеру детали</button></div>';
    html += state.mode === "num" ? numView() : (state.eng >= 0 ? engineView(ENG[state.eng]) : motorView());
    html += basketView();
    root.innerHTML = html;
    var inp = $(".pr-q");
    if (inp && !(state.eng >= 0 && state.mode === "motor")) { inp.focus({ preventScroll: true }); inp.setSelectionRange(inp.value.length, inp.value.length); }
  }

  function brandChips() {
    var counts = D.brands.map(function () { return 0; });
    ENG.forEach(function (e) { counts[e.brand]++; });
    return '<div class="pr-brands">' + '<button type="button" class="pr-chip' + (state.brand < 0 ? " on" : "") + '" data-brand="-1">Все марки</button>' +
      D.brands.map(function (b, i) {
        return '<button type="button" class="pr-chip' + (state.brand === i ? " on" : "") + '" data-brand="' + i + '">' + esc(b) + ' <span>' + counts[i] + '</span></button>';
      }).join("") + "</div>";
  }

  function motorView() {
    var list = findModels(), shown = list.slice(0, LIMIT);
    var h = brandChips() +
      '<label class="pr-search"><span>Модель, серия или серийный номер</span>' +
      '<input class="pr-q" type="search" autocomplete="off" placeholder="Например: DF140, Verado 250, F150, D6, 1B366823" value="' + esc(state.q) + '"></label>';
    if (!list.length) {
      h += '<div class="pr-empty">Ничего не нашлось. Попробуйте короче — только цифры мощности или серию (например «150», «Verado»). ' +
        'Или отправьте запрос ниже — подберём по серийному номеру.</div>';
      return h;
    }
    var bySerial = state.q && list.some(function (e) { return state.q.split(/[\s,;/]+/).map(key).some(function (t) { return serialHit(e, t) && e.key.indexOf(t) < 0; }); });
    h += '<div class="pr-count">' + plural(list.length, "модель", "модели", "моделей") + (bySerial ? " подходят по серийному номеру — добавьте мощность или серию, например «150»" : "") + (list.length > LIMIT ? " — показаны первые " + LIMIT + ", уточните запрос" : "") + "</div>";
    h += '<ul class="pr-models">' + shown.map(function (e) {
      return '<li><button type="button" class="pr-model" data-eng="' + e.i + '"><b>' + esc(e.model) + '</b><span>' +
        esc(D.brands[e.brand]) + " · " + (e.scope ? "стационарный" : "подвесной") + " · " + plural(e.n, "позиция", "позиции", "позиций") +
        (e.aliases.length ? " · " + esc(e.aliases.slice(0, 6).join(", ")) : "") + "</span></button></li>";
    }).join("") + "</ul>";
    return h;
  }

  function serialText(e) {
    if (!e.sf) return "";
    if (e.rule === "range") return "серийные номера " + e.sf + " – " + e.sl;
    if (e.rule === "from") return "серийные номера от " + e.sf;
    if (e.rule === "through") return "серийные номера до " + (e.sl || e.sf);
    return "";
  }

  function srcHtml(si, page, model) {
    var s = D.sources[si]; if (!s) return "";
    var name = s[0];
    // «<модель> — JLM Marine, веб-каталог» → «JLM Marine, веб-каталог»: модель и так в заголовке
    if (model && name.indexOf(" — ") > 0 && key(name.split(" — ")[0]) === key(model)) name = name.split(" — ").slice(1).join(" — ");
    var t = esc(name) + (page ? ", стр. " + page : "");
    return s[1] ? '<a href="' + esc(s[1]) + '" target="_blank" rel="noopener nofollow">' + t + "</a>" : t;
  }

  /** Строки одного мотора: одинаковые номера в разделе объединяем, ограничения и источники собираем вместе. */
  function groupFits(fis) {
    var cats = {};
    fis.forEach(function (fi) {
      var f = D.fits[fi], c = f[2], pk = f[1];
      var g = (cats[c] = cats[c] || { order: [], by: {} });
      if (!g.by[pk]) { g.by[pk] = { part: pk, fits: [] }; g.order.push(pk); }
      g.by[pk].fits.push(fi);
    });
    return Object.keys(cats).map(Number).sort(function (a, b) { return a - b; }).map(function (c) {
      return { cat: c, items: cats[c].order.map(function (pk) { return cats[c].by[pk]; }) };
    });
  }

  function uniq(arr) { var o = [], s = {}; arr.forEach(function (x) { if (x && !s[x]) { s[x] = 1; o.push(x); } }); return o; }

  function partRow(it, e) {
    var p = D.parts[it.part], fs = it.fits.map(function (fi) { return D.fits[fi]; });
    var desc = uniq(fs.map(function (f) { return f[3]; }));
    var restr = uniq(fs.map(function (f) { return f[4]; }));
    var asPrinted = uniq(fs.map(function (f) { return f[5]; }));
    var years = uniq(fs.map(function (f) { return f[6] ? (f[6] + (f[7] ? "–" + f[7] : " и новее")) : ""; }));
    var prev = uniq([].concat.apply([], fs.map(function (f) { return (f[8] ? f[8].split(/[,;]\s*/) : []).concat(f[11] || []); })));
    var desig = uniq([].concat.apply([], fs.map(function (f) { return f[12] || []; })));
    var srcs = uniq(fs.map(function (f) { return srcHtml(f[9], f[10], e.model); }));
    var id = p[0] + " " + p[1], on = !!state.picked[id];
    return '<li class="pr-part">' +
      '<div class="pr-num"><b>' + esc(p[1]) + '</b><span>' + esc(p[0]) + "</span>" +
      '<button type="button" class="pr-copy" data-copy="' + esc(p[1]) + '" title="Скопировать номер">Копировать</button></div>' +
      '<div class="pr-info">' +
      (desc.length ? '<div class="pr-desc">' + desc.map(esc).join("; ") + "</div>" : "") +
      (asPrinted.length ? '<div class="pr-meta">В источнике: ' + asPrinted.map(esc).join("; ") + "</div>" : "") +
      (desig.length ? '<div class="pr-meta">Обозначение: ' + desig.map(esc).join(", ") + "</div>" : "") +
      (restr.length ? '<div class="pr-meta">Применимость: ' + restr.map(esc).join("; ") + "</div>" : "") +
      (years.length ? '<div class="pr-meta">Модельные годы: ' + years.join(", ") + "</div>" : "") +
      (prev.length ? '<div class="pr-meta">Заменяет номера: ' + prev.map(esc).join(", ") + "</div>" : "") +
      '<div class="pr-src">Источник: ' + srcs.join("; ") + "</div></div>" +
      '<label class="pr-pick"><input type="checkbox" data-pick="' + esc(id) + '"' + (on ? " checked" : "") + "><span>В запрос</span></label></li>";
  }

  function engineView(e) {
    var groups = groupFits(BYENG[e.i]);
    var total = groups.reduce(function (s, g) { return s + g.items.length; }, 0);
    var h = '<button type="button" class="pr-back" data-back="1">← Все модели' + (state.brand >= 0 ? " " + esc(D.brands[state.brand]) : "") + "</button>";
    h += '<div class="pr-engine"><div class="pr-eyebrow">' + esc(D.brands[e.brand]) + " · " + (e.scope ? "стационарный мотор" : "подвесной мотор") + "</div>" +
      "<h2>" + esc(e.model) + "</h2>" +
      '<div class="pr-meta">' + [serialText(e), e.years ? "годы по документу: " + esc(e.years) : "", e.aliases.length ? "также: " + esc(e.aliases.join(", ")) : ""].filter(Boolean).join(" · ") + "</div>" +
      '<div class="pr-total">' + plural(total, "номер", "номера", "номеров") + " в " + plural(groups.length, "разделе", "разделах", "разделах") + "</div></div>";
    h += '<div class="pr-jump">' + groups.map(function (g) {
      return '<a href="#pr-cat-' + g.cat + '">' + esc(D.cats[g.cat]) + " <span>" + g.items.length + "</span></a>";
    }).join("") + "</div>";
    h += groups.map(function (g) {
      return '<section class="pr-cat" id="pr-cat-' + g.cat + '"><h3>' + esc(D.cats[g.cat]) + ' <span>' + plural(g.items.length, "позиция", "позиции", "позиций") + "</span></h3>" +
        '<ul class="pr-parts">' + g.items.map(function (it) { return partRow(it, e); }).join("") + "</ul></section>";
    }).join("");
    return h;
  }

  function numView() {
    var h = '<label class="pr-search"><span>Номер детали — оригинальный, прежний или обозначение свечи</span>' +
      '<input class="pr-q pr-qn" type="search" autocomplete="off" placeholder="Например: 16510-61A31, 8M0113799, DPR6EA-9, 21951356" value="' + esc(state.num) + '"></label>';
    var k = key(state.num);
    if (k.length < 3) return h + '<div class="pr-hint">Введите не меньше трёх знаков номера. Дефисы и пробелы можно не ставить.</div>';
    var hits = [];
    Object.keys(NUMIDX).forEach(function (nk) {
      if (nk === k || (k.length >= 5 && nk.indexOf(k) >= 0)) NUMIDX[nk].forEach(function (x) { hits.push(x); });
    });
    if (!hits.length) return h + '<div class="pr-empty">Такого номера в базе нет. Отправьте запрос ниже — проверим по каталогам производителя.</div>';
    var byPart = {};
    hits.forEach(function (x) {
      var f = D.fits[x[0]];
      var g = (byPart[f[1]] = byPart[f[1]] || { part: f[1], how: {}, eng: {} });
      if (x[1]) g.how[x[1]] = 1;
      (g.eng[f[0]] = g.eng[f[0]] || []).push(x[0]);
    });
    var groups = Object.keys(byPart).map(function (pk) { return byPart[pk]; });
    h += '<div class="pr-count">' + plural(groups.length, "номер", "номера", "номеров") + " в базе</div>";
    h += groups.map(function (g) {
      var p = D.parts[g.part], engs = Object.keys(g.eng).map(Number);
      var cats = uniq(engs.map(function (ei) { return D.cats[D.fits[g.eng[ei][0]][2]]; }));
      var id = p[0] + " " + p[1], on = !!state.picked[id];
      var how = Object.keys(g.how);
      return '<section class="pr-cat"><div class="pr-num big"><b>' + esc(p[1]) + "</b><span>" + esc(p[0]) + " · " + esc(cats.join(", ")) + "</span>" +
        '<button type="button" class="pr-copy" data-copy="' + esc(p[1]) + '">Копировать</button>' +
        '<label class="pr-pick"><input type="checkbox" data-pick="' + esc(id) + '"' + (on ? " checked" : "") + "><span>В запрос</span></label></div>" +
        (how.length ? '<div class="pr-meta">Найдено по: ' + esc(how.join(", ")) + " — актуальный номер выше</div>" : "") +
        '<div class="pr-meta">Подходит к ' + plural(engs.length, "модели", "моделям", "моделям") + ":</div>" +
        '<ul class="pr-models compact">' + engs.slice(0, 80).map(function (ei) {
          var e = ENG[ei], f = D.fits[g.eng[ei][0]];
          return '<li><button type="button" class="pr-model" data-eng="' + ei + '"><b>' + esc(e.model) + "</b><span>" + esc(D.brands[e.brand]) +
            (f[4] ? " · " + esc(f[4]) : "") + "</span></button></li>";
        }).join("") + (engs.length > 80 ? "<li class=\"pr-hint\">…и ещё " + (engs.length - 80) + "</li>" : "") + "</ul></section>";
    }).join("");
    return h;
  }

  function basketView() {
    var ids = Object.keys(state.picked);
    if (!ids.length) return "";
    return '<div class="pr-basket"><div><b>В запросе: ' + plural(ids.length, "номер", "номера", "номеров") + "</b><span>" + esc(ids.map(function (x) { return x.split(" ").slice(1).join(" "); }).join(", ")) + "</span></div>" +
      '<button type="button" class="pr-send" data-send="1">Запросить цену и наличие</button>' +
      '<button type="button" class="pr-clear" data-clear="1" aria-label="Очистить список">×</button></div>';
  }

  // ---------- заявка ----------
  function fillLead() {
    var form = document.querySelector(".lead-form");
    if (!form) return;
    var ids = Object.keys(state.picked);
    var motor = form.querySelector('[name="motor"]'), msg = form.querySelector('[name="message"]');
    var lines = ids.map(function (x) { return "• " + x + " — " + state.picked[x] + " — 1 шт."; });
    if (motor && state.eng >= 0 && !motor.value) motor.value = title(ENG[state.eng]);
    if (msg) msg.value = "Прошу цену и наличие:\n" + lines.join("\n");
    form.scrollIntoView({ behavior: "smooth", block: "start" });
    var c = form.querySelector('[name="contact"]'); if (c) setTimeout(function () { c.focus(); }, 600);
  }

  // ---------- события ----------
  var t = null;
  root.addEventListener("input", function (ev) {
    if (!ev.target.classList.contains("pr-q")) return;
    clearTimeout(t);
    var v = ev.target.value;
    t = setTimeout(function () { if (state.mode === "num") state.num = v; else state.q = v; render(); }, 180);
  });
  root.addEventListener("change", function (ev) {
    var id = ev.target.getAttribute("data-pick");
    if (id === null) return;
    if (ev.target.checked) {
      var e = state.eng >= 0 ? ENG[state.eng] : null;
      state.picked[id] = e ? title(e) : "подбор по номеру";
    } else delete state.picked[id];
    var b = root.querySelector(".pr-basket"), html = basketView();
    if (b) { if (html) b.outerHTML = html; else b.remove(); } else if (html) root.insertAdjacentHTML("beforeend", html);
  });
  root.addEventListener("click", function (ev) {
    var el = ev.target.closest("button, a");
    if (!el || !root.contains(el)) return;
    if (el.dataset.mode) { state.mode = el.dataset.mode; if (state.mode === "motor") state.eng = state.eng; render(); }
    else if (el.dataset.brand !== undefined) { state.brand = +el.dataset.brand; state.eng = -1; render(); }
    else if (el.dataset.eng !== undefined) { state.eng = +el.dataset.eng; state.mode = "motor"; state.brand = ENG[state.eng].brand; render(); root.scrollIntoView({ behavior: "smooth", block: "start" }); }
    else if (el.dataset.back) { state.eng = -1; render(); }
    else if (el.dataset.copy) {
      var txt = el.dataset.copy, done = function () { el.textContent = "Скопировано"; setTimeout(function () { el.textContent = "Копировать"; }, 1500); };
      if (navigator.clipboard) navigator.clipboard.writeText(txt).then(done, done); else done();
    }
    else if (el.dataset.send) fillLead();
    else if (el.dataset.clear) { state.picked = {}; render(); }
    else if (el.getAttribute("href") && el.getAttribute("href").indexOf("#pr-cat-") === 0) {
      ev.preventDefault();
      var tgt = document.getElementById(el.getAttribute("href").slice(1));
      if (tgt) tgt.scrollIntoView({ behavior: "smooth", block: "start" });
    }
  });
  window.addEventListener("hashchange", function () { if (!D) return; state = { mode: "motor", brand: -1, q: "", eng: -1, num: "", picked: state.picked }; fromHash(); render(); });
})();
