// Размер кольца: по обхвату пальца или по своему кольцу на экране (калибровка банковской картой, короткая сторона 53,98 мм).
(function () {
  var root = document.getElementById("ring"); if (!root || !window.DZ) return;
  var $ = function (i) { return document.getElementById(i); }, el = DZ.el, out = $("r-out"), mode = "n", CARD = 53.98, KEY = "dz_ppm", row;
  function fmt(n, d) { return n.toFixed(d == null ? 1 : d).replace(/\.0+$/, "").replace(".", ","); }
  function show(d) {
    if (row) row.classList.remove("hit");
    out.textContent = "";
    if (!(d >= 11 && d <= 27)) return false;
    var ru = Math.ceil((d - 0.06) * 2) / 2, us = Math.round((d - 11.63) / 0.8128 * 2) / 2, c = el("div", "who-c");
    c.appendChild(el("p", "", "Ваш размер")); c.appendChild(el("p", "who-n", fmt(ru)));
    var f = el("ul", "facts");
    [["диаметр ", fmt(d) + " мм"], ["Европа ", String(Math.round(Math.PI * d))], ["США ", us > 0 ? fmt(us) : "нет"]].forEach(function (x) { var li = el("li", "", x[0]); li.appendChild(el("b", "", x[1])); f.appendChild(li); });
    c.appendChild(f); c.appendChild(el("p", "who-s", "Для кольца шире 5 мм берите " + fmt(ru + 0.5) + "."));
    out.appendChild(c);
    row = $("r" + ru.toFixed(1).replace(".", "-")); if (row) row.classList.add("hit");
    return true;
  }
  function byC() {
    var v = parseFloat($("r-c").value.replace(",", "."));
    if (!v) { show(0); return; }
    if (v < 10) v *= 10; // ввели сантиметры
    if (!show(v / Math.PI)) out.appendChild(el("p", "err", "Обхват пальца обычно от 40 до 75 мм. Проверьте, что ввели длину в миллиметрах."));
  }
  function byS() {
    var px = +$("r-k").value, ppm = px / CARD, d = +$("r-d").value;
    $("r-card").firstChild.style.setProperty("width", px + "px");
    $("r-o").style.setProperty("width", d * ppm + "px"); $("r-o").style.setProperty("height", d * ppm + "px");
    try { localStorage.setItem(KEY, px); } catch (e) {}
    show(d);
  }
  var k0 = 204; try { k0 = +localStorage.getItem(KEY) || k0; } catch (e) {}
  $("r-k").max = Math.max(260, Math.min(620, root.clientWidth - 40)); $("r-k").value = matchMedia("(pointer:coarse)").matches && k0 === 204 ? 330 : k0;
  $("r-c").addEventListener("input", byC); $("r-k").addEventListener("input", byS); $("r-d").addEventListener("input", byS);
  root.querySelectorAll("[data-m]").forEach(function (b) {
    b.addEventListener("click", function () {
      mode = b.getAttribute("data-m");
      root.querySelectorAll("[data-m]").forEach(function (x) { x.setAttribute("aria-pressed", x === b ? "true" : "false"); });
      $("r-n").hidden = mode !== "n"; $("r-s").hidden = mode !== "s";
      if (mode === "s") byS(); else byC();
      DZ.goal("ring_" + mode);
    });
  });
})();
