# Главная, каталог, хабы разделов, Тайный Санта, вишлист и RSS. Файл выполняется внутри build.py, поэтому видит его функции.
# Интерактив живёт в static/js: app.js (сердечки, поделиться), santa.js, vishlist.js, katalog.js, quiz.js.

HUBTYPE = {
    "komu": ("Кому подарок", "Кому ищете подарок?", "Подарки по получателям: маме, папе, мужу, жене, подруге, другу, ребёнку и коллегам. С ценами и ссылками на Маркет.",
             "Выберите человека, и мы покажем вещи, которые ему подойдут. У каждой есть цена, рейтинг и ссылка на Маркет.",
             "Выбирать подарок проще от человека. Мама чаще радуется вещам для дома и отдыха, папа пользуется инструментами и техникой, подруге приятны мелочи для настроения. Внутри раздела сначала стоят вещи именно для этого человека, а рядом лежат готовые подборки. Если человек сразу в нескольких ролях, пройдите [подбор из шести вопросов](/chto-podarit/): он учтёт возраст, увлечения и то, что у него уже есть."),
    "povod": ("Повод", "Подарки по поводу", "Подарки на Новый год, 14 февраля, 23 февраля, 8 марта, день рождения, свадьбу, юбилей и новоселье. Идеи с ценами.",
              "Новый год, день рождения, новоселье и другие даты, к которым подарок нужен вовремя.",
              "Повод подсказывает размер подарка. На 23 февраля и 8 марта коллегам хватает приятной мелочи, на свадьбу и юбилей дарят заметную вещь, на новоселье то, чего в новой квартире ещё нет. Заказывайте с запасом: перед праздниками доставка идёт дольше, а популярные товары заканчиваются первыми."),
    "budzhet": ("Бюджет", "Подарки по бюджету", "Подарки до 500, до 1000, до 3000 и до 10 000 рублей. Конкретные вещи с ценами на дату проверки и ссылками на Маркет.",
                "Скажите, сколько готовы потратить, и смотрите только то, что укладывается в сумму.",
                "До 500 рублей хорошо работают свечи, кружки и мелочи для стола. До 1000 появляется выбор: пледы, игры, наборы. До 3000 можно взять технику и инструменты, до 10 000 уже большой подарок от семьи или коллектива. Цены мы записываем в день проверки, на Маркете они могут немного отличаться."),
}

def crumbs(*items):
    parts = [f'<a href="{p}">{esc(n)}</a>' if p else esc(n) for n, p in items]
    return f'<div class="wrap"><p class="crumbs">{" / ".join(parts)}</p></div>'

def faq_html(qa):
    return '<div class="faq">' + "".join(f"<details><summary>{esc(q)}</summary>{md(a)}</details>" for q, a in qa) + "</div>"

def gift_li(p, eager=False, who=""):
    """Компактная карточка: главная, каталог. Сердечко добавляет app.js по data-ym."""
    r = f'<span>★ {str(p["rating"]).replace(".", ",")}</span>' if p.get("rating") else ""
    data = f' data-k="{" ".join(p.get("komu", []))}" data-n="{" ".join(p.get("interes", []))}" data-p="{p["price"]}" data-r="{p.get("rating") or 0}"{" data-w" if p.get("neob") else ""}'
    return f"""<li class="gift" data-ym="{p["ym"]}"{data}><a class="gift-img" href="{p["link"]}" rel="sponsored nofollow noopener" target="_blank"><img src="{img(p["img"], "300x400")}" alt="{esc(p["title"])}" width="300" height="400" loading="{"eager" if eager else "lazy"}"></a><h3>{esc(p["title"])}</h3>{f'<p class="gift-w">{esc(who)}</p>' if who else ""}<p class="gift-meta"><b>{rub(p["price"])}</b>{r}</p><a class="btn btn-dk" href="{p["link"]}" rel="sponsored nofollow noopener" target="_blank">На Маркет</a></li>"""

def pick(cond, n, per=1):
    ps = [p for p in PRODUCTS.values() if p["ym"] in DESC and live(p["ym"]) and (p.get("rating") or 0) >= 4.6 and p.get("vid") != "himiya" and cond(p)]
    ps.sort(key=lambda p: (wow(p), -(p.get("rating") or 0), p["ym"]))
    return cap_kinds(ps, per)[:n]

def rail(title, ps, href, more, who={}):
    return f"""<section class="rail-s"><div class="wrap"><div class="sec-h"><h2>{esc(title)}</h2><a href="{href}">{esc(more)}</a></div></div>
<div class="rail-w"><ul class="rail">{"".join(gift_li(p, who=who.get(p["ym"], "")) for p in ps)}</ul></div></section>"""

def home_lists():
    """content/glavnaya.md: товары и советы главной, у каждого свой текст."""
    out, key = {}, ""
    for l in (ROOT / "content/glavnaya.md").read_text(encoding="utf-8").split("\n"):
        if l.startswith("## "):
            key = l[3:].strip(); out[key] = []
        elif l.startswith("- ") and key:
            out[key].append([x.strip() for x in l[2:].split("|")])
    return out

def advice_block(rows):
    """Кому что подарить: карточки с советом и ссылкой на раздел."""
    tiles = ""
    for key, yms, text in rows:
        sec = next(x for x in SECTIONS if x["key"] == key)
        tiles += tile(sec_path(sec), sec["name"], [PRODUCTS[y] for y in yms.split() if live(y)], text)
    return f'<section><div class="wrap"><h2>Кому что подарить?</h2><div class="tiles adv">{tiles}</div></div></section>'

DOORS = f"""<ul class="doors">
<li><a class="door d-quiz" href="/chto-podarit/"><span class="door-v" aria-hidden="true"><i>Маме</i><i class="on">Подруге</i><i>Папе</i><i class="on">до 1000 ₽</i></span><h3>Подобрать подарок</h3><p>Шесть вопросов, и вот список под человека и ваш бюджет</p></a></li>
<li><a class="door d-santa" href="/tajnyj-santa/"><span class="door-v" aria-hidden="true"><i>Аня</i><b></b><i>Дима</i><b></b><i class="on">?</i></span><h3>Тайный Санта</h3><p>Жеребьёвка онлайн: каждому своя ссылка, никто не узнает лишнего</p></a></li>
<li><a class="door d-wish" href="/vishlist/"><span class="door-v" aria-hidden="true"><i>{ic("heart")}Плед</i><i>{ic("heart")}Свеча</i><i>{ic("heart")}Наушники</i></span><h3>Вишлист</h3><p>Соберите список желаний и отправьте друзьям одной ссылкой</p></a></li>
<li><a class="door d-cols" href="/podborki/"><span class="door-v" aria-hidden="true"><i>1</i><i>2</i><i>3</i><i>4</i></span><h3>Готовые подборки</h3><p>Вещи для дома и подарки, собранные по темам, с ценами</p></a></li>
</ul>"""

HERO_PINS = [("p1", 1, "Лимонница с гусями"), ("p2", 2, "Капустный лист"), ("p4", 4, "Блюдо-лимон"), ("p5", 5, "Рифлёные стаканы"), ("p7", 7, "Бутылка для молока"), ("p22", 22, "Мельница для специй"), ("p23", 23, "Бежевые кружки")]

def build_index():
    org = {"@context": "https://schema.org", "@type": "WebSite", "name": "Дизайним", "alternateName": ["dizainimhome", "Dizainim Home", "dizainimhome.ru"], "url": URL + "/",
           "publisher": {"@type": "Organization", "name": "Дизайним", "alternateName": "dizainimhome", "url": URL + "/", "logo": URL + "/apple-touch-icon.png",
                         "sameAs": [CFG["telegram"], CFG["vk"], CFG["dzen"], CFG["pinterest"], CFG["ok"]]}}
    faq = [("Что это за сайт?", "Дизайним помогает выбрать подарок и красивые вещи для дома. Здесь есть подбор подарка из шести вопросов, готовые подборки с ценами, жеребьёвка Тайного Санты и вишлист. Всё бесплатно и без регистрации."),
           ("Как купить то, что понравилось?", "Кнопка на карточке ведёт на страницу товара на Яндекс Маркете. Там вы видите точную цену, наличие и срок доставки и оформляете заказ как обычно."),
           ("Почему цена на Маркете немного другая?", "Мы записываем цены в день проверки, а продавцы меняют их каждый день. Верная цена всегда на Маркете.")]
    who = "".join(f'<a href="/chto-podarit/#komu={v}">{t}</a>' for v, t in QUIZ_STEPS[0][3])
    pins = "".join(f'<a class="pin {c}" href="/podborki/kuhnya-kak-v-pinterest/#n{n}" aria-label="{t}">{n}</a>' for c, n, t in HERO_PINS)
    L = home_lists()
    own = lambda k: [PRODUCTS[y] for y, _ in L[k] if live(y)]
    who_t = {y: t for k in ("neob", "do1000", "dom", "deti") for y, t in L[k]}
    ps = lambda k: next(x for x in SECTIONS if x["type"] == "budzhet" and x["key"] == k)
    bud = "".join(f'<a href="{sec_path(ps(k))}"><b>{esc(ps(k)["name"])}</b></a>' for k in ORDER["budzhet"])
    code = CFG.get("market_blog_code", "")  # код проверки блога в реферальной программе Маркета, после проверки убрать из config.json
    page = head("Дизайним: что подарить, Тайный Санта онлайн, вишлист и вещи для дома", "Подберите подарок за полминуты, проведите Тайного Санту онлайн, соберите вишлист и смотрите готовые подборки вещей для дома с ценами. Бесплатно и без регистрации." + (f" {code}" if code else ""), "/", [org, faq_ld(faq)]) + f"""
<section class="home-hero"><div class="wrap hh"><div class="hh-tx">
<h1>Поможем выбрать подарок и красивые вещи для дома</h1>
<p class="lead">Скажите, кому дарите, ответьте ещё на пять коротких вопросов и получите список под свой бюджет. Займёт полминуты.</p>
<div class="who"><p id="who-t">Кому ищем подарок?</p><div class="who-in" aria-labelledby="who-t">{who}</div></div>
</div>
<div class="hh-im"><div class="hh-pic"><img src="/img/hero-s.webp" srcset="/img/hero-s.webp 720w, /img/hero.webp 1200w" sizes="(max-width:820px) 92vw, 540px" width="1200" height="1200" alt="Посуда и вещи для кухни из подборки «Кухня как в Pinterest»" fetchpriority="high">{pins}</div>
<a class="hh-cap" href="/podborki/kuhnya-kak-v-pinterest/">Смотреть подборку «Кухня как в Pinterest»</a></div></div></section>
{advice_block(L["sovety"])}
<section class="doors-s"><div class="wrap"><h2>Что здесь можно сделать</h2>{DOORS}</div></section>
{soon_block()}
{rail("Необычные подарки", own("neob"), "/podborki/neobychnye-podarki/", "Вся подборка", who_t)}
{rail("Подарки до 1000 рублей", own("do1000"), "/budzhet/do-1000/", "Ещё до 1000 ₽", who_t)}
<section id="podborki"><div class="wrap"><div class="sec-h"><h2>Свежие подборки</h2><a href="/podborki/">Все подборки</a></div><div class="ccs ccs-m">{"".join(col_card(c) for c in COLS[:6])}</div></div></section>
{rail("Красиво и для дома", own("dom"), "/dom/", "Всё для дома", who_t)}
<section><div class="wrap"><h2>Сколько готовы потратить?</h2><div class="buds">{bud}</div></div></section>
{rail("Детям", own("deti"), "/komu/rebenku/", "Подарки ребёнку", who_t)}
<section><div class="wrap"><h2>Маленькие помощники</h2><div class="mini m4 m7"><a href="/priglashenie/"><b>Приглашение</b><span>Открытка, дата, карта и вишлист по одной ссылке</span></a><a href="/podarochnyj-sertifikat/"><b>Подарочный сертификат</b><span>Выбрать шаблон, вписать текст, скачать или распечатать</span></a><a href="/pozdravleniya/"><b>Поздравления</b><span>Короткий живой текст под повод и человека</span></a><a href="/razmer-kolca/"><b>Размер кольца</b><span>Узнать по нитке или приложить кольцо к экрану</span></a><a href="/godovshchiny-svadby/"><b>Годовщина свадьбы</b><span>Какая по счёту, как называется и что подарить</span></a><a href="/razmery-odezhdy/"><b>Размер одежды</b><span>По меркам в сантиметрах, для взрослых, детей и обуви</span></a><a href="/remont/"><b>Калькуляторы ремонта</b><span>Обои, плитка, ламинат и краска с общим списком покупок</span></a></div></div></section>
{st_band()}
<section><div class="wrap"><h2>Какой повод?</h2>{chips("povod")}</div></section>
<section class="txt"><div class="wrap prose"><h2>Как мы отбираем вещи?</h2>
<p>Смотрим рейтинг на Маркете и характеристики в карточке, записываем цену и дату проверки. Раз в неделю проверяем наличие и убираем то, что распродали.</p>
<p>Потом отвечаем на вопрос, кому эта вещь пригодится. Лава-лампа хороша в тёмной комнате и бесполезна на солнечной кухне, пусковое устройство нужно водителю, чья машина ночует во дворе. Такие оговорки стоят под товарами на страницах разделов, чтобы вы отказались от неподходящего до оплаты.</p>
<h2>Что делать, если ни одна вещь не подходит?</h2>
<p>Спросите человека прямо и пришлите ему <a href="/vishlist/">вишлист</a>, пусть отметит желаемое. Если сюрприз важнее, подарите время: ужин, поездку или помощь с ремонтом можно оформить <a href="/podarochnyj-sertifikat/">сертификатом</a> и вложить в конверт.</p>
</div></section>
<section><div class="wrap"><h2>Частые вопросы</h2>{faq_html(faq)}</div></section>
{tg_band()}""" + foot(f"<p><small>{esc(code)}</small></p>" if code else "")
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
    seen = set()  # каждый праздник один раз, ближайшая дата
    return [h for h in sorted(out) if h[0] >= now and h[1] in have and not (h[1] in seen or seen.add(h[1]))]

def soon_block():
    hs = holidays(); cards = ""
    for i, (d, key, name) in enumerate(hs):
        sec = next(x for x in SECTIONS if x["type"] == "povod" and x["key"] == key)
        ps = [p["ym"] for p in section_products(sec)] or [ym for c in COLS if c.get("povod") == key for ym, _ in c["items"] if live(ym)]
        ims = "".join(f'<img src="{img(PRODUCTS[ym]["img"], "300x400")}" alt="" width="120" height="120" loading="lazy">' for ym in ps[:3])
        cards += f'<a class="soon-c" href="{sec_path(sec)}" data-date="{d.isoformat()}"{" hidden" if i > 2 else ""}><span class="soon-d">{ru_date(d.isoformat())}</span><h3>{esc(name)}</h3><div class="soon-i">{ims}</div><span class="soon-m">Смотреть подарки</span></a>'
    return f'<section class="soon"><div class="wrap"><h2>Ближайшие праздники</h2><div class="soon-g" data-soon>{cards}</div></div></section>' if cards else ""

def tile(href, name, ps, note):
    ims = "".join(f'<img src="{img(p["img"], "200x200")}" alt="" loading="lazy" width="200" height="200">' for p in ps[:3])
    return f'<a class="tile" href="{href}"><span class="tile-im">{ims}</span><b>{esc(name)}</b><span class="tile-n">{esc(note)}</span></a>'

KOMU_MORE = [("chto-podarit-babushke", "Бабушке"), ("podarok-uchitelyu", "Учителю"), ("podarok-malchiku-10-let", "Мальчику 10 лет"), ("podarok-devochke-10-let", "Девочке 10 лет")]
def komu_more():
    """Получатели, у которых нет своего раздела, а есть подборка."""
    have = {c["slug"] for c in COLS}
    return '<div class="chips komu-more"><div class="chip-row"><b>Ещё ищут</b>' + "".join(f'<a href="/podborki/{s}/">{n}</a>' for s, n in KOMU_MORE if s in have) + "</div></div>"

def build_hubs():
    # все подборки
    path = "/podborki/"
    desc = "Все подборки Дизайним: подарки по поводам и вещи для дома. В каждой товары с ценами, рейтингом и ссылками на Маркет."
    blocks = "".join(f'<section><div class="wrap"><h2>{esc(n)}</h2><div class="ccs ccs-m">{"".join(col_card(c) for c in COLS if c["hub"] == k)}</div></div></section>' for k, (n, _) in HUBS.items())
    write(path, head("Подборки подарков и вещей для дома с ценами | Дизайним", desc, path, [crumbs_ld([("Главная", "/"), ("Подборки", path)])]) + crumbs(("Главная", "/"), ("Подборки", "")) + f"""
<section class="pt"><div class="wrap"><h1>Подборки</h1><p class="lead">Собираем вещи по темам, чтобы не листать сотни карточек. Новые выходят каждые несколько дней.</p></div></section>
{blocks}{tg_band()}""" + foot(), max(c.get("date", CHECKED) for c in COLS))
    # кому, повод, бюджет
    for t, (name, h1, desc, lead, text) in HUBTYPE.items():
        path = TYPES[t][1]
        tiles, used = [], set()
        for x in SECTIONS:
            if x["type"] != t:
                continue
            ps = section_products(x)
            if not ps:
                ps = [PRODUCTS[y] for c in COLS if c.get("povod") == x["key"] for y, _ in c["items"][:1] if live(y)]
                note = "готовые подборки"
            else:
                note = f"от {rub(min(p['price'] for p in ps))}"
            ps = cap_kinds(ps, 1)
            ps = [p for p in ps if p["ym"] not in used] + [p for p in ps if p["ym"] in used]
            used |= {p["ym"] for p in ps[:3]}
            tiles.append(tile(sec_path(x), x["name"], ps, note))
        write(path, head(f"{h1.rstrip('?')}: идеи с ценами | Дизайним", desc, path, [crumbs_ld([("Главная", "/"), (name, path)])]) + crumbs(("Главная", "/"), (name, "")) + f"""
<section class="pt"><div class="wrap"><h1>{esc(h1)}</h1><p class="lead">{esc(lead)}</p><div class="tiles">{"".join(tiles)}</div>{komu_more() if t == "komu" else ""}</div></section>
<section class="txt"><div class="wrap prose">{md(text)}</div></section>
<section><div class="wrap"><h2>Что ещё пригодится</h2>{DOORS}</div></section>
{tg_band()}""" + foot())

def build_katalog():
    path = "/katalog/"
    ps = [p for p in PRODUCTS.values() if p["ym"] in DESC and live(p["ym"])]
    ps = sorted(ps, key=lambda p: (p.get("vid") == "himiya", wow(p), -(p.get("rating") or 0), p["ym"]))
    # чередуем типы вещей, чтобы рядом не стояло десять ёлочных шаров
    groups, order = {}, []
    for p in ps:
        groups.setdefault(p["vid"], []).append(p)
    while any(groups.values()):
        for g in groups.values():
            if g:
                order.append(g.pop(0))
    komu = "".join(f'<option value="{v}">{t}</option>' for v, t in QUIZ_STEPS[0][3])
    inter = "".join(f'<option value="{v}">{t}</option>' for v, t in QUIZ_STEPS[4][3])
    rows = ""
    for v, t in QUIZ_STEPS[0][3]:
        mine = sorted(p["price"] for p in order if v in p.get("komu", []))
        if len(mine) >= 5:
            rows += f'<tr><td><a href="/komu/{v}/">{t}</a></td><td>{len(mine)}</td><td>{sum(x <= 1000 for x in mine)}</td><td>{rub(mine[0])}</td><td>{rub(mine[len(mine) // 2])}</td></tr>' if any(x["type"] == "komu" and x["key"] == v for x in SECTIONS) else ""
    page = head(f"Каталог подарков и вещей для дома: {goods(len(order))} с ценами | Дизайним", "Весь каталог Дизайним с поиском и фильтрами: кому, бюджет, интересы. Подарки и вещи для дома с рейтингом, ценами и ссылками на Маркет.", path,
                [crumbs_ld([("Главная", "/"), ("Каталог", path)])]) + crumbs(("Главная", "/"), ("Каталог", "")) + f"""
<section class="pt"><div class="wrap"><h1>Каталог</h1><p class="lead">Все вещи из наших подборок в одном месте. Ищите по названию или сузьте список фильтрами.</p>
<div class="flt" id="poisk"><label class="fs">{ic("search")}<input type="search" id="q" placeholder="Кружка, плед, фонарь" autocomplete="off" aria-label="Поиск по каталогу"></label>
<label><span>Кому</span><select id="f-k"><option value="">Всем</option>{komu}</select></label>
<label><span>Бюджет</span><select id="f-p"><option value="">Любой</option><option value="500">до 500 ₽</option><option value="1000">до 1000 ₽</option><option value="3000">до 3000 ₽</option><option value="10000">до 10 000 ₽</option></select></label>
<label><span>Что любит</span><select id="f-n"><option value="">Неважно</option>{inter}</select></label>
<label><span>Сначала</span><select id="f-s"><option value="">вперемешку</option><option value="neob">необычные</option><option value="p">дешевле</option><option value="-p">дороже</option><option value="-r">с высоким рейтингом</option></select></label></div>
<p class="flt-n"><span id="cnt" aria-live="polite">{goods(len(order))}</span>, цены на {ru_date(CHECKED)}</p>
<ul class="gifts g4" id="kat">{"".join(gift_li(p, i < 4) for i, p in enumerate(order))}</ul>
<div class="res-empty" id="none" hidden><h2>Ничего не нашлось</h2><p>Попробуйте слово короче или снимите часть фильтров. Если нужен подарок под конкретного человека, поможет <a href="/chto-podarit/">подбор из шести вопросов</a>.</p></div></div></section>
<section class="txt"><div class="wrap prose">
<h2>Сколько стоят подарки: посчитали по каталогу</h2>
<p>Одна вещь может подойти нескольким людям, поэтому сумма строк больше числа товаров. В последнем столбце цена посередине: половина вещей дешевле, половина дороже.</p>
<div class="tbl"><table aria-label="Сколько вещей и по каким ценам"><thead><tr><th>Кому</th><th>Вещей</th><th>До 1000 ₽</th><th>Цены от</th><th>В сере&shy;дине</th></tr></thead><tbody>{rows}</tbody></table></div>
<h2>Как искать, если вы не знаете, чего хотите</h2>
<p>Поставьте сначала бюджет, потом человека. Список сократится в несколько раз, и его можно просмотреть за пару минут. Сортировка «необычные» поднимает наверх вещи, которые редко встретишь в соседнем магазине, а «с высоким рейтингом» пригодится для техники.</p>
<p>Поиск понимает часть названия. Напишите «свеч», и увидите свечи с подсвечниками, напишите «кот», и найдутся игрушки, постеры и столик с котом. Сердечко на карточке складывает вещь в ваш <a href="/vishlist/">вишлист</a>, список потом отправляют ссылкой.</p>
<h2>Откуда здесь эти вещи?</h2>
<p>Каждая попала сюда из подборки, где написано, кому она подойдёт. Раз в неделю мы сверяем цены с Яндекс Маркетом и убираем то, что распродали. Между проверками продавец может поменять цену, поэтому верьте той, что увидите на Маркете. Не нашли вещь, которую видели раньше? Скорее всего, она закончилась.</p>
<h2>С чего начать, если подарок нужен скоро?</h2>
<p>Откройте раздел с нужным праздником: <a href="/povod/den-rozhdeniya/">день рождения</a>, <a href="/povod/14-fevralya/">14 февраля</a>, <a href="/povod/23-fevralya/">23 февраля</a>, <a href="/povod/8-marta/">8 марта</a>. Там вещи разложены по людям и к каждой есть пояснение. Для одежды сверьтесь с <a href="/razmery-odezhdy/">таблицей размеров</a>, а слова для открытки возьмите в <a href="/pozdravleniya/">поздравлениях</a>.</p>
</div></section>
{tg_band()}
<script src="{ver("js/katalog.js")}" defer></script>""" + foot()
    write(path, page)

def tool_ld(name, desc, path):
    return {"@context": "https://schema.org", "@type": "WebApplication", "name": name, "url": URL + path, "description": desc, "applicationCategory": "LifestyleApplication", "operatingSystem": "Any", "inLanguage": "ru",
            "offers": {"@type": "Offer", "price": "0", "priceCurrency": "RUB"}}

def build_santa():
    path = "/tajnyj-santa/"
    desc = "Жеребьёвка Тайного Санты онлайн за две минуты: впишите имена, задайте бюджет и отправьте каждому свою ссылку. Бесплатно, без регистрации и почты, от 3 до 100 человек."
    faq = [("Нужна ли регистрация?", "Нет. Ни почта, ни телефон не нужны ни организатору, ни участникам. Достаточно вписать имена и отправить каждому его ссылку."),
           ("Узнает ли организатор, кто кому дарит?", "На экране организатора видны только имена и кнопки отправки, результат спрятан внутри ссылок. Если организатор сам участвует, он открывает только свою ссылку."),
           ("Сколько человек может участвовать?", "От трёх до ста. Вдвоём играть нет смысла: сразу понятно, кто кому дарит."),
           ("Можно ли сделать так, чтобы пара не дарила подарки друг другу?", "Да. В настройках есть пункт «Кто не должен достаться друг другу»: отметьте пару, и жеребьёвка это учтёт."),
           ("Что делать, если кто-то потерял ссылку?", "Откройте эту страницу в том же браузере, где проводили жеребьёвку: список сохранится, ссылку можно отправить ещё раз."),
           ("Можно ли играть, если участников нечётное число?", "Да. Каждый дарит одному человеку и получает от одного, поэтому подходит любое количество от трёх."),
           ("Могут ли двое вытянуть друг друга?", "Да, случайно такое бывает. Вы об этом узнаете только при обмене. Если для какой-то пары это нежелательно, запретите её в настройках: тогда они не достанутся друг другу."),
           ("Как отправить ссылки в Telegram, ВКонтакте или MAX?", "С телефона кнопка «Отправить» открывает список ваших приложений. На компьютере она копирует готовое сообщение, вставьте его в личную переписку с участником."),
           ("Как провести жеребьёвку заново?", "Нажмите «Провести заново». Старые ссылки продолжат открываться, поэтому предупредите участников, что нужна новая.")]
    how = {"@context": "https://schema.org", "@type": "HowTo", "name": "Как провести жеребьёвку Тайного Санты онлайн", "step": [
        {"@type": "HowToStep", "name": n, "text": t} for n, t in [("Впишите участников", "Добавьте имена всех, кто играет. Можно вставить список целиком."), ("Договоритесь о правилах", "Укажите бюджет и дату обмена подарками."), ("Разошлите ссылки", "У каждого участника своя ссылка. По ней открывается имя того, кому он готовит подарок.")]]}
    budgets = "".join(f'<label class="opt"><input type="radio" name="b" value="{v}"{" checked" if v == "1000" else ""}><span>{t}</span></label>' for v, t in [("500", "до 500 ₽"), ("1000", "до 1000 ₽"), ("2000", "до 2000 ₽"), ("3000", "до 3000 ₽"), ("5000", "до 5000 ₽"), ("0", "без лимита")])
    cols = [c for c in COLS if c["slug"] in ("tajnyj-santa-do-1000-rublej", "podarki-kollegam-na-novyj-god", "chto-podarit-podruge-nedorogo")]
    page = head("Тайный Санта: жеребьёвка онлайн бесплатно и без регистрации", desc, path, [crumbs_ld([("Главная", "/"), ("Тайный Санта", path)]), tool_ld("Тайный Санта онлайн", desc, path), how, faq_ld(faq)], "/img/og/santa.jpg") + f"""
<section class="hero tool-h" id="top"><div class="wrap hero-c"><h1 id="s-h1">Тайный Санта: жеребьёвка онлайн</h1><p class="lead" id="s-lead">Впишите имена, и мы проведём жеребьёвку. Каждый получит свою ссылку и узнает, кому готовит подарок. Бесплатно и без регистрации.</p>
<div class="picker tool ym-hide-content" id="santa">
<noscript><p>Для жеребьёвки нужен JavaScript. Включите его в настройках браузера и обновите страницу.</p></noscript>
<form id="s-form" action="#top" autocomplete="off">
<fieldset class="tq"><legend>Кто участвует?</legend><p class="q-hint">Минимум три человека. Можно вставить сразу весь список, каждое имя с новой строки.</p>
<ol class="ppl" id="s-ppl"></ol>
<div class="addr"><input class="inp ym-disable-keys" id="s-name" maxlength="40" placeholder="Имя участника" aria-label="Имя участника" enterkeyhint="done"><button class="btn btn-dk" type="button" id="s-add">Добавить</button></div></fieldset>
<fieldset class="tq"><legend>Какой бюджет подарка?</legend><div class="opts o3">{budgets}</div></fieldset>
<div class="two"><label class="fld"><span>Как называется компания</span><input class="inp ym-disable-keys" id="s-ev" maxlength="60" placeholder="Например, отдел продаж"></label>
<label class="fld"><span>Когда обмениваемся</span><input class="inp" id="s-date" type="date"></label></div>
<details class="more"><summary>Кто не должен достаться друг другу</summary><p class="q-hint">Например, муж и жена: они и так дарят подарки друг другу.</p><div class="two" id="s-exf"><label class="fld"><span>Первый</span><select class="inp" id="s-e1"></select></label><label class="fld"><span>Второй</span><select class="inp" id="s-e2"></select></label></div><button class="btn sm" type="button" id="s-exa">Запретить пару</button><ul class="exl" id="s-exl"></ul></details>
<p class="err" id="s-err" role="alert" hidden></p>
<button class="btn btn-ac big" type="submit">Провести жеребьёвку</button></form>
<div id="s-out" hidden></div></div></div></section>
<section class="steps-s"><div class="wrap"><h2>Как провести жеребьёвку Тайного Санты?</h2><ol class="steps"><li><h3>Впишите имена</h3><p>Всех, кто играет, включая себя. Пары, которые не должны совпасть, можно исключить.</p></li><li><h3>Отправьте ссылки</h3><p>В мессенджер, лично каждому. На вашем экране не видно, кто кому достался.</p></li><li><h3>Готовьте подарки</h3><p>По ссылке человек видит имя, бюджет, дату и идеи подарков на эту сумму.</p></li></ol></div></section>
<section class="txt"><div class="wrap prose">
<h2>Успеете ли сыграть до Нового года?</h2>
<p>Да. Жеребьёвка займёт пару минут, дольше всего ждать ответов в чате. План на последнюю неделю такой:</p>
<ul><li><b>Сегодня:</b> соберите имена, договоритесь о сумме и разошлите ссылки.</li><li><b>В тот же или на следующий день:</b> каждый выбирает подарок и проверяет срок доставки до оформления.</li><li><b>В последний рабочий день или вечером 31 декабря:</b> обмен.</li></ul>
<p>Если посылка опаздывает, вручите <a href="/podarochnyj-sertifikat/">подарочный сертификат</a> с названием подарка. А если собраться никак не выходит, перенесите обмен на старый Новый год, 13 января: времени станет больше, а праздник продлится.</p>
<h2>Что такое Тайный Санта?</h2>
<p>Это обмен подарками, где каждый дарит одному человеку и получает от одного. Кто именно ваш Санта, вы узнаёте только в день обмена или не узнаёте вовсе. Игра удобна для больших компаний: вместо десяти сувениров все готовят по одному нормальному подарку.</p>
<h2>Какие правила обсудить заранее?</h2>
<p>Подробно для работы, школы и семьи мы разобрали их в статье <a href="/stati/pravila-tajnogo-santy/">о правилах Тайного Санты</a>. Если коротко, договоритесь о четырёх вещах: сумма подарка, дата обмена, раскрываете ли вы имена и можно ли дарить самодельное или шуточное. Сумма важнее всего. Если один потратил 300 рублей, а другой 3000, неловко будет обоим.</p>
<h2>Как провести жеребьёвку в офисе и на удалёнке?</h2>
<p>В офисе хватит общего чата: организатор вписывает имена и рассылает личные сообщения. Если команда работает из разных городов, лучше начать за две или три недели, чтобы подарки успели доехать. Времени осталось меньше? Договоритесь об электронных подарках: книге, подписке, сертификате. Адрес пункта выдачи участник может написать своему Санте через организатора.</p>
<h2>Что подарить, если достался малознакомый человек?</h2>
<p>Берите нейтральное и полезное: чай в красивых баночках, свечу, термокружку, подставку для телефона, настольную игру. После открытия ссылки мы сразу показываем идеи под ваш бюджет, а ещё есть готовая подборка <a href="/podborki/tajnyj-santa-do-1000-rublej/">подарков до 1000 рублей</a>. Хотите попасть точно, попросите участников собрать <a href="/vishlist/">вишлист</a>.</p>
<h2>Что написать в записке к подарку?</h2>
<p>Пары строк хватит. Поздравьте, намекните, почему выбрали именно эту вещь, и подпишитесь «Твой Тайный Санта», если имена вы не раскрываете. Готовые тексты для коллег и друзей лежат в <a href="/pozdravleniya/#ng">новогодних поздравлениях</a>.</p>
</div></section>
<section><div class="wrap"><h2>Что подарить на Тайного Санту?</h2><div class="ccs ccs-m">{"".join(col_card(c) for c in cols)}</div></div></section>
<section><div class="wrap"><h2>Частые вопросы</h2>{faq_html(faq)}</div></section>
<section><div class="wrap"><h2>Что ещё поможет с подарком?</h2>{related(R_WISH, R_CERT, R_CONG)}</div></section>
{tg_band()}
{gifts_js()}<script src="{ver("js/santa.js")}" defer></script>""" + foot()
    write(path, page, "2026-12-23")

def build_izbrannoe():
    """Старый адрес избранного: app.js переносит список и ссылки друзей в вишлист."""
    pg = head("Избранное теперь в вишлисте | Дизайним", "Сохранённые вещи переехали в вишлист.", "/izbrannoe/").replace("</title>", '</title>\n<meta name="robots" content="noindex">', 1)
    write("/izbrannoe/index.html", pg + '<section class="pt"><div class="wrap" data-moved><h1>Избранное переехало</h1><p class="lead">Теперь сохранённые вещи лежат в вишлисте, и им можно поделиться одной ссылкой.</p><div class="cta"><a class="btn btn-dk" href="/vishlist/">Открыть вишлист</a></div></div></section>' + foot())

def build_vishlist():
    path = "/vishlist/"
    desc = "Создайте вишлист онлайн бесплатно и без регистрации: впишите желания со ссылками на любые магазины и отправьте друзьям одну ссылку. Для дня рождения, свадьбы и Нового года."
    faq = [("Нужно ли регистрироваться, чтобы создать вишлист?", "Нет. Список хранится в вашем браузере, а друзья видят его по ссылке без входа и паролей."),
           ("Можно ли добавить вещь из другого магазина?", "Да. Впишите название и вставьте ссылку на любой магазин. Можно и без ссылки: «билеты в театр» или «научиться кататься на сноуборде» тоже желания."),
           ("Увидят ли друзья изменения, если я обновлю список?", "Ссылка хранит список таким, каким он был в момент отправки. Добавили новое желание, отправьте ссылку ещё раз."),
           ("Как друзьям не подарить одно и то же?", "Рядом с каждым желанием есть кнопка «Забронировать». Гость нажимает её, и остальные видят, что подарок занят. Кто его берёт, не видит никто, а вы узнаёте только количество, чтобы сюрприз остался." if CFG.get("bron") else "Рядом с каждым желанием есть кнопка «Беру на себя». Она готовит сообщение для общего чата, где вас нет, и остальные видят, что уже занято."),
           ("Сколько желаний можно добавить?", "В ссылку для друзей помещается до шестидесяти. Для праздника обычно хватает десяти или пятнадцати."),
           ("Можно ли составить вишлист для ребёнка или на свадьбу?", "Да. Впишите вместо своего имени «Миша, 6 лет» или «Аня и Дима», это имя гости увидят в заголовке. В одном браузере хранится один список."),
           ("Что будет со списком, если я сменю телефон?", "Отправьте ссылку на вишлист себе. С нового телефона откройте её и нажмите «Сохранить себе», список перенесётся.")]
    how = {"@context": "https://schema.org", "@type": "HowTo", "name": "Как создать вишлист онлайн", "step": [{"@type": "HowToStep", "name": n, "text": t} for n, t in
          [("Соберите список", "Впишите желания со ссылками или без них, добавьте вещи из каталога сердечком."), ("Отправьте ссылку", "Одна ссылка для всех гостей, открывается без приложения и входа."), ("Получайте своё", "Гости бронируют подарки одной кнопкой, и они не повторяются." if CFG.get("bron") else "Гости отмечают, кто что берёт, и подарки не повторяются.")]]}
    sug = pick(lambda p: set(p["komu"]) & {"podruge", "devushke", "sebe", "zhene"} and p["vid"] not in ("igrushki", "uborka-inventar", "stolik", "hranenie-kuhnya"), 12, 1)
    page = head("Вишлист онлайн: создать список желаний бесплатно, без регистрации", desc, path, [crumbs_ld([("Главная", "/"), ("Вишлист", path)]), tool_ld("Вишлист онлайн", desc, path), how, faq_ld(faq)], "/img/og/vishlist.jpg") + f"""
<section class="hero tool-h" id="top"><div class="wrap hero-c"><h1 id="w-h1">Вишлист онлайн: ваш список желаний</h1><p class="lead" id="w-lead">Соберите список желаний и отправьте друзьям одну ссылку. Они увидят, что вас обрадует, и перестанут гадать. Бесплатно и без регистрации.</p>
<div class="picker tool ym-hide-content" id="wish"{" data-bron" if CFG.get("bron") else ""}>
<noscript><p>Для вишлиста нужен JavaScript. Включите его в настройках браузера и обновите страницу.</p></noscript>
<form id="w-form" action="#top" autocomplete="off">
<label class="fld"><span>Чей это вишлист</span><input class="inp ym-disable-keys" id="w-n" maxlength="40" placeholder="Ваше имя"></label>
<fieldset class="tq"><legend>Добавьте желание</legend>
<div class="addw"><input class="inp ym-disable-keys" id="w-t" maxlength="90" placeholder="Что хотите получить" aria-label="Что хотите получить"><input class="inp ym-disable-keys" id="w-u" inputmode="url" maxlength="400" placeholder="Ссылка, если есть" aria-label="Ссылка на товар"><button class="btn btn-dk" type="submit">Добавить</button></div>
<p class="err" id="w-err" role="alert" hidden></p></fieldset></form>
<div id="w-out" aria-live="polite"></div></div></div></section>
<div id="w-sug">{rail("Можно добавить отсюда", sug, "/katalog/", "Весь каталог")}</div>
<section class="steps-s"><div class="wrap"><h2>Как создать вишлист и поделиться ссылкой?</h2><ol class="steps"><li><h3>Соберите список</h3><p>Нажимайте на сердечки в каталоге и подборках или вписывайте свои желания со ссылками.</p></li><li><h3>Отправьте ссылку</h3><p>В чат друзьям, родителям или коллегам. Открывается сразу, без приложения и входа.</p></li><li><h3>Получайте своё</h3><p>{"Друзья бронируют подарки одной кнопкой, и никто не купит второй такой же." if CFG.get("bron") else "Друзья договариваются между собой, кто что берёт, и подарки не повторяются."}</p></li></ol></div></section>
<section class="txt"><div class="wrap prose">
<h2>Что такое вишлист?</h2>
<p>Вишлист это список желаний, который человек составляет сам. С ним гостям не нужно звонить маме именинника и шёпотом спрашивать, есть ли у него плед. А вам не придётся радоваться третьему набору полотенец.</p>
<h2>Как правильно составить вишлист?</h2>
<p>Добавляйте вещи разной цены. Коллеге удобно выбрать подарок за 500 рублей, друзьям скинуться на 5000. Пишите конкретно: «кружка на 400 мл, светлая» поможет больше, чем «посуда». Восьми или двенадцати пунктов хватает: есть из чего выбрать, и сюрприз остаётся.</p>
<h2>Прилично ли отправлять вишлист первым?</h2>
<p>Да, если подать это легко. Напишите: «Меня часто спрашивают, что подарить, поэтому собрала список. Ничего обязательного, просто подсказка». Большинство гостей выдохнет с облегчением.</p>
<h2>Что добавить в новогодний вишлист?</h2>
<p>То, что жалко купить самому: хороший плед, френч-пресс, проектор со звёздным небом, красивую посуду. Идеи лежат в <a href="/katalog/">каталоге</a> и <a href="/povod/novyj-god/">новогодних подборках</a>. До праздника мало времени? Отметьте в списке вещи, которые есть в обычных магазинах, и желания без доставки: билеты, сертификат, ужин вдвоём.</p>
<h2>Как использовать вишлист в Тайном Санте?</h2>
<p>После <a href="/tajnyj-santa/">жеребьёвки</a> пусть каждый участник отправит свой вишлист в общий чат. Даритель останется в секрете, а выбирать ему будет намного легче. Держитесь бюджета игры и добавьте хотя бы пять вариантов, чтобы сюрприз сохранился.</p>
</div></section>
<section><div class="wrap"><h2>Частые вопросы</h2>{faq_html(faq)}</div></section>
<section><div class="wrap"><h2>Что ещё поможет с подарком?</h2>{related(R_PRIG, R_SANTA, R_QUIZ)}</div></section>
{tg_band()}
{gifts_js()}<script src="{ver("js/podarki.js")}" defer></script><script src="{ver("js/vishlist.js")}" defer></script>""" + foot()
    write(path, page, "2026-12-23")

def build_rss():
    """RSS новых подборок: для читалок, Дзена и автопубликации пинов."""
    from datetime import datetime, timezone, timedelta
    from email.utils import format_datetime
    items = []
    for c in COLS:
        if c.get("cover"):  # мужские сюда не идут: лента кормит женские Pinterest и читалки
            continue
        t = datetime.fromisoformat(c.get("publish_at") or c["date"] + "T12:00").replace(tzinfo=timezone(timedelta(hours=5)))
        pic = img(PRODUCTS[next((y for y, _ in c["items"] if live(y)), c["items"][0][0])]["img"], "orig")
        u = f'{URL}/podborki/{c["slug"]}/'
        items.append(f'<item><title>{esc(c["title"])}</title><link>{u}</link><guid>{u}</guid><pubDate>{format_datetime(t)}</pubDate><description>{esc(c["description"])}</description><enclosure url="{esc(pic)}" type="image/jpeg" length="0"/></item>')
    (OUT / "rss.xml").write_text(f'<?xml version="1.0" encoding="UTF-8"?>\n<rss version="2.0"><channel><title>Дизайним</title><link>{URL}/</link><description>Подборки подарков и вещей для дома</description><language>ru</language>{"".join(items)}</channel></rss>\n', encoding="utf-8")
