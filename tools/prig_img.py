#!/usr/bin/env python3
"""Картинки для /priglashenie/: 12 открыток для выбора (static/img/prig) и превью ссылок (static/img/og/priglashenie.jpg, vam.jpg).
Рисует их static/js/prig-art.js, поэтому после правки открыток запустить: python3 tools/prig_img.py [путь к Chrome]"""
import functools, http.server, io, sys, threading
from pathlib import Path
from PIL import Image
from playwright.sync_api import sync_playwright
ROOT = Path(__file__).resolve().parent.parent
S = {"tort": ("Приглашаю на день рождения", "Аня", "2027-01-16", "18:00", "Кафе «Весна»"), "shary": ("Приглашаю на день рождения", "Кирилл", "2027-02-06", "17:00", "Ресторан «Сад»"), "disko": ("Вечеринка у Макса", "", "2027-01-23", "21:00", "Лофт «Крыша»"),
     "kot": ("Приходи на день рождения", "Лиза", "2027-02-20", "15:00", "Пушкина, 10"), "raketa": ("Приглашаю на день рождения", "Миша, 6 лет", "2027-02-13", "12:00", "Игровая «Космос»"), "cvety": ("Приглашаем на свадьбу", "Аня и Дима", "2027-06-19", "15:00", "Усадьба «Берёзки»"),
     "arka": ("Наша свадьба", "Соня и Илья", "2027-07-10", "14:30", "Летний сад"), "zoloto": ("Юбилей 60 лет", "Виктор Петрович", "2027-03-13", "18:00", "Ресторан «Империал»"), "dom": ("Зовём на новоселье", "Катя и Лёша", "2027-01-30", "16:00", "Парковая, 17"),
     "piknik": ("Едем на шашлыки", "Семья Орловых", "2027-05-02", "12:00", "СНТ «Ромашка»"), "ng": ("Встречаем Новый год", "Оля и Паша", "2026-12-31", "21:00", "Садовая, 5"), "plakat": ("Давайте соберёмся", "Дима", "2027-01-18", "19:00", "Бар «Подвал»")}
class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(H, directory=str(ROOT / "static"))); threading.Thread(target=srv.serve_forever, daemon=True).start(); B = f"http://127.0.0.1:{srv.server_port}"
LOGO = '<div class="lg"><i>d</i>дизайним</div>'
CSS = "*{margin:0;box-sizing:border-box}body{width:1200px;height:630px;overflow:hidden;position:relative;background:#F3F3F3;color:#111;font-family:Inter}.lg{display:flex;align-items:center;gap:14px;font-weight:800;font-size:31px;letter-spacing:-.035em}.lg i{display:grid;place-items:center;width:50px;height:50px;border-radius:50%;background:#111;color:#fff;font-style:normal;font-size:28px;padding-bottom:4px}h1{font-weight:800;font-size:80px;line-height:1.02;letter-spacing:-.045em;margin-top:34px}p{font-weight:600;font-size:29px;line-height:1.32}.l{position:absolute;left:64px;top:56px;width:560px}.l p{position:absolute;top:438px}canvas{position:absolute;border-radius:18px;box-shadow:0 18px 50px rgba(0,0,0,.24)}"
OG = {"priglashenie": ("Приглашение на праздник", "Открытка, дата, карта<br>и вишлист по одной ссылке", [("cvety", 640, 74, 300, -9), ("disko", 860, 64, 300, 8), ("tort", 742, 112, 340, -1)]),
      "vam": ("Вам приглашение", "Откройте, чтобы узнать,<br>когда и где праздник", [("shary", 700, 60, 400, 4)])}
(ROOT / "static/img/prig").mkdir(parents=True, exist_ok=True)
with sync_playwright() as p:
    b = p.chromium.launch(executable_path=sys.argv[1] if len(sys.argv) > 1 else "/usr/bin/google-chrome", args=["--no-sandbox"]); g = b.new_page(viewport={"width": 1200, "height": 630})
    g.goto(B + "/robots-none.html"); g.set_content(f'<link rel="stylesheet" href="{B}/css/style.css"><script src="{B}/js/prig-art.js"></script>'); g.wait_for_timeout(400); g.evaluate("PRIG.ready.then(()=>0)")
    paint = "([k,o])=>{const c=document.createElement('canvas');PRIG.paint(c,k,o);return c.toDataURL('image/png')}"
    import base64
    def card(k, empty=False):
        h, n, d, m, a = S[k]; o = dict(h=h, n=n, d=d, m=m, a=a) if not empty else dict(h="Вас приглашают на праздник")
        return g.evaluate(paint, [k, o])
    for k in S:
        im = Image.open(io.BytesIO(base64.b64decode(card(k).split(",")[1]))).convert("RGB"); im.resize((360, 450), Image.LANCZOS).save(ROOT / f"static/img/prig/{k}.webp", quality=84, method=6)
    for name, (t, s, cs) in OG.items():
        img = "".join(f'<img src="{card(k, name == "vam")}" style="position:absolute;left:{x}px;top:{y}px;width:{w}px;transform:rotate({r}deg);border-radius:18px;box-shadow:0 18px 50px rgba(0,0,0,.24)">' for k, x, y, w, r in cs)
        q = b.new_page(viewport={"width": 1200, "height": 630}); q.goto(B + "/robots-none.html"); q.set_content(f'<link rel="stylesheet" href="{B}/css/style.css"><style>{CSS}</style><div class="l">{LOGO}<h1>{t}</h1><p>{s}</p></div>{img}'); q.wait_for_timeout(500)
        Image.open(io.BytesIO(q.screenshot())).convert("RGB").save(ROOT / f"static/img/og/{name}.jpg", quality=88)
    b.close()
