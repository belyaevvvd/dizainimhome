// Поздравления: тексты берутся со страницы, выбор и копирование работают в браузере.
(function () {
  var D = window.DZ, P = document.getElementById("g-p"), W = document.getElementById("g-w"); if (!D || !P) return;
  var $ = function (i) { return document.getElementById(i); }, T = [], queue = [], cur = "", names = {};
  document.querySelectorAll(".cg-s").forEach(function (s) {
    s.querySelectorAll("li[data-w]").forEach(function (li) {
      var t = li.querySelector("p").textContent; T.push({ p: s.id, w: li.getAttribute("data-w"), t: t });
      var b = D.el("button", "btn sm", "Скопировать"); b.type = "button"; b.setAttribute("aria-label", "Скопировать: " + t.slice(0, 60));
      b.addEventListener("click", function () { D.goal("cong_copy"); D.copy(t, "Поздравление скопировано"); });
      li.appendChild(b);
    });
  });
  function pool() { return T.filter(function (x) { return x.p === P.value && (!W.value || x.w === W.value); }).map(function (x) { return x.t; }); }
  // получатели, для которых к этому поводу текстов нет, из списка убираются
  function who() {
    Array.prototype.forEach.call(W.options, function (o) { var no = !!o.value && !T.some(function (x) { return x.p === P.value && x.w === o.value; }); o.hidden = o.disabled = no; });
    if (W.selectedOptions[0] && W.selectedOptions[0].disabled) W.value = "";
  }
  function show(fresh) {
    if (fresh) queue = [];
    if (!queue.length) { // по кругу без повторов
      queue = pool(); for (var i = queue.length - 1; i > 0; i--) { var j = Math.floor(Math.random() * (i + 1)), t = queue[i]; queue[i] = queue[j]; queue[j] = t; }
      if (queue.length > 1 && queue[queue.length - 1] === cur) queue.unshift(queue.pop());
    }
    cur = queue.pop(); var n = pool().length;
    $("g-t").textContent = cur; $("g-s").href = "/podarochnyj-sertifikat/#t=" + encodeURIComponent(cur) + "&h=" + P.value;
    $("g-k").textContent = "Подходит " + D.plural(n, "текст", "текста", "текстов") + ". Добавьте имя и свою деталь."; $("g-n").hidden = n < 2;
  }
  P.addEventListener("change", function () { who(); show(true); });
  W.addEventListener("change", function () { show(true); });
  $("g-n").addEventListener("click", function () { show(); });
  $("g-c").addEventListener("click", function () { D.goal("cong_copy"); D.send(cur, "Поздравление скопировано"); });
  if (D.touch) $("g-c").textContent = "Отправить";
  who(); show(true);
})();
