/* Боты → подбор расходников: марка → модель → расходники.
   Данные: /assets/rashodniki/data.json (выгрузка tools/rashodniki/export.py). */
(function () {
  "use strict";
  var root = document.getElementById("podbor");
  if (!root) return;
  var D, ENG = [], BYENG = [], BYRULE = [], curEd = {};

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
    BYRULE = ENG.map(function () { return []; });
    (D.rules || []).forEach(function (r) { BYRULE[r[0]].push(r); });
  }

  function build() {
    root.innerHTML =
      '<div class="bt-filters">' +
      '<label class="bt-f"><span>Марка мотора</span><select id="btBrand"><option value="">Выберите марку</option>' +
      D.brands.map(function (b, i) {
        var n = ENG.filter(function (e) { return e.brand === i; }).length;
        return '<option value="' + i + '">' + esc(b) + " (" + n + ")</option>";
      }).join("") + "</select></label>" +
      '<label class="bt-f bt-grow"><span>Модель</span>' +
      '<select id="btModel" disabled><option value="">Сначала выберите марку</option></select></label>' +
      '</div><div id="btOut"></div>';
    var sb = document.getElementById("btBrand"), sm = document.getElementById("btModel");
    sb.addEventListener("change", function () { fillModels(); show(-1); save(); });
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

  function fillModels() {
    var sb = document.getElementById("btBrand"), sm = document.getElementById("btModel");
    if (sb.value === "") {
      sm.innerHTML = '<option value="">Сначала выберите марку</option>'; sm.disabled = true; return;
    }
    var bi = +sb.value;
    var list = ENG.filter(function (e) { return e.brand === bi; });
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

  function period(r) {
    var t = [];
    if (r[5]) t.push((r[4] && r[4] !== r[5] ? r[4] + "–" : "") + r[5] + " мч");
    if (r[6]) t.push(r[6] + " мес.");
    if (r[7]) t.push(r[7] + " дн.");
    t = t.join(" или ");
    return r[3] === 0 ? "первое ТО: " + t : r[3] === 1 ? "однократно, на " + t : "каждые " + t;
  }

  function reglament(ei, e) {
    var all = BYRULE[ei];
    if (!all.length) return "";
    var eds = uniq(all.map(function (r) { return D.reds[r[9]]; }));
    eds.sort(function (a, b) { return b.localeCompare(a, "ru", { numeric: true }); });
    var ed = curEd[ei] != null && eds.indexOf(curEd[ei]) >= 0 ? curEd[ei] : eds[0];
    var rs = all.filter(function (r) { return D.reds[r[9]] === ed; });
    var groups = {};
    rs.forEach(function (r) { (groups[r[1]] = groups[r[1]] || []).push(r); });
    var rows = Object.keys(groups).map(Number).sort(function (a, b) { return a - b; }).map(function (t) {
      var g = groups[t].slice().sort(function (a, b) { return a[3] - b[3] || (a[5] || 1e9) - (b[5] || 1e9) || a[6] - b[6] || a[2] - b[2]; });
      var seen = {};
      return '<tr class="bt-cat"><th colspan="3">' + esc(D.rtypes[t]) + "</th></tr>" + g.map(function (r) {
        var line = D.rops[r[2]] + "|" + period(r) + "|" + r[8];
        if (seen[line]) return ""; seen[line] = 1;
        var q = D.rquals[r[8]];
        return "<tr><td>" + esc(D.rops[r[2]]) + (q ? '<div class="bt-sub">' + esc(q) + "</div>" : "") + "</td>" +
          '<td class="bt-per">' + esc(period(r)) + "</td>" +
          '<td class="bt-src">' + srcLink(r[10], r[11], e) + "</td></tr>";
      }).join("");
    }).join("");
    var sel = eds.length > 1 || eds[0]
      ? '<label class="bt-f bt-ed"><span>Редакция регламента</span><select id="btEd">' +
        eds.map(function (x) { return '<option' + (x === ed ? " selected" : "") + ">" + esc(x || "без указания") + "</option>"; }).join("") + "</select></label>"
      : "";
    return '<h3 class="bt-h3">Регламент ТО: операции и периодичность</h3>' + sel +
      '<div class="bt-tbl bt-regl"><table><thead><tr><th>Операция</th><th>Периодичность</th><th>Источник</th></tr></thead><tbody>' + rows + "</tbody></table></div>" +
      '<div class="bt-actions"><span>Если указаны и моточасы, и календарный срок, обслуживание выполняют по тому пределу, который наступит первым.</span></div>';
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
      '<div class="bt-total">' + (total ? plural(total, "позиция", "позиции", "позиций") : "регламент ТО") + "</div></div>" +
      (total
        ? '<h3 class="bt-h3">Расходники</h3><div class="bt-tbl"><table><thead><tr><th>Номер</th><th>Деталь и применимость</th><th>Источник</th></tr></thead><tbody>' + rows + "</tbody></table></div>" +
          '<div class="bt-actions"><span>Сверяйте применимость и серийный номер мотора. Нажмите на номер, чтобы скопировать.</span></div>'
        : '<div class="bt-note">Номеров деталей для этой модели в базе пока нет — ниже регламент обслуживания.</div>') +
      reglament(ei, e);
    var se = document.getElementById("btEd");
    if (se) se.addEventListener("change", function () { curEd[ei] = se.value === "без указания" ? "" : se.value; show(ei); });
  }

  root.addEventListener("click", function (ev) {
    var b = ev.target.closest("[data-copy]");
    if (!b) return;
    var txt = b.getAttribute("data-copy"), done = function () { b.classList.add("ok"); setTimeout(function () { b.classList.remove("ok"); }, 1200); };
    if (navigator.clipboard) navigator.clipboard.writeText(txt).then(done, done); else done();
  });
})();
