# remont-katerov.ru
ship repairs and service

## Сборка
`python3 tools/pages.py` — пересобирает страницы, разметку schema.org и sitemap.xml.

- `tools/dates.json` — даты создания и последнего изменения текста страниц. Дата в sitemap меняется, только когда меняется сам текст. Файл коммитим вместе со страницами.
- `boty/rashodniki-<марка>.html` — таблицы расходников из `assets/rashodniki/<марка>.json` (без строк «по аналогии»), собираются автоматически.
- На страницах услуг, `works.html`, `en/`, `zh/` разметка между `<!-- ld:auto -->` вставляется сборкой, руками её не правим.
- `<32 символа>.txt` в корне — ключ IndexNow. После каждой публикации `.github/workflows/indexnow.yml` сообщает Яндексу и Bing о страницах с изменённым текстом (сравнивает `tools/dates.json`).
