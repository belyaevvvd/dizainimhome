// Избранное, каталог с отбором и ближайшие праздники
(function () {
  var KEY = "dz_fav", mem = [];
  function get() { try { return JSON.parse(localStorage.getItem(KEY) || "[]"); } catch (e) { return mem; } }
  function set(v) { mem = v; try { localStorage.setItem(KEY, JSON.stringify(v)); } catch (e) {} paint(); }
  function all(q, r) { return [].slice.call((r || document).querySelectorAll(q)); }
  function goal(n) { var s = document.querySelector('script[src*="metrika/tag.js"]'), id = s && (s.src.match(/id=(\d+)/) || [])[1]; if (id && window.ym) window.ym(Number(id), "reachGoal", n); }
  function days(iso) { var p = iso.split("-"), n = new Date(); return Math.round((Date.UTC(p[0], p[1] - 1, p[2]) - Date.UTC(n.getFullYear(), n.getMonth(), n.getDate())) / 864e5); }
  function plural(n, a, b, c) { var d = n % 100; if (d > 10 && d < 20) return c; d = n % 10; return d === 1 ? a : d > 1 && d < 5 ? b : c; }
  document.documentElement.classList.add("js");

  function paint() {
    var f = get();
    all("[data-fav]").forEach(function (b) { b.setAttribute("aria-pressed", f.indexOf(b.getAttribute("data-fav")) >= 0 ? "true" : "false"); });
    all(".favl i").forEach(function (i) { i.textContent = f.length; i.hidden = !f.length; });
  }
  document.addEventListener("click", function (e) {
    var b = e.target.closest && e.target.closest("[data-fav]"); if (!b) return;
    var f = get(), id = b.getAttribute("data-fav"), k = f.indexOf(id);
    if (k < 0) { f.push(id); goal("fav_add"); } else f.splice(k, 1);
    set(f);
  });

  // Ближайшие праздники
  var soon = document.querySelector("[data-soon]");
  if (soon) {
    var shown = 0, seen = {};
    all(".soon-c", soon).forEach(function (c) {
      var n = days(c.getAttribute("data-date")), ok = n >= 0 && shown < 3 && !seen[c.getAttribute("href")];
      c.hidden = !ok; if (!ok) return;
      shown++; seen[c.getAttribute("href")] = 1;
      c.querySelector(".soon-d").textContent = n === 0 ? "сегодня" : n === 1 ? "завтра" : "через " + n + " " + plural(n, "день", "дня", "дней");
    });
  }

  // Каталог
  var flt = document.querySelector("[data-catalog]");
  if (flt) (function () {
    var list = document.querySelector(".cat"), items = all(".gift", list), sels = all("select", flt), note = flt.querySelector(".flt-n"), tail = note.textContent.split(",").slice(1).join(",");
    var more = document.querySelector(".cat-m"), none = document.querySelector(".cat-0"), lim = 24;
    function v(k) { return sels.filter(function (s) { return s.getAttribute("data-f") === k; })[0].value; }
    function num(e, a) { return +e.getAttribute(a); }
    new URLSearchParams(location.search).forEach(function (val, k) { sels.forEach(function (s) { if (s.getAttribute("data-f") === k) s.value = val; if (!s.value && s.selectedIndex < 0) s.selectedIndex = 0; }); });
    function draw() {
      var k = v("k"), n = v("n"), p = +v("p"), s = v("s");
      items.sort(function (a, b) { return s === "a" ? num(a, "data-p") - num(b, "data-p") : s === "d" ? num(b, "data-p") - num(a, "data-p") : num(b, "data-r") - num(a, "data-r") || num(a, "data-p") - num(b, "data-p"); });
      var c = 0;
      items.forEach(function (g) {
        var ok = (!k || (" " + g.getAttribute("data-k") + " ").indexOf(" " + k + " ") >= 0) && (!n || (" " + g.getAttribute("data-n") + " ").indexOf(" " + n + " ") >= 0) && (!p || num(g, "data-p") <= p);
        if (ok) c++;
        g.hidden = !ok || c > lim; list.appendChild(g);
      });
      note.textContent = c + " " + plural(c, "вещь", "вещи", "вещей") + "," + tail;
      more.hidden = c <= lim; none.hidden = c > 0;
    }
    flt.addEventListener("change", function () {
      lim = 24; draw(); goal("catalog_filter");
      var u = sels.filter(function (s) { return s.selectedIndex > 0; }).map(function (s) { return s.getAttribute("data-f") + "=" + s.value; }).join("&");
      history.replaceState(null, "", location.pathname + (u ? "?" + u : ""));
    });
    more.addEventListener("click", function () { lim += 24; draw(); });
    draw();
  })();

  // Страница избранного: свой список или список из ссылки
  var fv = document.querySelector("[data-favs]");
  if (fv) (function () {
    var list = fv.querySelector(".cat"), none = fv.querySelector(".cat-0"), acts = fv.querySelector("[data-acts]"), lead = fv.querySelector("[data-lead]");
    var shared = location.hash.slice(1).split(",").filter(function (x) { return /^[A-Za-z0-9]{4,24}$/.test(x); });
    var heart = document.querySelector(".favl svg");
    function mk(t, c, x) { var e = document.createElement(t); if (c) e.className = c; if (x) e.textContent = x; return e; }
    function row(g) {
      var li = mk("li", "gift"), a = mk("a", "gift-img"), im = mk("img"), b = mk("button", "fav"), m = mk("div", "pc-meta"), go = mk("a", "btn btn-dk", "На Маркет");
      im.src = g.i; im.alt = g.t; im.width = im.height = 300; im.loading = "lazy"; a.appendChild(im);
      [a, go].forEach(function (x) { x.href = g.l; x.target = "_blank"; x.rel = "sponsored nofollow noopener"; });
      b.type = "button"; b.setAttribute("data-fav", g.ym); b.setAttribute("aria-label", "Сохранить: " + g.t); b.appendChild(heart.cloneNode(true));
      m.appendChild(mk("b", "", new Intl.NumberFormat("ru-RU").format(g.p) + " ₽")); if (g.r) m.appendChild(mk("span", "rt", "★ " + String(g.r).replace(".", ",")));
      [a, b, mk("h3", "", g.t), m, go].forEach(function (x) { li.appendChild(x); }); return li;
    }
    function draw() {
      var ids = shared.length ? shared : get(), got = (window.GIFTS || []).filter(function (g) { return ids.indexOf(g.ym) >= 0; });
      list.textContent = ""; got.forEach(function (g) { list.appendChild(row(g)); });
      none.hidden = got.length > 0; acts.hidden = !got.length || shared.length > 0;
      if (shared.length && got.length) { fv.querySelector("h1").textContent = "Список желаний"; lead.textContent = "Этим списком с вами поделились. Выберите подарок, сердечко сохранит его и в ваше избранное."; }
      paint();
    }
    fv.querySelector("[data-share]").addEventListener("click", function () {
      var b = this, u = location.origin + "/izbrannoe/#" + get().join(",");
      function ok() { b.textContent = "Ссылка скопирована"; goal("fav_share"); setTimeout(function () { b.textContent = "Скопировать ссылку на список"; }, 2500); }
      if (navigator.share && /Mobi|Android/i.test(navigator.userAgent)) navigator.share({ title: "Мой список желаний", url: u }).then(function () { goal("fav_share"); }, function () {});
      else if (navigator.clipboard) navigator.clipboard.writeText(u).then(ok);
    });
    fv.querySelector("[data-clear]").addEventListener("click", function () { set([]); draw(); });
    document.addEventListener("DOMContentLoaded", draw); // gifts.js грузится после этого файла
  })();
  paint();
})();
