# Раздел «Статьи»: /stati/ и /stati/<адрес>/ из content/stati/*.md. Файл выполняется внутри build.py.
# Шапка: title, seo_title, description, h1, lead, date, updated, publish_at (по желанию), tool: /адрес/ | Название | Подпись, cover: /img/og/….jpg (по желанию), podborka: адрес | текст кнопки (кнопка под вводкой, ведёт к товарам), items: товары из data/products.json.
# Статья про сертификат (сначала бланк, подборки справа), поля по желанию:
#   knopka: текст главной кнопки | подпись. Кнопка ведёт на адрес из tool, блок tool уходит в конец статьи.
#   obrazcy: ключи из CERT_EX, готовые картинки static/img/sertifikat/<ключ>.webp (рисует tools/cert_img.py). Первая крупная.
#   idei: оформления для нумерованных списков по порядку. У каждой идеи появляется кнопка «Сделать», текст уходит в конструктор после #.
#   ryadom: заголовок | ключ раздела /komu/ или адрес подборки и артикул для фото | … Артикул распродан: берётся первая вещь раздела.
CERT_EX = json.loads((ROOT / "data/obrazcy-sertifikatov.json").read_text(encoding="utf-8"))

def cert_url(**k):
    """Ссылка на конструктор с готовым текстом: w что, z заголовок, k кому, o от кого, p пожелание, d оформление."""
    from urllib.parse import quote
    return "/podarochnyj-sertifikat/#" + "&".join(f"{n}={quote(v, safe='')}" for n, v in k.items() if v)

def st_ideas(html_, designs):
    from html import unescape
    ds = iter(designs)
    def one(text, d):
        t = unescape(re.sub(r"<[^>]+>", "", text)).strip().rstrip(".")
        who, _, rest = t.partition(": ")
        to, what = (who, rest[0].upper() + rest[1:]) if rest and " " not in who else ("", t)
        wish = ""
        if len(what) > 70:  # в строку подарка помещается 70 знаков, хвост уходит в пожелание
            what, _, wish = what.rpartition(", ")
            wish = wish[:1].upper() + wish[1:]
        if not 0 < len(what) <= 70: sys.exit(f"Идея для сертификата длиннее 70 знаков: {t}")
        return f'<li>{text} <a class="st-mk" href="{esc(cert_url(w=what, z="Сертификат", k=to, p=wish, d=d))}" aria-label="Сделать сертификат: {esc(what)}"></a></li>'
    def block(m):
        d = next(ds, None)
        return m[0] if not d else re.sub(r"<li>(.*?)</li>", lambda x: one(x[1], d), m[0], flags=re.S).replace("<ol", '<ol class="st-id"', 1)
    return re.sub(r"<ol.*?</ol>", block, html_, flags=re.S)

def st_near(spec):
    title, *rows = (x.strip() for x in spec.split("|"))
    out = ""
    for r in rows:
        key, ym = r.split()
        sec = next((x for x in SECTIONS if x["type"] == "komu" and x["key"] == key), None)
        col = next((x for x in COLS if x["slug"] == key), None)
        if sec: href, name, ps = sec_path(sec), sec["name"], section_products(sec)
        elif col: href, name, ps = f"/podborki/{key}/", "Смешные" if key == "smeshnye-podarki" else col["title"], [PRODUCTS[y] for y, _ in col["items"] if live(y)]
        else: continue
        if not ps: continue
        pic = PRODUCTS[ym] if ym in PRODUCTS and live(ym) else ps[0]
        out += f'<a href="{href}"><img src="{img(pic["img"], "300x400")}" alt="" loading="lazy" width="300" height="200"><b>{esc(name)}</b><span>от {rub(min(p["price"] for p in ps))}</span></a>'
    return f'<b class="st-h">{esc(title)}</b><div class="st-nr">{out}</div>'

def st_samples(keys):
    return '<div class="st-ex">' + "".join(f'<a href="{esc(cert_url(**CERT_EX[k]))}"><img src="/img/sertifikat/{k}.webp" alt="Шуточный сертификат: {esc(CERT_EX[k]["w"])}" width="1050" height="740"></a>' for k in keys.split()) + '</div><p class="q-hint">Нажмите на любой, он откроется в конструкторе с этим текстом.</p>'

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
{f'<section class="txt"><div class="wrap prose">{md(HUB_TXT["stati"]["body"])}</div></section>' if "stati" in HUB_TXT else ""}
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
        body = md(a["body"])
        hero = f'<h1>{esc(a["h1"])}</h1><p class="lead">{esc(a["lead"])}</p><p class="st-d">Обновлено {ru_date(upd)}</p>{go}'
        main = f'<section class="pt"><div class="wrap">{hero}</div></section>\n<section class="txt"><div class="wrap st"><article class="prose">{body}</article><aside class="st-a">{tool}{goods_}</aside></div></section>'
        if a.get("knopka"):
            kt, _, kh = (x.strip() for x in a["knopka"].partition("|"))
            body = st_ideas(body, a.get("idei", "").split())
            hero += f'<div class="cta"><a class="btn btn-ac" href="{h}">{esc(kt)}</a></div><p class="q-hint">{esc(kh)}</p>' + (st_samples(a["obrazcy"]) if a.get("obrazcy") else "")
            main = f'<section class="pt"><div class="wrap st st-c"><div class="st-top">{hero}</div><aside class="st-a">{st_near(a["ryadom"]) if a.get("ryadom") else goods_}</aside><article class="prose">{body}{tool}</article></div></section>'
        more = [x for x in STATI if x["slug"] != a["slug"]][:3]
        write(path, head(a["seo_title"], a["description"], path, lds, pic) + crumbs(("Главная", "/"), ("Статьи", "/stati/"), (a["title"], "")) + f"""
{main}
{f'<section><div class="wrap"><h2>Частые вопросы</h2>{faq_html(a["faq"])}</div></section>' if a["faq"] else ""}
{f'<section><div class="wrap"><div class="sec-h"><h2>Ещё статьи</h2><a href="/stati/">Все статьи</a></div><div class="ccs">{"".join(st_card(x) for x in more)}</div></div></section>' if more else ""}
<section><div class="wrap"><h2>Подарки по разделам</h2>{chips()}</div></section>
{tg_band()}""" + foot(), upd)
