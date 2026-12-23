"""Карточки товаров и обложка для статей Дзена Дизайним.
python3 cards.py spec.json outdir
spec.json: {"theme": "pastel|dark|warm|split|minimal", "cover": {"big": "10", "title": "...", "sub": "...", "cuts": [4 пути]},
            "items": [{"cut": "путь.png", "name": "...", "rate": "4,9 · 269 оценок", "rev": "выжимка отзывов",
                       "revh": "Покупатели хвалят", "price": "≈ 480 ₽"}, ...]}
Пишет outdir/cover.jpg и outdir/01.jpg … в двойном размере 2400×1600 (обложка 2400×1350), JPEG 95 без цветового сжатия."""
import sys, json, os
from PIL import Image, ImageDraw, ImageFont, ImageFilter
F = '/usr/share/fonts/opentype/inter/'
STAR = '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
def f(w, s): return ImageFont.truetype(F + {'b': 'Inter-Bold.otf', 'x': 'Inter-ExtraBold.otf', 'm': 'Inter-Medium.otf', 's': 'Inter-SemiBold.otf', 'r': 'Inter-Regular.otf'}[w], int(s * S))
ACC = (255, 90, 54)
S = 2  # рисуем в 2 раза крупнее (2400×1600), чтобы после сжатия Дзеном не было пикселей
def k(*v): return tuple(int(x * S) for x in v) if len(v) > 1 else int(v[0] * S)
THEMES = {
 'pastel':  dict(bg=(255,255,255), panel=True, tints=[(255,227,214),(221,241,230),(230,225,247),(220,235,247),(255,241,201)], ink=(17,17,17), ink3=(118,118,126), bub=(244,244,245), chip=(17,17,17), chipt=(255,255,255), num=ACC, cover_bg=(244,244,245)),
 'dark':    dict(bg=(21,21,24), panel=True, tints=[(38,38,44)], glow=(255,255,255,40), ink=(245,245,247), ink3=(160,160,170), bub=(38,38,44), chip=ACC, chipt=(255,255,255), num=ACC, cover_bg=(21,21,24)),
 'warm':    dict(bg=(243,237,228), panel=True, tints=[(232,222,207),(226,213,196)], ink=(43,33,24), ink3=(128,112,96), bub=(255,250,243), chip=(43,33,24), chipt=(243,237,228), num=(176,96,56), cover_bg=(243,237,228)),
 'split':   dict(bg=(255,255,255), panel='full', tints=[(255,90,54),(36,99,235),(16,150,110),(124,58,237),(234,88,140)], ink=(17,17,17), ink3=(118,118,126), bub=(244,244,245), chip=(17,17,17), chipt=(255,255,255), num=None, cover_bg=(255,255,255)),
 'minimal': dict(bg=(255,255,255), panel=False, tints=[(255,255,255)], ink=(17,17,17), ink3=(118,118,126), bub=(246,246,247), chip=(17,17,17), chipt=(255,255,255), num=ACC, cover_bg=(255,255,255)),
}
def wrap(d, t, font, maxw):
    out, line = [], ''
    for w in t.split():
        tt = (line + ' ' + w).strip()
        if d.textlength(tt, font=font) > maxw and line: out.append(line); line = w
        else: line = tt
    out.append(line); return out
def place(c, cut, box, shadow=True, dark=False):
    x, y, w, h = k(*box); im = Image.open(cut).convert('RGBA'); s = min(w / im.width, h / im.height)
    if s > 1.1:  # мелкая вырезка: увеличиваем нейросетью (upscale.py), растягивание даёт лесенку и мыло
        big = os.path.splitext(cut)[0] + '.x4.png'
        if not os.path.exists(big) or Image.open(big).size[0] < im.width * s * 0.98:
            import subprocess
            subprocess.run([sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'upscale.py'), cut, big,
                            str(int(max(im.size) * s + 1))], check=True)
        print(f'{os.path.basename(cut)}: {im.size} мелко, увеличено нейросетью в {s:.1f} раза')
        im = Image.open(big).convert('RGBA'); s = min(w / im.width, h / im.height)
    im = im.resize((int(im.width * s), int(im.height * s)), Image.LANCZOS)
    px = x + (w - im.width) // 2; py = y + (h - im.height) // 2
    if shadow:
        sh = Image.new('RGBA', c.size, (0, 0, 0, 0)); d = ImageDraw.Draw(sh); ew = int(im.width * 0.8)
        d.ellipse((px + (im.width - ew) // 2, py + im.height - k(22), px + (im.width + ew) // 2, py + im.height + k(22)), fill=(0, 0, 0, 140 if dark else 70))
        c.alpha_composite(sh.filter(ImageFilter.GaussianBlur(k(18))))
    c.alpha_composite(im, (px, py))
def glow(c, box, col):
    g = Image.new('RGBA', c.size, (0, 0, 0, 0)); ImageDraw.Draw(g).ellipse(k(*box), fill=col); c.alpha_composite(g.filter(ImageFilter.GaussianBlur(k(45))))
def text_block(c, d, T, o, x, y, maxw, num_col):
    D = lambda xy: k(*xy)
    if num_col: d.text(D((x, y)), o['n'], font=f('x', 96), fill=num_col); y += 140
    else:
        nf = f('x', 40); tw = d.textlength(o['n'], font=nf) / S; d.rounded_rectangle(D((x, y, x + tw + 44, y + 64)), k(32), outline=T['ink'], width=k(3)); d.text(D((x + 22, y + 8)), o['n'], font=nf, fill=T['ink']); y += 100
    for sz in (48, 44, 40, 36):
        nl = wrap(d, o['name'], f('b', sz), k(maxw))
        if len(nl) <= 2: break
    for ln in nl: d.text(D((x, y)), ln, font=f('b', sz), fill=T['ink']); y += int(sz * 1.2)
    y += 18
    d.text(D((x, y)), '★★★★★', font=ImageFont.truetype(STAR, k(30)), fill=(255, 176, 0)); d.text(D((x + 170, y - 2)), o['rate'], font=f('m', 30), fill=T['ink3']); y += 62
    lines = wrap(d, o['rev'], f('m', 27), k(maxw - 60)); bh = 26 + 34 + len(lines) * 36 + 18
    d.rounded_rectangle(D((x, y, x + maxw, y + bh)), k(24), fill=T['bub'])
    d.text(D((x + 24, y + 20)), o.get('revh', 'Покупатели хвалят'), font=f('s', 22), fill=T['ink3'])
    yy = y + 56
    for ln in lines: d.text(D((x + 24, yy)), ln, font=f('m', 27), fill=T['ink']); yy += 36
    y += bh + 30
    pf = f('b', 36); tw = d.textlength(o['price'], font=pf) / S
    d.rounded_rectangle(D((x, y, x + tw + 56, y + 70)), k(35), fill=T['chip']); d.text(D((x + 28, y + 14)), o['price'], font=pf, fill=T['chipt'])
def save(c, path):
    c.convert('RGB').save(path, quality=95, subsampling=0, optimize=False)
def card(o, i, T, path):
    W, H = 1200, 800; c = Image.new('RGBA', k(W, H), T['bg'] + (255,)); d = ImageDraw.Draw(c)
    tint = T['tints'][i % len(T['tints'])]; dark = T is THEMES['dark']
    if T['panel'] == 'full':
        d.rectangle(k(0, 0, 640, H), fill=tint); glow(c, (120, 140, 560, 580), (255, 255, 255, 70)); place(c, o['cut'], (90, 100, 460, 560), dark=True)
    elif T['panel']:
        d.rounded_rectangle(k(40, 40, 640, 760), k(40), fill=tint); glow(c, (110, 130, 570, 590), T.get('glow', (255, 255, 255, 120))); place(c, o['cut'], (100, 110, 480, 560), dark=dark)
    else:
        glow(c, (120, 140, 580, 600), (0, 0, 0, 14)); place(c, o['cut'], (80, 90, 520, 600))
        d.line(k(660, 80, 660, 720), fill=(231, 231, 234), width=k(2))
    d = ImageDraw.Draw(c)
    text_block(c, d, T, o, 700, 90, 460, T['num'] if T['num'] else None)
    d.text(k(700, 720), 'dizainimhome.ru', font=f('m', 26), fill=T['ink3'])
    save(c, path)
def cover(o, T, path):
    W, H = 1200, 675; c = Image.new('RGBA', k(W, H), T['cover_bg'] + (255,)); d = ImageDraw.Draw(c)
    d.rounded_rectangle(k(620, 40, 1160, 635), k(40), fill=T['tints'][0])
    glow(c, (680, 120, 1100, 560), T.get('glow', (255, 255, 255, 110)))
    pos = [(650, 70, 250, 260), (900, 90, 230, 240), (660, 350, 240, 260), (905, 345, 235, 270)]
    for cut, b in zip(o['cuts'], pos): place(c, cut, b, dark=T is THEMES['dark'])
    d = ImageDraw.Draw(c)
    d.text(k(60, 60), o['big'], font=f('x', 190), fill=T['num'] or ACC)
    y = 280
    for ln in wrap(d, o['title'], f('x', 58), k(520)): d.text(k(60, y), ln, font=f('x', 58), fill=T['ink']); y += 68
    y += 14
    for ln in wrap(d, o['sub'], f('m', 30), k(520)): d.text(k(60, y), ln, font=f('m', 30), fill=T['ink3']); y += 40
    d.text(k(60, 622), 'dizainimhome.ru', font=f('m', 26), fill=T['ink3'])
    save(c, path)

if __name__ == '__main__':
    spec = json.load(open(sys.argv[1], encoding='utf-8')); out = sys.argv[2]; os.makedirs(out, exist_ok=True)
    T = THEMES[spec.get('theme', 'pastel')]
    for i, o in enumerate(spec['items']):
        o.setdefault('n', '%02d' % (i + 1)); card(o, i, T, os.path.join(out, '%02d.jpg' % (i + 1)))
    if spec.get('cover'): cover(spec['cover'], T, os.path.join(out, 'cover.jpg'))
