#!/usr/bin/env python3
"""Генератор сайта dizainimhome.ru: подборки товаров для дома и подарков.

Подборки лежат в content/podborki/*.md (шапка + список товаров + текст + FAQ),
товары в data/products.json (ключ: уникальный артикул YM). Сборка: python3 build.py [--out dist].
Проверки в конце сборки останавливают выкладку, если что-то сломано."""
import html, json, re, shutil, sys
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent
OUT = ROOT / (sys.argv[sys.argv.index("--out") + 1] if "--out" in sys.argv else "dist")
CFG = json.loads((ROOT / "config.json").read_text(encoding="utf-8"))
URL = CFG["url"].rstrip("/")
DATA = json.loads((ROOT / "data/products.json").read_text(encoding="utf-8"))
PRODUCTS, CHECKED = DATA["products"], DATA["checked"]
TODAY = date.today().isoformat()
esc = html.escape

HUBS = {
    "podarki": ("Подарки", "Подборки подарков по поводам и получателям: коллегам, родителям, на Тайного Санту и праздники."),
    "dom": ("Для дома", "Красивые и полезные вещи для дома: декор, мебель с характером, всё для уборки и уюта."),
}

def md(text):
    import markdown
    return markdown.markdown(text, extensions=["tables"])

def rub(n):
    return f"{n:,}".replace(",", "\u00a0") + "\u00a0₽"

def ru_date(iso):
    m = ["января", "февраля", "марта", "апреля", "мая", "июня", "июля", "августа", "сентября", "октября", "ноября", "декабря"]
    y, mo, d = iso.split("-")
    return f"{int(d)} {m[int(mo) - 1]} {y}"

def img(g, size="600x800"):
    return f"https://avatars.mds.yandex.net/get-mpic/{g}/{size}"

# ---------- чтение подборок
def parse(path):
    raw = path.read_text(encoding="utf-8")
    m = re.match(r"---\n(.*?)\n---\n(.*)", raw, re.S)
    if not m:
        sys.exit(f"{path}: нет шапки")
    head, body = m.groups()
    meta, items, in_items = {}, [], False
    for line in head.split("\n"):
        if line.strip() == "items:":
            in_items = True
            continue
        if in_items and line.startswith("- "):
            ym, _, text = line[2:].partition("|")
            items.append((ym.strip(), text.strip()))
        elif ":" in line:
            in_items = False
            k, _, v = line.partition(":")
            meta[k.strip()] = v.strip()
    body, _, faq_raw = body.partition("<!--FAQ-->")
    faq = re.findall(r"### (.+?)\n(.+?)(?=\n### |\Z)", faq_raw.strip(), re.S)
    meta.update(slug=path.stem, items=items, body=body.strip(), faq=[(q.strip(), a.strip()) for q, a in faq])
    for ym, _ in items:
        if ym not in PRODUCTS:
            sys.exit(f"{path.name}: товара {ym} нет в data/products.json")
    return meta

def parse_section(path):
    raw = path.read_text(encoding="utf-8")
    head_, body = re.match(r"---\n(.*?)\n---\n(.*)", raw, re.S).groups()
    meta = dict((k.strip(), v.strip()) for k, _, v in (l.partition(":") for l in head_.split("\n")) if k.strip())
    body, _, faq_raw = body.partition("<!--FAQ-->")
    faq = re.findall(r"### (.+?)\n(.+?)(?=\n### |\Z)", faq_raw.strip(), re.S)
    meta.update(body=body.strip(), faq=[(q.strip(), a.strip()) for q, a in faq])
    return meta

# Отложенная публикация: publish_at: 2026-12-23T18:40 (время Екатеринбурга). До этого момента подборки нет нигде на сайте.
# PUBLISH_NOW (ISO-время) задаёт «сейчас» для проверки сборки; сервер пересобирает сайт, когда время наступит (deploy/update.sh).
def _now_ekb():
    import os
    from datetime import datetime, timedelta, timezone
    v = os.environ.get("PUBLISH_NOW")
    if v:
        return datetime.fromisoformat(v).astimezone(timezone(timedelta(hours=5))).replace(tzinfo=None)
    return datetime.now(timezone(timedelta(hours=5))).replace(tzinfo=None)
NOW_EKB = _now_ekb()
_ALL_COLS = [parse(p) for p in (ROOT / "content/podborki").glob("*.md")]
def _due(c):
    from datetime import datetime
    v = (c.get("publish_at") or "").strip()
    return not v or datetime.fromisoformat(v) <= NOW_EKB
PENDING = sorted(c["publish_at"].strip() for c in _ALL_COLS if not _due(c))
COLS = sorted((c for c in _ALL_COLS if _due(c)), key=lambda c: (c.get("date", ""), c["slug"]), reverse=True)

SECTIONS = [parse_section(p) for p in sorted((ROOT / "content/razdely").glob("*.md"))]
TYPES = {"komu": ("Кому", "/komu/"), "budzhet": ("Бюджет", "/budzhet/"), "povod": ("Повод", "/povod/")}
ORDER = {"komu": ["mame", "pape", "zhene", "muzhu", "devushke", "podruge", "drugu", "rebenku", "kollegam", "rukovoditelyu"], "budzhet": ["do-500", "do-1000", "do-3000", "do-10000"], "povod": ["novyj-god", "14-fevralya", "23-fevralya", "8-marta", "den-rozhdeniya", "den-uchitelya", "den-otca", "den-materi", "yubilej", "svadba", "godovshchina-svadby", "novoselye"]}
SECTIONS.sort(key=lambda x: (list(TYPES).index(x["type"]), ORDER[x["type"]].index(x["key"]) if x["key"] in ORDER[x["type"]] else 99))
def live(ym):
    """Товар в продаже: еженедельная проверка ставит out=дата, если он распродан или удалён с Маркета."""
    return not PRODUCTS[ym].get("out")

DESC = {}
for c in COLS:
    for ym, t in c["items"]:
        DESC.setdefault(ym, t)
BUDGET_MIN = {"do-500": 0, "do-1000": 0, "do-3000": 1000, "do-10000": 3000}

def cap_kinds(ps, n):
    seen, out = {}, []
    for p in ps:
        seen[p.get("vid")] = seen.get(p.get("vid"), 0) + 1
        if seen[p.get("vid")] <= n:
            out.append(p)
    return out

def section_products(sec):
    ps = [p for p in PRODUCTS.values() if p["ym"] in DESC and not p.get("out")]
    if sec["type"] == "komu":
        ps = [p for p in ps if sec["key"] in p.get("komu", [])]
        ps = sorted(ps, key=lambda p: (-(p.get("rating") or 0), p["price"]))
        out = cap_kinds(ps, 2)
        return out if len(out) >= 8 else cap_kinds(ps, 8)
    if sec["type"] == "povod":
        # повод без своих подборок: товары по получателям (komu:) и интересам (interes:) из шапки раздела
        komu, inter = sec.get("komu", "").split(), sec.get("interes", "").split()
        if not komu and not inter:
            return []
        ps = [p for p in ps if (not komu or set(komu) & set(p.get("komu", []))) and (not inter or set(inter) & set(p.get("interes", [])))
              and p.get("vid") not in ("igrushki", "himiya")]
        ps = sorted(ps, key=lambda p: (-(p.get("rating") or 0), p["price"]))
        out = cap_kinds(ps, 2)
        return out if len(out) >= 8 else cap_kinds(ps, 4)
    if sec["type"] == "budzhet":
        lo, hi = BUDGET_MIN[sec["key"]], int(sec["max"])
        ps = [p for p in ps if lo < p["price"] <= hi and p.get("komu") != ["sebe"]]
        return cap_kinds(sorted(ps, key=lambda p: (-(p.get("rating") or 0), p["price"])), 3)
    return []

def sec_path(sec):
    return TYPES[sec["type"]][1] + sec["key"] + "/"

# ---------- общие куски
def jsonld(o):
    return '<script type="application/ld+json">' + json.dumps(o, ensure_ascii=False) + "</script>"

def crumbs_ld(items):
    return {"@context": "https://schema.org", "@type": "BreadcrumbList",
            "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": n, "item": URL + p} for i, (n, p) in enumerate(items)]}

def faq_ld(qa):
    return {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
        {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", a)}} for q, a in qa]}

ASSET_V = __import__("hashlib").sha256(b"".join((ROOT / x).read_bytes() for x in ("static/css/style.css", "static/js/ui.js", "static/js/quiz.js"))).hexdigest()[:10]
HEART = '<svg viewBox="0 0 24 24" width="20" height="20" aria-hidden="true"><path d="M12 20.3 4.6 13a4.9 4.9 0 0 1 0-7 4.9 4.9 0 0 1 7 0l.4.5.4-.5a4.9 4.9 0 0 1 7 0 4.9 4.9 0 0 1 0 7Z"/></svg>'
NAV = [("/katalog/", "Все подарки"), ("/komu/mame/", "Маме"), ("/komu/pape/", "Папе"), ("/komu/drugu/", "Другу"), ("/komu/devushke/", "Девушке"), ("/komu/zhene/", "Жене"),
       ("/komu/muzhu/", "Мужу"), ("/komu/rebenku/", "Ребёнку")]

def head(title, desc, path, lds=(), og_img=""):
    ver = f'<meta name="yandex-verification" content="{CFG["yandex_verification"]}">' if CFG.get("yandex_verification") else ""
    if CFG.get("google_verification"): ver += f'<meta name="google-site-verification" content="{CFG["google_verification"]}">'
    if CFG.get("zen_verification"): ver += f'<meta name="zen-verification" content="{CFG["zen_verification"]}">'
    if CFG.get("pinterest_verification"): ver += f'<meta name="p:domain_verify" content="{CFG["pinterest_verification"]}">'
    metrika = '<script src="/js/m.js" defer></script>' if CFG.get("metrika_id") else ""
    og = f'<meta property="og:image" content="{og_img}">' if og_img else ""
    nav = "".join(f'<a href="{h}"{" aria-current=page" if path.startswith(h) else ""}>{t}</a>' for h, t in NAV)
    return f"""<!DOCTYPE html>
<html lang="ru"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{esc(title)}</title>
<meta name="description" content="{esc(desc)}">
<link rel="canonical" href="{URL}{path}">
<meta property="og:type" content="website"><meta property="og:title" content="{esc(title)}"><meta property="og:description" content="{esc(desc)}"><meta property="og:url" content="{URL}{path}"><meta property="og:site_name" content="Дизайним">{og}
<link rel="icon" href="/favicon.svg" type="image/svg+xml">
<link rel="preload" href="/fonts/inter-cyrillic-400.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="/css/style.css?v={ASSET_V}">{ver}{metrika}<script src="/js/ui.js?v={ASSET_V}" defer></script>
{"".join(jsonld(x) for x in lds)}
</head><body>
<header class="hdr"><div class="wrap"><div class="bar">
<a class="logo" href="/"><span class="logo-d">d</span><span>дизайним</span></a>
<nav class="nav" aria-label="Разделы"><a class="nav-q" href="/chto-podarit/">Подобрать</a>{nav}</nav>
<a class="favl" href="/izbrannoe/" aria-label="Избранное">{HEART}<i hidden></i></a>
<a class="btn btn-dk sm" href="/chto-podarit/">Подобрать подарок</a>
</div></div></header>
<main>"""

def foot():
    links = "".join(f'<a href="/podborki/{c["slug"]}/">{esc(c["title"])}</a>' for c in COLS[:6])
    return f"""</main>
<footer class="ftr"><div class="wrap ftr-in">
<div><a class="logo" href="/"><span class="logo-d">d</span><span>дизайним</span></a>
<p>Подборки красивых, полезных и иногда смешных вещей для дома. У каждого товара свой номер и ссылка.</p>
<p><a href="{CFG["telegram"]}" rel="noopener">Telegram</a>, <a href="{CFG["vk"]}" rel="noopener">ВКонтакте</a>, <a href="{CFG["dzen"]}" rel="noopener">Дзен</a></p></div>
<div><b>Подборки</b>{links}</div>
<div><b>Сайт</b><a href="/chto-podarit/">Что подарить</a><a href="/katalog/">Все подарки</a><a href="/izbrannoe/">Избранное</a><a href="/komu/mame/">Подарки маме</a><a href="/budzhet/do-1000/">Подарки до 1000 ₽</a><a href="/podarki/">Подарки</a><a href="/dom/">Для дома</a><a href="/o-proekte/">О проекте</a><a href="/konfidencialnost/">Конфиденциальность</a></div>
</div></footer>
</body></html>"""

def fav(ym):
    p = PRODUCTS[ym]
    return f'<button class="fav" type="button" data-fav="{ym}" aria-pressed="false" aria-label="Сохранить: {esc(p["title"])}">{HEART}</button>' if ym in DESC and live(ym) else ""

def card(n, ym, text):
    p = PRODUCTS[ym]
    rating = f'<span class="rt">★ {str(p["rating"]).replace(".", ",")}</span>' if p.get("rating") else ""
    return f"""<li class="pc" id="n{n}">
<a class="pc-img" href="{p["link"]}" rel="sponsored nofollow noopener" target="_blank"><span class="num">{n}</span><img src="{img(p["img"])}" alt="{esc(p["title"])}" width="600" height="600" loading="{"eager" if n <= 3 else "lazy"}"></a>{fav(ym)}
<div class="pc-tx"><h3>{esc(p["title"])}</h3>{f"<p>{esc(text)}</p>" if text else ""}
<div class="pc-meta"><b>{rub(p["price"])}</b>{rating}{f'<span class="ym">Артикул {p["ym"]}</span>' if p["ym"].startswith("YM") else ""}</div>
<a class="btn btn-dk" href="{p["link"]}" rel="sponsored nofollow noopener" target="_blank">Смотреть на Маркете</a></div></li>"""

def cover(c, cls="cov"):
    ims = "".join(f'<img src="{img(PRODUCTS[ym]["img"], "300x400")}" alt="" loading="lazy" width="300" height="300">' for ym, _ in [x for x in c["items"] if live(x[0])][:4])
    return f'<div class="{cls}">{ims}</div>'

def col_card(c):
    prices = [PRODUCTS[ym]["price"] for ym, _ in c["items"] if live(ym)] or [0]
    return f"""<a class="cc" href="/podborki/{c["slug"]}/">{cover(c)}<div class="cc-tx"><span class="cc-tag">{esc(HUBS[c["hub"]][0])}</span>
<h3>{esc(c["title"])}</h3><p>{sum(live(ym) for ym, _ in c["items"])} товаров, от {rub(min(prices))}</p></div></a>"""

def tg_band():
    return f"""<section class="band"><div class="wrap band-in"><div><h2>Новые подборки раньше всех</h2>
<p>В Telegram выходят свежие подборки под ближайшие праздники и просто красивые вещи для дома. Номер на картинке совпадает с номером ссылки.</p></div>
<a class="btn btn-lt" href="{CFG["telegram"]}" rel="noopener">Подписаться в Telegram</a></div></section>"""

PAGES = []

def write(path, content, lastmod=None):
    f = OUT / path.strip("/") / "index.html" if path.endswith("/") else OUT / path.lstrip("/")
    f.parent.mkdir(parents=True, exist_ok=True)
    f.write_text(content, encoding="utf-8")
    if path.endswith("/"):
        PAGES.append((path, lastmod or CHECKED))

# ---------- страницы
def build_collection(c):
    path = f"/podborki/{c['slug']}/"
    prices = [PRODUCTS[ym]["price"] for ym, _ in c["items"] if live(ym)] or [0]
    items_html = "".join(card(i + 1, ym, t) for i, (ym, t) in enumerate(c["items"]) if live(ym))
    item_ld = {"@context": "https://schema.org", "@type": "ItemList", "name": c["title"], "numberOfItems": len(c["items"]),
               "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": PRODUCTS[ym]["title"], "url": PRODUCTS[ym]["link"]} for i, (ym, _) in enumerate(c["items"])]}
    hub_name = HUBS[c["hub"]][0]
    lds = [crumbs_ld([("Главная", "/"), (hub_name, f"/{c['hub']}/"), (c["title"], path)]), item_ld]
    if c["faq"]:
        lds.append(faq_ld(c["faq"]))
    faq = "".join(f"<details><summary>{esc(q)}</summary>{md(a)}</details>" for q, a in c["faq"])
    others = [o for o in COLS if o["slug"] != c["slug"]]
    others.sort(key=lambda o: o["hub"] != c["hub"])
    jump = "".join(f'<a href="#n{i + 1}">{i + 1}</a>' for i in range(len(c["items"])))
    page = head(c["seo_title"], c["description"], path, lds, img(PRODUCTS[c["items"][0][0]]["img"])) + f"""
<div class="wrap"><p class="crumbs"><a href="/">Главная</a> / <a href="/{c['hub']}/">{esc(hub_name)}</a></p></div>
<section class="col-hero"><div class="wrap col-hero-in"><div>
<h1>{esc(c["h1"])}</h1><p class="lead">{esc(c["lead"])}</p>
<ul class="facts"><li><b>{sum(live(ym) for ym, _ in c["items"])}</b> товаров</li><li>от <b>{rub(min(prices))}</b></li><li>цены на <b>{ru_date(CHECKED)}</b></li></ul>
<p class="hint">Номер на картинке совпадает с номером в нашем Telegram-посте. Можно перейти по кнопке или вбить артикул YM в поиск Маркета.</p></div>
{cover(c, "cov big")}</div></section>
<nav class="jump wrap" aria-label="Номера товаров">{jump}</nav>
<section><div class="wrap"><ol class="pcs">{items_html}</ol></div></section>
<section class="txt"><div class="wrap prose">{md(c["body"])}</div></section>
{f'<section><div class="wrap"><h2>Частые вопросы</h2><div class="faq">{faq}</div></div></section>' if faq else ""}
{tg_band()}
<section><div class="wrap"><h2>Ещё подборки</h2><div class="ccs">{"".join(col_card(o) for o in others[:3])}</div></div></section>
<section><div class="wrap"><h2>Подарки по разделам</h2>{chips()}</div></section>""" + foot()
    write(path, page, c.get("date"))

def build_hub(key):
    name, desc = HUBS[key]
    path = f"/{key}/"
    cols = [c for c in COLS if c["hub"] == key]
    page = head(f"{name}: подборки товаров с ценами | Дизайним", desc, path, [crumbs_ld([("Главная", "/"), (name, path)])]) + f"""
<div class="wrap"><p class="crumbs"><a href="/">Главная</a> / {esc(name)}</p></div>
<section class="pt"><div class="wrap"><h1>{esc(name)}</h1><p class="lead">{esc(desc)}</p><div class="ccs">{"".join(col_card(c) for c in cols)}</div></div></section>
{tg_band()}""" + foot()
    write(path, page)

def chips():
    out = []
    for t, (name, base) in TYPES.items():
        links = "".join(f'<a href="{sec_path(x)}">{esc(x["name"])}</a>' for x in SECTIONS if x["type"] == t)
        out.append(f'<div class="chip-row"><b>{name}</b>{links}</div>')
    return '<div class="chips">' + "".join(out) + '<div class="chip-row"><b>Не знаете?</b><a class="hot" href="/chto-podarit/">Подобрать подарок</a></div></div>'

def build_section(sec):
    path = sec_path(sec)
    tname = TYPES[sec["type"]][0]
    if sec["type"] == "povod" and not section_products(sec):
        cols = [c for c in COLS if c.get("povod") == sec["key"]]
        grid = f'<div class="ccs">{"".join(col_card(c) for c in cols)}</div>'
        cnt = f"{len(cols)} подборок"
        item_ld = None
    else:
        ps = section_products(sec)
        grid = '<ol class="pcs">' + "".join(card(i + 1, p["ym"], DESC.get(p["ym"], "")) for i, p in enumerate(ps)) + "</ol>"
        cnt = f"{len(ps)} товаров"
        item_ld = {"@context": "https://schema.org", "@type": "ItemList", "name": sec["h1"], "numberOfItems": len(ps),
                   "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": p["title"], "url": p["link"]} for i, p in enumerate(ps)]}
        cols = ([c for c in COLS if sec["key"] in c.get("komu", "").split()] if sec["type"] == "komu" else
                [c for c in COLS if c.get("povod") == sec["key"]] if sec["type"] == "povod" else [])
    lds = [crumbs_ld([("Главная", "/"), (sec["h1"], path)])] + ([item_ld] if item_ld else []) + ([faq_ld(sec["faq"])] if sec["faq"] else [])
    faq = "".join(f"<details><summary>{esc(q)}</summary>{md(a)}</details>" for q, a in sec["faq"])
    related = cols if (sec["type"] != "povod" or item_ld) else []
    page = head(sec["seo_title"], sec["description"], path, lds) + f"""
<div class="wrap"><p class="crumbs"><a href="/">Главная</a> / {esc(tname)}: {esc(sec["name"])}</p></div>
<section class="pt"><div class="wrap"><h1>{esc(sec["h1"])}</h1><p class="lead">{esc(sec["lead"])}</p>
<ul class="facts"><li><b>{cnt}</b></li><li>цены на <b>{ru_date(CHECKED)}</b></li></ul>
<div class="cta"><a class="btn btn-dk" href="/chto-podarit/">Подобрать подарок по интересам</a></div></div></section>
<section><div class="wrap">{grid}</div></section>
{f'<section><div class="wrap"><h2>Готовые подборки</h2><div class="ccs">{"".join(col_card(c) for c in related)}</div></div></section>' if related else ""}
<section class="txt"><div class="wrap prose">{md(sec["body"])}</div></section>
{f'<section><div class="wrap"><h2>Частые вопросы</h2><div class="faq">{faq}</div></div></section>' if faq else ""}
<section><div class="wrap"><h2>Другие разделы</h2>{chips()}</div></section>
{tg_band()}""" + foot()
    write(path, page)

QUIZ_STEPS = [
    ("komu", "Кому дарим?", "radio", [("mame", "Маме"), ("pape", "Папе"), ("zhene", "Жене"), ("muzhu", "Мужу"), ("devushke", "Девушке"), ("podruge", "Подруге"), ("drugu", "Другу"), ("kollegam", "Коллеге"), ("rukovoditelyu", "Руководителю"), ("rebenku", "Ребёнку"), ("sebe", "Себе домой")]),
    ("vozrast", "Сколько ему лет?", "radio", [("k0", "До 3 лет"), ("k3", "3–7 лет"), ("k7", "7–12 лет"), ("k12", "12–17 лет"),
                                              ("do18", "До 18"), ("18", "18–25"), ("25", "25–40"), ("40", "40–60"), ("60", "Больше 60")]),
    ("povod", "Какой повод?", "radio", [("ng", "Новый год"), ("dr", "День рождения"), ("14", "14 февраля"), ("23", "23 февраля"), ("8", "8 марта"), ("uchitel", "День учителя"), ("svadba", "Свадьба или годовщина"), ("novoselye", "Новоселье"), ("yubilej", "Юбилей"), ("prosto", "Просто так")]),
    ("budget", "Сколько готовы потратить?", "radio", [("500", "до 500 ₽"), ("1000", "до 1000 ₽"), ("3000", "до 3000 ₽"), ("10000", "до 10 000 ₽"), ("0", "Не важно")]),
    ("interes", "Что человеку нравится?", "checkbox", [("rybalka", "Рыбалка"), ("turizm", "Походы и природа"), ("dacha", "Дача и сад"), ("tekhnika", "Гаджеты"), ("kukhnya", "Готовить"), ("uyut", "Уют и тепло"), ("otdyh", "Отдых и массаж"), ("rabota", "Работа и учёба"), ("dekor", "Красивый декор"), ("uborka", "Чистота")]),
    ("est", "Что у него уже есть?", "checkbox", [("spinning", "Спиннинг"), ("palatka", "Палатка"), ("mangal", "Мангал"), ("gazonokosilka", "Газонокосилка"), ("kolonka", "Умная колонка"), ("kofe", "Кофемашина"), ("massazher", "Массажёр"), ("aerogril", "Аэрогриль"), ("multivarka", "Мультиварка"), ("uvlazhnitel", "Увлажнитель"), ("pylesos", "Робот-пылесос"), ("zaryadka", "Беспроводная зарядка")]),
]

ADULT = "muzhu zhene devushke drugu podruge kollegam rukovoditelyu sebe"
AGE_FOR = {"k0": "rebenku", "k3": "rebenku", "k7": "rebenku", "k12": "rebenku", "do18": "drugu podruge devushke",
           "18": ADULT, "25": ADULT + " mame pape", "40": ADULT + " mame pape", "60": ADULT + " mame pape"}

def quiz_form():
    steps = []
    total = len(QUIZ_STEPS)
    for k, (key, q, kind, opts) in enumerate(QUIZ_STEPS):
        o = "".join(f'<label class="opt"{(" data-for=" + chr(34) + AGE_FOR[v] + chr(34)) if key == "vozrast" else ""}><input type="{kind}" name="{key}" value="{v}"><span>{esc(t)}</span></label>' for v, t in opts)
        hint = '<p class="q-hint">Можно выбрать несколько или пропустить</p>' if kind == "checkbox" else ""
        last = k == total - 1
        nav = ""
        if kind == "checkbox":
            nav = f'<div class="q-nav"><button class="btn btn-dk" type="{"submit" if last else "button"}" data-next>{"Показать подарки" if last else "Дальше"}</button></div>'
        steps.append(f'<fieldset class="q" data-step="{k}"><legend><span class="q-n">{k + 1} из {total}</span><span class="q-t">{q}</span></legend>{hint}<div class="opts">{o}</div>{nav}</fieldset>')
    return f"""<div class="picker"><div class="prog" aria-hidden="true"><i></i></div>
<form id="quiz" class="quiz" action="#res">{"".join(steps)}<button class="btn btn-dk nojs" type="submit">Показать подарки</button>
<button class="back" type="button" data-back hidden>Назад</button></form>
<div id="res" class="res" aria-live="polite"></div></div>"""

def write_gifts():
    data = [{"ym": p["ym"], "t": p["title"], "d": DESC.get(p["ym"], ""), "p": p["price"], "r": p.get("rating"), "l": p["link"],
             "i": img(p["img"], "300x400"), "k": p.get("komu", []), "n": p.get("interes", []), "v": p.get("vid", "")}
            for p in PRODUCTS.values() if p["ym"] in DESC and not p.get("out")]
    (OUT / "js").mkdir(exist_ok=True)
    (OUT / "js/gifts.js").write_text("window.GIFTS=" + json.dumps(data, ensure_ascii=False) + ";\n", encoding="utf-8")

QUIZ_JS = '<script src="/js/gifts.js" defer></script><script src="/js/quiz.js?v=' + ASSET_V + '" defer></script>'

def build_quiz():
    path = "/chto-podarit/"
    faq = [("Как работает подбор подарка?", "Вы отвечаете на шесть коротких вопросов, а сайт отбирает вещи, которые подходят получателю, укладываются в бюджет и совпадают с его интересами. То, что у человека уже есть, в результат не попадает."),
           ("Откуда товары и цены?", "Товары с Яндекс Маркета с рейтингом от 4,6. Цены указаны на дату проверки, точную цену и наличие показывает Маркет при переходе по ссылке.")]
    page = head("Что подарить: подбор подарка за 30 секунд по бюджету и интересам | Дизайним", "Ответьте на 6 вопросов: кому подарок, повод, бюджет, интересы и что у человека уже есть. Покажем подходящие подарки с ценами и ссылками на Маркет.", path,
                [crumbs_ld([("Главная", "/"), ("Что подарить", path)]), faq_ld(faq)]) + f"""
<section class="hero"><div class="wrap hero-c"><h1>Что подарить?</h1><p class="lead">Шесть вопросов, и мы покажем подарки, которые подходят именно этому человеку и вашему бюджету.</p>
{quiz_form()}</div></section>
<section><div class="wrap"><h2>Или выберите сами</h2>{chips()}</div></section>
<section><div class="wrap"><h2>Частые вопросы</h2><div class="faq">{"".join(f"<details><summary>{esc(q)}</summary><p>{esc(a)}</p></details>" for q, a in faq)}</div></div></section>
{tg_band()}
{QUIZ_JS}""" + foot()
    write(path, page)

def build_index():
    org = {"@context": "https://schema.org", "@type": "WebSite", "name": "Дизайним", "url": URL + "/"}
    faq = [("Как подобрать подарок на сайте?", "Ответьте на шесть вопросов: кому дарите, какой повод, сколько готовы потратить, что человеку нравится и что у него уже есть. Сайт покажет подходящие подарки с ценами и ссылками на Маркет."),
           ("Сколько стоят подарки?", "Есть подарки до 500 рублей и большие подарки до 40 000 рублей. Цены указаны на дату проверки, точная цена видна на Маркете.")]
    page = head("Что подарить: подбор подарка за 30 секунд | Дизайним", "Не знаете, что подарить? Ответьте на 6 вопросов: кому, повод, бюджет, интересы и что уже есть. Покажем подарки с ценами и ссылками на Маркет: маме, папе, подруге, коллегам.", "/", [org, faq_ld(faq)]) + f"""
<section class="hero"><div class="wrap hero-c">
<h1>Не знаете, что подарить?</h1>
<p class="lead">Ответьте на шесть вопросов, и мы подберём подарок под человека и ваш бюджет. Займёт полминуты.</p>
{quiz_form()}</div></section>
{soon_block()}
<section><div class="wrap"><h2>Быстрый выбор</h2>{chips()}<p class="cta"><a class="btn" href="/katalog/">Открыть весь каталог</a></p></div></section>
<section id="podborki"><div class="wrap"><h2>Готовые подборки</h2><div class="ccs">{"".join(col_card(c) for c in COLS)}</div></div></section>
<section><div class="wrap"><h2>Частые вопросы</h2><div class="faq">{"".join(f"<details><summary>{esc(q)}</summary><p>{esc(a)}</p></details>" for q, a in faq)}</div></div></section>
{tg_band()}
{QUIZ_JS}""" + foot()
    write("/", page)

def _nth_sunday(y, m, n):
    from datetime import date, timedelta
    if n > 0:
        d = date(y, m, 1); d += timedelta(days=(6 - d.weekday()) % 7 + 7 * (n - 1))
    else:
        d = date(y, m, 30); d -= timedelta(days=(d.weekday() - 6) % 7)
    return d

def holidays():
    """Ближайшие праздники на два года вперёд: дату и порядок пересчитывает static/js/ui.js, чтобы блок не устаревал между сборками."""
    from datetime import date
    now = _now_ekb().date(); out = []
    for y in (now.year, now.year + 1, now.year + 2):
        out += [(date(y, 1, 1), "novyj-god", "Новый год"), (date(y, 2, 14), "14-fevralya", "14 февраля"), (date(y, 2, 23), "23-fevralya", "23 февраля"), (date(y, 3, 8), "8-marta", "8 марта"),
                (date(y, 10, 5), "den-uchitelya", "День учителя"), (_nth_sunday(y, 10, 3), "den-otca", "День отца"), (_nth_sunday(y, 11, -1), "den-materi", "День матери")]
    have = {x["key"] for x in SECTIONS if x["type"] == "povod"}
    return sorted(h for h in out if h[0] >= now and h[1] in have)[:9]

def soon_block():
    hs = holidays(); cards = ""
    for i, (d, key, name) in enumerate(hs):
        sec = next(x for x in SECTIONS if x["type"] == "povod" and x["key"] == key)
        ps = [p["ym"] for p in section_products(sec)] or [ym for c in COLS if c.get("povod") == key for ym, _ in c["items"] if live(ym)]
        ims = "".join(f'<img src="{img(PRODUCTS[ym]["img"], "300x400")}" alt="" width="120" height="120" loading="lazy">' for ym in ps[:3])
        cards += f'<a class="soon-c" href="{sec_path(sec)}" data-date="{d.isoformat()}"{" hidden" if i > 2 else ""}><span class="soon-d">{ru_date(d.isoformat())}</span><h3>{esc(name)}</h3><div class="soon-i">{ims}</div><span class="soon-m">Смотреть подарки</span></a>'
    return f'<section class="soon"><div class="wrap"><h2>Ближайшие праздники</h2><div class="soon-g" data-soon>{cards}</div></div></section>' if cards else ""

def mini(p):
    return f'''<li class="gift" data-k="{" ".join(p.get("komu", []))}" data-n="{" ".join(p.get("interes", []))}" data-p="{p["price"]}" data-r="{p.get("rating") or 0}">
<a class="gift-img" href="{p["link"]}" rel="sponsored nofollow noopener" target="_blank"><img src="{img(p["img"], "300x400")}" alt="{esc(p["title"])}" width="300" height="300" loading="lazy"></a>{fav(p["ym"])}
<h3>{esc(p["title"])}</h3><div class="pc-meta"><b>{rub(p["price"])}</b>{f'<span class="rt">★ {str(p["rating"]).replace(".", ",")}</span>' if p.get("rating") else ""}</div>
<a class="btn btn-dk" href="{p["link"]}" rel="sponsored nofollow noopener" target="_blank">На Маркет</a></li>'''

def build_catalog():
    path = "/katalog/"
    ps = sorted((p for p in PRODUCTS.values() if p["ym"] in DESC and live(p["ym"])), key=lambda p: (-(p.get("rating") or 0), p["price"]))
    komu = QUIZ_STEPS[0][3]; inter = QUIZ_STEPS[4][3]
    def sel(name, label, opts): return f'<label><span>{label}</span><select data-f="{name}">' + "".join(f'<option value="{v}">{esc(t)}</option>' for v, t in opts) + "</select></label>"
    form = (sel("k", "Кому", [("", "Всем")] + komu) + sel("p", "Бюджет", [("", "Любой"), ("500", "до 500 ₽"), ("1000", "до 1000 ₽"), ("3000", "до 3000 ₽"), ("10000", "до 10 000 ₽")])
            + sel("n", "Что любит", [("", "Всё подряд")] + inter) + sel("s", "Сначала", [("r", "с высоким рейтингом"), ("a", "дешёвые"), ("d", "дорогие")]))
    page = head(f"Каталог подарков: {len(ps)} вещей с ценами и рейтингом | Дизайним", f"{len(ps)} подарков и вещей для дома с ценами и рейтингом. Отберите по получателю, бюджету и интересам, сохраните понравившееся в избранное.", path, [crumbs_ld([("Главная", "/"), ("Каталог подарков", path)])]) + f"""
<div class="wrap"><p class="crumbs"><a href="/">Главная</a> / Все подарки</p></div>
<section class="pt"><div class="wrap"><h1>Все подарки</h1><p class="lead">Выберите, кому дарите и сколько готовы потратить. Сердечко сохраняет вещь в избранное, список потом можно отправить близким.</p>
<div class="flt" data-catalog>{form}<p class="flt-n" aria-live="polite">{len(ps)} вещей, цены на {ru_date(CHECKED)}</p></div>
<ol class="gifts cat">{"".join(mini(p) for p in ps)}</ol>
<div class="cat-0" hidden><h3>Под такие условия ничего не нашлось</h3><p>Поднимите бюджет или уберите одно из условий.</p></div>
<p class="cat-m" hidden><button class="btn" type="button" data-more>Показать ещё</button></p></div></section>
<section><div class="wrap"><h2>Готовые подборки</h2><div class="ccs">{"".join(col_card(c) for c in COLS[:3])}</div></div></section>
{tg_band()}""" + foot()
    write(path, page)
    fv = head("Избранное | Дизайним", "Вещи, которые вы сохранили.", "/izbrannoe/").replace("</title>", '</title>\n<meta name="robots" content="noindex">', 1) + f"""
<section class="pt"><div class="wrap" data-favs><h1>Избранное</h1><p class="lead" data-lead>Список хранится в этом браузере. Отправьте ссылку близким, и они увидят, что вам нравится.</p>
<div class="cta" data-acts hidden><button class="btn btn-dk" type="button" data-share>Скопировать ссылку на список</button><button class="btn" type="button" data-clear>Очистить</button></div>
<ol class="gifts cat"></ol>
<div class="cat-0"><h3>Здесь пока пусто</h3><p>Нажмите на сердечко у любой вещи, и она появится в списке.</p><p><a class="btn btn-dk" href="/katalog/">Посмотреть подарки</a></p></div></div></section>
<script src="/js/gifts.js" defer></script>""" + foot()
    write("/izbrannoe/index.html", fv)

def build_static_pages():
    about = head("О проекте Дизайним", "Кто собирает подборки Дизайним, как выбираются товары и откуда берутся цены.", "/o-proekte/") + f"""
<div class="wrap"><p class="crumbs"><a href="/">Главная</a> / О проекте</p></div>
<section class="pt"><div class="wrap prose"><h1>О проекте</h1>
<p>Дизайним собирает подборки вещей для дома и подарков. Мы выбираем товары с хорошим рейтингом и отзывами, проверяем, что их можно заказать, и раскладываем по поводам: подарки коллегам, родителям, на Тайного Санту, декор и всё для уборки.</p>
<p>У каждого товара в подборке свой номер. Он совпадает с номером на картинке в нашем <a href="{CFG["telegram"]}" rel="noopener">Telegram-канале</a> и во <a href="{CFG["vk"]}" rel="noopener">ВКонтакте</a>, поэтому понравившуюся вещь легко найти.</p>
<h2>Откуда цены?</h2><p>Цены и рейтинги мы записываем в день проверки подборки, дата указана на каждой странице. Маркетплейс может менять цену в любой момент, поэтому точную цену и наличие показывает страница товара при переходе по ссылке.</p>
</div></section>""" + foot()
    write("/o-proekte/", about)
    conf = head("Конфиденциальность | Дизайним", "Какие данные собирает сайт Дизайним.", "/konfidencialnost/") + """
<section class="pt"><div class="wrap prose"><h1>Конфиденциальность</h1>
<p>На сайте нет регистрации и форм, мы не собираем имена, телефоны и адреса.</p>
<p>Для статистики посещений сайт использует Яндекс Метрику. Она сохраняет файлы cookie и обезличенно учитывает просмотры страниц. Отключить cookie можно в настройках браузера.</p>
<p>При переходе по ссылке на товар вы попадаете на сайт маркетплейса, где действуют его собственные правила обработки данных.</p>
</div></section>""" + foot()
    write("/konfidencialnost/", conf)
    nf = head("Страница не найдена | Дизайним", "Такой страницы нет.", "/404.html") + f"""
<section class="pt"><div class="wrap"><h1>Такой страницы нет</h1><p class="lead">Возможно, подборку переименовали. Свежие подборки на главной.</p><p><a class="btn btn-dk" href="/">На главную</a></p></div></section>""" + foot()
    write("/404.html", nf)

def build_assets():
    shutil.copytree(ROOT / "static", OUT, dirs_exist_ok=True)
    if CFG.get("metrika_id"):
        mid = CFG["metrika_id"]
        (OUT / "js").mkdir(exist_ok=True)
        (OUT / "js/m.js").write_text(
            "(function(m,e,t,r,i,k,a){m[i]=m[i]||function(){(m[i].a=m[i].a||[]).push(arguments)};m[i].l=1*new Date();"
            "for(var j=0;j<document.scripts.length;j++){if(document.scripts[j].src===r){return;}}"
            "k=e.createElement(t),a=e.getElementsByTagName(t)[0],k.async=1,k.src=r,a.parentNode.insertBefore(k,a)})"
            f"(window,document,'script','https://mc.yandex.ru/metrika/tag.js?id={mid}','ym');"
            f"ym({mid},'init',{{ssr:true,webvisor:true,clickmap:true,accurateTrackBounce:true,trackLinks:true}});\n", encoding="utf-8")
    key = CFG.get("indexnow_key")
    if key:
        (OUT / f"{key}.txt").write_text(key, encoding="utf-8")
    (OUT / "robots.txt").write_text(f"User-agent: *\nDisallow: /404.html\n\nSitemap: {URL}/sitemap.xml\n", encoding="utf-8")
    sm = "".join(f"<url><loc>{URL}{p}</loc><lastmod>{d}</lastmod></url>" for p, d in PAGES)
    (OUT / "next_publish.txt").write_text((PENDING[0] if PENDING else "") + "\n", encoding="utf-8")
    (OUT / "sitemap.xml").write_text(f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{sm}</urlset>\n', encoding="utf-8")
    lines = ["# Дизайним", "", "> Подборки товаров для дома и подарков с ценами и ссылками на Яндекс Маркет.", "", "## Подборки"]
    lines += [f"- [{c['title']}]({URL}/podborki/{c['slug']}/): {c['description']}" for c in COLS]
    (OUT / "llms.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")

def checks():
    bad = []
    for f in OUT.rglob("*.html"):
        t = f.read_text(encoding="utf-8")
        if "\u2014" in t:
            bad.append(f"{f.relative_to(OUT)}: длинное тире")
        if re.search(r"<script(?![^>]*(src=|application/ld\+json))", t):
            bad.append(f"{f.relative_to(OUT)}: встроенный скрипт (CSP его заблокирует)")
        if ' style="' in t:
            bad.append(f"{f.relative_to(OUT)}: встроенный стиль (CSP его заблокирует)")
    if bad:
        sys.exit("ОШИБКИ:\n" + "\n".join(bad))

if __name__ == "__main__":
    if OUT.exists():
        shutil.rmtree(OUT)
    OUT.mkdir(parents=True)
    for c in COLS:
        build_collection(c)
    for k in HUBS:
        build_hub(k)
    for sec in SECTIONS:
        build_section(sec)
    write_gifts()
    build_quiz()
    build_index()
    build_catalog()
    build_static_pages()
    build_assets()
    checks()
    print(f"Собрано: {len(PAGES)} страниц, {len(COLS)} подборок, {sum(len(c['items']) for c in COLS)} товаров")
