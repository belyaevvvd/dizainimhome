// Вишлист: список лежит в браузере владельца, гости открывают его копию из ссылки (#w=…).
(function () {
  var root = document.getElementById("wish"); if (!root || !window.DZ) return;
  var D = DZ, el = D.el, $ = function (i) { return document.getElementById(i); }, out = $("w-out"), form = $("w-form"), BRON = root.hasAttribute("data-bron"), busy = null;

  function list(items) {
    var ul = el("ul", "wl");
    items.forEach(function (it) {
      var q = D.giftRow(it); if (!q) return; var r = el("button", "x", "\u00d7"); r.type = "button"; r.setAttribute("aria-label", "Убрать: " + q.title);
      r.addEventListener("click", function () { var v = D.load(); v.i = v.i.filter(function (z) { return it.y ? z.y !== it.y : !(z.t === it.t && z.u === it.u); }); if (!v.i.length) delete v.b; D.save(v); D.sync(); draw(); });
      if (busy && busy[D.giftKey(it)]) { q.li.classList.add("gone"); q.tx.appendChild(el("p", "wi-s", "Уже занято")); }
      q.act.appendChild(r); ul.appendChild(q.li);
    });
    return ul;
  }

  // номер списка нужен только для брони: по нему гости видят, что уже занято
  function url(v) { if (BRON && !v.b) { v.b = D.rnd(12); D.save(v); } var o = { n: v.n, i: D.packItems(v.i) }; if (BRON) o.b = v.b; return location.origin + location.pathname + "#w=" + D.pack(o); }
  function draw() {
    var v = D.load(); out.textContent = "";
    if (!v.i.length) { out.appendChild(el("p", "empty", "Пока пусто. Впишите первое желание или нажмите на сердечко у любой вещи ниже.")); return; }
    out.appendChild(el("h2", "res-h", D.plural(v.i.length, "желание", "желания", "желаний")));
    out.appendChild(list(v.i));
    var nav = el("div", "cta"), s = el("button", "btn btn-ac", D.touch ? "Отправить друзьям" : "Скопировать ссылку для друзей"), p = el("a", "btn", "Посмотреть глазами гостя"); s.type = "button";
    s.addEventListener("click", function () { v = D.load(); D.goal("wish_share"); D.send((v.n ? "Мой вишлист, " + v.n : "Мой вишлист") + ". Выбирайте, что нравится: " + url(v), "Ссылка скопирована, отправьте её друзьям"); });
    p.href = url(v); p.target = "_blank"; nav.appendChild(s); nav.appendChild(p); out.appendChild(nav);
    var h = el("p", "q-hint", "Зовёте гостей? "), a = el("a", "", "Вложите список в приглашение"); a.href = "/priglashenie/"; h.appendChild(a); h.appendChild(document.createTextNode(", и место, время и подарки откроются по одной ссылке.")); out.appendChild(h);
    if (BRON && v.b) D.bronAsk(v.b).then(function (r) { // хозяину сначала показываем только количество, чтобы не испортить сюрприз
      var n = Object.keys(r.t).length; if (!n || !h.isConnected || busy) return;
      var q = el("p", "q-hint", "Гости уже заняли: " + D.plural(n, "подарок", "подарка", "подарков") + ". "), b = el("button", "rm-j1", "Показать, какие"); b.type = "button"; b.addEventListener("click", function () { busy = r.t; draw(); }); q.appendChild(b); out.insertBefore(q, h);
    }, function () {});
  }

  function guest(w) {
    var name = String(w.n || "").slice(0, 40), items = D.items(w.i), box = el("div", "");
    form.hidden = true; var sh = $("w-sug").querySelector("h2"); if (sh) sh.textContent = "Ещё идеи для подарка";
    $("w-h1").textContent = name ? "Вишлист: " + name : "Вишлист";
    $("w-lead").textContent = "Выберите подарок и нажмите «Беру на себя»: получится сообщение для чата гостей, и никто не подарит то же самое.";
    out.textContent = ""; out.appendChild(box);
    box.addEventListener("dz:bron", function () { $("w-lead").textContent = "Выберите подарок и нажмите «Забронировать». Другие гости увидят, что он занят, а кто его берёт, не узнает никто."; });
    D.guestList(box, items, name, BRON && w.b);
    var nav = el("div", "cta"), mk = el("a", "btn btn-ac", "Собрать свой вишлист"), sv = el("button", "btn", "Сохранить себе"), q = el("a", "btn", "Подобрать другой подарок"); mk.href = location.pathname; q.href = "/chto-podarit/"; sv.type = "button";
    sv.addEventListener("click", function () { var v = D.load(); items.forEach(function (it) { if (!v.i.some(function (z) { return it.y ? z.y === it.y : z.t === it.t; })) v.i.push(it); }); if (!v.n) v.n = name; D.save(v); D.toast("Список сохранён в вашем браузере. ", location.pathname, "Открыть"); });
    nav.appendChild(mk); nav.appendChild(q); nav.appendChild(sv); out.appendChild(nav);
  }

  form.addEventListener("submit", function (e) {
    e.preventDefault();
    var t = $("w-t"), u = $("w-u"), title = t.value.trim(), link = u.value.trim(), er = $("w-err"), m = "";
    if (/^https?:\/\//i.test(title) && !link) { link = title; title = ""; }
    if (link && !D.safe(link)) m = "Не похоже на ссылку. Скопируйте адрес страницы товара целиком.";
    else if (!title) m = "Напишите, что это за вещь, чтобы друзья поняли без ссылки.";
    er.textContent = m; er.hidden = !m;
    if (m) { if (link && !u.value) { u.value = link; t.value = ""; } (title ? u : t).focus(); return; }
    var v = D.load(); v.i.push({ t: title, u: link ? D.safe(link).href : "" }); D.save(v); t.value = u.value = ""; t.focus(); draw();
  });
  $("w-n").addEventListener("input", function () { var v = D.load(); v.n = this.value.trim(); D.save(v); });
  $("w-n").addEventListener("change", draw);
  document.addEventListener("dz:wish", function () { if (!form.hidden) draw(); });
  window.addEventListener("hashchange", function () { location.reload(); });

  var m = /^#w=([\w-]+)/.exec(location.hash), w = m && D.unpack(m[1]);
  if (w && Array.isArray(w.i)) guest(w);
  else { $("w-n").value = D.load().n || ""; if (m) { $("w-err").textContent = "Ссылка скопировалась не полностью. Попросите прислать её ещё раз."; $("w-err").hidden = false; } draw(); }
})();
