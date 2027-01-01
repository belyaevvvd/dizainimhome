#!/usr/bin/env python3
"""Картинки для /podarochnyj-sertifikat/ и превью ссылок: рисует их тот же static/js/sertifikat.js, что и на сайте.
Запуск после правки оформлений: python3 build.py, затем в dist поднять python3 -m http.server 8165 и python3 tools/cert_img.py http://127.0.0.1:8165"""
import base64, io, json, sys
from pathlib import Path
from PIL import Image
from playwright.sync_api import sync_playwright

ROOT, U = Path(__file__).resolve().parent.parent, sys.argv[1]
DEMO = {"vetka": ("С Новым годом", "Ужин при свечах", "Маме"), "noch": ("С Новым годом", "Вечер на катке", "Лизе"), "bant": ("", "Сеанс массажа", "Ане"), "konfetti": ("С днём рождения", "Мастер-класс", "Кате"),
        "cvety": ("", "Букет каждый месяц", "Бабушке"), "shary": ("С днём рождения", "Прыжок с парашютом", "Лёше"), "mandarin": ("С Новым годом", "Поездка к друзьям", "Оле"), "serdce": ("Для тебя", "Одно любое желание", "Любимой"), "bilet": ("", "Поездка на море", "Диме"), "kletka": ("", "День на рыбалке", "Папе"), "klassika": ("", "На сумму 5 000 ₽", "Ольге"), "kot": ("Сертификат", "День без уроков", "Мише")}

def og(files, title, sub, bg, extra=""):
    ims = "".join(f'<img class="i{i}" src="data:image/png;base64,{f}">' for i, f in enumerate(files))
    return f"""<style>*{{box-sizing:border-box;margin:0}}body{{width:1200px;height:630px;background:{bg};font-family:Inter;color:#111;position:relative;overflow:hidden}}
.l{{position:absolute;left:64px;top:56px;display:flex;align-items:center;gap:14px;font-weight:800;font-size:34px;letter-spacing:-.03em}}.l b{{display:grid;place-items:center;width:50px;height:50px;border-radius:50%;background:#111;color:#fff;font-size:28px;padding-bottom:4px}}
h1{{position:absolute;left:64px;top:148px;width:600px;font-size:78px;line-height:1.02;letter-spacing:-.045em;font-weight:800}}p{{position:absolute;left:64px;bottom:66px;width:540px;font-size:29px;line-height:1.3;font-weight:600}}
img{{position:absolute;border-radius:10px;box-shadow:0 16px 40px rgba(0,0,0,.25);width:470px}}.i0{{left:700px;top:46px;transform:rotate(-5deg)}}.i1{{left:770px;top:216px;transform:rotate(4deg)}}.i2{{left:680px;top:372px;transform:rotate(-3deg)}}
.q{{position:absolute;background:#fff;border-radius:28px;padding:24px 28px;font-size:25px;line-height:1.36;font-weight:600;width:450px}}</style><div class="l"><b>d</b>дизайним</div><h1>{title}</h1><p>{sub}</p>{ims}{extra}"""

with sync_playwright() as p:
    b = p.chromium.launch(); g = b.new_page(viewport={"width": 1200, "height": 630}); g.goto(U + "/podarochnyj-sertifikat/"); g.evaluate("document.fonts.ready"); g.wait_for_timeout(600)
    big = {}
    for k, (h, w, t) in DEMO.items():
        s = g.evaluate("([k,h,w,t])=>{var c=document.createElement('canvas');CERT.paint(c,k,false,{head:h,what:w,to:t,wish:'',from:'Ваше имя',till:''});return c.toDataURL('image/png').split(',')[1]}", [k, h, w, t]); big[k] = s
        Image.open(io.BytesIO(base64.b64decode(s))).convert("RGB").resize((420, 296), Image.LANCZOS).save(ROOT / f"static/img/sertifikat/{k}.webp", quality=82, method=6)
    for k, e in json.loads((ROOT / "data/obrazcy-sertifikatov.json").read_text(encoding="utf-8")).items():  # образцы для статьи
        s = g.evaluate("([k,e])=>{var c=document.createElement('canvas');CERT.paint(c,e.d,false,{head:e.z||'',what:e.w,to:e.k||'',wish:e.p||'',from:e.o||'',till:''});return c.toDataURL('image/png').split(',')[1]}", [k, e])
        Image.open(io.BytesIO(base64.b64decode(s))).convert("RGB").resize((1050, 740), Image.LANCZOS).save(ROOT / f"static/img/sertifikat/{k}.webp", quality=84, method=6)
    g = b.new_page(viewport={"width": 1200, "height": 630})  # чистая страница без CSP сайта
    def shot(html, name):
        g.set_content(html); g.wait_for_timeout(500)
        Image.open(io.BytesIO(g.screenshot())).convert("RGB").save(ROOT / f"static/img/og/{name}.jpg", quality=86, optimize=True)
    shot(og([big["vetka"], big["konfetti"], big["bilet"]], "Подарочный сертификат", "Двенадцать шаблонов: впишите текст, скачайте или распечатайте", "#FFC9BC"), "sertifikat")
    q = '<div class="q" style="left:690px;top:70px">С Новым годом. Желаю горячего чая, тёплых носков и людей рядом, с которыми уютно даже молчать.</div><div class="q" style="left:640px;top:270px;background:#FF5A36">С днём рождения, дружище. Подарок можно обменять в течение двух недель, меня уже нельзя.</div><div class="q" style="left:710px;top:436px;background:#111;color:#fff">Мама, с 8 Марта. Сегодня цветы в вазе, завтрак на столе, а ты в кресле.</div>'
    shot(og([], "Живые<br>поздравле&shy;ния", "Выберите повод и человека, скопируйте текст", "#FFE9E3", q).replace("width:600px;font-size:78px", "width:570px;font-size:70px"), "pozdravleniya")
    b.close()
