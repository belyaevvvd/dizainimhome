// Подбор подарка: фильтрует товары из подборок (window.GIFTS, его пишет build.py) по ответам формы.
(function () {
  var form = document.getElementById("quiz");
  var out = document.getElementById("res");
  if (!form || !out) return;

  function val(name) {
    var el = form.querySelector('input[name="' + name + '"]:checked');
    return el ? el.value : "";
  }
  function vals(name) {
    return Array.prototype.map.call(form.querySelectorAll('input[name="' + name + '"]:checked'), function (e) { return e.value; });
  }
  function rub(n) {
    return String(n).replace(/\B(?=(\d{3})+(?!\d))/g, "\u00a0") + "\u00a0₽";
  }
  function el(tag, cls, text) {
    var e = document.createElement(tag);
    if (cls) e.className = cls;
    if (text) e.textContent = text;
    return e;
  }

  function pick() {
    var komu = val("komu"), povod = val("povod"), budget = parseInt(val("budget"), 10) || 0;
    var likes = vals("interes"), has = vals("est");
    var list = (window.GIFTS || []).filter(function (g) {
      if (komu === "sebe") { if (g.k.indexOf("sebe") < 0 && g.n.indexOf("uyut") < 0 && g.n.indexOf("dekor") < 0) return false; }
      else if (g.k.indexOf(komu) < 0) return false;
      if (budget && g.p > budget) return false;
      if (has.indexOf(g.v) >= 0) return false;
      if (povod !== "ng" && g.v === "igrushki") return false;
      if (komu !== "sebe" && g.v === "himiya") return false;
      return true;
    });
    list.forEach(function (g) {
      g.s = likes.filter(function (x) { return g.n.indexOf(x) >= 0; }).length * 10 + (g.r || 4);
    });
    list.sort(function (a, b) { return b.s - a.s || b.p - a.p; });
    // не больше двух вещей одного вида, чтобы результат был разнообразным
    var seen = {}, res = [];
    list.forEach(function (g) {
      seen[g.v] = (seen[g.v] || 0) + 1;
      if (seen[g.v] <= 2 && res.length < 6) res.push(g);
    });
    return { res: res, likes: likes };
  }

  function render(r) {
    out.textContent = "";
    if (!r.res.length) {
      var box = el("div", "res-empty");
      box.appendChild(el("h2", "", "Под такие условия пока ничего нет"));
      box.appendChild(el("p", "", "Попробуйте увеличить бюджет или снять пару галочек в «что уже есть». Мы добавляем новые подборки каждые несколько дней."));
      out.appendChild(box);
      return;
    }
    var h = el("h2", "res-h", "Вот что можно подарить");
    out.appendChild(h);
    var ol = el("ol", "pcs res-list");
    r.res.forEach(function (g, i) {
      var li = el("li", "pc pop");
      li.style.setProperty("--d", (i * 90) + "ms");
      var a = el("a", "pc-img");
      a.href = g.l; a.rel = "sponsored nofollow noopener"; a.target = "_blank";
      a.appendChild(el("span", "num", String(i + 1)));
      var im = document.createElement("img");
      im.src = g.i; im.alt = g.t; im.width = 300; im.height = 300; im.loading = "lazy";
      a.appendChild(im);
      var tx = el("div", "pc-tx");
      tx.appendChild(el("h3", "", g.t));
      if (g.d) tx.appendChild(el("p", "", g.d));
      var meta = el("div", "pc-meta");
      meta.appendChild(el("b", "", rub(g.p)));
      if (g.r) meta.appendChild(el("span", "rt", "★ " + String(g.r).replace(".", ",")));
      if (/^YM/.test(g.ym)) meta.appendChild(el("span", "ym", "Артикул " + g.ym));
      tx.appendChild(meta);
      var b = el("a", "btn btn-dk", "Смотреть на Маркете");
      b.href = g.l; b.rel = "sponsored nofollow noopener"; b.target = "_blank";
      tx.appendChild(b);
      li.appendChild(a); li.appendChild(tx);
      ol.appendChild(li);
    });
    out.appendChild(ol);
    var again = el("button", "btn", "Подобрать ещё раз");
    again.type = "button";
    again.addEventListener("click", function () { form.scrollIntoView({ behavior: "smooth" }); });
    out.appendChild(again);
  }

  form.addEventListener("submit", function (e) {
    e.preventDefault();
    render(pick());
    out.scrollIntoView({ behavior: "smooth", block: "start" });
  });
})();
