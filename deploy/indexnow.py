#!/usr/bin/env python3
"""Сообщает Яндексу (IndexNow) о новых и изменённых страницах.
Сравнивает sitemap.xml новой и прошлой версии сайта. Ошибки не ломают выкладку.
Использование: indexnow.py <новая_папка> [<прошлая_папка>]"""
import json, re, sys, urllib.request
from pathlib import Path

def entries(folder):
    try:
        xml = (Path(folder) / "sitemap.xml").read_text(encoding="utf-8")
    except Exception:
        return {}
    return dict(re.findall(r"<loc>([^<]+)</loc><lastmod>([^<]+)</lastmod>", xml))

def main():
    new = Path(sys.argv[1])
    old = entries(sys.argv[2]) if len(sys.argv) > 2 else {}
    cur = entries(new)
    urls = [u for u, d in cur.items() if old.get(u) != d]
    keys = [p.stem for p in new.glob("*.txt") if re.fullmatch(r"[a-f0-9]{32}", p.stem)]
    if not urls or not keys or not cur:
        print("IndexNow: нечего отправлять"); return
    host = re.match(r"https?://([^/]+)", next(iter(cur))).group(1)
    body = json.dumps({"host": host, "key": keys[0], "keyLocation": f"https://{host}/{keys[0]}.txt",
                       "urlList": urls[:10000]}).encode()
    req = urllib.request.Request("https://yandex.com/indexnow", data=body,
                                 headers={"Content-Type": "application/json; charset=utf-8"})
    try:
        with urllib.request.urlopen(req, timeout=20) as r:
            print(f"IndexNow: отправлено {len(urls)} адресов, ответ {r.status}")
    except Exception as e:
        print(f"IndexNow: не удалось отправить ({e})")

if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        print(f"IndexNow: ошибка {e}")
