# Подбор расходников

Страница: https://remontkaterov.ru/boty/podbor-zapchastej/ (раздел «Инструменты» в главном меню; старый адрес /magazin/podbor-rashodnikov.html перенаправляет туда)

Обновление базы:
1. `python3 tools/rashodniki/export.py путь/к/Расходники_лодочных_моторов.sqlite`
   — пишет `assets/rashodniki/data.json` и `tools/rashodniki/meta.json`, сообщает о битых ссылках в базе.
2. `python3 tools/pages.py` — пересобирает страницу (счётчики, дата базы, версия файлов).

Сам файл .sqlite в репозиторий не кладём: на сайт попадает только выгрузка.
Интерфейс: `assets/rashodniki/boty.js`, стили: `assets/rashodniki/boty.css`.
