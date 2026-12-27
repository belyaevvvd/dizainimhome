// Калькуляторы ремонта: обои, плитка, ламинат, краска и общий список покупок. Считает в браузере, на сервер ничего не уходит.
(function () {
  var D = window.DZ; if (!D) return;
  var el = D.el, $ = function (i) { return document.getElementById(i); }, NB = "\u00a0", EPS = 1e-6;
  var ceil = function (x) { return Math.ceil(x - EPS); }, floor = function (x) { return Math.floor(x + EPS); };
  function fmt(x, k) { var p = Math.pow(10, k == null ? 2 : k); return String(Math.round(x * p) / p).replace(".", ","); }
  function read(k, d) { try { return JSON.parse(localStorage.getItem(k)) || d; } catch (e) { return d; } }
  function keep(k, v) { try { localStorage.setItem(k, JSON.stringify(v)); } catch (e) {} }
  function many(n, a, b, c) { return D.plural(n, a, b, c); }

  // ---------- расчёты, все размеры в метрах
  var C = {};

  // Обои: режем рулоны на полосы, куски над дверью и у окна кладём в остатки (по принципу «сначала длинные»)
  C.oboi = function (o) {
    var up = function (x) { return o.rap ? ceil(x / o.rap) * o.rap : x; };
    var strip = up(o.h + 0.1), len = o.len - (o.rap && o.shift ? o.rap / 2 : 0), per = floor(len / strip);
    if (per < 1) return { err: "Полоса длиннее рулона. Проверьте высоту стен и длину рулона." };
    var all = ceil(o.p / o.w), d = o.doors * Math.max(0, floor(o.dw / o.w - 0.5)), w = o.wins * Math.max(0, floor(o.ww / o.w - 0.5));
    if (d + w > all) { d = Math.min(d, all); w = Math.min(w, all - d); }
    var full = all - d - w, sill = Math.min(0.9, Math.max(0, o.h - o.wh)), sm = [], i, k;
    function piece(x) { if (x > 0.03) sm.push(up(x + 0.1)); }
    for (i = 0; i < d; i++) piece(o.h - o.dh);
    for (i = 0; i < w; i++) { piece(sill); piece(o.h - sill - o.wh); }
    sm.sort(function (a, b) { return b - a; });
    var rolls = [];
    for (i = 0; i < ceil(full / per); i++) { k = Math.min(per, full - i * per); rolls.push({ n: k, s: [], r: len - k * strip }); }
    sm.forEach(function (x) {
      for (var j = 0; j < rolls.length; j++) if (rolls[j].r + EPS >= x) { rolls[j].s.push(x); rolls[j].r -= x; return; }
      rolls.push({ n: 0, s: [x], r: len - x });
    });
    return { rolls: rolls.length, list: rolls, all: all, full: full, small: sm.length, strip: strip, per: per, area: Math.max(0, o.p * o.h - o.doors * o.dw * o.dh - o.wins * o.ww * o.wh) };
  };

  // Плитка: раскладываем по рядам, обрезок идёт в дело, если его хватает на следующий кусок
  function line(len, a, start) { // куски одного направления: [размер, координата]
    var r = [], x = 0, w = start > EPS && start < a - EPS ? start : a;
    while (x < len - 0.002) { var c = Math.min(w, len - x); r.push([c, x]); x += c; w = a; }
    return r;
  }
  function edge(len, a) { var n = floor(len / a), e = len - n * a; return e < 0.002 ? 0 : e; }
  function mid(len, a) { // начало от центра: берём вариант, где куски у стен шире
    var n = floor(len / a), e = (len - n * a) / 2;
    if (e < 0.002) return 0;
    return e < a / 3 ? (e + a / 2) : e;
  }
  C.plitka = function (o) {
    var a = o.a + o.seam, b = o.b + o.seam, S = o.l * o.w, net = Math.max(0, S - (o.minus || 0));
    if (o.a <= 0 || o.b <= 0 || !S) return { err: "Впишите размеры." };
    if (S / (a * b) > 9000) return { err: "Слишком много плиток для одного расчёта. Проверьте размеры плитки." };
    var need, rows = [], cut = 0, whole = 0;
    if (o.lay === "diag") need = ceil(net / (a * b) * 1.1);
    else {
      var sx = o.from === "c" ? mid(o.l, a) : 0, sy = o.from === "c" ? mid(o.w, b) : 0, pool = [], used = 0;
      line(o.w, b, sy).forEach(function (r, j) {
        var s = sx; if (o.lay === "smesh" && j % 2) { s = (sx || a) - a / 2; if (s <= EPS) s += a; if (s >= a - EPS) s = 0; }
        var row = { y: r[1], h: r[0], c: line(o.l, a, s) };
        row.c.forEach(function (c) {
          var w = c[0], h = r[0], fw = w > a - 0.002, fh = h > b - 0.002;
          if (fw && fh) { whole++; used++; return; }
          cut++;
          var best = -1; // самый маленький подходящий обрезок
          pool.forEach(function (p, i) { if (p[0] + EPS >= w && p[1] + EPS >= h && (best < 0 || p[0] * p[1] < pool[best][0] * pool[best][1])) best = i; });
          var src = best < 0 ? (used++, [a, b]) : pool.splice(best, 1)[0], rx = src[0] - w - 0.003, ry = src[1] - h - 0.003;
          if (!fw && rx > 0.03) pool.push([rx, src[1]]); else if (!fh && ry > 0.03) pool.push([src[0], ry]);
        });
        rows.push(row);
      });
      need = S > EPS ? ceil(used * net / S) : 0;
    }
    var total = ceil(need * (o.lay === "diag" ? 1.05 : 1.05)), box = Math.max(1, Math.round(o.box / (o.a * o.b)));
    return { need: need, total: total, per: box, boxes: ceil(total / box), whole: whole, cut: cut, rows: rows, area: net, ex: edge(o.l, a), ey: edge(o.w, b), cx: o.from === "c" ? mid(o.l, a) : 0, a: a, b: b };
  };
  C.klej = function (cm) { return cm <= 5 ? 2 : cm <= 10 ? 2.5 : cm <= 15 ? 3 : cm <= 25 ? 3.7 : cm <= 30 ? 4.2 : cm <= 40 ? 5.2 : 6; }; // кг/м², таблица Ceresit CM 11, крупнее 40 см с запасом
  C.zatirka = function (a, b, h, s) { return (a + b) / (a * b) * h * s * 1.6; }; // всё в мм, результат кг/м²

  // Ламинат: укладываем ряд за рядом. Обрезок начинает следующий ряд, если он не короче 30 см и стыки расходятся минимум на 30 см.
  // Пробуем несколько порядков укладки и берём тот, где досок ушло меньше.
  function floorRows(L, W, B, H, n, mode, first) {
    var M = 0.3, KERF = 0.003, starts = [], ends = [], used = 0, rows = [], prev = null;
    function ok(s) {
      if (s < M - EPS && s < L - EPS) return false;
      var e = L > s ? (L - s) % B : 0; if (e > EPS && B - e > EPS && e < M - EPS) return false;
      if (prev == null || L <= B) return true;
      var d = ((s - prev) % B + B) % B; return Math.min(d, B - d) >= M - EPS;
    }
    function trim(x) { for (var s = Math.min(x, L); s >= Math.min(M, L) - EPS; s -= 0.02) if (ok(s)) return s; return 0; } // обрезок можно укоротить у стены
    for (var i = 0; i < n; i++) {
      var k = -1, s = 0;
      starts.forEach(function (x, j) { var z = mode === 3 ? (ok(Math.min(x, L)) ? Math.min(x, L) : 0) : trim(x); if (!z) return; if (k < 0 || (mode === 1 && x - z < starts[k] - s) || (mode === 2 && z > s)) { k = j; s = z; } });
      if (k >= 0) starts.splice(k, 1);
      else { for (var q = 0; q < first.length && !s; q++) if (ok(Math.min(B * first[q], L))) s = Math.min(B * first[q], L); if (!s) s = Math.min(B, L); used++; if (B - s > M) (L <= B ? starts : ends).push(B - s - KERF); }
      var row = [[0, s, s < B - 0.002]], x = s;
      while (x < L - 0.002) {
        var c = Math.min(B, L - x), full = c > B - 0.002;
        if (full) used++;
        else { var e = -1; ends.forEach(function (z, j) { if (z + EPS >= c && (e < 0 || z < ends[e])) e = j; }); if (e >= 0) ends.splice(e, 1); else { used++; if (B - c > M) starts.push(B - c - KERF); } }
        row.push([x, c, !full]); x += c;
      }
      prev = s % B; rows.push(row);
    }
    return { used: used, rows: rows };
  }
  C.laminat = function (o) {
    var G = 0.01, L = o.l - 2 * G, W = o.w - 2 * G, B = o.a, H = o.b;
    if (L <= 0 || W <= 0 || B < 0.4 || H < 0.05) return { err: "Проверьте размеры комнаты и доски." };
    if (L * W / (B * H) > 6000) return { err: "Слишком большая площадь для одного расчёта. Посчитайте комнаты по отдельности." };
    var n = ceil(W / H), last = W - (n - 1) * H, best = null;
    [[1, 0.67, 0.33, 0.5, 0.8, 0.45, 0.6, 0.9, 0.25], [0.67, 1, 0.33, 0.5, 0.8, 0.4, 0.6, 0.9, 0.25], [0.5, 1, 0.75, 0.25, 0.33, 0.67, 0.4, 0.6, 0.9], [0.33, 0.67, 1, 0.5, 0.8, 0.4, 0.6, 0.9, 0.25], [0.8, 0.55, 0.3, 1, 0.67, 0.45, 0.9, 0.6, 0.25]].forEach(function (f) {
      for (var m = 0; m < 4; m++) { var r = floorRows(L, W, B, H, n, m, f); if (!best || r.used < best.used) best = r; }
    });
    var packs = ceil(best.used / o.pack);
    return { boards: best.used, packs: packs, spare: packs * o.pack - best.used, n: n, last: last, rows: best.rows, L: L, W: W, area: o.l * o.w, waste: best.used * B * H / (L * W) - 1, per: 2 * (o.l + o.w) };
  };

  // Краска: литры и самый выгодный набор банок
  C.banki = function (need, sizes) { // большая банка обычно дешевле за литр, поэтому вес банки растёт медленнее объёма
    var U = Math.round(need * 10 + 0.4), Z = sizes.map(function (s) { return Math.round(s * 10); }), max = U + Math.max.apply(0, Z), c = [0], from = [], i, b;
    for (i = 1; i <= max; i++) { c[i] = Infinity; Z.forEach(function (z, j) { if (i >= z && c[i - z] + Math.pow(z, 0.8) < c[i] - EPS) { c[i] = c[i - z] + Math.pow(z, 0.8); from[i] = j; } }); }
    for (b = i = Math.max(1, U); i <= max; i++) if (c[i] < c[b] - EPS) b = i;
    var res = sizes.map(function () { return 0; }), vol = b; while (b > 0) { res[from[b]]++; b -= Z[from[b]]; }
    return { n: res, vol: vol / 10 };
  };
  C.kraska = function (o) { var l = o.area / o.cov * o.coats, r = l * 1.1; return { l: l, r: r, cans: C.banki(Math.max(r, 0.1), o.sizes) }; };
  D.rm = C;

  // ---------- рисунки. Ширина рисунка 1000 единиц, U переводит пиксели экрана в эти единицы, чтобы подписи не мельчали на телефоне
  var U = 1.5;
  function S(t, a, p) { var e = document.createElementNS("http://www.w3.org/2000/svg", t); for (var k in a) e.setAttribute(k, a[k]); if (p) p.appendChild(e); return e; }
  function T(p, x, y, t, c, px) { S("text", { x: n1(x), y: n1(y), "class": c || "", "font-size": n1((px || 14) * U) }, p).textContent = t; }
  function fig(svg, cap) { var f = el("figure", "rm-f"); f.appendChild(svg); if (cap) f.appendChild(el("figcaption", "", cap)); return f; }
  function n1(x) { return Math.round(x * 10) / 10; }
  function box(p, x, y, w, h, c) { return S("rect", { x: n1(x), y: n1(y), width: n1(Math.max(0, w)), height: n1(Math.max(0, h)), "class": c }, p); }
  function rects(p, d, c) { if (d) S("path", { d: d, "class": c }, p); }
  function R4(x, y, w, h) { return "M" + n1(x) + " " + n1(y) + "h" + n1(w) + "v" + n1(h) + "h" + n1(-w) + "z"; }

  function drawOboi(r, o) {
    var P = 1000, one = o.walls.length < 2, gap = 16 * U, sum = one ? o.walls[0] : o.walls[0] + o.walls[1], k = Math.min((P - (one ? 0 : gap)) / sum, 460 / o.h), X0 = (P - sum * k - (one ? 0 : gap)) / 2, H = o.h * k, cap = 24 * U, rows = one ? 1 : 2, pos = 0;
    var svg = S("svg", { viewBox: "-2 0 1004 " + n1(rows * (H + cap) + (rows - 1) * 10 * U + 2), role: "img", "aria-label": "Развёртка стен с полосами обоев" });
    o.walls.forEach(function (w, i) {
      var g = S("g", { transform: "translate(" + n1(X0 + (i % 2 ? o.walls[0] * k + gap : 0)) + " " + n1(Math.floor(i / 2) * (H + cap + 10 * U) + cap) + ")" }, svg), x = 0, st, e, d = "";
      T(g, 0, -8 * U, (one ? "Стена " : "Стена " + (i + 1) + ", ") + fmt(w) + " м", "rm-t"); box(g, 0, 0, w * k, H, "rm-w");
      while (x < w - 0.002) { st = Math.floor((pos + EPS) / o.w); e = Math.min(w, x + (st + 1) * o.w - pos); if (st % 2) box(g, x * k, 0, (e - x) * k, H, "rm-s"); if (e < w - 0.002) d += "M" + n1(e * k) + " 0v" + n1(H); pos += e - x; x = e; }
      if (d) S("path", { d: d, "class": "rm-j" }, g); box(g, 0, 0, w * k, H, "rm-r");
      var on = function (n, a) { return one ? n : a.reduce(function (z, v, q) { return z + (v === i && q < n ? 1 : 0); }, 0); }, dn = on(o.doors, [0, 1, 2, 3, 0, 1, 2, 3, 0]), wn = on(o.wins, [2, 3, 1, 0, 2, 3, 1, 0, 2]), n = dn + wn, q = w / Math.max(1, n);
      for (var m = 0; m < n; m++) {
        var door = m < dn, ww = Math.min(door ? o.dw : o.ww, q * 0.92) * k, hh = Math.min(door ? o.dh : o.wh, o.h) * k, y = door ? H - hh : Math.max(0, H - 0.9 * k - hh), x0 = q * (m + 0.5) * k - ww / 2; box(g, x0, y, ww, hh, "rm-o");
        if (door) S("circle", { cx: n1(x0 + ww * 0.82), cy: n1(y + hh * 0.52), r: n1(2.6 * U), "class": "rm-dk" }, g);
        else S("path", { d: "M" + n1(x0 + ww / 2) + " " + n1(y) + "v" + n1(hh) + "M" + n1(x0) + " " + n1(y + hh * 0.3) + "h" + n1(ww), "class": "rm-om" }, g);
      }
    });
    return svg;
  }
  function drawCut(r, len) { // как резать рулоны: одинаковые собираем вместе
    var m = {}, ks = []; r.list.forEach(function (x) { var k = x.n + "|" + x.s.map(function (z) { return fmt(z); }).join("+"); if (!m[k]) { m[k] = { x: x, n: 0 }; ks.push(k); } m[k].n++; });
    ks.sort(function (a, b) { return m[b].n - m[a].n; });
    var H = 38 * U, cap = 24 * U, step = H + cap + 8 * U, k = 1000 / len, svg = S("svg", { viewBox: "-2 0 1004 " + n1(ks.length * step - 8 * U + 2), role: "img", "aria-label": "Как разрезать рулоны" });
    ks.forEach(function (key, i) {
      var x = m[key].x, y = i * step + cap, p = 0, j;
      T(svg, 0, y - 8 * U, many(m[key].n, "рулон", "рулона", "рулонов"), "rm-t"); box(svg, 0, y, 1000, H, "rm-w");
      for (j = 0; j < x.n; j++) { box(svg, p * k, y, r.strip * k, H, "rm-s rm-e"); if (r.strip * k > 34 * U) T(svg, (p + r.strip / 2) * k, y + H / 2 + 5 * U, fmt(r.strip), "rm-c rm-b"); p += r.strip; }
      x.s.forEach(function (z) { box(svg, p * k, y, z * k, H, "rm-x"); if (z * k > 30 * U) T(svg, (p + z / 2) * k, y + H / 2 + 5 * U, fmt(z), "rm-c rm-b"); p += z; });
      if ((len - p) * k > 62 * U) T(svg, (p + (len - p) / 2) * k, y + H / 2 + 5 * U, "остаток", "rm-c rm-gr", 13);
    });
    return svg;
  }
  function plan(o, label) {
    var k = Math.min(1000 / o.l, 720 / o.w), W = o.l * k, H = o.w * k, svg = S("svg", { viewBox: "0 0 1000 " + n1(H + 34 * U), role: "img", "aria-label": label }), x = (1000 - W) / 2;
    T(svg, 500, 14 * U, fmt(o.l) + " × " + fmt(o.w) + " м", "rm-c rm-b"); return { k: k, W: W, H: H, svg: svg, g: S("g", { transform: "translate(" + n1(x) + " " + n1(24 * U) + ")" }, svg) };
  }
  function drawPlitka(r, o) {
    var f = plan(o, "Схема раскладки плитки"), k = f.k, g = f.g, W = "", X = "";
    if (o.lay === "diag") {
      box(S("clipPath", { id: "rm-cp" }, f.svg), 0, 0, f.W, f.H, ""); box(g, 0, 0, f.W, f.H, "rm-w");
      var q = S("g", { transform: "rotate(45 " + n1(f.W / 2) + " " + n1(f.H / 2) + ")" }, S("g", { "clip-path": "url(#rm-cp)" }, g)), z = f.W + f.H, d = "", v;
      for (v = -z; v < 2 * z; v += r.a * k) d += "M" + n1(v) + " " + n1(-z) + "V" + n1(2 * z); for (v = -z; v < 2 * z; v += r.b * k) d += "M" + n1(-z) + " " + n1(v) + "H" + n1(2 * z); S("path", { d: d, "class": "rm-j" }, q);
    } else {
      r.rows.forEach(function (row) { row.c.forEach(function (c) { var p = R4(c[1] * k, row.y * k, c[0] * k, row.h * k); if (c[0] > r.a - 0.002 && row.h > r.b - 0.002) W += p; else X += p; }); });
      rects(g, W, "rm-w"); rects(g, X, "rm-x");
    }
    box(g, 0, 0, f.W, f.H, "rm-r"); return f.svg;
  }
  function drawLaminat(r, o) {
    var f = plan(o, "Схема укладки ламината"), k = f.k, W = "", X = "";
    r.rows.forEach(function (row, i) { row.forEach(function (c) { var p = R4((0.01 + c[0]) * k, (0.01 + i * o.b) * k, c[1] * k, (i === r.n - 1 ? r.last : o.b) * k); if (c[2]) X += p; else W += p; }); });
    rects(f.g, W, "rm-w"); rects(f.g, X, "rm-x"); box(f.g, 0, 0, f.W, f.H, "rm-r"); return f.svg;
  }
  function drawKraska(cans, sizes) {
    var L = [], tot = 0; sizes.map(function (s, i) { return [s, cans.n[i]]; }).sort(function (a, b) { return b[0] - a[0]; }).forEach(function (z) { for (var i = 0; i < z[1]; i++) L.push(z[0]); });
    var show = L.slice(0, 7), wd = show.map(function (s) { return 46 + 27 * Math.pow(s, 0.6); }); wd.forEach(function (w) { tot += w + 16; }); // ширина банок в пикселях
    var k = Math.min(U, 1000 / tot), H = Math.max.apply(0, wd) * 1.5 * k, x = (1000 - (tot - 16) * k) / 2, svg = S("svg", { viewBox: "0 0 1000 " + n1(H + 4), role: "img", "aria-label": "Сколько банок краски взять" });
    show.forEach(function (s, i) {
      var w = wd[i] * k, h = w * 1.08, y = H - h;
      S("path", { d: "M" + n1(x + w * 0.07) + " " + n1(y + 4) + "C" + n1(x + w * 0.1) + " " + n1(y - w * 0.46) + " " + n1(x + w * 0.9) + " " + n1(y - w * 0.46) + " " + n1(x + w * 0.93) + " " + n1(y + 4), "class": "rm-h" }, svg);
      box(svg, x, y, w, h, "rm-k").setAttribute("rx", n1(w * 0.05)); box(svg, x, y + h * 0.34, w, h * 0.38, "rm-kl"); box(svg, x - w * 0.03, y - w * 0.02, w * 1.06, w * 0.12, "rm-kc").setAttribute("rx", n1(w * 0.04));
      T(svg, x + w / 2, y + h * 0.53 + 5 * k, fmt(s, 1) + " л", "rm-c rm-kt", Math.max(11.5, 15 * k / U)); x += w + 16 * k;
    });
    return svg;
  }

  // ---------- страница калькулятора
  var root = $("rm"), KIND = root && root.getAttribute("data-k"), out = $("rm-out"), TITLE = { oboi: "Обои", plitka: "Плитка", laminat: "Ламинат", kraska: "Краска" }, sent = {};
  function num(id) { var e = $(id); return e ? Math.max(0, parseFloat(String(e.value).replace(",", ".").replace(/\s/g, "")) || 0) : 0; }
  function seg(id) { var b = root.querySelector('[data-seg="' + id + '"] [aria-pressed=true]'); return b ? b.getAttribute("data-v") : ""; }
  function show(id, on) { var e = $(id); if (e) e.hidden = !on; }
  function nb(s) { return String(s).replace(/(\d) (?=(?:м²|мм|см|м|л|кг|г|шт\.|₽)(?![а-яё]))/g, "$1\u00a0").replace(/(\d) × (?=\d)/g, "$1\u00a0×\u00a0").replace(/(\d) (?=(?:штук|короб|рулон|пач|меш|планк|планок|упаков|досок|доск|полос|плит))/g, "$1\u00a0"); } // число не отрывается от единицы
  function answer(big, sub) { var a = el("div", "rm-a"); a.setAttribute("aria-live", "polite"); a.appendChild(el("p", "rm-n", big)); if (sub) a.appendChild(el("p", "rm-u", nb(sub))); return a; }
  function note(t, c) { return el("p", c || "rm-p", nb(t)); }

  var LK = "dz_remont", lines = [];
  function text(title, ls) { return title + ":\n" + ls.map(function (x) { return "• " + x[0] + (x[1] ? ": " + x[1] : ""); }).join("\n"); }
  function listCard(ls) {
    lines = ls; var c = el("div", "rm-l"), ul = el("ul", ""), all = read(LK, {});
    c.appendChild(el("h2", "res-h", "Список в магазин"));
    ls.forEach(function (x) { var li = el("li", ""); li.appendChild(el("span", "", nb(x[0]))); if (x[1]) li.appendChild(el("b", "", nb(x[1]))); ul.appendChild(li); }); c.appendChild(ul);
    var nav = el("div", "cta"), s = el("button", "btn btn-dk", D.touch ? "Отправить список" : "Скопировать список"), a = el("button", "btn", all[KIND] ? "Обновить в общем списке" : "Добавить в общий список"); s.type = a.type = "button";
    s.addEventListener("click", function () { D.goal("remont_list"); D.send(text(TITLE[KIND], ls), "Список скопирован, вставьте его в заметки или сообщение"); });
    a.addEventListener("click", function () { var v = read(LK, {}); v[KIND] = ls; keep(LK, v); D.goal("remont_add"); a.textContent = "Обновить в общем списке"; D.toast("Добавлено в общий список. ", "/remont/#spisok", "Открыть"); });
    nav.appendChild(s); nav.appendChild(a); c.appendChild(nav); return c;
  }

  function jump() { var b = el("button", "rm-j1", "Сдвинуть к центру"); b.type = "button"; b.addEventListener("click", function () { press(root.querySelector('[data-seg="from"] [data-v="c"]')); run(); }); return b; }

  // цена: одна строка под ответом
  function money(id, n, what) { var p = num(id); return p ? "За " + what + " выйдет " + D.rub(Math.round(p * n)) + "." : ""; }

  var DRAW = {
    oboi: function () {
      var one = seg("mode") === "wall", l = num("r-l"), w = num("r-w"), h = num("r-h"); show("r-wf", !one);
      if (!l || (!one && !w) || !h) return note("Впишите размеры комнаты, и здесь появится расчёт.");
      var rl = seg("roll").split("x"), own = seg("roll") === "own"; show("r-own", own);
      var o = { walls: one ? [l] : [l, w, l, w], p: one ? l : 2 * (l + w), h: h, doors: Math.round(num("r-d")), wins: Math.round(num("r-o")), dw: num("r-dw") || 0.9, dh: num("r-dh") || 2.1, ww: num("r-ww") || 1.5, wh: num("r-wh") || 1.5, w: own ? num("r-rw") / 100 : +rl[0], len: own ? num("r-rl") : +rl[1], rap: num("r-rap") / 100, shift: seg("match") === "half" };
      show("r-mt", o.rap > 0); if (!o.w || !o.len) return note("Впишите ширину и длину рулона, они указаны на этикетке.");
      if (h > 6 || o.p > 200) return note("Проверьте размеры: они должны быть в метрах.", "err");
      var r = C.oboi(o); if (r.err) return note(r.err, "err");
      var f = document.createDocumentFragment(), rn = many(r.rolls, "рулон", "рулона", "рулонов");
      f.appendChild(answer(rn, "Возьмите " + (r.rolls + 1) + ": запасной выручит, если полоса порвётся или окажется с браком."));
      f.appendChild(note("Из рулона выходит " + many(r.per, "полоса", "полосы", "полос") + " по " + fmt(r.strip) + " м" + (o.rap ? " с подгонкой рисунка" : ", это высота стены и по 5 см на подрезку сверху и снизу") + ". На " + (one ? "стену" : "комнату") + " нужно " + many(r.full, "целая полоса", "целые полосы", "целых полос") + (r.small ? " и " + many(r.small, "короткий кусок", "коротких куска", "коротких кусков") + " у окон и дверей" : "") + ". " + money("r-pr", r.rolls + 1, many(r.rolls + 1, "рулон", "рулона", "рулонов"))));
      f.appendChild(fig(drawOboi(r, o), "Стены в развёртке. Каждая полоска на рисунке это одна полоса обоев."));
      f.appendChild(fig(drawCut(r, o.len - (o.rap && o.shift ? o.rap / 2 : 0)), r.small ? "Как резать рулоны, метры. Оранжевым отмечены куски для окон и дверей: они вырезаны из остатков." : "Как резать рулоны, метры."));
      f.appendChild(listCard([["Обои " + fmt(o.w) + " × " + fmt(o.len) + " м", many(r.rolls + 1, "рулон", "рулона", "рулонов")], ["Обойный клей, пачки по 250 г", many(ceil(r.area / 25), "пачка", "пачки", "пачек")], ["Грунтовка для стен", fmt(Math.max(1, ceil(r.area * 0.15)), 0) + " л"], ["Валик или кисть для клея", ""], ["Шпатель или щётка, чтобы разгладить", ""], ["Нож со сменными лезвиями", ""], ["Уровень, чтобы первая полоса встала ровно", ""]]));
      return f;
    },
    plitka: function () {
      var wall = seg("mode") === "wall", l = num("r-l"), w = num("r-w"); $("r-ll").textContent = wall ? "Длина стен вместе, м" : "Длина, м"; $("r-wl").textContent = wall ? "Высота плитки, м" : "Ширина, м"; show("r-mf", wall);
      if (!l || !w) return note("Впишите размеры, и здесь появится расчёт.");
      var v = seg("size"), own = v === "own"; show("r-own", own); var a = own ? num("r-a") : +v.split("x")[0], b = own ? num("r-b") : +v.split("x")[1]; if (!a || !b) return note("Впишите размер плитки в сантиметрах.");
      if (seg("turn") === "y") { var z = a; a = b; b = z; }
      var o = { l: l, w: w, a: a / 100, b: b / 100, seam: num("r-s") / 1000, lay: seg("lay"), from: seg("from"), minus: wall ? num("r-m") : 0, box: num("r-box") || 1.44 }; show("r-ff", o.lay !== "diag");
      if (l * w > 1500) return note("Проверьте размеры: они должны быть в метрах.", "err");
      var r = C.plitka(o); if (r.err) return note(r.err, "err");
      var f = document.createDocumentFragment(), big = Math.max(a, b), glue = r.area * C.klej(big), gr = r.area * C.zatirka(a * 10, b * 10, wall ? 7 : 8, Math.max(1, num("r-s"))) * 1.1;
      f.appendChild(answer(many(r.total, "плитка", "плитки", "плиток"), "Это " + many(r.boxes, "коробка", "коробки", "коробок") + " по " + r.per + " шт. и " + fmt(r.total * o.a * o.b) + " м² плитки на " + fmt(r.area) + " м² " + (wall ? "стен" : "пола") + "."));
      f.appendChild(note((o.lay === "diag" ? "По диагонали обрезков больше: на подрезку заложено 10%, на бой ещё 5%. " : "Целиком ляжет " + many(r.whole, "плитка", "плитки", "плиток") + ", подрезать придётся " + r.cut + ". Обрезки идут в дело, на бой заложено 5%. ") + money("r-pr", r.boxes * r.per * o.a * o.b, many(r.boxes, "коробку", "коробки", "коробок"))));
      if (o.lay !== "diag") {
        var bad = [], better = []; [[r.ex, r.a, l], [r.ey, r.b, w]].forEach(function (q) { if (q[0] && q[0] < q[1] / 3) { bad.push(fmt(q[0] * 100, 0)); better.push(fmt(mid(q[2], q[1]) * 100, 0)); } });
        if (bad.length && o.from !== "c") f.appendChild(note("У стены останется узкая полоска: " + bad.join(" и ") + " см. Выберите «От центра», тогда у обеих стен будет по " + better.join(" и ") + " см: так красивее и плитка меньше колется.", "rm-w1")).appendChild(jump());
      }
      f.appendChild(fig(drawPlitka(r, o), o.lay === "diag" ? "Раскладка по диагонали." : "Оранжевым отмечены плитки, которые придётся подрезать."));
      f.appendChild(listCard([["Плитка " + fmt(a) + " × " + fmt(b) + " см", many(r.boxes, "коробка", "коробки", "коробок") + ", " + many(r.boxes * r.per, "штука", "штуки", "штук")], ["Плиточный клей, мешки по 25 кг", many(Math.max(1, ceil(glue / 25)), "мешок", "мешка", "мешков")], ["Затирка", fmt(Math.max(0.5, gr), 1) + " кг"], ["Грунтовка", fmt(Math.max(1, ceil(r.area * 0.2)), 0) + " л"], ["Крестики" + (big >= 40 ? " или система выравнивания" : "") + " под шов " + fmt(num("r-s"), 1) + " мм", ""], ["Зубчатый шпатель " + (big <= 10 ? 4 : big <= 15 ? 6 : big <= 25 ? 8 : big <= 30 ? 10 : 12) + " мм", ""], ["Плиткорез или диск по керамике", ""]]));
      return f;
    },
    laminat: function () {
      var l = num("r-l"), w = num("r-w"); if (!l || !w) return note("Впишите размеры комнаты, и здесь появится расчёт.");
      var v = seg("size"), own = v === "own", s = v.split("x"); show("r-own", own);
      var o = { l: l, w: w, a: own ? num("r-a") / 1000 : s[0] / 1000, b: own ? num("r-b") / 1000 : s[1] / 1000, pack: Math.max(1, Math.round(own ? num("r-n") : +s[2])) }, long = Math.max(l, w), short = Math.min(l, w), along = seg("dir") !== "short";
      o.l = along ? long : short; o.w = along ? short : long; if (!o.a || !o.b) return note("Впишите размер доски в миллиметрах.");
      if (l * w > 1000) return note("Проверьте размеры: они должны быть в метрах.", "err");
      var r = C.laminat(o); if (r.err) return note(r.err, "err");
      var f = document.createDocumentFragment(), d = Math.round(num("r-d")), pl = Math.max(0, r.per - d * 0.8);
      f.appendChild(answer(many(r.packs, "упаковка", "упаковки", "упаковок"), "На пол уйдёт " + many(r.boards, "доска", "доски", "досок") + ", в упаковке их " + o.pack + ". " + (r.spare ? "Останется " + many(r.spare, "запасная", "запасные", "запасных") + "." : "Запаса не останется, возьмите ещё одну упаковку.")));
      f.appendChild(note("Обрезок длиннее 30 см начинает следующий ряд, стыки в соседних рядах расходятся минимум на 30 см, у стен остаётся зазор 1 см. На подрезку уходит " + fmt(Math.max(0, r.waste * 100), 0) + "%. " + money("r-pr", r.packs, many(r.packs, "упаковку", "упаковки", "упаковок"))));
      if (r.last < 0.05) f.appendChild(note("Последний ряд выйдет шириной всего " + fmt(r.last * 100, 1) + " см. Распилите вдоль и первый ряд: по " + fmt((r.last + o.b) / 2 * 100, 1) + " см с каждой стороны.", "rm-w1"));
      f.appendChild(fig(drawLaminat(r, o), "Оранжевым отмечены доски, которые придётся отпилить. Рядов: " + r.n + "."));
      f.appendChild(listCard([["Ламинат " + fmt(o.a * 1000, 0) + " × " + fmt(o.b * 1000, 0) + " мм", many(r.packs + (r.spare ? 0 : 1), "упаковка", "упаковки", "упаковок")], ["Подложка", fmt(ceil(r.area * 1.05), 0) + " м²"], ["Плинтус, планки по 2,5 м", many(Math.max(1, ceil(pl / 2.5)), "планка", "планки", "планок")], ["Внутренние углы для плинтуса", "4 штуки"], ["Порожек к двери", d ? many(d, "штука", "штуки", "штук") : ""], ["Клинья для зазора у стены", ""], ["Пила или лобзик, рулетка, угольник", ""]].filter(function (x) { return x[0] !== "Порожек к двери" || d; })));
      return f;
    },
    kraska: function () {
      var m = seg("mode"), l = num("r-l"), w = num("r-w"), h = num("r-h"), S_; show("r-lf", m !== "own"); show("r-wf", m !== "own"); show("r-hf", m === "wall"); show("r-op", m === "wall"); show("r-sf", m === "own");
      S_ = m === "own" ? num("r-s") : m === "top" ? l * w : Math.max(0, 2 * (l + w) * h - Math.round(num("r-d")) * 0.9 * 2.1 - Math.round(num("r-o")) * 1.5 * 1.5);
      if (!S_) return note("Впишите размеры, и здесь появится расчёт."); if (S_ > 3000) return note("Проверьте размеры: они должны быть в метрах.", "err");
      var own = seg("base") === "own"; show("r-own", own); var o = { area: S_, cov: own ? num("r-cov") : +seg("base"), coats: Math.max(1, Math.round(num("r-c"))), sizes: seg("cans").split("x").map(Number) }; if (!o.cov) return note("Впишите расход с банки, сколько м² красит один литр.");
      var r = C.kraska(o), f = document.createDocumentFragment(), cans = o.sizes.map(function (s, i) { return [s, r.cans.n[i]]; }).filter(function (x) { return x[1]; }).sort(function (a, b) { return b[0] - a[0]; }).map(function (x) { return (x[1] > 1 ? x[1] + " × " : "") + fmt(x[0], 1) + " л"; }).join(" + ");
      var solo = r.cans.n.reduce(function (z, x) { return z + x; }, 0) === 1; if (solo) cans = "1 банка, " + cans;
      f.appendChild(answer(fmt(r.r, 1) + " л краски", solo ? "Хватит одной банки на " + fmt(r.cans.vol, 1) + " л." : "Возьмите банки: " + cans + "."));
      f.appendChild(note("Красим " + fmt(S_, 1) + " м² в " + many(o.coats, "слой", "слоя", "слоёв") + ", литра хватает на " + fmt(o.cov, 1) + " м². Чистый расход " + fmt(r.l, 1) + " л, к нему добавлено 10% на валик и подкраску. " + money("r-pr", r.cans.vol, fmt(r.cans.vol, 1) + " л")));
      f.appendChild(fig(drawKraska(r.cans, o.sizes), "Если краску колеруют, заказывайте весь объём сразу: в другой день оттенок может получиться чуть иным."));
      f.appendChild(listCard([["Краска для " + (m === "top" ? "потолка" : "стен"), cans], ["Грунтовка", fmt(Math.max(1, ceil(S_ * 0.15)), 0) + " л"], ["Валик и ванночка", ""], ["Кисть для углов", ""], ["Малярная лента", ""], ["Плёнка на пол и мебель", ""], ["Шпаклёвка, шпатель и шлифовальная бумага, если есть трещины", ""]]));
      return f;
    }
  };

  function run() {
    U = 1000 / Math.max(250, Math.min(720, out.clientWidth - 32)); var f = DRAW[KIND](); out.textContent = ""; out.appendChild(f.nodeType === 11 || f.nodeType === 1 ? f : note(""));
    var st = {}; root.querySelectorAll("input[id]").forEach(function (e) { st[e.id] = e.value; }); root.querySelectorAll("[data-seg]").forEach(function (s) { st["seg:" + s.getAttribute("data-seg")] = seg(s.getAttribute("data-seg")); });
    keep("dz_rm_" + KIND, st); var R = read("dz_room", {}); if (KIND !== "plitka" && !(KIND === "kraska" && seg("mode") === "own") && !(KIND === "oboi" && seg("mode") === "wall")) { ["r-l", "r-w", "r-h", "r-d", "r-o"].forEach(function (i) { if ($(i)) R[i] = $(i).value; }); keep("dz_room", R); }
  }
  function press(b) { b.parentNode.querySelectorAll("button").forEach(function (x) { x.setAttribute("aria-pressed", String(x === b)); }); }

  if (root && out && DRAW[KIND]) {
    var st = read("dz_rm_" + KIND, null), room = read("dz_room", {}), k;
    if (st) for (k in st) { if (k.indexOf("seg:") === 0) { var b = root.querySelector('[data-seg="' + k.slice(4) + '"] [data-v="' + String(st[k]).replace(/[^\w.\-]/g, "") + '"]'); if (b) press(b); } else if ($(k) && root.contains($(k))) $(k).value = st[k]; }
    if (KIND !== "plitka") for (k in room) if (/^r-[lwhdo]$/.test(k) && $(k)) $(k).value = room[k];
    var tm; root.addEventListener("input", function () { clearTimeout(tm); tm = setTimeout(function () { run(); if (!sent[KIND]) { sent[KIND] = 1; D.goal("remont_" + KIND); } }, 120); });
    root.addEventListener("click", function (e) {
      var b = e.target.closest("[data-seg] button"), s = e.target.closest(".stp button");
      if (b) { press(b); run(); }
      if (s) { var i = s.parentNode.querySelector("input"), v = Math.max(+i.getAttribute("min") || 0, Math.min(+i.getAttribute("max") || 9, (parseInt(i.value, 10) || 0) + +s.getAttribute("data-d"))); i.value = v; run(); }
    });
    root.addEventListener("submit", function (e) { e.preventDefault(); });
    var wide = innerWidth; window.addEventListener("resize", function () { if (Math.abs(innerWidth - wide) > 40) { wide = innerWidth; run(); } });
    run();
  }

  // ---------- общий список на /remont/
  var all = $("rm-all");
  if (all) (function draw() {
    var v = read(LK, {}), ks = ["oboi", "plitka", "laminat", "kraska"].filter(function (x) { return Array.isArray(v[x]); }); all.textContent = "";
    if (!ks.length) { all.appendChild(el("p", "empty", "Пока пусто. Посчитайте обои, плитку, ламинат или краску и нажмите «Добавить в общий список».")); return; }
    ks.forEach(function (x) {
      var c = el("div", "rm-l"), h = el("div", "rm-lh"), r = el("button", "x", "\u00d7"), ul = el("ul", ""); r.type = "button"; r.setAttribute("aria-label", "Убрать: " + TITLE[x]);
      r.addEventListener("click", function () { var z = read(LK, {}); delete z[x]; keep(LK, z); draw(); }); h.appendChild(el("h3", "", TITLE[x])); h.appendChild(r); c.appendChild(h);
      v[x].forEach(function (q) { var li = el("li", ""); li.appendChild(el("span", "", nb(q[0]))); if (q[1]) li.appendChild(el("b", "", nb(q[1]))); ul.appendChild(li); }); c.appendChild(ul); all.appendChild(c);
    });
    var nav = el("div", "cta"), s = el("button", "btn btn-ac", D.touch ? "Отправить весь список" : "Скопировать весь список"); s.type = "button";
    s.addEventListener("click", function () { D.goal("remont_all"); D.send(ks.map(function (x) { return text(TITLE[x], v[x]); }).join("\n\n"), "Список скопирован, вставьте его в заметки или сообщение"); }); nav.appendChild(s); all.appendChild(nav);
  })();
})();
