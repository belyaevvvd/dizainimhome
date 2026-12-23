// Подбор подарка по шагам. Без JS форма показывает все вопросы сразу.
// Товары берутся из window.GIFTS (файл js/gifts.js пишет build.py).
(function () {
  var form = document.getElementById("quiz");
  var out = document.getElementById("res");
  if (!form || !out) return;
  var picker = form.parentNode;
  var steps = Array.prototype.slice.call(form.querySelectorAll(".q"));
  var bar = picker.querySelector(".prog i");
  var back = form.querySelector("[data-back]");
  var cur = 0;
  picker.classList.add("js");

  function show(i) {
    cur = Math.max(0, Math.min(i, steps.length - 1));
    steps.forEach(function (s, k) { s.classList.toggle("on", k === cur); });
    if (bar) bar.style.width = Math.round((cur / steps.length) * 100) + "%";
    back.hidden = cur === 0;
  }

  // Возраст: варианты и формулировка зависят от того, кому дарим
  var Q_AGE = { mame: "Сколько ей лет?", podruge: "Сколько ей лет?", zhene: "Сколько ей лет?", devushke: "Сколько ей лет?", rebenku: "Сколько лет ребёнку?", sebe: "Сколько вам лет?" };
  var Q_HAS = { mame: "Что у неё уже есть?", podruge: "Что у неё уже есть?", zhene: "Что у неё уже есть?", devushke: "Что у неё уже есть?", rebenku: "Что у ребёнка уже есть?", sebe: "Что у вас уже есть?" };
  function fitAge() {
    var komu = (form.querySelector('input[name="komu"]:checked') || {}).value || "";
    var ageStep = form.querySelector('input[name="vozrast"]');
    ageStep = ageStep && ageStep.closest(".q");
    if (ageStep) {
      ageStep.querySelector(".q-t").textContent = Q_AGE[komu] || "Сколько ему лет?";
      Array.prototype.forEach.call(ageStep.querySelectorAll(".opt[data-for]"), function (o) {
        var fit = !komu || (" " + o.getAttribute("data-for") + " ").indexOf(" " + komu + " ") >= 0;
        o.hidden = !fit;
        if (!fit) o.querySelector("input").checked = false;
      });
    }
    var hasStep = form.querySelector('input[name="est"]');
    hasStep = hasStep && hasStep.closest(".q");
    if (hasStep) hasStep.querySelector(".q-t").textContent = Q_HAS[komu] || "Что у него уже есть?";
  }
  Array.prototype.forEach.call(form.querySelectorAll('input[name="komu"]'), function (r) { r.addEventListener("change", fitAge); });
  fitAge();

  steps.forEach(function (s, k) {
    s.addEventListener("change", function (e) {
      if (e.target.type === "radio") setTimeout(function () { show(k + 1); }, 160);
    });
    var nx = s.querySelector("[data-next]");
    if (nx && nx.type === "button") nx.addEventListener("click", function () { show(k + 1); });
  });
  back.addEventListener("click", function () { out.textContent = ""; picker.classList.remove("done"); show(cur - 1); });

  function val(name) { var el = form.querySelector('input[name="' + name + '"]:checked'); return el ? el.value : ""; }
  function vals(name) { return Array.prototype.map.call(form.querySelectorAll('input[name="' + name + '"]:checked'), function (e) { return e.value; }); }
  function rub(n) { return String(n).replace(/\B(?=(\d{3})+(?!\d))/g, "\u00a0") + "\u00a0₽"; }
  function el(tag, cls, text) { var e = document.createElement(tag); if (cls) e.className = cls; if (text) e.textContent = text; return e; }

  function pick() {
    var komu = val("komu") || "podruge", povod = val("povod"), budget = parseInt(val("budget"), 10) || 0;
    var likes = vals("interes"), has = vals("est");
    var kid = val("vozrast"), NO = { k0: ["konstruktor", "pazl", "kartina", "nastolnaya-igra", "mashinka", "kukla", "shkatulka", "magnity", "opyty", "golovolomka", "ferma", "robot", "kopilka", "igra-para", "karta", "antistress", "foto"], k7: ["igra-para"], k3: ["konstruktor", "pazl", "kartina", "nastolnaya-igra", "magnity", "opyty", "golovolomka", "ferma", "igra-para", "foto"] };
    var list = (window.GIFTS || []).filter(function (g) {
      if (g.o || (NO[kid] || []).indexOf(g.v) >= 0) return false;
      if (komu === "sebe") { if (g.k.indexOf("sebe") < 0 && g.n.indexOf("uyut") < 0 && g.n.indexOf("dekor") < 0) return false; }
      else if (g.k.indexOf(komu) < 0) return false;
      if (budget && g.p > budget) return false;
      if (has.indexOf(g.v) >= 0) return false;
      if (povod && povod !== "ng" && g.v === "igrushki") return false;
      if (komu !== "sebe" && g.v === "himiya") return false;
      return true;
    });
    var age = val("vozrast");
    var AGE = { k0: ["uyut"], k3: ["uyut", "dekor"], k7: ["tekhnika", "turizm"], k12: ["tekhnika", "turizm"], do18: ["tekhnika", "dekor", "uyut"], "18": ["tekhnika", "turizm", "uyut"], "25": ["tekhnika", "turizm", "rybalka", "kukhnya"], "40": ["rybalka", "dacha", "otdyh", "kukhnya"], "60": ["otdyh", "dacha", "uyut", "kukhnya"] };
    var ageLikes = AGE[age] || [];
    list.forEach(function (g) {
      g.s = likes.filter(function (x) { return g.n.indexOf(x) >= 0; }).length * 10
        + ageLikes.filter(function (x) { return g.n.indexOf(x) >= 0; }).length * 2
        + ((povod === "23" && ["rybalka", "turizm", "dacha"].some(function (x) { return g.n.indexOf(x) >= 0; })) ? 3 : 0)
        + ((povod === "novoselye" || povod === "svadba") && ["kukhnya", "uborka", "uyut", "tekhnika"].some(function (x) { return g.n.indexOf(x) >= 0; }) ? 3 : 0)
        + (povod === "uchitel" && ["rabota", "uyut"].some(function (x) { return g.n.indexOf(x) >= 0; }) ? 3 : 0)
        + (g.w || 0) * 4 // необычное выше типичного
        + (g.r || 4);
    });
    list.sort(function (a, b) { return b.s - a.s || b.p - a.p; });
    var seen = {}, res = [];
    list.forEach(function (g) { seen[g.v] = (seen[g.v] || 0) + 1; if (seen[g.v] <= 2 && res.length < 12) res.push(g); });
    return res;
  }

  var WHO = { mame: "маме", pape: "папе", muzhu: "мужу", drugu: "другу", podruge: "подруге", kollegam: "коллеге", rukovoditelyu: "руководителю", rebenku: "ребёнку", devushke: "девушке", zhene: "жене", sebe: "для дома" };

  function render(res) {
    out.textContent = "";
    picker.classList.add("done");
    if (!res.length) {
      var box = el("div", "res-empty");
      box.appendChild(el("h2", "", "Под такие условия пока ничего нет"));
      box.appendChild(el("p", "", "Увеличьте бюджет или снимите пару отметок в «что уже есть». Новые подарки добавляются каждые несколько дней."));
      out.appendChild(box);
    } else {
      out.appendChild(el("h2", "res-h", (val("komu") === "sebe" ? "Вещи для дома" : "Подарки " + (WHO[val("komu")] || "")) + ": " + (window.DZ ? DZ.plural(res.length, "идея", "идеи", "идей") : res.length)));
      var ol = el("ol", "gifts");
      res.forEach(function (g, i) {
        var li = el("li", "gift pop");
        li.style.setProperty("--d", (i * 80) + "ms");
        var a = el("a", "gift-img");
        a.href = g.l; a.rel = "sponsored nofollow noopener"; a.target = "_blank";
        var im = document.createElement("img");
        im.src = g.i; im.alt = g.t; im.width = 300; im.height = 300; im.loading = "lazy";
        a.appendChild(im);
        li.appendChild(a);
        li.appendChild(el("h3", "", g.t));
        var meta = el("p", "gift-meta");
        meta.appendChild(el("b", "", rub(g.p)));
        if (g.r) meta.appendChild(el("span", "", "★ " + String(g.r).replace(".", ",")));
        li.appendChild(meta);
        var b = el("a", "btn btn-dk", "На Маркет");
        b.href = g.l; b.rel = "sponsored nofollow noopener"; b.target = "_blank";
        li.appendChild(b);
        if (window.DZ) li.appendChild(DZ.heart(g.ym, g.t));
        ol.appendChild(li);
      });
      out.appendChild(ol);
    }
    var nav = el("div", "cta");
    out.appendChild(nav);
    if (res.length && window.DZ) {
      var sh = el("button", "btn btn-dk", "Поделиться подборкой");
      sh.type = "button";
      sh.addEventListener("click", function () { DZ.send("Помоги выбрать подарок, вот что нашлось: " + location.origin + "/chto-podarit/" + hash(), "Ссылка на подборку скопирована"); });
      nav.appendChild(sh);
    }
    var again = el("button", "btn", "Подобрать заново");
    again.type = "button";
    again.addEventListener("click", function () { form.reset(); out.textContent = ""; picker.classList.remove("done"); clearHash(); show(0); picker.scrollIntoView({ behavior: "smooth", block: "center" }); });
    nav.appendChild(again);
  }

  form.addEventListener("submit", function (e) {
    e.preventDefault();
    if (bar) bar.style.width = "100%";
    render(pick());
    if (window.DZ) DZ.goal("quiz_done");
    try { history.replaceState(null, "", hash()); } catch (x) {}
    out.scrollIntoView({ behavior: "smooth", block: "start" });
  });

  // состояние подбора живёт в адресе: #komu=mame&budget=1000&go=1. Так работают ссылки с главной и «Поделиться»
  function hash() {
    var a = [];
    ["komu", "vozrast", "povod", "budget"].forEach(function (n) { if (val(n)) a.push(n + "=" + val(n)); });
    ["interes", "est"].forEach(function (n) { if (vals(n).length) a.push(n + "=" + vals(n).join(",")); });
    return "#" + a.concat("go=1").join("&");
  }
  function clearHash() { try { history.replaceState(null, "", location.pathname); } catch (x) {} }
  function fromHash() {
    var q = {};
    location.hash.slice(1).split("&").forEach(function (p) { var i = p.indexOf("="); if (i > 0) q[p.slice(0, i)] = p.slice(i + 1); });
    if (!q.komu) return false;
    Array.prototype.forEach.call(form.elements, function (e) { if (e.name && q[e.name] && q[e.name].split(",").indexOf(e.value) >= 0) e.checked = true; });
    if (!val("komu")) return false;
    fitAge();
    if (q.go) { if (bar) bar.style.width = "100%"; render(pick()); } else show(1);
    return true;
  }
  window.addEventListener("hashchange", function () { form.reset(); out.textContent = ""; picker.classList.remove("done"); if (!fromHash()) show(0); });
  if (!fromHash()) show(0);
})();
