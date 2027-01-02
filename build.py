#!/usr/bin/env python3
"""Генератор сайта dizainimhome.ru: подборки товаров для дома и подарков.

Подборки лежат в content/podborki/*.md (шапка + список товаров + текст + FAQ),
товары в data/products.json (ключ: уникальный артикул YM). Сборка: python3 build.py [--out dist].
Проверки в конце сборки останавливают выкладку, если что-то сломано."""
import html, json, re, shutil, sys, hashlib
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
    "muzhchinam": ("Мужчинам", "Подборки для мужчин: баня, машина, рыбалка, мангал, кухня, спорт и смешные находки. С ценами и рейтингом."),
}

def ver(rel):
    """Адрес файла из static с меткой содержимого: при правке браузер берёт свежую версию."""
    import hashlib
    return "/" + rel + "?v=" + hashlib.md5((ROOT / "static" / rel).read_bytes()).hexdigest()[:8]

ICONS = {
    "home": '<path d="M4 11.5 12 5l8 6.5V20h-5.5v-5h-5v5H4z"/>',
    "gift": '<path d="M4 12h16v8H4zM3 8h18v4H3zM12 8v12M12 8C9 8 7.500 6.800 7.500 5.300 7.500 3 11 3 12 8zM12 8c3 0 4.500-1.200 4.500-2.700C16.500 3 13 3 12 8z"/>',
    "santa": '<path d="M4 17c1-7 4.500-11 9-11 3 0 5 1.500 6 4l-3 .5M4 17h14.500M4 17v3h14.500v-3M18 12.500a1.800 1.800 0 1 0 0-.1"/>',
    "heart": '<path d="M12 20S4 15 4 9.300C4 6.700 6 5 8.200 5 10 5 11.300 6 12 7.300 12.700 6 14 5 15.800 5 18 5 20 6.700 20 9.300 20 15 12 20 12 20z"/>',
    "search": '<circle cx="11" cy="11" r="6.500"/><path d="m16 16 4.500 4.500"/>',
    "grid": '<path d="M4 4h7v7H4zM13 4h7v7h-7zM4 13h7v7H4zM13 13h7v7h-7z"/>',
    "share": '<path d="M12 15V4M8 7.500 12 4l4 3.500M5 12v8h14v-8"/>',
}
def ic(name):
    return f'<svg class="ic" viewBox="0 0 24 24" aria-hidden="true">{ICONS[name]}</svg>'

def md(text):
    """Markdown в HTML. Ссылка на подборку, которая ещё не вышла, остаётся просто текстом и включится сама в день выхода."""
    import markdown
    h = markdown.markdown(text, extensions=["tables"])
    return re.sub(r'<a href="/podborki/([a-z0-9-]+)/(?:#[^"]*)?">(.*?)</a>', lambda m: m[2] if m[1] in HIDDEN else m[0], h)

def rub(n):
    return f"{n:,}".replace(",", "\u00a0") + "\u00a0₽"

def plural(n, a="товар", b="товара", c="товаров"):
    d, h = n % 10, n % 100
    return a if d == 1 and h != 11 else b if 1 < d < 5 and not 11 < h < 15 else c

def goods(n, bold=False):
    return (f"<b>{n}</b>" if bold else str(n)) + " " + plural(n)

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
    body, _, tov = body.partition("<!--TOVARY-->")
    # свои товары раздела: «### для кого», строка-пояснение, «- YM… | свой текст именно для этого раздела»
    groups = []
    for part in re.split(r"(?m)^### ", tov.strip())[1:]:
        ls = part.strip().split("\n")
        groups.append((ls[0].strip(), " ".join(l.strip() for l in ls[1:] if l.strip() and not l.startswith("- ")),
                       [tuple(x.strip() for x in l[2:].split("|", 1)) for l in ls[1:] if l.startswith("- ")]))
    meta["groups"] = groups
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
HIDDEN = {c["slug"] for c in _ALL_COLS if not _due(c)}
# порядок по времени выхода: женские подборки выходят вечером, мужские днём, поэтому в списках они чередуются
COLS = sorted((c for c in _ALL_COLS if _due(c)), key=lambda c: (c.get("publish_at") or c.get("date", ""), c["slug"]), reverse=True)
HUB_TXT = {p.stem[4:]: parse_section(p) for p in (ROOT / "content").glob("hub-*.md")}  # свой текст у страницы раздела /<ключ>/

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

# Типичные подарки, которые есть везде: в разделах, рейлах, опроснике и Тайном Санте идут последними. Поле neob:1 у товара поднимает его наверх.
TYPICAL = {"kruzhka", "svecha", "pled", "tekstil-kuhnya", "doska", "chaj", "termokruzhka", "organaizer", "podstavka", "kosmetichka", "butylka", "ezhednevnik", "lampa", "zaryadka", "chasy", "hranenie-kuhnya", "uborka-inventar"}
def wow(p):
    return 0 if p.get("neob") else 2 if p.get("vid") in TYPICAL else 1

def mixkey(sec, p):
    """Порядок в разделе: сначала вещи, которые подходят именно этому человеку (меньше адресатов), внутри свой порядок у каждого раздела,
    чтобы разделы не начинались с одних и тех же товаров. Слабый рейтинг уходит вниз."""
    import hashlib
    h = int(hashlib.md5((sec["key"] + p["ym"]).encode()).hexdigest()[:6], 16)
    return ((p.get("rating") or 4.6) < 4.6, wow(p), len(p.get("komu", [])) // 2 if sec["type"] == "komu" else 0, h)

REST = 8  # сколько общих карточек добавить к своим товарам раздела: чем их меньше, тем меньше разделы повторяют друг друга

def section_products(sec):
    """Раздел со своими товарами (<!--TOVARY-->): сначала они, потом немного общих. Остальные лежат в каталоге."""
    own = [PRODUCTS[ym] for _, _, its in sec.get("groups", []) for ym, _ in its if live(ym)]
    if not own:
        return section_all(sec)[:int(sec.get("maks", 999))]  # «maks: 24» в шапке: больше карточек раздел не показывает, остальные в каталоге
    ids, vids = {p["ym"] for p in own}, {p.get("vid") for p in own}
    return own + cap_kinds([p for p in section_all(sec) if p["ym"] not in ids and p.get("vid") not in vids], 1)[:REST]

def section_all(sec):
    ps = [p for p in PRODUCTS.values() if p["ym"] in DESC and not p.get("out")]
    if sec["type"] == "komu":
        ps = [p for p in ps if sec["key"] in p.get("komu", [])]
        ps = sorted(ps, key=lambda p: mixkey(sec, p))
        out = cap_kinds(ps, 2)
        return out if len(out) >= 8 else cap_kinds(ps, 8)
    if sec["type"] == "povod":
        # повод без своих подборок: товары по получателям (komu:) и интересам (interes:) из шапки раздела
        komu, inter = sec.get("komu", "").split(), sec.get("interes", "").split()
        if not komu and not inter:
            return []
        ps = [p for p in ps if (not komu or set(komu) & set(p.get("komu", []))) and (not inter or set(inter) & set(p.get("interes", [])))
              and p.get("vid") not in ("igrushki", "himiya")]
        ps = sorted(ps, key=lambda p: mixkey(sec, p))
        out = cap_kinds(ps, 2)
        return out if len(out) >= 8 else cap_kinds(ps, 4)
    if sec["type"] == "budzhet":
        lo, hi = BUDGET_MIN[sec["key"]], int(sec["max"])
        ps = [p for p in ps if lo < p["price"] <= hi and p.get("komu") != ["sebe"]]
        return cap_kinds(sorted(ps, key=lambda p: mixkey(sec, p)), 3)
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

NAV = [("/chto-podarit/", "Подбор подарка"), ("/tajnyj-santa/", "Тайный Санта"), ("/vishlist/", "Вишлист"), ("/podborki/", "Подборки"), ("/katalog/", "Каталог")]
TABS = [("/", "home", "Главная"), ("/chto-podarit/", "gift", "Подбор"), ("/katalog/", "grid", "Каталог"), ("/tajnyj-santa/", "santa", "Санта"), ("/vishlist/", "heart", "Вишлист")]
BADGE = '<i class="cnt" data-count hidden></i>'
OG_DEFAULT = "/img/og/main.jpg"

ver_ = ver
def metrika_js():
    """Счётчик Метрики. Браузер с отметкой «это я» (dz_ya в localStorage) счётчик не загружает.
    Ставит отметку адрес /#eto-ya или кнопка на странице «Конфиденциальность», снимает /#eto-ne-ya."""
    mid = CFG["metrika_id"]
    return (ROOT / "static/js/ya.js").read_text(encoding="utf-8") + (
        "if(!window.DZ_YA){(function(m,e,t,r,i,k,a){m[i]=m[i]||function(){(m[i].a=m[i].a||[]).push(arguments)};m[i].l=1*new Date();"
        "for(var j=0;j<document.scripts.length;j++){if(document.scripts[j].src===r){return;}}"
        "k=e.createElement(t),a=e.getElementsByTagName(t)[0],k.async=1,k.src=r,a.parentNode.insertBefore(k,a)})"
        f"(window,document,'script','https://mc.yandex.ru/metrika/tag.js?id={mid}','ym');"
        f"ym({mid},'init',{{defer:true,webvisor:true,clickmap:true,accurateTrackBounce:true,trackLinks:true}});"
        f"ym({mid},'hit',location.origin+location.pathname+location.search);}}\n")
def head(title, desc, path, lds=(), og_img=""):
    ver = f'<meta name="yandex-verification" content="{CFG["yandex_verification"]}">' if CFG.get("yandex_verification") else ""
    if CFG.get("google_verification"): ver += f'<meta name="google-site-verification" content="{CFG["google_verification"]}">'
    if CFG.get("zen_verification"): ver += f'<meta name="zen-verification" content="{CFG["zen_verification"]}">'
    if CFG.get("pinterest_verification"): ver += f'<meta name="p:domain_verify" content="{CFG["pinterest_verification"]}">'
    metrika = '<script src="/js/m.js?v=' + hashlib.md5(metrika_js().encode()).hexdigest()[:8] + '" defer></script>' if CFG.get("metrika_id") else ""
    og_img = og_img or OG_DEFAULT
    if og_img.startswith("/"):
        og = f'<meta property="og:image" content="{URL}{og_img}"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630"><meta name="twitter:card" content="summary_large_image">'
    else:
        og = f'<meta property="og:image" content="{og_img}">'
    nav = "".join(f'<a href="{h}"{" aria-current=page" if path.startswith(h) else ""}>{t}{BADGE if h == "/vishlist/" else ""}</a>' for h, t in NAV)
    return f"""<!DOCTYPE html>
<html lang="ru"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{esc(title)}</title>
<meta name="description" content="{esc(desc)}">
<link rel="canonical" href="{URL}{path}">
<meta property="og:type" content="website"><meta property="og:title" content="{esc(title)}"><meta property="og:description" content="{esc(desc)}"><meta property="og:url" content="{URL}{path}"><meta property="og:site_name" content="Дизайним">{og}
<link rel="icon" href="/favicon.svg" type="image/svg+xml"><link rel="icon" href="/favicon-120.png" sizes="120x120" type="image/png"><link rel="apple-touch-icon" href="/apple-touch-icon.png"><link rel="manifest" href="/site.webmanifest"><meta name="theme-color" content="#ffffff">
<link rel="alternate" type="application/rss+xml" title="Дизайним: новые подборки" href="/rss.xml">
<link rel="preload" href="/fonts/inter-cyrillic-400.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="{ver_("css/style.css")}">{ver}{metrika}<script src="{ver_("js/app.js")}" defer></script>
{"".join(jsonld(x) for x in lds)}
</head><body>
<header class="hdr"><div class="wrap"><div class="bar">
<a class="logo" href="/"><span class="logo-d">d</span><span>дизайним</span></a>
<nav class="nav">{nav}</nav>
<a class="hb" href="/katalog/#poisk" aria-label="Поиск по каталогу">{ic("search")}</a>
</div></div></header>
<main>"""

TABBAR = "".join(f'<a href="{h}">{ic(i)}<span>{t}</span>{BADGE if h == "/vishlist/" else ""}</a>' for h, i, t in TABS)
def foot(note=""):
    links = "".join(f'<a href="/podborki/{c["slug"]}/">{esc(c["title"])}</a>' for c in COLS[:6])
    return f"""</main>
<footer class="ftr"><div class="wrap ftr-in">
<div><a class="logo" href="/"><span class="logo-d">d</span><span>дизайним</span></a>
<p>Подборки красивых, полезных и иногда смешных вещей для дома. Плюс бесплатные инструменты: подбор подарка, Тайный Санта и вишлист.</p>
<p><a href="{CFG["telegram"]}" rel="noopener">Telegram</a>, <a href="{CFG["vk"]}" rel="noopener">ВКонтакте</a>, <a href="{CFG["dzen"]}" rel="noopener">Дзен</a></p>{note}</div>
<div><b>Подборки</b>{links}</div>
<div><b>Инструменты</b><a href="/chto-podarit/">Подобрать подарок</a><a href="/tajnyj-santa/">Тайный Санта онлайн</a><a href="/vishlist/">Создать вишлист</a><a href="/priglashenie/">Приглашение на праздник</a><a href="/razmer-kolca/">Размер кольца</a><a href="/razmery-odezhdy/">Размеры одежды</a><a href="/godovshchiny-svadby/">Годовщины свадьбы</a><a href="/podarochnyj-sertifikat/">Подарочный сертификат</a><a href="/pozdravleniya/">Поздравления</a><a href="/remont/">Калькуляторы ремонта</a><a href="/katalog/">Каталог</a></div>
<div><b>Разделы</b><a href="/podborki/">Все подборки</a><a href="/stati/">Статьи</a><a href="/komu/">Кому подарок</a><a href="/povod/">По поводу</a><a href="/budzhet/">По бюджету</a><a href="/dom/">Для дома</a><a href="/muzhchinam/">Мужчинам</a><a href="/o-proekte/">О проекте</a><a href="/konfidencialnost/">Конфиденциальность</a></div>
</div></footer>
<nav class="tabs" aria-label="Разделы сайта">{TABBAR}</nav>
</body></html>"""

def card(n, ym, text):
    p = PRODUCTS[ym]
    rating = f'<span class="rt">★ {str(p["rating"]).replace(".", ",")}</span>' if p.get("rating") else ""
    return f"""<li class="pc" id="n{n}" data-ym="{ym}">
<a class="pc-img" href="{p["link"]}" rel="sponsored nofollow noopener" target="_blank"><span class="num">{n}</span><img src="{img(p["img"])}" alt="{esc(p["title"])}" width="600" height="800" loading="{"eager" if n <= 3 else "lazy"}"></a>
<div class="pc-tx"><h3>{esc(p["title"])}</h3>{f"<p>{esc(text)}</p>" if text else ""}
<div class="pc-meta"><b>{rub(p["price"])}</b>{rating}{f'<span class="ym">Артикул {p["ym"]}</span>' if p["ym"].startswith("YM") else ""}</div>
<div class="pc-act"><a class="btn btn-dk" href="{p["link"]}" rel="sponsored nofollow noopener" target="_blank">На Маркет</a></div></div></li>"""

def cover(c, cls="cov"):
    if c.get("cover"):  # своя обложка: <адрес>.webp для страницы и <адрес>-k.webp для карточки
        if "big" in cls:
            return f'<div class="{cls} own"><img src="{c["cover"]}.webp" alt="{esc(c.get("cover_alt", c["title"]))}" width="900" height="1125"></div>'
        return f'<div class="{cls} own"><img src="{c["cover"]}-k.webp" alt="" loading="lazy" width="640" height="640"></div>'
    ims = "".join(f'<img src="{img(PRODUCTS[ym]["img"], "300x400")}" alt="" loading="lazy" width="300" height="300">' for ym, _ in [x for x in c["items"] if live(x[0])][:4])
    return f'<div class="{cls}">{ims}</div>'

def col_card(c):
    prices = [PRODUCTS[ym]["price"] for ym, _ in c["items"] if live(ym)] or [0]
    return f"""<a class="cc" href="/podborki/{c["slug"]}/">{cover(c)}<div class="cc-tx"><span class="cc-tag">{esc(HUBS[c["hub"]][0])}</span>
<h3>{esc(c["title"])}</h3><p>{goods(sum(live(ym) for ym, _ in c["items"]))}, от {rub(min(prices))}</p></div></a>"""

def tg_band(men=False):
    if men:  # мужские страницы зовут в мужской канал
        return f"""<section class="band"><div class="wrap band-in"><div><h2>Мужские подборки раньше всех</h2>
<p>В Telegram-канале «Мужицкое Логово» новая подборка каждый день: баня, машина, кухня и вещи, над которыми смешно.</p></div>
<a class="btn btn-lt" href="{CFG["telegram_men"]}" rel="noopener">Подписаться в Telegram</a></div></section>"""
    return f"""<section class="band"><div class="wrap band-in"><div><h2>Новые подборки раньше всех</h2>
<p>В Telegram выходят свежие подборки под ближайшие праздники и просто красивые вещи для дома. </p></div>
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
    item_ld = {"@context": "https://schema.org", "@type": "ItemList", "name": c["title"], "numberOfItems": sum(live(ym) for ym, _ in c["items"]),
               "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": PRODUCTS[ym]["title"], "url": f"{URL}{path}#n{n}"} for i, (n, ym) in enumerate((n, y) for n, (y, _) in enumerate(c["items"], 1) if live(y))]}
    hub_name = HUBS[c["hub"]][0]
    lds = [crumbs_ld([("Главная", "/"), (hub_name, f"/{c['hub']}/"), (c["title"], path)]), item_ld]
    if c["faq"]:
        lds.append(faq_ld(c["faq"]))
    faq = "".join(f"<details><summary>{esc(q)}</summary>{md(a)}</details>" for q, a in c["faq"])
    others = [o for o in COLS if o["slug"] != c["slug"]]
    others.sort(key=lambda o: o["hub"] != c["hub"])
    jump = "".join(f'<a href="#n{i + 1}">{i + 1}</a>' for i, (ym, _) in enumerate(c["items"]) if live(ym))
    page = head(c["seo_title"], c["description"], path, lds, c.get("og") or img(PRODUCTS[next((y for y, _ in c["items"] if live(y)), c["items"][0][0])]["img"], "orig")) + f"""
<div class="wrap"><p class="crumbs"><a href="/">Главная</a> / <a href="/{c['hub']}/">{esc(hub_name)}</a></p></div>
<section class="col-hero"><div class="wrap col-hero-in"><div>
<h1>{esc(c["h1"])}</h1><p class="lead">{esc(c["lead"])}</p>
<ul class="facts"><li>{goods(sum(live(ym) for ym, _ in c["items"]), True)}</li><li>от <b>{rub(min(prices))}</b></li><li>цены на <b>{ru_date(prices_day(c))}</b></li></ul>
<div class="cta"><button class="btn" type="button" data-share hidden>{ic("share")}Поделиться</button></div>
<p class="hint">Нажмите на сердечко, чтобы сохранить вещь в <a href="/vishlist/">вишлист</a>. Товар можно открыть кнопкой или найти по артикулу YM в поиске Маркета.</p></div>
{cover(c, "cov big")}</div></section>
<nav class="jump wrap" aria-label="Номера товаров">{jump}</nav>
<section><div class="wrap"><ol class="pcs">{items_html}</ol></div></section>
<section class="txt"><div class="wrap prose">{md(c["body"])}</div></section>
{f'<section><div class="wrap"><h2>Частые вопросы</h2><div class="faq">{faq}</div></div></section>' if faq else ""}
{tg_band(c.get("cover", "").startswith("/img/men/"))}
<section><div class="wrap"><h2>Ещё подборки</h2><div class="ccs">{"".join(col_card(o) for o in others[:3])}</div></div></section>
<section><div class="wrap"><h2>Подарки по разделам</h2>{chips()}</div></section>""" + foot()
    write(path, page, c.get("date"))

def prices_day(c):
    """Дата цен на странице: самая старая проверка среди её товаров, но не раньше общей."""
    return max(CHECKED, min((PRODUCTS[y].get("checked") or CHECKED for y, _ in c["items"] if live(y)), default=CHECKED))

MEN = {"muzhu", "pape", "drugu"}
def for_men(c):
    who = set(c.get("komu", "").split())
    return bool(who & MEN) and who <= MEN | {"kollegam", "rukovoditelyu"}

def build_hub(key):
    name, desc = HUBS[key]
    path = f"/{key}/"
    if key in HUB_TXT:  # раздел со своим текстом: content/hub-<ключ>.md
        x = HUB_TXT[key]
        cols = [c for c in COLS if c["hub"] == key or (key == "muzhchinam" and for_men(c))]
        lds = [crumbs_ld([("Главная", "/"), (name, path)])] + ([faq_ld(x["faq"])] if x["faq"] else [])
        faq = "".join(f"<details><summary>{esc(q)}</summary>{md(a)}</details>" for q, a in x["faq"])
        rm = f'<section><div class="wrap"><h2>Посчитать материалы для ремонта</h2><div class="mini m4">{rm_links()}</div></div></section>\n' if key == "dom" else ""
        write(path, head(x["seo_title"], x["description"], path, lds) + f"""
<div class="wrap"><p class="crumbs"><a href="/">Главная</a> / {esc(name)}</p></div>
<section class="pt"><div class="wrap"><h1>{esc(x["h1"])}</h1><p class="lead">{esc(x["lead"])}</p><div class="ccs{" ccs-m" if key == "muzhchinam" else ""}">{"".join(col_card(c) for c in cols)}</div></div></section>
{rm}<section class="txt"><div class="wrap prose">{md(x["body"])}</div></section>
{f'<section><div class="wrap"><h2>Частые вопросы</h2><div class="faq">{faq}</div></div></section>' if faq else ""}
<section><div class="wrap"><h2>Подарки по разделам</h2>{chips()}</div></section>
{tg_band(key == "muzhchinam")}""" + foot(), max((c.get("date", CHECKED) for c in cols), default=CHECKED))
        return
    cols = [c for c in COLS if c["hub"] == key]
    page = head(f"{name}: подборки товаров с ценами | Дизайним", desc, path, [crumbs_ld([("Главная", "/"), (name, path)])]) + f"""
<div class="wrap"><p class="crumbs"><a href="/">Главная</a> / {esc(name)}</p></div>
<section class="pt"><div class="wrap"><h1>{esc(name)}</h1><p class="lead">{esc(desc)}</p><div class="ccs">{"".join(col_card(c) for c in cols)}</div></div></section>
{f'<section><div class="wrap"><h2>Посчитать материалы для ремонта</h2><div class="mini m4">{rm_links()}</div></div></section>' if key == "dom" else ""}
{tg_band()}""" + foot()
    write(path, page)

def chips(only=""):
    out = []
    for t, (name, base) in TYPES.items():
        if only and t != only:
            continue
        links = "".join(f'<a href="{sec_path(x)}">{esc(x["name"])}</a>' for x in SECTIONS if x["type"] == t)
        if t == "komu" and "muzhchinam" in HUB_TXT:
            links += '<a href="/muzhchinam/">Мужчине</a>'
        out.append(f'<div class="chip-row">{"" if only else f"<b>{name}</b>"}{links}</div>')
    if only:
        return '<div class="chips">' + "".join(out) + "</div>"
    return '<div class="chips">' + "".join(out) + '<div class="chip-row"><b>Не знаете?</b><a class="hot" href="/chto-podarit/">Подобрать подарок</a></div></div>'

def build_section(sec):
    """В шапке раздела можно указать «glavnaya: slug | текст кнопки»: эта подборка встанет первой, кнопка вверху поведёт на неё."""
    main_slug, _, main_text = (x.strip() for x in sec.get("glavnaya", "").partition("|"))
    path = sec_path(sec)
    tname = TYPES[sec["type"]][0]
    if sec["type"] == "povod" and not section_products(sec):
        cols = sorted((c for c in COLS if c.get("povod") == sec["key"]), key=lambda c: c["slug"] != main_slug)
        grid = f'<div class="ccs">{"".join(col_card(c) for c in cols)}</div>'
        cnt = f"{len(cols)} {plural(len(cols), 'подборка', 'подборки', 'подборок')}"
        item_ld = None
    else:
        ps = section_products(sec)
        grid = '<ol class="pcs">' + "".join(card(i + 1, p["ym"], DESC.get(p["ym"], "")) for i, p in enumerate(ps)) + "</ol>"
        if sec.get("maks") and not sec.get("groups"):
            q = f'?do={sec["max"]}' if sec["type"] == "budzhet" else f'?komu={sec["komu"]}' if len(sec.get("komu", "").split()) == 1 else ""
            grid += f'<div class="prose"><p>Здесь самое интересное. Остальные вещи лежат в <a href="/katalog/{q}">каталоге с фильтрами</a>.</p></div>'
        if sec.get("groups"):
            n, out = 0, []
            for title, note, its in sec["groups"]:
                its = [(ym, t) for ym, t in its if live(ym)]
                if its:
                    out.append(f'<div class="prose"><h2>{esc(title)}</h2>{md(note)}</div><ol class="pcs" start="{n + 1}">' + "".join(card(n + i + 1, ym, t) for i, (ym, t) in enumerate(its)) + "</ol>")
                    n += len(its)
            more = f'Все подходящие вещи с фильтром по цене лежат в [каталоге](/katalog/?komu={sec["key"]}).' if sec["type"] == "komu" else "Остальные вещи с фильтром по цене лежат в [каталоге](/katalog/)."
            out.append(f'<div class="prose"><h2>Ещё варианты</h2>{md(more)}</div><ol class="pcs" start="{n + 1}">' + "".join(card(n + i + 1, p["ym"], DESC.get(p["ym"], "")) for i, p in enumerate(ps[n:])) + "</ol>")
            grid = '</div></section><section><div class="wrap">'.join(out)
        cnt = goods(len(ps))
        item_ld = {"@context": "https://schema.org", "@type": "ItemList", "name": sec["h1"], "numberOfItems": len(ps),
                   "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": p["title"], "url": f"{URL}{path}#n{i + 1}"} for i, p in enumerate(ps)]}
        cols = ([c for c in COLS if sec["key"] in c.get("komu", "").split()] if sec["type"] == "komu" else
                [c for c in COLS if c.get("povod") == sec["key"]] if sec["type"] == "povod" else [])
    lds = [crumbs_ld([("Главная", "/"), (HUBTYPE[sec["type"]][0], TYPES[sec["type"]][1]), (sec["h1"], path)])] + ([item_ld] if item_ld else []) + ([faq_ld(sec["faq"])] if sec["faq"] else [])
    faq = "".join(f"<details><summary>{esc(q)}</summary>{md(a)}</details>" for q, a in sec["faq"])
    related = cols if (sec["type"] != "povod" or item_ld) else []
    # «tovary: YM1 YM2 | заголовок»: товары с кнопкой «На Маркет» сразу под шапкой раздела («да» Даниила 28.12.2026)
    picks, _, picks_h = (x.strip() for x in sec.get("tovary", "").partition("|"))
    picks = [ym for ym in picks.split() if live(ym)]
    goods_top = (f'<section><div class="wrap"><h2>{esc(picks_h)}</h2><ol class="pcs">{"".join(card(i + 1, ym, DESC.get(ym, "")) for i, ym in enumerate(picks))}</ol></div></section>'
                 if picks else "")
    page = head(sec["seo_title"], sec["description"], path, lds) + f"""
<div class="wrap"><p class="crumbs"><a href="/">Главная</a> / <a href="{TYPES[sec["type"]][1]}">{esc(HUBTYPE[sec["type"]][0])}</a> / {esc(sec["name"])}</p></div>
<section class="pt"><div class="wrap"><h1>{esc(sec["h1"])}</h1><p class="lead">{esc(sec["lead"])}</p>
<ul class="facts"><li><b>{cnt}</b></li><li>цены на <b>{ru_date(CHECKED)}</b></li></ul>
<div class="cta">{f'<a class="btn btn-dk" href="/podborki/{main_slug}/">{esc(main_text)}</a>' if main_slug else '<a class="btn btn-dk" href="/chto-podarit/">Подобрать подарок по интересам</a>'}</div></div></section>
{goods_top}<section><div class="wrap">{"<h2>Все подборки к празднику</h2>" if picks else ""}{grid}</div></section>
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

LP, IP = "https://market.yandex.ru/cc/", "https://avatars.mds.yandex.net/get-mpic/"  # общие начала ссылок и фото: файл вдвое легче
def write_gifts():
    data = [{"ym": p["ym"], "t": p["title"], "p": p["price"], "r": p.get("rating"), "l": p["link"],
             "i": img(p["img"], "300x400"), "k": p.get("komu", []), "n": p.get("interes", []), "v": p.get("vid", ""), "w": 2 - wow(p), **({"o": 1} if p.get("out") else {})}
            for p in PRODUCTS.values() if p["ym"] in DESC]
    (OUT / "js").mkdir(exist_ok=True)
    (OUT / "js/gifts.js").write_text("window.GIFTS=" + json.dumps(data, ensure_ascii=False, separators=(",", ":")).replace(LP, "").replace(IP, "").replace("/300x400", "")
        + f";GIFTS.forEach(function(g){{g.l='{LP}'+g.l;g.i='{IP}'+g.i+'/300x400'}});\n", encoding="utf-8")

def gifts_js():
    """gifts.js собирается из товаров, метка версии по дате проверки и числу подборок."""
    import hashlib
    h = hashlib.md5(json.dumps([PRODUCTS, sorted(DESC.items())], ensure_ascii=False).encode()).hexdigest()[:8]
    return f'<script src="/js/gifts.js?v={h}" defer></script>'

QUIZ_JS = gifts_js() + f'<script src="{ver("js/quiz.js")}" defer></script>'

def build_quiz():
    path = "/chto-podarit/"
    faq = [("Как работает подбор подарка?", "Вы отвечаете на шесть коротких вопросов, а сайт отбирает вещи, которые подходят получателю, укладываются в бюджет и совпадают с его интересами. То, что у человека уже есть, в результат не попадает."),
           ("Откуда товары и цены?", "Это товары с Яндекс Маркета, которые мы отобрали по рейтингу и отзывам. Цены указаны на дату проверки, точную цену и наличие показывает Маркет при переходе по ссылке.")]
    page = head("Что подарить: подбор подарка за 30 секунд по бюджету и интересам | Дизайним", "Ответьте на 6 вопросов: кому подарок, повод, бюджет, интересы и что у человека уже есть. Покажем подходящие подарки с ценами и ссылками на Маркет.", path,
                [crumbs_ld([("Главная", "/"), ("Что подарить", path)]), faq_ld(faq)], "/img/og/podbor.jpg") + f"""
<section class="hero"><div class="wrap hero-c"><h1>Что подарить?</h1><p class="lead">Шесть вопросов, и мы покажем подарки, которые подходят именно этому человеку и вашему бюджету.</p>
{quiz_form()}</div></section>
<section><div class="wrap"><h2>Или выберите сами</h2>{chips()}{komu_more()}</div></section>
<section><div class="wrap"><h2>Частые вопросы</h2><div class="faq">{"".join(f"<details><summary>{esc(q)}</summary><p>{esc(a)}</p></details>" for q, a in faq)}</div></div></section>
{tg_band()}
{QUIZ_JS}""" + foot()
    write(path, page)

exec(compile((ROOT / "pages.py").read_text(encoding="utf-8"), "pages.py", "exec"))
exec(compile((ROOT / "tools.py").read_text(encoding="utf-8"), "tools.py", "exec"))
exec(compile((ROOT / "cards.py").read_text(encoding="utf-8"), "cards.py", "exec"))
exec(compile((ROOT / "stati.py").read_text(encoding="utf-8"), "stati.py", "exec"))
exec(compile((ROOT / "remont.py").read_text(encoding="utf-8"), "remont.py", "exec"))
exec(compile((ROOT / "priglashenie.py").read_text(encoding="utf-8"), "priglashenie.py", "exec"))

def build_static_pages():
    about = head("О проекте Дизайним: кто выбирает товары и откуда цены", "Кто собирает подборки Дизайним, как мы выбираем товары, откуда берутся цены и рейтинги и на чём зарабатывает проект.", "/o-proekte/", [crumbs_ld([("Главная", "/"), ("О проекте", "/o-proekte/")])]) + f"""
<div class="wrap"><p class="crumbs"><a href="/">Главная</a> / О проекте</p></div>
<section class="pt"><div class="wrap prose"><h1>О проекте</h1>
<p>Дизайним (dizainimhome.ru) собирает подборки вещей для дома и подарков. Мы смотрим на рейтинг и отзывы, проверяем, что их можно заказать, и раскладываем по поводам: подарки коллегам, родителям, на Тайного Санту, декор и всё для уборки.</p>
<p>У каждого товара в подборке свой номер, понравившуюся вещь легко найти. Новые находки выходят в нашем <a href="{CFG["telegram"]}" rel="noopener">Telegram-канале</a>, во <a href="{CFG["vk"]}" rel="noopener">ВКонтакте</a>, в <a href="{CFG["ok"]}" rel="noopener">Одноклассниках</a>, <a href="{CFG["dzen"]}" rel="noopener">Дзене</a> и <a href="{CFG["pinterest"]}" rel="noopener">Pinterest</a>.</p>
<h2>Что ещё здесь есть?</h2><p>Подбор подарка из шести вопросов, <a href="/tajnyj-santa/">жеребьёвка Тайного Санты</a> и <a href="/vishlist/">вишлист</a>, которым можно поделиться ссылкой. Ещё можно сделать <a href="/podarochnyj-sertifikat/">подарочный сертификат</a> и выбрать <a href="/pozdravleniya/">текст поздравления</a>. Всё бесплатно и без регистрации.</p>
<h2>На чём проект зарабатывает?</h2><p>Ссылки на товары партнёрские: если вы покупаете по ним, Маркет платит нам небольшое вознаграждение. Цена для вас от этого не меняется.</p>
<h2>Откуда цены?</h2><p>Цены и рейтинги мы записываем в день проверки подборки, дата указана на каждой странице. Маркетплейс может менять цену в любой момент, поэтому точную цену и наличие показывает страница товара при переходе по ссылке.</p>
</div></section>""" + foot()
    write("/o-proekte/", about)
    conf = head("Конфиденциальность: какие данные видит сайт | Дизайним", "Что хранится в вашем браузере, что видит Яндекс Метрика и почему имена из Тайного Санты и вишлиста не попадают на сервер.", "/konfidencialnost/", [crumbs_ld([("Главная", "/"), ("Конфиденциальность", "/konfidencialnost/")])]) + """
<section class="pt"><div class="wrap prose"><h1>Конфиденциальность</h1>
<p>На сайте нет регистрации, мы не собираем имена, телефоны и адреса.</p>
<p>Вишлист и жеребьёвка Тайного Санты хранятся в вашем браузере. Когда вы делитесь ссылкой, нужные данные зашиты в саму ссылку, на наш сервер они не отправляются. Очистите данные сайта в браузере, и списки удалятся.</p>
<p>Приглашение на праздник устроено так же: имена, дата, адрес и список подарков лежат в ссылке, и прочитать их может тот, кому вы её отправили.</p>
<p>Подарочный сертификат собирается прямо на вашем устройстве. Текст с него никуда не отправляется и не сохраняется.</p>
<p>Для статистики посещений сайт использует Яндекс Метрику. Она сохраняет файлы cookie и обезличенно учитывает просмотры страниц. Имена и пожелания в Тайном Санте, вишлисте, приглашении и сертификате скрыты от записи Метрики. Отключить cookie можно в настройках браузера.</p>
<div data-ya></div>
<p>При переходе по ссылке на товар вы попадаете на сайт маркетплейса, где действуют его собственные правила обработки данных.</p>
</div></section>""" + foot()
    if CFG.get("bron"): conf = conf.replace("<p>Подарочный сертификат собирается", "<p>Когда гость бронирует подарок из вишлиста, на сервере сохраняются случайный номер списка, номер подарка и время. Имени, названия подарка и самого списка там нет, а запись удаляется через 400 дней.</p>\n<p>Подарочный сертификат собирается", 1)
    write("/konfidencialnost/", conf)
    nf = head("Страница не найдена | Дизайним", "Такой страницы нет.", "/404.html") + f"""
<section class="pt"><div class="wrap"><h1>Такой страницы нет</h1><p class="lead">Возможно, подборку переименовали. Свежие подборки на главной.</p><p><a class="btn btn-dk" href="/">На главную</a></p></div></section>""" + foot()
    write("/404.html", nf)

def build_assets():
    shutil.copytree(ROOT / "static", OUT, dirs_exist_ok=True)
    if CFG.get("metrika_id"):
        (OUT / "js").mkdir(exist_ok=True)
        (OUT / "js/m.js").write_text(metrika_js(), encoding="utf-8")
    key = CFG.get("indexnow_key")
    if key:
        (OUT / f"{key}.txt").write_text(key, encoding="utf-8")
    (OUT / "robots.txt").write_text(f"User-agent: *\nDisallow: /404.html\n\nSitemap: {URL}/sitemap.xml\n", encoding="utf-8")
    sm = "".join(f"<url><loc>{URL}{p}</loc><lastmod>{d}</lastmod></url>" for p, d in PAGES)
    (OUT / "next_publish.txt").write_text((PENDING[0] if PENDING else "") + "\n", encoding="utf-8")
    (OUT / "sitemap.xml").write_text(f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{sm}</urlset>\n', encoding="utf-8")
    lines = ["# Дизайним", "", "> Подборки товаров для дома и подарков с ценами и ссылками на Яндекс Маркет.", "", "## Инструменты", f"- [Подбор подарка]({URL}/chto-podarit/): шесть вопросов и список подарков под человека и бюджет", f"- [Тайный Санта онлайн]({URL}/tajnyj-santa/): жеребьёвка без регистрации, каждому участнику своя ссылка", f"- [Вишлист]({URL}/vishlist/): список желаний, которым делятся ссылкой", f"- [Приглашение на праздник]({URL}/priglashenie/): двенадцать открыток, дата, карта и вишлист по одной ссылке", f"- [Размер кольца]({URL}/razmer-kolca/): калькулятор по обхвату пальца и таблица размеров России, Европы и США", f"- [Размеры одежды]({URL}/razmery-odezhdy/): определитель по меркам и таблицы женских, мужских, детских размеров и обуви", f"- [Годовщины свадьбы]({URL}/godovshchiny-svadby/): названия по годам, калькулятор по дате и идеи подарков", f"- [Подарочный сертификат]({URL}/podarochnyj-sertifikat/): двенадцать шаблонов, свой текст, скачать PNG или распечатать", f"- [Поздравления]({URL}/pozdravleniya/): короткие тексты по поводу и получателю", f"- [Калькуляторы ремонта]({URL}/remont/): обои, плитка, ламинат и краска, общий список покупок"] + [f"- [{n}]({URL}{h}): {d[0].lower() + d[1:]}" for h, n, d in RM.values()] + ["", "## Подборки"]
    lines += [f"- [{c['title']}]({URL}/podborki/{c['slug']}/): {c['description']}" for c in COLS]
    if STATI: lines += ["", "## Статьи"] + [f"- [{a['title']}]({URL}/stati/{a['slug']}/): {a['description']}" for a in STATI]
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
    build_hubs()
    build_katalog()
    build_santa()
    build_vishlist()
    build_priglashenie()
    build_izbrannoe()
    build_godovshchiny()
    build_kolco()
    build_razmery()
    build_rm()
    build_sertifikat()
    build_pozdravleniya()
    build_stati()
    write_gifts()
    build_quiz()
    build_index()
    build_static_pages()
    build_assets()
    build_rss()
    checks()
    print(f"Собрано: {len(PAGES)} страниц, {len(COLS)} подборок, {sum(len(c['items']) for c in COLS)} товаров")
