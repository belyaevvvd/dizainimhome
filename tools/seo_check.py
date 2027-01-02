#!/usr/bin/env python3
"""SEO-проверка собранного сайта. Запуск: python3 build.py && python3 tools/seo_check.py [dist]
Ошибки (код выхода 1): дубли и пустые title/description, не один H1, битые внутренние ссылки и якоря, сироты, sitemap, canonical, JSON-LD, img без alt.
Замечания (выкладку не останавливают): длина title и description, дубли H1. Наружу скрипт не ходит."""
import json, re, sys
from collections import defaultdict
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parent.parent
OUT = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else ROOT / "dist"
SITE = json.loads((ROOT / "config.json").read_text(encoding="utf-8"))["url"].rstrip("/")
TITLE, DESC = (30, 75), (80, 180)  # разумные границы, в выдаче длинное обрезается

class Page(HTMLParser):
    def __init__(self, text):
        super().__init__()
        self.title, self.h1, self.meta, self.links, self.ids, self.imgs, self.ld, self.canon, self.res = "", [], {}, [], set(), [], [], [], []
        self._in = None
        self.feed(text)
    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if a.get("id"): self.ids.add(a["id"])
        if tag == "title": self._in = "title"
        elif tag == "h1": self._in = "h1"; self.h1.append("")
        elif tag == "meta" and a.get("name"): self.meta[a["name"]] = a.get("content") or ""
        elif tag == "a" and a.get("href"): self.links.append(a["href"])
        elif tag == "link" and a.get("rel") == "canonical": self.canon.append(a.get("href"))
        elif tag == "link" and a.get("href"): self.res.append(a["href"])
        elif tag == "script" and a.get("type") == "application/ld+json": self._in = "ld"; self.ld.append("")
        elif tag == "script" and a.get("src"): self.res.append(a["src"])
        elif tag == "img":
            self.imgs.append(a); self.res.append(a.get("src") or "")
    def handle_endtag(self, tag):
        if tag in ("title", "h1", "script"): self._in = None
    def handle_data(self, d):
        if self._in == "title": self.title += d
        elif self._in == "h1": self.h1[-1] += d
        elif self._in == "ld": self.ld[-1] += d

def url_of(f):
    r = "/" + f.relative_to(OUT).as_posix()
    return r[:-len("index.html")] if r.endswith("/index.html") else r

WORDS = "девять десять одиннадцать двенадцать тринадцать четырнадцать пятнадцать шестнадцать семнадцать восемнадцать девятнадцать двадцать".split()
SKIP = set("набор подарок подарка подароч подставк настольн портативн деревянн красн черн чёрн розов белы сталь металл работ ручная ручной режим режима режимов подсветк голосов сенсорн экраном управлен новогодн ароматич иску машинк прозрачн".split())

def gone_goods():
    """Подборки: в тексте не должно быть вещей, которые распроданы и пропали из списка, а число в заголовке должно совпадать с числом карточек.
    Сравнение по началу слов из названия, поэтому это подсказка человеку: замечание, сборку не останавливает."""
    goods = json.loads((ROOT / "data/products.json").read_text(encoding="utf-8"))["products"]
    goods = {p["ym"]: p for p in goods} if isinstance(goods, list) else goods
    stems = lambda t: {w[:6] for w in re.findall(r"[а-яёa-z]{5,}", t.lower())}
    out = []
    for f in sorted((ROOT / "content/podborki").glob("*.md")):
        head, text = f.read_text(encoding="utf-8").split("---\n", 2)[1:]
        items = [(ym, t) for ym, t in re.findall(r"(?m)^- (YM\d+) \|(.*)$", head) if ym in goods]
        live = [(ym, t) for ym, t in items if not goods[ym].get("out")]
        meta = " ".join(re.findall(r"(?m)^(?:seo_title|description|h1|lead): (.*)$", head))
        have = set().union(*[stems(goods[ym]["title"] + " " + t) for ym, t in live]) if live else set()
        said = stems(re.sub(r"\]\([^)]*\)", " ", meta + " " + text))
        for ym, _ in items:
            if not goods[ym].get("out"): continue
            hit = {w for w in stems(goods[ym]["title"]) & said - have if not any(w.startswith(x[:6]) or x.startswith(w) for x in SKIP)}
            if hit: out.append(f"/podborki/{f.stem}/: в тексте осталось распроданное, {ym} «{goods[ym]['title'][:50]}» ({', '.join(sorted(hit))})")
        m = re.search(r"(?<![\d-])(\d{1,2}) (?:\w+ )?(?:иде|подарк|вещ|набор)", meta) or next((re.search(rf"(?i)\b{w}\b", meta) for w in WORDS if re.search(rf"(?i)\b{w}\b (?:\w+ )?(?:иде|подарк|вещ|набор)", meta)), None)
        if m:
            n = int(m[1]) if m.groups() else WORDS.index(m[0].lower()) + 9
            if n != len(live): out.append(f"/podborki/{f.stem}/: в заголовке {n}, в продаже {len(live)}")
    return out

def main():
    err, warn = [], gone_goods()
    pages = {url_of(f): Page(f.read_text(encoding="utf-8")) for f in sorted(OUT.rglob("*.html"))}
    index = {u: p for u, p in pages.items() if "noindex" not in p.meta.get("robots", "") and u != "/404.html"}
    inbound = defaultdict(set)

    def resolve(src, href):
        """Путь и якорь внутренней ссылки, None для внешней."""
        s = urlsplit(href)
        if s.scheme in ("mailto", "tel", "data") or (s.netloc and f"{s.scheme or 'https'}://{s.netloc}" != SITE): return None
        path = unquote(s.path) or src
        if not path.startswith("/"): path = src.rsplit("/", 1)[0] + "/" + path
        return path, unquote(s.fragment)

    for u, p in pages.items():
        for h in p.links:
            r = resolve(u, h)
            if not r: continue
            path, frag = r
            if path in pages:
                if path != u: inbound[path].add(u)
                # после # у инструментов бывают данные (#komu=mame), они якорями не считаются
                if frag and "=" not in frag and frag not in pages[path].ids: err.append(f"{u}: нет якоря {h}")
            elif not (OUT / path.lstrip("/")).is_file(): err.append(f"{u}: битая ссылка {h}")
        for h in p.res:
            r = resolve(u, h)
            if r and not (OUT / r[0].lstrip("/")).is_file(): err.append(f"{u}: нет файла {h}")
        for a in p.imgs:
            if "alt" not in a: err.append(f"{u}: img без alt {a.get('src')}")
            if not a.get("width") or not a.get("height"): warn.append(f"{u}: img без размеров {a.get('src')}")
        for raw in p.ld:
            try: d = json.loads(raw)
            except ValueError as e: err.append(f"{u}: JSON-LD не читается ({e})"); continue
            if d.get("@context") != "https://schema.org" or not d.get("@type"): err.append(f"{u}: JSON-LD без @context или @type")
            if d.get("@type") == "ItemList" and d.get("numberOfItems") != len(d["itemListElement"]): err.append(f"{u}: ItemList: число товаров не совпадает")
            if d.get("@type") == "BreadcrumbList":
                for i in d["itemListElement"]:
                    if i["item"].replace(SITE, "", 1) not in pages: err.append(f"{u}: крошка ведёт на несуществующую {i['item']}")

    seen = {"title": defaultdict(list), "description": defaultdict(list), "H1": defaultdict(list)}
    for u, p in index.items():
        t, d = p.title.strip(), p.meta.get("description", "").strip()
        h = [re.sub(r"\s+", " ", x).strip() for x in p.h1]
        for k, v in (("title", t), ("description", d), ("H1", h[0] if h else "")): seen[k][v.lower()].append(u)
        if len(h) != 1 or not h[0]: err.append(f"{u}: H1 на странице {len(h)}")
        for name, v, (lo, hi) in (("title", t, TITLE), ("description", d, DESC)):
            if not v: err.append(f"{u}: нет {name}")
            elif not lo <= len(v) <= hi: warn.append(f"{u}: {name} {len(v)} знаков: {v}")
        if p.canon != [SITE + u]: err.append(f"{u}: canonical {p.canon}")
        if not p.ld: warn.append(f"{u}: нет JSON-LD")
        if u != "/" and not inbound[u]: err.append(f"{u}: сирота, на страницу нет ссылок")
        elif u != "/" and len(inbound[u]) < 3: warn.append(f"{u}: входящих ссылок {len(inbound[u])}")
    for k, m in seen.items():
        for v, us in m.items():
            if v and len(us) > 1: (warn if k == "H1" else err).append(f"дубль {k} на {', '.join(us)}")

    sm = re.findall(r"<loc>(.*?)</loc>", (OUT / "sitemap.xml").read_text(encoding="utf-8"))
    if len(sm) != len(set(sm)): err.append("sitemap: повторяются адреса")
    want = {SITE + u for u in index}
    err += [f"sitemap: лишний адрес {x}" for x in sorted(set(sm) - want)] + [f"sitemap: нет страницы {x}" for x in sorted(want - set(sm))]
    if f"Sitemap: {SITE}/sitemap.xml" not in (OUT / "robots.txt").read_text(encoding="utf-8"): err.append("robots.txt: нет строки Sitemap")

    print(f"Страниц: {len(pages)}, в индекс: {len(index)}. Ошибок: {len(err)}, замечаний: {len(warn)}")
    for x in err: print("ОШИБКА ", x)
    for x in warn: print("замечание ", x)
    return 1 if err else 0

if __name__ == "__main__":
    sys.exit(main())
