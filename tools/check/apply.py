"""Применить итог market_check.js к data/products.json.
python3 tools/check/apply.py summary.txt YYYY-MM-DD
summary.txt: строки из CHECK_SUMMARY() (YM… SOLD / LOWRATE x / P old>new [R x] / ERR …).
Цены, изменившиеся больше чем вдвое, не применяет, а печатает для ручной проверки на странице товара.
Печатает список выбывших товаров для замен."""
import json, sys, re
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
P = ROOT / 'data/products.json'
data = json.loads(P.read_text(encoding='utf-8')); prods = data['products']; day = sys.argv[2]
out, manual, upd = [], [], 0
for line in Path(sys.argv[1]).read_text(encoding='utf-8').splitlines():
    m = re.match(r'(\S+) (SOLD|LOWRATE|P|ERR)\s*(.*)', line.strip())
    if not m or m.group(1) not in prods: continue
    ym, kind, rest = m.groups(); p = prods[ym]
    if kind in ('SOLD', 'LOWRATE'):
        p['out'] = day; out.append(ym)
    elif kind == 'P':
        old, new = map(int, re.match(r'(\d+)>(\d+)', rest).groups())
        if new > old * 2 or new < old / 2: manual.append(f'{ym} {old}>{new}'); continue
        p['price'] = new; upd += 1
        r = re.search(r'R ([\d.]+)', rest)
        if r: p['rating'] = float(r.group(1))
    elif kind == 'ERR':
        manual.append(f'{ym} ошибка {rest}')
for p in prods.values():
    if p.get('card') and not p.get('out') and not p.get('men'): p['checked'] = day  # мужские (men) проверяет чат Димы
data['checked'] = day
P.write_text(json.dumps(data, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')
print(f'цены обновлены: {upd}; выбыли: {len(out)}'); print('ВЫБЫЛИ:', ' '.join(out)); print('ПРОВЕРИТЬ РУКАМИ:', '; '.join(manual))
