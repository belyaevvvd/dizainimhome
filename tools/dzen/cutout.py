"""Чистка вырезанного товара (PNG с прозрачностью после удаления фона).
python3 cutout.py in.png out.png [порог=0.08] [--trim-top]
порог: оставить куски не меньше доли от самого большого (0.08 для наборов из нескольких вещей,
0.5 если остались плашки с текстом продавца). --trim-top срезает надписи над товаром
(отрезает всё выше строки, где товар впервые становится широким)."""
import sys, numpy as np, cv2
from PIL import Image
src, dst = sys.argv[1], sys.argv[2]
thr = float(sys.argv[3]) if len(sys.argv) > 3 and not sys.argv[3].startswith('--') else 0.08
im = Image.open(src).convert('RGBA'); a = np.array(im)
m = (a[:, :, 3] > 40).astype(np.uint8)
k, lab, st, _ = cv2.connectedComponentsWithStats(m, 8)
if k > 1:
    areas = st[1:, 4]; big = areas.max()
    keep = [i + 1 for i, ar in enumerate(areas) if ar >= thr * big]
    a[:, :, 3] = np.where(np.isin(lab, keep), a[:, :, 3], 0)
out = Image.fromarray(a); out = out.crop(out.getbbox())
if '--trim-top' in sys.argv:
    al = np.array(out)[:, :, 3] > 40; wid = al.sum(1); y0 = int(np.argmax(wid > 0.85 * wid.max()))
    out = out.crop((0, max(0, y0 - 25), out.width, out.height)); out = out.crop(out.getbbox())
out.save(dst)
