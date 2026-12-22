// Калькулятор годовщины: ближайшая годовщина по дате свадьбы, название, сколько осталось, идеи из каталога.
(function () {
  var root = document.getElementById("wed"); if (!root || !window.DZ) return;
  var $ = function (i) { return document.getElementById(i); }, el = DZ.el, out = $("g-out"), dt = $("g-d"), sel = $("g-y"), row, G = {};
  (window.GIFTS || []).forEach(function (g) { if (!g.o) G[g.ym] = g; });
  // вещи каталога, которые подходят к материалу года
  var MAP = { 1: "13243681 13241673 13241681 13246827", 2: "13246824 13246821 13246854 13246858", 3: "13246846", 4: "13243709 13241656", 5: "13243703 13243694 13241661 13246798", 7: "13243722 13241351", 9: "13243748 13241676 13246840 13246842", 10: "13246810 13246851 13246820 13243664", 11: "13229117 13243715", 13: "13246827", 15: "13241630 13241631 13241632 13241633", 20: "13241674 13241677 13241657", 29: "13241351", 41: "13246848", 43: "13246827 13243722", 46: "13243664" };
  var ANY = "13243748 13246820 13241351 13246824 13241674 13243703 13241630 13246843".split(" ");
  var M = "января февраля марта апреля мая июня июля августа сентября октября ноября декабря".split(" ");
  function cap(s) { return s.charAt(0).toUpperCase() + s.slice(1); }
  function gift(g) {
    var li = el("li", "gift"), a = el("a", "gift-img"), im = el("img"), b = el("a", "btn btn-dk", "На Маркет"), m = el("p", "gift-meta");
    [a, b].forEach(function (x) { x.href = g.l; x.target = "_blank"; x.rel = "sponsored nofollow noopener"; });
    im.src = g.i; im.alt = g.t; im.width = im.height = 300; im.loading = "lazy"; a.appendChild(im); m.appendChild(el("b", "", DZ.rub(g.p)));
    [a, el("h3", "", g.t), m, b, DZ.heart(g.ym, g.t)].forEach(function (x) { li.appendChild(x); }); return li;
  }
  function show(n, when, days) {
    if (row) row.classList.remove("hit");
    out.textContent = "";
    var o = sel.querySelector('option[value="' + n + '"]'), c = el("div", "who-c");
    c.appendChild(el("p", "", DZ.plural(n, "год", "года", "лет") + " вместе"));
    c.appendChild(el("p", "who-n sm", o ? cap(o.getAttribute("data-t")) : "Без своего названия"));
    if (when) { var f = el("ul", "facts"), a = el("li", "", when), b = el("li", "", ""); b.appendChild(el("b", "", days === 0 ? "сегодня" : days === 1 ? "завтра" : "через " + DZ.plural(days, "день", "дня", "дней"))); f.appendChild(a); f.appendChild(b); c.appendChild(f); }
    c.appendChild(el("p", "who-s", o ? "По традиции дарят: " + o.getAttribute("data-g") + "." : "У этой годовщины нет устоявшегося символа, поэтому выбирайте подарок по душе."));
    out.appendChild(c);
    var own = (MAP[n] || "").split(" ").filter(Boolean), ids = own.concat(ANY.filter(function (x) { return own.indexOf(x) < 0; })).slice(0, 4).map(function (x) { return G["YM" + x]; }).filter(Boolean);
    if (ids.length) { out.appendChild(el("h2", "res-h", "Идеи подарка")); var ul = el("ul", "gifts g4"); ids.forEach(function (g) { ul.appendChild(gift(g)); }); out.appendChild(ul); }
    var nav = el("div", "cta"), q = el("a", "btn btn-dk", "Подобрать точнее"), s = el("button", "btn", "Поделиться"); q.href = "/chto-podarit/"; s.type = "button";
    s.addEventListener("click", function () { DZ.send(DZ.plural(n, "год", "года", "лет") + " вместе: " + (o ? o.getAttribute("data-t") + " свадьба" : "годовщина") + ". Посчитать свою: " + location.origin + location.pathname, "Текст скопирован"); });
    nav.appendChild(q); nav.appendChild(s); out.appendChild(nav);
    row = $("g" + n); if (row) row.classList.add("hit");
    DZ.goal("wed_calc");
  }
  dt.addEventListener("change", function () {
    var p = dt.value.split("-").map(Number); if (p.length < 3 || p[0] < 1900) return;
    sel.value = "";
    var now = new Date(), t0 = Date.UTC(now.getFullYear(), now.getMonth(), now.getDate()), y = now.getFullYear();
    if (Date.UTC(p[0], p[1] - 1, p[2]) > t0) { out.textContent = ""; out.appendChild(el("p", "err", "Эта дата ещё впереди. Поздравляем заранее! Впишите день, когда поженились.")); return; }
    if (Date.UTC(y, p[1] - 1, p[2]) < t0) y++;
    if (y === p[0]) y++;
    var w = new Date(Date.UTC(y, p[1] - 1, p[2]));
    show(y - p[0], w.getUTCDate() + " " + M[w.getUTCMonth()] + " " + y, Math.round((w - t0) / 864e5));
  });
  sel.addEventListener("change", function () { if (sel.value) { dt.value = ""; show(+sel.value); } });
})();
