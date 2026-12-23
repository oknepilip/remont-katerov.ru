/* Страницы /kody-oshibok/: поиск по коду и открытие кода по ссылке вида #f02. Таблицы собирает tools/kody.py. */
(function () {
  var q = document.getElementById('kdq'), note = document.getElementById('kdn'), LOOK = { 'Ф': 'F', 'А': 'A', 'Е': 'E', 'Ё': 'E', 'Т': 'T', 'Н': 'H', 'С': 'C', 'В': 'B', 'Р': 'P', 'К': 'K', 'М': 'M', 'Х': 'X', 'У': 'Y' };
  function norm(s) { // «ф 02» → F02, «521-24» → 521: число после дефиса у Mercury только уточняет
    s = s.toUpperCase(); var m = s.match(/^\s*(\d{3,4})\s*[-–]\s*\d{1,2}\s*$/); if (m) s = m[1];
    return s.replace(/[А-ЯЁ]/g, function (c) { return LOOK[c] || ''; }).replace(/[^A-Z0-9]/g, '');
  }
  function rank(keys, code, v) { // код слово в слово («3-4»), потом то же без знаков, потом начало кода
    var raw = q.value.trim().replace('–', '-'); if (raw === code && /[^0-9a-zа-яё]/i.test(raw)) return 3;
    var l = keys.split(' '); return l.indexOf(v) > -1 ? 2 : l.some(function (k) { return k.indexOf(v) === 0; }) ? 1 : 0;
  }
  function pick(list, get, v) {
    var r = list.map(function (x) { return rank(get(x), x[3] || x.dataset.c, v); }), top = Math.max.apply(0, r.concat(0));
    return top ? list.filter(function (x, i) { return r[i] === top; }) : [];
  }
  function esc(s) { return String(s).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); }
  var NONE = 'Такого кода в таблицах нет. Проверьте цифры или напишите мастеру: форма внизу страницы.', all = document.getElementById('kdj'), told = '';
  function tell(v, n) { if (window.leadGoal && v.length > 1 && v !== told) { told = v; window.leadGoal('code_search', { code: v, found: n }); } }

  if (q && all) { // общая страница: ищем по всем маркам
    var data = JSON.parse(all.textContent), box = document.getElementById('kdr'), grid = document.getElementById('kdg');
    q.addEventListener('input', function () {
      var v = norm(q.value), l = v ? pick(data, function (x) { return x[5]; }, v).slice(0, 40) : [];
      box.hidden = !l.length; grid.hidden = !!l.length;
      box.innerHTML = l.map(function (x) { return '<a href="/kody-oshibok/' + x[0] + '/#' + x[2] + '"><b>' + esc(x[1]) + ', ' + esc(x[3]) + '</b><span>' + esc(x[4]) + '</span></a>'; }).join('');
      note.textContent = !v ? '' : l.length > 1 ? 'Нашли ' + l.length + '. Выберите свою марку.' : l.length ? 'Нашли в одной марке.' : NONE;
      clearTimeout(q.t); q.t = setTimeout(function () { tell(v, l.length); }, 1200);
    });
  } else if (q) { // страница марки: прячем лишние строки
    var rows = [].slice.call(document.querySelectorAll('.cd[data-k]')), side = document.querySelectorAll('.kd-s,.kd-how'), secs = document.querySelectorAll('.kd-x');
    q.addEventListener('input', function () {
      var v = norm(q.value), l = v ? pick(rows, function (x) { return x.dataset.k; }, v) : rows;
      rows.forEach(function (x) { x.hidden = l.length > 0 && l.indexOf(x) < 0; if (v) x.open = l.length === 1 && l[0] === x; });
      [].forEach.call(side, function (x) { x.hidden = !!v && l.length > 0; });
      if (secs.length > 1) [].forEach.call(secs, function (s) { s.hidden = !!v && l.length > 0 && !s.querySelector('.cd[data-k]:not([hidden])'); });
      note.textContent = !v ? '' : l.length > 1 ? 'Нашли ' + l.length + '. ' + (q.dataset.lamp ? 'На экране смотрите код, у лампы — число вспышек.' : 'Выберите свой.') : l.length ? 'Нашли, смотрите ниже.' : NONE;
      clearTimeout(q.t); q.t = setTimeout(function () { tell(v, l.length); }, 1200);
    });
  }
  if (q) q.addEventListener('keydown', function (e) { if (e.key === 'Enter') q.blur(); }); // «Найти» на телефоне убирает клавиатуру
  function open() { var d = location.hash.length > 1 && document.getElementById(decodeURIComponent(location.hash.slice(1))); if (d && d.tagName === 'DETAILS') { d.open = true; d.scrollIntoView(); } }
  open(); addEventListener('hashchange', open);
})();
