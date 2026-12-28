# Раздел «Статьи»: /stati/ и /stati/<адрес>/ из content/stati/*.md. Файл выполняется внутри build.py.
# Шапка: title, seo_title, description, h1, lead, date, updated, publish_at (по желанию), tool: /адрес/ | Название | Подпись, cover: /img/og/….jpg (по желанию), podborka: адрес | текст кнопки (кнопка под вводкой, ведёт к товарам), items: товары из data/products.json.

def _stati():
    d = ROOT / "content/stati"
    every = [parse(p) for p in d.glob("*.md")] if d.exists() else []
    PENDING.extend(a["publish_at"].strip() for a in every if not _due(a)); PENDING.sort()
    return sorted((a for a in every if _due(a)), key=lambda a: (a["date"], a.get("publish_at", ""), a["slug"]), reverse=True)
STATI = _stati()

def st_card(a):
    pic = f'<div class="st-im"><img src="{a["cover"]}" alt="" loading="lazy" width="1200" height="630"></div>' if a.get("cover") else cover(a)
    return f'<a class="cc" href="/stati/{a["slug"]}/">{pic}<div class="cc-tx"><h3>{esc(a["title"])}</h3><p>{esc(a["lead"])}</p></div></a>'

def st_band():
    """Блок статей на главной."""
    return f'<section><div class="wrap"><div class="sec-h"><h2>Полезно почитать</h2><a href="/stati/">Все статьи</a></div><div class="ccs">{"".join(st_card(a) for a in STATI[:3])}</div></div></section>' if STATI else ""

def build_stati():
    if not STATI: return
    path, desc = "/stati/", "Статьи Дизайним о подарках и праздниках: правила Тайного Санты, упаковка, поздравления, вишлисты. Коротко, с примерами и бесплатными инструментами."
    write(path, head("Статьи о подарках и праздниках: советы, примеры, инструкции", desc, path, [crumbs_ld([("Главная", "/"), ("Статьи", path)])]) + crumbs(("Главная", "/"), ("Статьи", "")) + f"""
<section class="pt"><div class="wrap"><h1>Статьи</h1><p class="lead">Как выбрать, упаковать, подписать и вручить подарок.</p><div class="ccs st-l">{"".join(st_card(a) for a in STATI)}</div></div></section>
{tg_band()}""" + foot(), max(a.get("updated") or a["date"] for a in STATI))
    for a in STATI:
        path = f"/stati/{a['slug']}/"; upd = a.get("updated") or a["date"]
        pic = a.get("cover") or next((img(PRODUCTS[y]["img"], "orig") for y, _ in a["items"] if live(y)), OG_DEFAULT)
        ld = {"@context": "https://schema.org", "@type": "Article", "headline": a["h1"], "description": a["description"], "datePublished": a["date"], "dateModified": upd, "image": URL + pic if pic.startswith("/") else pic,
              "mainEntityOfPage": URL + path, "author": {"@type": "Organization", "name": "Дизайним", "url": URL + "/"}, "publisher": {"@type": "Organization", "name": "Дизайним", "url": URL + "/"}}
        lds = [crumbs_ld([("Главная", "/"), ("Статьи", "/stati/"), (a["title"], path)]), ld] + ([faq_ld(a["faq"])] if a["faq"] else [])
        tool = ""
        if a.get("tool"):
            h, n, t = (x.strip() for x in a["tool"].split("|"))
            tool = f'<div class="st-tool"><b>{esc(n)}</b><p>{esc(t)}</p><a class="btn btn-dk" href="{h}">Открыть</a></div>'
        slug, _, label = (x.strip() for x in a.get("podborka", "").partition("|"))
        go = f'<div class="cta"><a class="btn btn-dk" href="/podborki/{slug}/">{esc(label)}</a></div>' if any(c["slug"] == slug for c in COLS) else ""
        ps = [PRODUCTS[y] for y, _ in a["items"] if live(y)][:3]
        goods_ = "<b class=\"st-h\">Идеи подарков</b>" + "".join(f'<a class="st-g" href="{p["link"]}" rel="sponsored nofollow noopener" target="_blank"><img src="{img(p["img"], "200x200")}" alt="" loading="lazy" width="72" height="72"><span>{esc(p["title"])}<b>{rub(p["price"])}</b></span></a>' for p in ps) if ps else ""
        more = [x for x in STATI if x["slug"] != a["slug"]][:3]
        write(path, head(a["seo_title"], a["description"], path, lds, pic) + crumbs(("Главная", "/"), ("Статьи", "/stati/"), (a["title"], "")) + f"""
<section class="pt"><div class="wrap"><h1>{esc(a["h1"])}</h1><p class="lead">{esc(a["lead"])}</p><p class="st-d">Обновлено {ru_date(upd)}</p>{go}</div></section>
<section class="txt"><div class="wrap st"><article class="prose">{md(a["body"])}</article><aside class="st-a">{tool}{goods_}</aside></div></section>
{f'<section><div class="wrap"><h2>Частые вопросы</h2>{faq_html(a["faq"])}</div></section>' if a["faq"] else ""}
{f'<section><div class="wrap"><div class="sec-h"><h2>Ещё статьи</h2><a href="/stati/">Все статьи</a></div><div class="ccs">{"".join(st_card(x) for x in more)}</div></div></section>' if more else ""}
<section><div class="wrap"><h2>Подарки по разделам</h2>{chips()}</div></section>
{tg_band()}""" + foot(), upd)
