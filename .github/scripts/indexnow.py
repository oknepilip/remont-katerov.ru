"""Находит страницы с изменённым текстом по tools/dates.json и отправляет их адреса в IndexNow.
Сначала ждёт, пока GitHub Pages опубликует новую версию."""
import glob, json, os, re, subprocess, sys, time, urllib.error, urllib.request

SITE = "https://remontkaterov.ru"
ENDPOINTS = ["https://yandex.com/indexnow", "https://www.bing.com/indexnow"]
KEY = next(os.path.basename(f)[:-4] for f in glob.glob("*.txt") if re.fullmatch(r"[0-9a-f]{32}\.txt", os.path.basename(f)))


def dates(rev):
    r = subprocess.run(["git", "show", f"{rev}:tools/dates.json"], capture_output=True, text=True)
    return json.loads(r.stdout) if r.returncode == 0 else {}


def fetch(url):
    req = urllib.request.Request(url, headers={"User-Agent": "remontkaterov-indexnow", "Cache-Control": "no-cache"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.read().decode("utf-8")


before = os.environ.get("BEFORE", "")
old = dates(before) if re.search(r"[1-9a-f]", before) else {}
if not old:
    old = dates("HEAD~1")
new = dates("HEAD")
urls = [SITE + p for p in new if p not in old or old[p][0] != new[p][0]]
urls += [SITE + p for p in old if p not in new]   # удалённые страницы тоже сообщаем
print("изменённых страниц:", len(urls))
if not urls:
    sys.exit(0)

want = open("sitemap.xml", encoding="utf-8").read().strip()
for _ in range(40):
    try:
        if fetch(f"{SITE}/sitemap.xml?t={int(time.time())}").strip() == want:
            break
    except Exception as ex:
        print("сайт пока не отвечает:", ex)
    time.sleep(20)
else:
    print("новая версия не появилась за отведённое время, отправляю как есть")

body = json.dumps({"host": "remontkaterov.ru", "key": KEY, "keyLocation": f"{SITE}/{KEY}.txt", "urlList": urls[:10000]}).encode()
ok = 0
for ep in ENDPOINTS:
    req = urllib.request.Request(ep, data=body, headers={"Content-Type": "application/json; charset=utf-8"})
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            print(ep, r.status, r.read()[:200].decode("utf-8", "replace")); ok += 1
    except urllib.error.HTTPError as ex:
        print(ep, "ошибка", ex.code, ex.read()[:300].decode("utf-8", "replace"))
    except Exception as ex:
        print(ep, "ошибка", ex)
print("\n".join(urls))
sys.exit(0 if ok else 1)
