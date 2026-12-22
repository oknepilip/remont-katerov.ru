/* Подбор расходников и план ТО (/magazin/rashodniki/ и /boty/).
   Данные: /assets/rashodniki/<марка>.json = {src:[[название, ссылка]], e:[модель]}
   модель: {m, s, a, sn, p:[[раздел, номер, каталог, описание, ограничения, годы, прежние, заменяет, источник, стр., узел, аналог]],
            r:[[узел, операция, этап, мч от, мч до, мес., дн., пояснение, редакция, источник, стр., аналог]]} */
(function () {
  var B = document.getElementById('rB'), Q = document.getElementById('rQ'), M = document.getElementById('rM'),
    H = document.getElementById('rH'), R = document.getElementById('rRes');
  if (!B) return;
  var data = [], src = [], cur = null, picked = {}, rows = [];
  var TYPES = [['oil', 'Масляный фильтр'], ['fuel', 'Топливный фильтр'], ['fuel_element', 'Вставка топливного фильтра'],
    ['separator', 'Фильтр-сепаратор'], ['separator_element', 'Вставка сепаратора'], ['spark', 'Свечи зажигания'],
    ['glow', 'Свечи накаливания'], ['impeller', 'Крыльчатка помпы'], ['belt', 'Ремень'], ['thermostat', 'Термостат'], ['anode', 'Аноды']];
  var OPS = { replace: 'Заменить', inspect: 'Проверить', inspect_condition: 'Проверить, при износе заменить', inspect_adjust: 'Проверить и отрегулировать', drain: 'Слить воду', clean: 'Очистить' };
  var CAT = ['Комплект ТО', 'Деталь комплекта ТО', 'Комплект замены масла', 'Моторное масло', 'Воздушный фильтр', 'Фильтр вентиляции картера', 'Комплект помпы', 'Ремкомплект насоса', 'Трансмиссионное масло', 'Охлаждающая жидкость'];
  var STEPS = [20, 50, 100, 150, 200, 250, 300, 400, 500, 600, 750, 800, 1000, 1200, 1500, 2000];
  function esc(s) { return String(s == null ? '' : s).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); }
  function norm(s) { return String(s).toUpperCase().replace(/[^A-Z0-9А-Я]/g, ''); }
  function srcUrl(i, pg) { var s = src[i]; if (!s || !s[1]) return ''; var u = s[1]; if (pg && /\.pdf($|\?)/i.test(u) && u.indexOf('#') < 0) u += '#page=' + pg; return u; }
  function srcLink(i, pg) {
    var s = src[i]; if (!s) return '';
    var t = esc(s[0]) + (pg ? ' · стр. ' + pg : ''), u = srcUrl(i, pg), lbl = pg ? 'стр. ' + pg : 'источник';
    return u ? '<a class="rs-src" href="' + esc(u) + '" target="_blank" rel="noopener" title="' + t + '">' + lbl + '</a>' : '<span class="rs-src" title="' + t + '">' + lbl + '</span>';
  }
  function interval(r) {
    var hrs = r[4] ? ((r[3] && r[3] !== r[4]) ? r[3] + '–' : '') + r[4] + ' мч' : '';
    var t = [hrs, r[5] ? r[5] + ' мес.' : '', r[6] ? r[6] + ' дн.' : ''].filter(Boolean).join(' или ');
    return (r[2] === 'initial' ? 'первое ТО: ' : r[2] === 'milestone' ? 'на ' : 'каждые ') + t;
  }
  function plural(n, a, b, c) { var m = n % 10, mm = n % 100; return m === 1 && mm !== 11 ? a : (m >= 2 && m <= 4 && (mm < 12 || mm > 14) ? b : c); }

  B.onchange = function () {
    R.innerHTML = ''; M.innerHTML = ''; Q.value = ''; cur = null; H.innerHTML = '<option>—</option>'; H.disabled = true;
    if (!B.value) { Q.disabled = M.disabled = true; return; }
    fetch('/assets/rashodniki/' + B.value + '.json?v=' + (window.RASH_V || 1)).then(function (r) { return r.json(); }).then(function (d) {
      data = d.e; src = d.src; Q.disabled = M.disabled = false; list(); Q.focus();
    });
  };
  Q.oninput = list;
  M.onchange = function () { cur = +M.value; prepare(); };
  H.onchange = show;
  function list() {
    var q = norm(Q.value), out = [];
    data.forEach(function (e, i) { if (!q || norm(e.m + ' ' + e.a.join(' ') + ' ' + e.sn).indexOf(q) > -1) out.push(i); });
    M.innerHTML = (out.length ? '' : '<option value="">не найдено — напишите модель мастеру</option>') +
      out.map(function (i) { var e = data[i]; return '<option value="' + i + '">' + esc(e.m) + (e.sn ? ' · ' + esc(e.sn) : '') + '</option>'; }).join('');
    if (!out.length) { R.innerHTML = ''; return; }
    if (out.indexOf(cur) < 0) { cur = out[0]; prepare(); } else M.value = cur;
  }
  // Последняя редакция регламента по каждому узлу; номера — без повторов одной детали из разных редакций.
  function model() {
    var e = data[cur], newest = {}, parts = [], pk = {};
    e.r.forEach(function (r) { if (r[8] && (!newest[r[0]] || r[8] > newest[r[0]])) newest[r[0]] = r[8]; });
    var rules = e.r.filter(function (r) { return !r[8] || r[8] === newest[r[0]]; });
    e.p.forEach(function (p) {
      var k = p[10] + '|' + p[0] + '|' + norm(p[1]).replace(/0+$/, '');
      if (pk[k]) return; pk[k] = 1; parts.push(p);
    });
    return { e: e, rules: rules, parts: parts };
  }
  function due(r, h) {
    var hrs = r[4]; if (!hrs) return false;
    if (r[2] === 'initial' || r[2] === 'milestone') return h === hrs;
    return h % hrs === 0;
  }
  function prepare() {
    M.value = cur; var x = model(), marks = {}, first = {};
    x.rules.forEach(function (r) {
      if (!r[4]) return;
      if (r[2] === 'initial') first[r[4]] = 1;
      if (r[2] !== 'repeat') marks[r[4]] = 1;
      else STEPS.forEach(function (h) { if (h % r[4] === 0) marks[h] = 1; });
    });
    var hs = Object.keys(marks).map(Number).sort(function (a, b) { return a - b; });
    H.innerHTML = hs.map(function (h) { return '<option value="' + h + '">' + (first[h] ? 'Первое ТО — ' : 'ТО ') + h + ' мч</option>'; }).join('') +
      '<option value="all">Все узлы и интервалы</option>';
    H.disabled = false;
    var regular = hs.filter(function (h) { return !first[h]; });
    H.value = hs.indexOf(100) > -1 ? '100' : (regular.length ? String(regular[0]) : (hs.length ? String(hs[0]) : 'all'));
    picked = {}; show();
    if (window.leadGoal) leadGoal('parts_db_model');
  }
  function show() {
    var x = model(), e = x.e, all = H.value === 'all', h = +H.value;
    var brand = B.options[B.selectedIndex].text.split(' — ')[0];
    var title = e.m.toUpperCase().indexOf(brand.toUpperCase()) === 0 ? e.m : brand + ' ' + e.m;
    rows = [];
    TYPES.forEach(function (t) {
      var rs = x.rules.filter(function (r) { return r[0] === t[0] && (all || due(r, h)); });
      var ps = x.parts.filter(function (p) { return p[10] === t[0]; });
      if (all ? (!rs.length && !ps.length) : !rs.length) return;
      var ops = {}; rs.forEach(function (r) { ops[r[1]] = 1; });
      var op = ops.replace ? 'replace' : Object.keys(ops)[0];
      rows.push({ key: t[0], name: t[1], op: all ? '' : (OPS[op] || ''), need: !all && op === 'replace', rules: rs, parts: ps });
    });
    var kits = x.parts.filter(function (p) { return !p[10]; });
    var info = all ? 'все узлы' : (rows.length ? 'ТО ' + h + ' мч — ' + rows.length + ' ' + plural(rows.length, 'узел', 'узла', 'узлов') : '');
    var t = '<div class="rs-head"><h2>' + esc(title) + '</h2><span class="muted">' + (e.sn ? 'с/н ' + esc(e.sn) + ' · ' : '') + info + '</span></div>';
    t += '<div class="tbl"><table class="rs-tbl"><thead><tr><th></th><th>Узел</th><th>' + (all ? 'Периодичность' : 'Что сделать') + '</th><th>Номер детали</th></tr></thead><tbody>';
    rows.forEach(function (row, i) {
      if (picked[row.key] === undefined) picked[row.key] = !all;
      var per = row.rules.map(function (r) {
        return '<span class="rs-int" title="' + esc([r[8], r[7]].filter(Boolean).join(' · ')) + '">' + (all ? esc(OPS[r[1]] || '') + ' ' : '') + esc(interval(r)) + ' ' + srcLink(r[9], r[10]) +
          (r[11] ? ' <i class="rs-an" title="по аналогии с ' + esc(r[11]) + '">≈</i>' : '') + '</span>';
      }).join('');
      var nums = row.parts.length ? row.parts.map(partHtml).join('') : '<span class="muted">подберём по серийному номеру</span>';
      t += '<tr><td><input type="checkbox" data-i="' + i + '"' + (picked[row.key] ? ' checked' : '') + '></td><td class="rs-type">' + row.name + '</td><td>' +
        (all ? per : '<b>' + esc(row.op) + '</b><span class="rs-why">' + per + '</span>') + '</td><td class="rs-nums">' + nums + '</td></tr>';
    });
    if (!rows.length) t += '<tr><td colspan="4" class="muted">' + (x.rules.length ? 'На этом интервале по руководству ничего не меняют — выберите другой.' : 'Регламента для этой модели в базе пока нет — номера ниже, интервалы уточнит мастер.') + '</td></tr>';
    t += '</tbody></table></div>';
    if (kits.length) {
      var g = {}; kits.forEach(function (p) { (g[p[0]] = g[p[0]] || []).push(p); });
      t += '<div class="rs-kits">' + Object.keys(g).sort(function (a, b) { var ia = CAT.indexOf(a), ib = CAT.indexOf(b); return (ia < 0 ? 99 : ia) - (ib < 0 ? 99 : ib) || a.localeCompare(b); })
        .map(function (c) { return '<div><b>' + esc(c) + ':</b> ' + g[c].map(partHtml).join('') + '</div>'; }).join('') + '</div>';
    }
    t += '<div class="rs-acts"><button type="button" class="shop-order-btn" id="rPdf">Скачать PDF</button>' +
      '<a href="#order">Отправить список мастеру</a><span class="muted">Отмеченные строки попадут в PDF. ≈ — по аналогии с моделью того же семейства, номер сверяем по серийному номеру. Часы или месяцы — что наступит раньше.</span></div>';
    R.innerHTML = t;
    [].forEach.call(R.querySelectorAll('input[type=checkbox]'), function (c) { c.onchange = function () { picked[rows[+c.dataset.i].key] = c.checked; fill(title); }; });
    document.getElementById('rPdf').onclick = function () { pdf(title, e, all, h, kits); if (window.leadGoal) leadGoal('rash_pdf'); };
    fill(title);
  }
  function partHtml(p) {
    var note = [p[3], p[4], p[5] ? 'годы: ' + p[5] : '', p[6] ? 'прежние номера: ' + p[6] : '', p[7] ? 'заменяет: ' + p[7] : ''].filter(Boolean).join('; ');
    return '<span class="rs-num" title="' + esc(note) + '"><code>' + esc(p[1]) + '</code>' + (p[2] ? ' <small>' + esc(p[2]) + '</small>' : '') + ' ' + srcLink(p[8], p[9]) +
      (p[11] ? ' <i class="rs-an" title="по аналогии с ' + esc(p[11]) + '">≈</i>' : '') + '</span>';
  }
  function chosen() { return rows.filter(function (r) { return picked[r.key]; }); }
  function fill(title) {
    var t = document.querySelector('#order [name=message]'), m = document.querySelector('#order [name=motor]');
    if (m) m.value = title;
    if (t) t.value = (H.value === 'all' ? '' : 'ТО ' + H.value + ' мч\n') + chosen().map(function (r) {
      return r.name + (r.op ? ' — ' + r.op.toLowerCase() : '') + ': ' + (r.parts.length ? r.parts.map(function (p) { return p[1]; }).join(', ') : 'подобрать');
    }).join('\n');
  }
  function pdf(title, e, all, h, kits) {
    var list = chosen(); if (!list.length) list = rows;
    var d = new Date(), date = ('0' + d.getDate()).slice(-2) + '.' + ('0' + (d.getMonth() + 1)).slice(-2) + '.' + d.getFullYear();
    var head = all ? 'Расходники и периодичность обслуживания' : 'План ТО на ' + h + ' моточасов';
    var srcs = {};
    var body = list.map(function (r, i) {
      r.rules.forEach(function (x) { srcs[x[9]] = 1; }); r.parts.forEach(function (x) { srcs[x[8]] = 1; });
      return '<tr><td>' + (i + 1) + '</td><td><b>' + esc(r.name) + '</b></td><td>' + esc(r.op || '') +
        (r.rules.length ? '<div class="s">' + r.rules.map(function (x) { return esc((all ? (OPS[x[1]] || '') + ' ' : '') + interval(x)); }).join('; ') + '</div>' : '') + '</td><td>' +
        (r.parts.length ? r.parts.map(function (p) { return '<div><b>' + esc(p[1]) + '</b> ' + esc(p[2] || '') + (p[11] ? ' ≈' : '') + '</div>'; }).join('') : 'подобрать по с/н') +
        '</td><td class="q"></td><td class="q"></td></tr>';
    }).join('');
    kits.forEach(function (p) { srcs[p[8]] = 1; });
    var kit = kits.length ? '<p><b>Комплекты и прочее:</b> ' + kits.map(function (p) { return esc(p[0] + ' ' + p[1]); }).join('; ') + '</p>' : '';
    var srcList = Object.keys(srcs).filter(function (i) { return src[i]; }).map(function (i) { return '<li>' + esc(src[i][0]) + (src[i][1] ? ' — ' + esc(src[i][1]) : '') + '</li>'; }).join('');
    var html = '<!DOCTYPE html><html lang="ru"><head><meta charset="utf-8"><title>' + esc(head + ' — ' + title) + '</title><style>' +
      '@page{size:A4;margin:14mm}body{font:12px/1.4 Arial,Helvetica,sans-serif;color:#111;margin:0}h1{font-size:18px;margin:0 0 2px}' +
      '.top{display:flex;justify-content:space-between;border-bottom:2px solid #111;padding-bottom:6px;margin-bottom:10px}.brand{font-weight:900;letter-spacing:2px}' +
      'table{width:100%;border-collapse:collapse;font-size:12px}th,td{font-size:12px;border:1px solid #999;padding:4px 6px;vertical-align:top;text-align:left}th{background:#eee;font-size:11px}' +
      '.s{color:#555;font-size:10.5px}.q{width:46px}.n{color:#555;font-size:9.5px;margin-top:10px;word-break:break-all}ol{margin:4px 0 0 16px;padding:0}</style></head><body>' +
      '<div class="top"><div><h1>' + esc(head) + '</h1><div>' + esc(title) + (e.sn ? ' · с/н ' + esc(e.sn) : '') + ' · ' + date + '</div></div>' +
      '<div style="text-align:right"><div class="brand">СУДОРЕМОНТ</div>remontkaterov.ru<br>+7 (921) 772-71-77</div></div>' +
      '<table><thead><tr><th>№</th><th>Узел</th><th>Что сделать</th><th>Номер детали</th><th>Кол-во</th><th>Отметка</th></tr></thead><tbody>' + body + '</tbody></table>' + kit +
      '<p>Серийный номер мотора: ____________________ &nbsp; Моточасы: __________ &nbsp; Дата: __________</p>' +
      '<div class="n">Если указаны и моточасы, и месяцы — обслуживание по тому пределу, который наступит раньше. «≈» — номер по аналогии с моделью того же семейства. ' +
      'Номера сверяйте по серийному номеру мотора. Справочные данные из каталогов и руководств производителей:<ol>' + srcList + '</ol></div></body></html>';
    var f = document.createElement('iframe'); f.style.cssText = 'position:fixed;right:0;bottom:0;width:0;height:0;border:0';
    document.body.appendChild(f); var w = f.contentWindow; w.document.open(); w.document.write(html); w.document.close();
    setTimeout(function () { w.focus(); w.print(); setTimeout(function () { f.remove(); }, 60000); }, 300);
  }
})();
