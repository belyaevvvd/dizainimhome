#!/usr/bin/env python3
"""Обложка статьи 1200×630 в стиле сайта: python3 tools/cover_st.py "Как упаковать|подарок" "Подпись|в две строки" static/img/og/upakovka.jpg [тема 0-3]
Знак | переносит строку. Заголовок до 3 строк по 14–16 знаков. Готовую картинку посмотреть глазами."""
import sys
from PIL import Image, ImageDraw, ImageFont
F = "/usr/share/fonts/opentype/inter/"
TH = [("#FF5733", "#FFFFFF", "#111111", "#FFE9E3"), ("#FFE9E3", "#111111", "#FF5733", "#FFFFFF"), ("#111111", "#FFFFFF", "#FF5733", "#FFE9E3"), ("#F3F3F3", "#111111", "#FF5733", "#FFD9CF")]
t, sub, out = sys.argv[1:4]; bg, ink, a, b = TH[int(sys.argv[4]) if len(sys.argv) > 4 else 1]
S = 2; im = Image.new("RGB", (1200 * S, 630 * S), bg); d = ImageDraw.Draw(im); f = lambda n, s: ImageFont.truetype(F + n, s * S)
def r(x, y, w, h, c, k=0): d.rounded_rectangle([x * S, y * S, (x + w) * S, (y + h) * S], k * S, c)
d.ellipse([64 * S, 52 * S, 114 * S, 102 * S], ink); d.text((89 * S, 76 * S), "d", bg, f("InterDisplay-Bold.otf", 30), anchor="mm"); d.text((130 * S, 77 * S), "дизайним", ink, f("InterDisplay-Bold.otf", 32), anchor="lm")
y = 150
for l in t.split("|"): d.text((64 * S, y * S), l, ink, f("InterDisplay-ExtraBold.otf", 80)); y += 86
y = 500
for l in sub.split("|"): d.text((64 * S, y * S), l, ink, f("Inter-SemiBold.otf", 28)); y += 38
# подарок
r(800, 270, 310, 250, a, 22); r(780, 220, 350, 76, a, 20); r(932, 220, 46, 300, b); r(780, 290, 350, 6, bg)
for s in (-1, 1): d.polygon([(955 * S, 222 * S), ((955 + s * 120) * S, 130 * S), ((955 + s * 150) * S, 200 * S)], b)
r(931, 192, 48, 44, b, 12)
im.resize((1200, 630), Image.LANCZOS).save(out, quality=90)
