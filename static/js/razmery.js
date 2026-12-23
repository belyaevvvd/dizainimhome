// Размер одежды и обуви по меркам. Все числа берутся из таблиц на странице (data-атрибуты строк), здесь только логика.
(function () {
  var root = document.getElementById("size"); if (!root || !window.DZ) return;
  var $ = function (i) { return document.getElementById(i); }, el = DZ.el, out = $("z-out"), mode = "w", shoe = "sw", hits = [], sent = {};
  function rows(t) { return [].slice.call(document.querySelectorAll('tr[data-t="' + t + '"]')); }
  function num(id) { return parseFloat($(id).value.replace(",", ".")) || 0; }
  function a(r, k) { return r.getAttribute("data-" + k); }
  // первая строка, верхняя граница которой не меньше мерки; low: насколько мерка может быть ниже самой маленькой строки
  function find(rs, k, v, low) {
    if (!v || v < +a(rs[0], k) - low) return -1;
    for (var i = 0; i < rs.length; i++) if (v <= +a(rs[i], k)) return i;
    return -1;
  }
  function err(t) { out.appendChild(el("p", "err", t)); }
  function card(big, facts, notes) {
    var c = el("div", "who-c"), f = el("ul", "facts");
    c.appendChild(el("p", "", "Российский размер")); c.appendChild(el("p", "who-n", big));
    facts.forEach(function (x) { if (!x[1]) return; var li = el("li", "", x[0] + " "); li.appendChild(el("b", "", x[1])); f.appendChild(li); });
    c.appendChild(f); notes.forEach(function (t) { c.appendChild(el("p", "who-s", t)); });
    out.appendChild(c);
    if (!sent[mode]) { sent[mode] = 1; if (DZ.goal) DZ.goal("size_" + mode); }
  }
  function hit(r) { r.classList.add("hit"); hits.push(r); }
  function adult() {
    var rs = rows(mode), h = num("z-h"), g = num("z-g"), w = num("z-w"), b = num("z-b");
    if (!g && !w && !b) return;
    var gi = find(rs, "g", g, 4), wi = find(rs, "w", w, 4), bi = find(rs, "b", b, 4);
    if ((g && gi < 0) || (w && wi < 0) || (b && bi < 0)) { err("Одна из мерок вне таблицы. Проверьте, что это сантиметры и обхват целиком."); return; }
    var low = Math.max(wi, bi), top = gi < 0 ? low : gi, r = rs[top], notes = [], ru = a(r, "ru");
    hit(r);
    if (gi >= 0 && low >= 0 && low !== gi) {
      hit(rs[low]);
      notes.push("Это размер верха. Для брюк" + (mode === "w" ? " и юбок" : "") + " берите " + a(rs[low], "ru") + (mode === "w" ? ", платье выбирайте по большему из двух." : "."));
    } else if (gi < 0) notes.push("Это размер для низа. Чтобы подобрать верх, добавьте обхват груди.");
    if (gi >= 0 && rs[gi + 1] && +a(r, "g") - g < 0.6) notes.push("Мерка на границе с " + a(rs[gi + 1], "ru") + ". Для свободной вещи и подарка берите больший.");
    card(ru, [["буквы", a(r, "let")], ["Европа", a(r, "eu")], ["США", a(r, "us")], ["рост на этикетке", h >= 140 && h <= 210 ? String(Math.floor((h + 1) / 6) * 6 + 2) : ""]], notes);
  }
  function kid() {
    var rs = rows("k"), h = num("z-kh"), g = num("z-kg");
    if (!h) return;
    var i = find(rs, "h", h, 8);
    if (i < 0) { err(h > 164 ? "При росте выше 164 см смотрите женскую или мужскую таблицу." : "Впишите рост в сантиметрах, от 48 до 164."); return; }
    var r = rs[i], notes = []; hit(r);
    if (rs[i + 1] && +a(r, "h") - h < 2) notes.push("Ребёнок скоро вырастет из этого размера. В подарок лучше взять " + a(rs[i + 1], "h") + ".");
    if (g && g > +a(r, "g") + 2) notes.push("Обхват груди больше среднего для этого роста, поэтому берите вещь на размер больше.");
    card(a(r, "ru"), [["по росту", a(r, "h")], ["обычно это", a(r, "age")], ["США", a(r, "us")]], notes);
  }
  function foot() {
    var rs = rows(shoe), l = num("z-l"); if (!l) return;
    if (l > 60) l /= 10; // ввели миллиметры
    var i = find(rs, "l", l, 1);
    if (i < 0) { err("Такой длины нет в этой таблице. Проверьте мерку или выберите, чья это обувь."); return; }
    hit(rs[i]);
    card(a(rs[i], "ru"), [["Европа", a(rs[i], "eu")], ["США", a(rs[i], "us")], ["стопа до", a(rs[i], "l").replace(".", ",") + " см"]], ["Для зимней обуви с тёплым носком смотрите на полразмера или размер больше."]);
  }
  function run() {
    hits.forEach(function (r) { r.classList.remove("hit"); }); hits = []; out.textContent = "";
    if (mode === "k") kid(); else if (mode === "s") foot(); else adult();
  }
  function seg(attr, fn) {
    var bs = root.querySelectorAll("[" + attr + "]");
    bs.forEach(function (b) { b.addEventListener("click", function () { bs.forEach(function (x) { x.setAttribute("aria-pressed", x === b ? "true" : "false"); }); fn(b.getAttribute(attr)); run(); }); });
  }
  seg("data-m", function (m) { mode = m; $("z-a").hidden = m === "k" || m === "s"; $("z-k").hidden = m !== "k"; $("z-s").hidden = m !== "s"; });
  seg("data-s", function (s) { shoe = s; });
  root.querySelectorAll("input").forEach(function (i) { i.addEventListener("input", run); });
  run();
})();
