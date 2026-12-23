"""Увеличение мелкого фото товара нейросетью Real-ESRGAN general x4v3 (ONNX, на процессоре, около 10 секунд на фото).
python3 upscale.py in.png out.png [длинная_сторона=1600]
Вход: вырезка после cutout.py (PNG с прозрачностью) или обычное фото.
Цвет увеличивается нейросетью (убирает лесенку и квадраты JPEG), прозрачность увеличивается
плавно и сглаживается по краю. Если длинная сторона уже не меньше нужной, файл просто копируется.
Модель (5 МБ) скачивается один раз в ~/.cache/dizainim/esr-general-x4v3.onnx; нужен pip install onnxruntime."""
import sys, os, urllib.request, numpy as np
from PIL import Image, ImageFilter

URL = 'https://huggingface.co/vlad-grig/realesr-general-x4v3-onnx/resolve/main/onnx/model.onnx'
CACHE = os.path.expanduser('~/.cache/dizainim/esr-general-x4v3.onnx')
T, PAD = 256, 16  # плитки 256×256, края плиток перекрываем


def model():
    if not os.path.exists(CACHE):
        os.makedirs(os.path.dirname(CACHE), exist_ok=True)
        urllib.request.urlretrieve(URL, CACHE + '.part'); os.rename(CACHE + '.part', CACHE)
    import onnxruntime as ort
    return ort.InferenceSession(CACHE, providers=['CPUExecutionProvider'])


def sr4(rgb, sess):
    """rgb: HxWx3 uint8 -> 4H x 4W x 3 uint8, плитками с перекрытием."""
    h, w, _ = rgb.shape
    src = np.pad(rgb.astype(np.float32) / 255, ((PAD, PAD + T), (PAD, PAD + T), (0, 0)), mode='reflect')
    out = np.zeros((h * 4, w * 4, 3), np.float32)
    step = T - 2 * PAD
    name = sess.get_inputs()[0].name
    for y in range(0, h, step):
        for x in range(0, w, step):
            tile = src[y:y + T, x:x + T].transpose(2, 0, 1)[None]
            r = sess.run(None, {name: tile})[0][0].transpose(1, 2, 0)
            r = r[PAD * 4:(T - PAD) * 4, PAD * 4:(T - PAD) * 4]
            hh, ww = min(step, h - y) * 4, min(step, w - x) * 4
            out[y * 4:y * 4 + hh, x * 4:x * 4 + ww] = r[:hh, :ww]
    return (np.clip(out, 0, 1) * 255 + 0.5).astype(np.uint8)


def main():
    src, dst = sys.argv[1], sys.argv[2]
    target = int(sys.argv[3]) if len(sys.argv) > 3 else 1600
    im = Image.open(src).convert('RGBA')
    if max(im.size) >= target:
        im.save(dst); print(f'{im.size}: увеличивать не нужно'); return
    a = np.array(im)
    rgb, alpha = a[:, :, :3].copy(), a[:, :, 3]
    # под прозрачными пикселями цвет часто мусорный: заливаем его соседним цветом товара,
    # иначе нейросеть тянет тёмную кайму на край
    if alpha.min() < 255:
        base = Image.fromarray(rgb); m = Image.fromarray((alpha > 128).astype(np.uint8) * 255)
        fill = base.filter(ImageFilter.GaussianBlur(6)); fm = m.filter(ImageFilter.GaussianBlur(6))
        f = np.array(fill).astype(np.float32); fmv = np.array(fm).astype(np.float32)[:, :, None] / 255
        bg = np.where(fmv > 0.01, f / np.maximum(fmv, 0.01), 255)
        rgb = np.where((alpha > 128)[:, :, None], rgb, np.clip(bg, 0, 255)).astype(np.uint8)
    big = Image.fromarray(sr4(rgb, model()))
    scale = target / max(im.size)
    size = (round(im.width * scale), round(im.height * scale))
    big = big.resize(size, Image.LANCZOS)
    # прозрачность: плавное увеличение и мягкий край без лесенки
    al = Image.fromarray(alpha).resize(size, Image.BICUBIC).filter(ImageFilter.GaussianBlur(scale * 0.6))
    al = np.array(al).astype(np.float32)
    al = np.clip((al - 128) * 2.2 + 128, 0, 255).astype(np.uint8)
    out = big.convert('RGBA'); out.putalpha(Image.fromarray(al))
    out.save(dst); print(f'{im.size} -> {size}')


if __name__ == '__main__':
    main()
