/* Боты → подбор расходников: марка → модель → расходники.
   Данные: /assets/rashodniki/data.json (выгрузка tools/rashodniki/export.py). */
(function () {
  "use strict";
  var root = document.getElementById("podbor");
  if (!root) return;
  var D, ENG = [], BYENG = [];

  function esc(s) { return String(s == null ? "" : s).replace(/[&<>"']/g, function (c) { return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]; }); }
  function key(s) { return String(s || "").toUpperCase().replace(/[^0-9A-ZА-ЯЁ]/g, ""); }
  function plural(n, a, b, c) { var m = n % 10, h = n % 100; return n + " " + (m === 1 && h !== 11 ? a : m >= 2 && m <= 4 && (h < 10 || h >= 20) ? b : c); }
  function uniq(a) { var o = [], s = {}; a.forEach(function (x) { if (x && !s[x]) { s[x] = 1; o.push(x); } }); return o; }
  function shortModel(e) { var b = D.brands[e.brand]; return e.model.toUpperCase().indexOf(b.toUpperCase() + " ") === 0 ? e.model.slice(b.length + 1) : e.model; }
  function fullName(e) { return D.brands[e.brand] + " " + shortModel(e); }

  root.innerHTML = '<div class="bt-note">Загружаю базу…</div>';
  fetch(root.getAttribute("data-src"), { cache: "no-cache" })
    .then(function (r) { if (!r.ok) throw new Error(r.status); return r.json(); })
    .then(function (d) { D = d; prepare(); build(); })
    .catch(function () { root.innerHTML = '<div class="bt-note">Не удалось загрузить базу. Обновите страницу или позвоните — подберём по телефону.</div>'; });

  function prepare() {
    ENG = D.engines.map(function (e, i) { return { i: i, brand: e[0], scope: e[1], model: e[2], years: e[3], sf: e[4], sl: e[5], rule: e[6], aliases: e[7] || [] }; });
    BYENG = ENG.map(function () { return []; });
    D.fits.forEach(function (f, fi) { BYENG[f[0]].push(fi); });
  }

  function build() {
    root.innerHTML =
      '<div class="bt-filters">' +
      '<label class="bt-f"><span>Марка мотора</span><select id="btBrand"><option value="">Выберите марку</option>' +
      D.brands.map(function (b, i) {
        var n = ENG.filter(function (e) { return e.brand === i; }).length;
        return '<option value="' + i + '">' + esc(b) + " (" + n + ")</option>";
      }).join("") + "</select></label>" +
      '<label class="bt-f bt-grow"><span>Модель</span><input id="btFind" type="search" placeholder="Фильтр: мощность, серия, серийный номер" autocomplete="off" disabled>' +
      '<select id="btModel" disabled><option value="">Сначала выберите марку</option></select></label>' +
      '</div><div id="btOut"></div>';
    var sb = document.getElementById("btBrand"), sm = document.getElementById("btModel"), fi = document.getElementById("btFind");
    sb.addEventListener("change", function () { fi.value = ""; fillModels(); show(-1); save(); });
    fi.addEventListener("input", function () { fillModels(); });
    sm.addEventListener("change", function () { show(sm.value === "" ? -1 : +sm.value); save(); });
    // состояние из адреса: #Марка|Модель
    var h = decodeURIComponent(location.hash.slice(1)).split("|");
    var bi = D.brands.indexOf(h[0]);
    if (bi >= 0) {
      sb.value = String(bi); fillModels();
      var e = ENG.filter(function (x) { return x.brand === bi && x.model === h.slice(1).join("|"); })[0];
      if (e) { sm.value = String(e.i); show(e.i); }
    }
  }

  function serialHit(e, q) {
    if (!e.sf || !/[0-9]{4}/.test(q) || q.length !== key(e.sf).length) return false;
    var sf = key(e.sf), sl = key(e.sl);
    if (e.rule === "range") return q >= sf && q <= sl;
    if (e.rule === "from") return q.slice(0, 2) === sf.slice(0, 2) && q >= sf;
    if (e.rule === "through") { var t = sl || sf; return q.slice(0, 2) === t.slice(0, 2) && q <= t; }
    return false;
  }

  function fillModels() {
    var sb = document.getElementById("btBrand"), sm = document.getElementById("btModel"), fi = document.getElementById("btFind");
    if (sb.value === "") {
      sm.innerHTML = '<option value="">Сначала выберите марку</option>'; sm.disabled = true; fi.disabled = true; fi.hidden = true; return;
    }
    var bi = +sb.value, toks = fi.value.split(/[\s,;/]+/).map(key).filter(Boolean);
    var list = ENG.filter(function (e) { return e.brand === bi; });
    fi.hidden = list.length < 25; fi.disabled = false;
    if (toks.length) list = list.filter(function (e) {
      var k = key(e.model) + " " + e.aliases.map(key).join(" ");
      return toks.every(function (t) { return k.indexOf(t) >= 0 || serialHit(e, t); });
    });
    list.sort(function (a, b) { return shortModel(a).localeCompare(shortModel(b), "ru", { numeric: true }); });
    var cur = sm.value;
    sm.innerHTML = '<option value="">' + (list.length ? "Выберите модель (" + list.length + ")" : "Ничего не найдено") + "</option>" +
      list.map(function (e) { return '<option value="' + e.i + '">' + esc(shortModel(e)) + "</option>"; }).join("");
    sm.disabled = !list.length;
    if (cur && list.some(function (e) { return String(e.i) === cur; })) sm.value = cur;
  }

  function save() {
    var sb = document.getElementById("btBrand"), sm = document.getElementById("btModel");
    var h = "";
    if (sb.value !== "") { h = "#" + D.brands[+sb.value]; if (sm.value !== "") h += "|" + ENG[+sm.value].model; }
    history.replaceState(null, "", h ? encodeURI(h) : location.pathname);
  }

  function serialText(e) {
    if (!e.sf) return "";
    if (e.rule === "range") return "серийные № " + e.sf + " – " + e.sl;
    if (e.rule === "from") return "серийные № от " + e.sf;
    if (e.rule === "through") return "серийные № до " + (e.sl || e.sf);
    return "";
  }

  function srcLink(si, page, e) {
    var s = D.sources[si]; if (!s) return "";
    var name = s[0];
    if (name.indexOf(" — ") > 0 && key(name.split(" — ")[0]) === key(e.model)) name = name.split(" — ").slice(1).join(" — ");
    var t = esc(name) + (page ? ", стр. " + page : "");
    return s[1] ? '<a href="' + esc(s[1]) + '" target="_blank" rel="noopener nofollow">' + t + "</a>" : t;
  }

  function show(ei) {
    var out = document.getElementById("btOut");
    if (ei < 0) { out.innerHTML = ""; return; }
    var e = ENG[ei], cats = {};
    BYENG[ei].forEach(function (fi) {
      var f = D.fits[fi], c = f[2], g = (cats[c] = cats[c] || { order: [], by: {} });
      if (!g.by[f[1]]) { g.by[f[1]] = []; g.order.push(f[1]); }
      g.by[f[1]].push(f);
    });
    var cids = Object.keys(cats).map(Number).sort(function (a, b) { return a - b; });
    var total = cids.reduce(function (s, c) { return s + cats[c].order.length; }, 0);
    var rows = cids.map(function (c) {
      var g = cats[c];
      return '<tr class="bt-cat"><th colspan="3">' + esc(D.cats[c]) + "<span>" + plural(g.order.length, "позиция", "позиции", "позиций") + "</span></th></tr>" +
        g.order.map(function (pk) {
          var fs = g.by[pk], p = D.parts[pk];
          var desc = uniq(fs.map(function (f) { return f[3]; })).join("; ");
          var notes = [];
          var r = uniq(fs.map(function (f) { return f[4]; })); if (r.length) notes.push(r.join("; "));
          var y = uniq(fs.map(function (f) { return f[6] ? f[6] + (f[7] ? "–" + f[7] : " и новее") : ""; })); if (y.length) notes.push("годы: " + y.join(", "));
          var prev = uniq([].concat.apply([], fs.map(function (f) { return (f[8] ? f[8].split(/[,;]\s*/) : []).concat(f[11] || []); })));
          if (prev.length) notes.push("заменяет: " + prev.join(", "));
          var src = uniq(fs.map(function (f) { return srcLink(f[9], f[10], e); }));
          return "<tr><td class=\"bt-num\"><button type=\"button\" data-copy=\"" + esc(p[1]) + "\" title=\"Скопировать номер\">" + esc(p[1]) + "</button></td>" +
            "<td>" + esc(desc || p[0]) + (notes.length ? '<div class="bt-sub">' + esc(notes.join(" · ")) + "</div>" : "") + "</td>" +
            '<td class="bt-src">' + src.join("<br>") + "</td></tr>";
        }).join("");
    }).join("");
    out.innerHTML =
      '<div class="bt-head"><div><b>' + esc(fullName(e)) + "</b><span>" + [e.scope ? "стационарный" : "подвесной", serialText(e), e.aliases.length ? "также: " + esc(e.aliases.join(", ")) : ""].filter(Boolean).join(" · ") + "</span></div>" +
      '<div class="bt-total">' + plural(total, "позиция", "позиции", "позиций") + "</div></div>" +
      '<div class="bt-tbl"><table><thead><tr><th>Номер</th><th>Деталь и применимость</th><th>Источник</th></tr></thead><tbody>' + rows + "</tbody></table></div>" +
      '<div class="bt-actions"><button type="button" class="bt-ask" id="btAsk">Запросить цену и наличие</button>' +
      '<span>Перед заказом сверьте применимость и серийный номер мотора. Нажмите на номер, чтобы скопировать.</span></div>';
    document.getElementById("btAsk").addEventListener("click", function () { ask(e, cids, cats); });
  }

  function ask(e, cids, cats) {
    var form = document.querySelector(".lead-form");
    if (!form) return;
    var lines = [];
    cids.forEach(function (c) { cats[c].order.forEach(function (pk) { lines.push("• " + D.parts[pk][1] + " — " + D.cats[c]); }); });
    var m = form.querySelector('[name="motor"]'), t = form.querySelector('[name="message"]');
    if (m) m.value = fullName(e);
    if (t) t.value = "Прошу цену и наличие (оставьте нужное):\n" + lines.join("\n");
    form.scrollIntoView({ behavior: "smooth", block: "start" });
    var c = form.querySelector('[name="contact"]'); if (c) setTimeout(function () { c.focus(); }, 600);
  }

  root.addEventListener("click", function (ev) {
    var b = ev.target.closest("[data-copy]");
    if (!b) return;
    var txt = b.getAttribute("data-copy"), done = function () { b.classList.add("ok"); setTimeout(function () { b.classList.remove("ok"); }, 1200); };
    if (navigator.clipboard) navigator.clipboard.writeText(txt).then(done, done); else done();
  });
})();
