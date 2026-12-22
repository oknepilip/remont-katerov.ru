/* Подбор расходников в магазине (/magazin/rashodniki/).
   Данные: /assets/rashodniki/<марка>.json = {src:[[название, ссылка]], e:[модель]}
   модель: {m, s, a, sn, p:[[раздел, номер, каталог, описание, ограничения, годы, прежние, заменяет, источник, стр., узел, аналог]],
            r:[[узел, операция, этап, мч от, мч до, мес., дн., пояснение, редакция, источник, стр., аналог]]} */
(function () {
  var B = document.getElementById('rB'), Q = document.getElementById('rQ'), L = document.getElementById('rList'), R = document.getElementById('rRes');
  if (!B) return;
  var data = [], src = [], cur = null, picked = {}, edition = null;
  var TYPES = [['oil', 'Масляный фильтр'], ['fuel', 'Топливный фильтр'], ['fuel_element', 'Вставка топливного фильтра'],
    ['separator', 'Фильтр-сепаратор'], ['separator_element', 'Вставка сепаратора'], ['spark', 'Свеча зажигания'],
    ['glow', 'Свеча накаливания'], ['impeller', 'Крыльчатка'], ['belt', 'Ремень'], ['thermostat', 'Термостат'], ['anode', 'Анод']];
  var OPS = { replace: 'Замена', inspect: 'Осмотр', inspect_condition: 'Осмотр, замена по состоянию', inspect_adjust: 'Проверка и регулировка', drain: 'Слив воды', clean: 'Очистка' };
  var CAT = ['Комплект ТО', 'Деталь комплекта ТО', 'Комплект замены масла', 'Моторное масло', 'Воздушный фильтр', 'Комплект помпы', 'Ремкомплект насоса', 'Трансмиссионное масло', 'Охлаждающая жидкость'];
  function esc(s) { return String(s).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); }
  function norm(s) { return String(s).toUpperCase().replace(/[^A-Z0-9А-Я]/g, ''); }
  function srcLink(i, pg) {
    var s = src[i]; if (!s) return '';
    var t = esc(s[0]) + (pg ? ' · стр. ' + pg : '');
    if (!s[1]) return '<small class="rs-src">' + t + '</small>';
    var u = s[1]; if (pg && /\.pdf($|\?)/i.test(u) && u.indexOf('#') < 0) u += '#page=' + pg;
    return '<a class="rs-src" href="' + esc(u) + '" target="_blank" rel="noopener" title="' + t + '">Источник' + (pg ? ' · стр. ' + pg : '') + '</a>';
  }
  function analog(a) { return a ? '<small class="rs-an">по аналогии с ' + esc(a) + ' — сверим по серийному номеру</small>' : ''; }

  B.onchange = function () {
    R.innerHTML = ''; L.innerHTML = ''; Q.value = ''; cur = null;
    if (!B.value) { Q.disabled = true; return; }
    L.innerHTML = '<p class="muted">Загружаем…</p>';
    fetch('/assets/rashodniki/' + B.value + '.json?v=' + (window.RASH_V || 1)).then(function (r) { return r.json(); }).then(function (d) {
      data = d.e; src = d.src; Q.disabled = false; list(); Q.focus();
    });
  };
  Q.oninput = list;
  function count(e) { var t = {}; e.p.forEach(function (p) { t[p[10] || p[0]] = 1; }); e.r.forEach(function (r) { t[r[0]] = 1; }); return Object.keys(t).length; }
  function list() {
    var q = norm(Q.value), out = data.map(function (e, i) { return [e, i]; }).filter(function (x) {
      if (!q) return true; var e = x[0]; return norm(e.m + ' ' + e.a.join(' ') + ' ' + e.sn).indexOf(q) > -1;
    });
    L.innerHTML = out.slice(0, 60).map(function (x) {
      var e = x[0]; return '<button type="button" data-i="' + x[1] + '"' + (cur === x[1] ? ' class="on"' : '') + '>' + esc(e.m) + (e.sn ? ' <small>' + esc(e.sn) + '</small>' : '') + ' <span>' + count(e) + '</span></button>';
    }).join('') + (out.length > 60 ? '<p class="muted">Показаны 60 из ' + out.length + ' — уточните запрос.</p>' : '') +
      (out.length ? '' : '<p class="muted">Ничего не найдено. Напишите модель и серийный номер в заявке — подберём вручную.</p>');
    [].forEach.call(L.querySelectorAll('button'), function (b) { b.onclick = function () { cur = +b.dataset.i; edition = null; show(); list(); }; });
    if (out.length === 1 && cur !== out[0][1]) { cur = out[0][1]; edition = null; show(); }
  }
  function partCell(p, title) {
    var key = title + ': ' + (p[0]) + ' ' + p[1];
    var note = [p[3], p[4], p[5] ? 'годы: ' + p[5] : '', p[6] ? 'прежние номера: ' + p[6] : '', p[7] ? 'заменяет: ' + p[7] : ''].filter(Boolean).join('; ');
    return '<label class="rs-part"><input type="checkbox" data-k="' + esc(key) + '"' + (picked[key] ? ' checked' : '') + '><span><b class="rash-num">' + esc(p[1]) +
      '</b> <small>' + esc(p[2]) + '</small>' + (note ? '<small>' + esc(note) + '</small>' : '') + srcLink(p[8], p[9]) + analog(p[11]) + '</span></label>';
  }
  function ruleCell(r) {
    var hrs = r[4] ? ((r[3] && r[3] !== r[4]) ? r[3] + '–' : '') + r[4] + ' мч' : '';
    var time = [hrs, r[5] ? r[5] + ' мес.' : '', r[6] ? r[6] + ' дн.' : ''].filter(Boolean).join(' или ');
    var ph = r[2] === 'initial' ? 'первое ТО через ' : r[2] === 'milestone' ? 'на отметке ' : 'каждые ';
    var sub = [r[8], r[7]].filter(Boolean).join(' · ');
    return '<div class="rs-rule"><b>' + esc(OPS[r[1]] || r[1]) + (time ? ' · ' + ph + time : '') + '</b>' + (sub ? '<small>' + esc(sub) + '</small>' : '') + srcLink(r[9], r[10]) + analog(r[11]) + '</div>';
  }
  function show() {
    var e = data[cur]; if (!e) return;
    var brand = B.options[B.selectedIndex].text.split(' — ')[0];
    var title = e.m.toUpperCase().indexOf(brand.toUpperCase()) === 0 ? e.m : brand + ' ' + e.m;
    var eds = []; e.r.forEach(function (r) { if (r[8] && eds.indexOf(r[8]) < 0) eds.push(r[8]); }); eds.sort();
    if (edition === null) edition = '';
    var newest = {}; e.r.forEach(function (r) { if (r[8] && (!newest[r[0]] || r[8] > newest[r[0]])) newest[r[0]] = r[8]; });
    var rules = e.r.filter(function (r) { return !r[8] || (edition ? r[8] === edition : r[8] === newest[r[0]]); });
    var parts = [], pk = {};
    e.p.forEach(function (p) {
      var ed = p[4].indexOf('Редакция ') === 0 ? p[4].slice(9) : '';
      if (edition && ed && ed !== edition) return;
      var k = p[10] + '|' + p[0] + '|' + p[1] + '|' + p[11];
      if (pk[k]) { if (ed && pk[k][4].indexOf(ed) < 0) pk[k][4] += ', ' + ed; return; }
      pk[k] = p.slice(); parts.push(pk[k]);
    });
    var h = '<h2>' + esc(title) + '</h2>' + (e.sn ? '<p class="muted">Серийные номера: ' + esc(e.sn) + '</p>' : '') + (function () { var al = e.a.filter(function (x) { return norm(x) !== norm(e.m); }); return al.length ? '<p class="muted">Также: ' + esc(al.join(', ')) + '</p>' : ''; })();
    if (eds.length > 1) h += '<p class="rs-ed"><label>Редакция руководства или модельный год <select id="rEd"><option value="">Последняя редакция по каждому узлу</option>' +
      eds.map(function (x) { return '<option' + (x === edition ? ' selected' : '') + '>' + esc(x) + '</option>'; }).join('') + '</select></label></p>';
    h += '<div class="tbl"><table class="rash-tbl rs-tbl"><tr><th>Узел</th><th>Номер</th><th>Операция и периодичность</th></tr>';
    var rows = 0;
    TYPES.forEach(function (t) {
      var ps = parts.filter(function (p) { return p[10] === t[0]; }), rs = rules.filter(function (r) { return r[0] === t[0]; });
      if (!ps.length && !rs.length) return; rows++;
      h += '<tr><td class="rs-type">' + t[1] + '</td><td>' + (ps.length ? ps.map(function (p) { return partCell(p, title); }).join('') : '<small class="muted">номер подберём по серийному номеру</small>') +
        '</td><td>' + (rs.length ? rs.map(ruleCell).join('') : '<small class="muted rs-empty">—</small>') + '</td></tr>';
    });
    var other = {}; parts.forEach(function (p) { if (!p[10]) (other[p[0]] = other[p[0]] || []).push(p); });
    Object.keys(other).sort(function (a, b) { var ia = CAT.indexOf(a), ib = CAT.indexOf(b); return (ia < 0 ? 99 : ia) - (ib < 0 ? 99 : ib) || a.localeCompare(b); }).forEach(function (c) {
      rows++; h += '<tr><td class="rs-type">' + esc(c) + '</td><td colspan="2">' + other[c].map(function (p) { return partCell(p, title); }).join('') + '</td></tr>';
    });
    h += '</table></div>';
    h += '<p class="muted">Если указаны и моточасы, и календарный срок, обслуживание выполняют по тому пределу, который наступит первым. Строки «по аналогии» взяты у модели того же семейства или из общего руководства.</p>';
    h += '<p><a class="shop-order-btn" href="#order">Заказать отмеченное</a></p>';
    R.innerHTML = h;
    var ed = document.getElementById('rEd'); if (ed) ed.onchange = function () { edition = ed.value; show(); };
    [].forEach.call(R.querySelectorAll('input[type=checkbox]'), function (x) { x.onchange = function () { if (x.checked) picked[x.dataset.k] = 1; else delete picked[x.dataset.k]; fill(); }; });
    var m = document.querySelector('#order [name=motor]'); if (m) m.value = title;
    if (window.leadGoal) leadGoal('parts_db_model');
  }
  function fill() { var t = document.querySelector('#order [name=message]'); if (t) t.value = Object.keys(picked).join('\n'); }
})();
