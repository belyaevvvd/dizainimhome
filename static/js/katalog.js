// Поиск и фильтры каталога. Карточки уже есть на странице, скрипт их скрывает и сортирует.
(function () {
  var ul = document.getElementById("kat"); if (!ul) return;
  var $ = function (i) { return document.getElementById(i); };
  var q = $("q"), k = $("f-k"), p = $("f-p"), n = $("f-n"), s = $("f-s");
  function norm(t) { return t.toLowerCase().replace(/ё/g, "е"); }
  var items = Array.prototype.map.call(ul.children, function (li, i) {
    return { li: li, i: i, t: norm(li.querySelector("h3").textContent), k: " " + li.getAttribute("data-k") + " ", n: " " + li.getAttribute("data-n") + " ", p: +li.getAttribute("data-p"), r: +li.getAttribute("data-r"), w: li.hasAttribute("data-w") ? 1 : 0 };
  });
  // простая основа слова: «кружки» найдёт «кружка»
  function stem(w) { return w.length > 4 ? w.slice(0, w.length > 6 ? -2 : -1) : w; }
  function run() {
    var ws = norm(q.value).split(/\s+/).filter(Boolean).map(stem), c = 0;
    items.forEach(function (x) {
      var ok = ws.every(function (w) { return x.t.indexOf(w) >= 0; }) && (!k.value || x.k.indexOf(" " + k.value + " ") >= 0) && (!n.value || x.n.indexOf(" " + n.value + " ") >= 0) && (!p.value || x.p <= +p.value);
      x.li.hidden = !ok; if (ok) c++;
    });
    $("cnt").textContent = DZ.plural(c, "товар", "товара", "товаров");
    $("none").hidden = c > 0;
    var u = new URLSearchParams();
    [["q", q.value.trim()], ["komu", k.value], ["do", p.value], ["lyubit", n.value], ["sort", s.value]].forEach(function (a) { if (a[1]) u.set(a[0], a[1]); });
    try { history.replaceState(null, "", location.pathname + (u.toString() ? "?" + u : "")); } catch (e) {}
  }
  function sort() {
    var v = s.value;
    items.slice().sort(function (a, b) { return v === "p" ? a.p - b.p : v === "-p" ? b.p - a.p : v === "-r" ? b.r - a.r || a.i - b.i : v === "neob" ? b.w - a.w || a.i - b.i : a.i - b.i; }).forEach(function (x) { ul.appendChild(x.li); });
  }
  var u = new URLSearchParams(location.search);
  if (location.hash === "#poisk") q.focus({ preventScroll: true });
  q.value = u.get("q") || ""; k.value = u.get("komu") || ""; p.value = u.get("do") || ""; n.value = u.get("lyubit") || ""; s.value = u.get("sort") || "";
  [k, p, n, s].forEach(function (e) { if (e.selectedIndex < 0) e.value = ""; });
  var t; q.addEventListener("input", function () { clearTimeout(t); t = setTimeout(run, 120); });
  [k, p, n].forEach(function (e) { e.addEventListener("change", function () { run(); DZ.goal("catalog_filter"); }); });
  s.addEventListener("change", function () { sort(); run(); });
  if (s.value) sort();
  run();
})();
