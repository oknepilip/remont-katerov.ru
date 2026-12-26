/* Подбор расходников и план ТО (/magazin/rashodniki/ и /boty/).
   Данные: /assets/rashodniki/<марка>.json = {src:[[название, ссылка]], e:[модель]}
   модель: {m, s, a, sn, p:[[раздел, номер, каталог, описание, ограничения, годы, прежние, заменяет, источник, стр., узел, аналог]],
            r:[[узел, операция, этап, мч от, мч до, мес., дн., пояснение, редакция, источник, стр., аналог]]} */
(function () {
  var B = document.getElementById('rB'), Q = document.getElementById('rQ'), M = document.getElementById('rM'),
    H = document.getElementById('rH'), R = document.getElementById('rRes');
  if (!B) return;
  var data = [], src = [], cur = null, want = '', brand = '', kitNo = {}, picked = {}, rows = [];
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
      data = d.e; src = d.src; Q.disabled = M.disabled = false; if (want) { preset(want); want = ''; } else { list(); Q.focus(); }
    });
  };
  Q.oninput = list;
  // ссылка вида #Марка|Модель (из кибермеханика) сразу открывает нужный мотор
  function preset(m) {
    var n = norm(m), at = -1;
    data.forEach(function (e, i) { if (at < 0 && e.m === m) at = i; });
    if (at < 0) data.forEach(function (e, i) { if (at < 0 && norm(e.m) === n) at = i; });
    if (at < 0) Q.value = m;
    list();
    if (at > -1) { cur = at; prepare(); }
  }
  M.onchange = function () { cur = +M.value; prepare(); };
  H.onchange = function () { picked = {}; show(); };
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
    // Сразу показываем самое большое ТО: где больше всего узлов, а из равных — с наибольшей наработкой.
    var regular = hs.filter(function (h) { return !first[h]; }), best = 'all', most = 0;
    (regular.length ? regular : hs).forEach(function (h) {
      var n = TYPES.filter(function (t) { return x.rules.some(function (r) { return r[0] === t[0] && due(r, h); }); }).length;
      if (n >= most) { most = n; best = String(h); }
    });
    H.value = best;
    picked = {}; show();
    if (window.leadGoal) leadGoal('parts_db_model');
  }
  function show() {
    var x = model(), e = x.e, all = H.value === 'all', h = +H.value;
    brand = B.options[B.selectedIndex].text.split(' — ')[0];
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
    kitNo = {}; kits.forEach(function (p) { if (p[0] === CAT[0]) kitNo[p[1]] = 1; });   // номер целого комплекта у отдельного узла подписываем
    // Если у модели нет регламента, столбец с периодичностью не показываем.
    var noInt = all && !rows.some(function (r) { return r.rules.length; }), seen = {};
    rows.forEach(function (r) { r.parts.forEach(function (p) { seen[p[1]] = 1; }); });
    var nn = Object.keys(seen).length;
    var cnt = rows.length ? rows.length + '\u00a0' + plural(rows.length, 'узел', 'узла', 'узлов') + ', ' + nn + '\u00a0' + plural(nn, 'номер детали', 'номера деталей', 'номеров деталей') : '';
    var info = all ? (cnt ? 'Все узлы: ' + cnt : '') : 'ТО на ' + h + ' моточасов' + (cnt ? ': ' + cnt : '');
    var t = '<section class="rs-box"><header class="rs-head"><div class="rs-ttl"><p class="rs-over">Расходники для вашего мотора</p><h2>' + esc(title) + '</h2><p class="rs-info">' + info + (e.sn ? '<span>с/н ' + esc(e.sn) + '</span>' : '') + '</p></div>' +
      '<div class="rs-acts"><button type="button" class="rs-btn" data-k="pdf">Скачать PDF</button><button type="button" class="rs-btn rs-main" id="rSend" aria-expanded="false" aria-controls="rVia">Отправить в мастерскую</button></div>' +
      '<div class="rs-via" id="rVia" hidden><span>Куда отправить список:</span><button type="button" class="rs-btn" data-k="tg">Telegram</button><button type="button" class="rs-btn" data-k="wa">WhatsApp</button><button type="button" class="rs-btn" data-k="max">MAX</button><button type="button" class="rs-btn" data-k="mail">Почта</button></div>' +
      '<p class="rs-note" id="rNote" role="status" hidden></p></header>';
    t += '<table class="rs-tbl' + (noInt ? ' rs-noint' : '') + '"><thead><tr><th scope="col">Узел</th>' + (noInt ? '' : '<th scope="col">' + (all ? 'Периодичность' : 'Что сделать') + '</th>') + '<th scope="col">Номер детали</th></tr></thead><tbody>';
    rows.forEach(function (row, i) {
      if (picked[row.key] === undefined) picked[row.key] = !all;
      var per = row.rules.map(function (r) {
        return '<span class="rs-int" title="' + esc([r[8], r[7]].filter(Boolean).join(' · ')) + '">' + (all ? '<b>' + esc(OPS[r[1]] || '') + '</b> ' : '') + esc(interval(r)) + ' ' + srcLink(r[9], r[10]) +
          (r[11] ? ' <i class="rs-an" title="по аналогии с ' + esc(r[11]) + '">≈</i>' : '') + '</span>';
      }).filter(function (q, k, l) { return l.map(bare).indexOf(bare(q)) === k; }).join('');
      var nums = row.parts.length ? row.parts.map(partHtml).join('') : '<span class="rs-ask">Подберём по серийному номеру</span>';
      t += '<tr><th scope="row"><label><input type="checkbox" data-i="' + i + '"' + (picked[row.key] ? ' checked' : '') + '><span>' + row.name + '</span></label></th>' +
        (noInt ? '' : '<td class="rs-do">' + (all ? per || '<span class="rs-ask">Уточнит мастер</span>' : '<b>' + esc(row.op) + '</b>' + per) + '</td>') + '<td class="rs-nums"><div>' + nums + '</div></td></tr>';
    });
    if (!rows.length) t += '<tr><td colspan="3" class="rs-empty">' + (x.rules.length ? 'На этом интервале по руководству ничего не меняют — выберите другой.' : kits.length ? 'Регламента для этой модели в базе пока нет — номера ниже, интервалы уточнит мастер.' : 'Данных по этой модели в базе пока нет — напишите нам, подберём по серийному номеру.') + '</td></tr>';
    t += '</tbody></table>';
    if (kits.length) {
      var g = {}; kits.forEach(function (p) { (g[p[0]] = g[p[0]] || []).push(p); });
      t += '<div class="rs-kits">' + Object.keys(g).sort(function (a, b) { var ia = CAT.indexOf(a), ib = CAT.indexOf(b); return (ia < 0 ? 99 : ia) - (ib < 0 ? 99 : ib) || a.localeCompare(b); })
        .map(function (c) { return '<div' + (c === CAT[0] ? ' class="rs-kit"' : '') + '><b>' + esc(c) + '</b><div>' + g[c].map(partHtml).join('') + '</div></div>'; }).join('') + '</div>';
    }
    t += '</section>' + (noInt && rows.length ? '<p class="muted rs-hint">Периодичности замены для этой модели в базе пока нет — интервалы уточнит мастер.</p>' : '') +
      '<p class="muted rs-hint">В PDF попадут отмеченные строки, а если отметок нет — все. ≈ — по аналогии с моделью того же семейства, номер сверяем по серийному номеру. Если указаны часы и месяцы — что наступит раньше.</p>';
    R.innerHTML = t;
    [].forEach.call(R.querySelectorAll('input[type=checkbox]'), function (c) { c.onchange = function () { picked[rows[+c.dataset.i].key] = c.checked; }; });
    var sb = document.getElementById('rSend'), via = document.getElementById('rVia');
    sb.onclick = function () { via.hidden = !via.hidden; sb.setAttribute('aria-expanded', String(!via.hidden)); };
    [].forEach.call(R.querySelectorAll('.rs-btn[data-k]'), function (bt) { bt.onclick = function () { act(bt.dataset.k, title, e, all, h, kits); }; });
  }
  function partHtml(p) {
    var note = [p[3], p[4], p[5] ? 'годы: ' + p[5] : '', p[6] ? 'прежние номера: ' + p[6] : '', p[7] ? 'заменяет: ' + p[7] : ''].filter(Boolean).join('; ');
    return '<span class="rs-num" title="' + esc(note) + '"><code>' + esc(p[1]) + '</code>' + (p[2] && p[2] !== brand ? ' <small>' + esc(p[2]) + '</small>' : '') + (p[10] && kitNo[p[1]] ? ' <small class="rs-inkit">в комплекте ТО</small>' : '') + ' ' + srcLink(p[8], p[9]) +
      (p[11] ? ' <i class="rs-an" title="по аналогии с ' + esc(p[11]) + '">≈</i>' : '') + '</span>';
  }
  function bare(q) { return q.replace(/ title="[^"]*"/g, ''); }   // одинаковые на вид строки показываем один раз
  function chosen() { return rows.filter(function (r) { return picked[r.key]; }); }
  function fill(title) {
    var t = document.querySelector('#order [name=message]'), m = document.querySelector('#order [name=motor]');
    if (m) m.value = title;
    if (t) t.value = (H.value === 'all' ? '' : 'ТО ' + H.value + ' мч\n') + chosen().map(function (r) {
      return r.name + (r.op ? ' — ' + r.op.toLowerCase() : '') + ': ' + (r.parts.length ? r.parts.map(function (p) { return p[1]; }).join(', ') : 'подобрать');
    }).join('\n');
  }
  // ---- PDF: страница рисуется на canvas (кириллица — системным шрифтом) и упаковывается в PDF с картинками JPEG ----
  function planData(title, e, all, h, kits) {
    var list = chosen(); if (!list.length) list = rows;
    var d = new Date(), date = ('0' + d.getDate()).slice(-2) + '.' + ('0' + (d.getMonth() + 1)).slice(-2) + '.' + d.getFullYear();
    var srcs = {};
    list.forEach(function (r) { r.rules.forEach(function (x) { srcs[x[9]] = 1; }); r.parts.forEach(function (x) { srcs[x[8]] = 1; }); });
    kits.forEach(function (p) { srcs[p[8]] = 1; });
    return {
      head: all ? 'Расходники и периодичность обслуживания' : 'План ТО на ' + h + ' моточасов', title: title, sn: e.sn, date: date,
      rows: list.map(function (r) {
        return [r.name, (r.op || '') + (r.rules.length ? '\n' + r.rules.map(function (x) { return (all ? (OPS[x[1]] || '') + ' ' : '') + interval(x); }).join('; ') : ''),
          r.parts.length ? r.parts.map(function (p) { return p[1] + (p[2] ? ' ' + p[2] : '') + (kitNo[p[1]] ? ' (в комплекте ТО)' : '') + (p[11] ? ' ≈' : ''); }).join('\n') : 'подобрать по с/н'];
      }),
      kits: kits.map(function (p) { return p[0] + ' ' + p[1]; }),
      srcs: Object.keys(srcs).filter(function (i) { return src[i]; }).map(function (i) { return src[i][0]; }),
      file: (all ? 'Расходники' : 'ТО-' + h + 'мч') + ' ' + title.replace(/[\\/:*?"<>|]+/g, '-') + '.pdf'
    };
  }
  function makePdf(D) {
    var W = 1240, Hh = 1754, M = 70, pages = [], c, x, y;
    var cols = [44, 230, 360, 346, 60, 60], F = 'Arial, Helvetica, sans-serif';
    function page() { c = document.createElement('canvas'); c.width = W; c.height = Hh; x = c.getContext('2d'); x.fillStyle = '#fff'; x.fillRect(0, 0, W, Hh); x.fillStyle = '#111'; x.textBaseline = 'top'; pages.push(c); y = M; }
    function wrap(t, w, font) {
      x.font = font; var out = [];
      String(t).split('\n').forEach(function (par) {
        var words = par.split(' '), line = '';
        words.forEach(function (wd) { var tst = line ? line + ' ' + wd : wd; if (x.measureText(tst).width > w && line) { out.push(line); line = wd; } else line = tst; });
        out.push(line);
      });
      return out;
    }
    function text(t, X, Y, font, color) { x.font = font; x.fillStyle = color || '#111'; x.fillText(t, X, Y); x.fillStyle = '#111'; }
    function header() {
      text(D.head, M, y, 'bold 34px ' + F); text('СУДОРЕМОНТ', W - M - 220, y, 'bold 24px ' + F);
      text(D.title + (D.sn ? ' · с/н ' + D.sn : '') + ' · ' + D.date, M, y + 46, '22px ' + F); text('remontkaterov.ru', W - M - 220, y + 32, '19px ' + F); text('+7 (921) 772-71-77', W - M - 220, y + 56, '19px ' + F);
      y += 92; x.fillRect(M, y, W - 2 * M, 3); y += 16;
    }
    function thead() {
      var X = M, hd = ['№', 'Узел', 'Что сделать', 'Номер детали', 'Кол-во', 'Отм.'];
      x.fillStyle = '#eee'; x.fillRect(M, y, W - 2 * M, 34); x.fillStyle = '#111';
      hd.forEach(function (t, i) { text(t, X + 6, y + 8, 'bold 17px ' + F); X += cols[i]; }); y += 34;
    }
    page(); header(); thead();
    D.rows.forEach(function (r, i) {
      var cells = [[String(i + 1)], wrap(r[0], cols[1] - 12, 'bold 19px ' + F), wrap(r[1], cols[2] - 12, '18px ' + F), wrap(r[2], cols[3] - 12, '18px ' + F)];
      var hgt = Math.max.apply(null, cells.map(function (l) { return l.length; })) * 24 + 14;
      if (y + hgt > Hh - M - 40) { page(); thead(); }
      var X = M; x.strokeStyle = '#999'; x.lineWidth = 1;
      cols.forEach(function (w, ci) {
        x.strokeRect(X, y, w, hgt);
        (cells[ci] || []).forEach(function (ln, li) {
          var f = ci === 1 ? 'bold 19px ' : (ci === 2 && li > 0 ? '15px ' : '18px ');
          text(ln, X + 6, y + 7 + li * 24, f + F, ci === 2 && li > 0 ? '#555' : '#111');
        });
        X += w;
      });
      y += hgt;
    });
    y += 18;
    function para(t, font, color, lh) { wrap(t, W - 2 * M, font).forEach(function (ln) { if (y > Hh - M) page(); text(ln, M, y, font, color); y += lh; }); }
    if (D.kits.length) para('Комплекты и прочее: ' + D.kits.join('; '), '18px ' + F, '#111', 24);
    y += 8; para('Серийный номер мотора: ____________________   Моточасы: __________   Дата: __________', '18px ' + F, '#111', 30);
    para('Если указаны и моточасы, и месяцы — обслуживание по тому пределу, который наступит раньше. «≈» — номер по аналогии с моделью того же семейства. Номера сверяйте по серийному номеру мотора. Справочные данные из каталогов и руководств производителей:', '15px ' + F, '#555', 20);
    D.srcs.forEach(function (s, i) { para((i + 1) + '. ' + s, '14px ' + F, '#555', 19); });
    // сборка PDF
    var enc = new TextEncoder(), parts = [], off = 0, xref = [];
    function push(b) { if (typeof b === 'string') b = enc.encode(b); parts.push(b); off += b.length; }
    function obj(n, body, stream) { xref[n] = off; push(n + ' 0 obj\n' + body); if (stream) { push('stream\n'); push(stream); push('\nendstream'); } push('\nendobj\n'); }
    push('%PDF-1.4\n%\xE2\xE3\xCF\xD3\n'.replace(/[\u0080-\u00ff]/g, ''));
    var n = pages.length, kids = [];
    for (var i = 0; i < n; i++) kids.push((3 + i * 3) + ' 0 R');
    obj(1, '<< /Type /Catalog /Pages 2 0 R >>');
    obj(2, '<< /Type /Pages /Count ' + n + ' /Kids [' + kids.join(' ') + '] >>');
    pages.forEach(function (cv, i) {
      var b64 = cv.toDataURL('image/jpeg', 0.9).split(',')[1], bin = atob(b64), img = new Uint8Array(bin.length);
      for (var k = 0; k < bin.length; k++) img[k] = bin.charCodeAt(k);
      var p = 3 + i * 3, content = 'q 595.28 0 0 841.89 0 0 cm /Im0 Do Q';
      obj(p, '<< /Type /Page /Parent 2 0 R /MediaBox [0 0 595.28 841.89] /Resources << /XObject << /Im0 ' + (p + 2) + ' 0 R >> >> /Contents ' + (p + 1) + ' 0 R >>');
      obj(p + 1, '<< /Length ' + content.length + ' >>\n', enc.encode(content));
      obj(p + 2, '<< /Type /XObject /Subtype /Image /Width ' + W + ' /Height ' + Hh + ' /ColorSpace /DeviceRGB /BitsPerComponent 8 /Filter /DCTDecode /Length ' + img.length + ' >>\n', img);
    });
    var total = 3 + n * 3, xo = off, xr = 'xref\n0 ' + total + '\n0000000000 65535 f \n';
    for (var j = 1; j < total; j++) xr += ('000000000' + xref[j]).slice(-10) + ' 00000 n \n';
    push(xr + 'trailer\n<< /Size ' + total + ' /Root 1 0 R >>\nstartxref\n' + xo + '\n%%EOF');
    return new Blob(parts, { type: 'application/pdf' });
  }
  var CONTACT = { tg: 'https://t.me/Remont_katerov', wa: 'https://wa.me/79217727177', mail: 'info@mmgmt.ru' };
  function msgText(D) { return 'Здравствуйте! ' + D.head + ': ' + D.title + (D.sn ? ', с/н ' + D.sn : '') + '. Список во вложении (PDF). Прошу назвать цену и срок.'; }
  function download(blob, name) { var a = document.createElement('a'); a.href = URL.createObjectURL(blob); a.download = name; document.body.appendChild(a); a.click(); setTimeout(function () { URL.revokeObjectURL(a.href); a.remove(); }, 4000); }
  function act(kind, title, e, all, h, kits) {
    var D = planData(title, e, all, h, kits), blob = makePdf(D), text = msgText(D), file;
    try { file = new File([blob], D.file, { type: 'application/pdf' }); } catch (er) { file = null; }
    if (window.leadGoal) leadGoal(kind === 'pdf' ? 'rash_pdf' : 'rash_send_' + kind);
    if (kind === 'pdf') { download(blob, D.file); return; }
    var mobile = /Android|iPhone|iPad|iPod/i.test(navigator.userAgent);
    if (mobile && file && navigator.canShare && navigator.canShare({ files: [file] })) {
      navigator.share({ files: [file], title: D.head, text: text }).catch(function () {});
      note('Выберите ' + ({ tg: 'Telegram', wa: 'WhatsApp', max: 'MAX', mail: 'Почту' })[kind] + ' и наш контакт: ' + ({ tg: '@Remont_katerov', wa: '+7 921 772-71-77', max: 'Ремонт катеров', mail: CONTACT.mail })[kind] + ' — файл уже приложен.');
      return;
    }
    download(blob, D.file);
    try { navigator.clipboard.writeText(text).catch(function () {}); } catch (er) {}
    var url = kind === 'tg' ? CONTACT.tg + '?text=' + encodeURIComponent(text) : kind === 'max' ? 'https://max.ru/u/f9LHodD0cOI1N1qFl1Eb7KUrCI3uWOSfiHIY3FNTqloJN3x5KZoaxPAHCyY' : kind === 'wa' ? CONTACT.wa + '?text=' + encodeURIComponent(text) :
      'mailto:' + CONTACT.mail + '?subject=' + encodeURIComponent(D.head + ' — ' + D.title) + '&body=' + encodeURIComponent(text);
    note('PDF «' + D.file + '» скачан. Открываем ' + ({ tg: 'Telegram', wa: 'WhatsApp', max: 'MAX', mail: 'почту' })[kind] + ' — прикрепите файл к сообщению' + (kind === 'max' ? ' (текст скопирован, вставьте его)' : '') + '.');
    setTimeout(function () { if (kind === 'mail') location.href = url; else window.open(url, '_blank', 'noopener'); }, 400);
  }
  function note(t) { var n = document.getElementById('rNote'); if (n) { n.textContent = t; n.hidden = false; } }
  var hp = ''; try { hp = decodeURIComponent(location.hash.slice(1)).split('|'); } catch (er) {}
  if (hp.length > 1) [].forEach.call(B.options, function (o) { if (o.value && o.text.split(' — ')[0] === hp[0]) { B.value = o.value; want = hp.slice(1).join('|'); B.onchange(); } });
})();
