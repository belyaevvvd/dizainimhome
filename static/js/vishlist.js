// Вишлист: список лежит в браузере владельца, гости открывают его копию из ссылки (#w=…).
(function () {
  var root = document.getElementById("wish"); if (!root || !window.DZ) return;
  var D = DZ, el = D.el, $ = function (i) { return document.getElementById(i); }, out = $("w-out"), form = $("w-form"), G = {};
  (window.GIFTS || []).forEach(function (g) { G[g.ym] = g; });
  function safe(u) { try { var x = new URL(/^https?:\/\//i.test(u) ? u : "https://" + u); return /^https?:$/.test(x.protocol) && /\./.test(x.hostname) ? x : null; } catch (e) { return null; } }
  function host(x) { return x.hostname.replace(/^www\./, ""); }

  function row(it, guest, name) {
    var g = it.y && G[it.y]; if (it.y && !g) return null;
    var li = el("li", "wi"), title = g ? g.t : it.t, im = el("span", "wi-im");
    if (g) { var i = el("img"); i.src = g.i; i.alt = ""; i.width = i.height = 96; i.loading = "lazy"; im.appendChild(i); } else im.appendChild(D.el("b", "", (title || "?").charAt(0).toUpperCase()));
    li.appendChild(im);
    var tx = el("div", "wi-tx"); tx.appendChild(el("h3", "", title));
    var x = g ? null : it.u && safe(it.u), note = g ? (g.o ? "Сейчас нет в продаже" : D.rub(g.p)) : x ? host(x) : "";
    if (note) tx.appendChild(el("p", "", note));
    li.appendChild(tx);
    var act = el("div", "wi-a");
    if ((g && !g.o) || x) { var a = el("a", "btn sm", g ? "На Маркет" : "Открыть"); a.href = g ? g.l : x.href; a.target = "_blank"; a.rel = g ? "sponsored nofollow noopener" : "nofollow ugc noopener noreferrer"; act.appendChild(a); }
    if (guest) {
      var t = el("button", "btn sm btn-dk", "Беру на себя"); t.type = "button";
      t.addEventListener("click", function () { D.goal("wish_take"); D.send("Беру на себя подарок" + (name ? " для «" + name + "»" : "") + ": " + title + ". Остальное из вишлиста свободно: " + location.href, "Сообщение скопировано, отправьте его в чат гостей").then(function (ok) { if (ok) { t.textContent = "Вы берёте это"; li.classList.add("mine"); } }); });
      act.appendChild(t);
    } else {
      var r = el("button", "x", "\u00d7"); r.type = "button"; r.setAttribute("aria-label", "Убрать: " + title);
      r.addEventListener("click", function () { var v = D.load(); v.i = v.i.filter(function (z) { return it.y ? z.y !== it.y : !(z.t === it.t && z.u === it.u); }); D.save(v); D.sync(); draw(); });
      act.appendChild(r);
    }
    li.appendChild(act); return li;
  }
  function list(items, guest, name) { var ul = el("ul", "wl"); items.forEach(function (it) { var r = row(it, guest, name); if (r) ul.appendChild(r); }); return ul; }

  function url(v) { return location.origin + location.pathname + "#w=" + D.pack({ n: v.n, i: v.i.slice(0, 60).map(function (x) { return x.y ? x.y.replace(/^YM/, "") : [x.t, x.u || ""]; }) }); }
  function draw() {
    var v = D.load(); out.textContent = "";
    if (!v.i.length) { out.appendChild(el("p", "empty", "Пока пусто. Впишите первое желание или нажмите на сердечко у любой вещи ниже.")); return; }
    out.appendChild(el("h2", "res-h", D.plural(v.i.length, "желание", "желания", "желаний")));
    out.appendChild(list(v.i, false));
    var nav = el("div", "cta"), s = el("button", "btn btn-ac", D.touch ? "Отправить друзьям" : "Скопировать ссылку для друзей"), p = el("a", "btn", "Посмотреть глазами гостя"); s.type = "button";
    s.addEventListener("click", function () { v = D.load(); D.goal("wish_share"); D.send((v.n ? "Мой вишлист, " + v.n : "Мой вишлист") + ". Выбирайте, что нравится: " + url(v), "Ссылка скопирована, отправьте её друзьям"); });
    p.href = url(v); p.target = "_blank"; nav.appendChild(s); nav.appendChild(p); out.appendChild(nav);
  }

  function guest(w) {
    var name = String(w.n || "").slice(0, 40), items = w.i.slice(0, 60).map(function (x) { return typeof x === "string" ? { y: /^\d/.test(x) ? "YM" + x : x } : Array.isArray(x) && x[0] ? { t: String(x[0]).slice(0, 90), u: String(x[1] || "").slice(0, 400) } : null; }).filter(Boolean);
    form.hidden = true; $("w-sug").hidden = true;
    $("w-h1").textContent = name ? "Вишлист: " + name : "Вишлист";
    $("w-lead").textContent = "Выберите подарок и нажмите «Беру на себя»: получится сообщение для чата гостей, и никто не подарит то же самое.";
    out.textContent = ""; out.appendChild(list(items, true, name));
    var nav = el("div", "cta"), mk = el("a", "btn btn-ac", "Собрать свой вишлист"), sv = el("button", "btn", "Сохранить себе"), q = el("a", "btn", "Подобрать другой подарок"); mk.href = location.pathname; q.href = "/chto-podarit/"; sv.type = "button";
    sv.addEventListener("click", function () { var v = D.load(); items.forEach(function (it) { if (!v.i.some(function (z) { return it.y ? z.y === it.y : z.t === it.t; })) v.i.push(it); }); if (!v.n) v.n = name; D.save(v); D.toast("Список сохранён в вашем браузере. ", location.pathname, "Открыть"); });
    nav.appendChild(mk); nav.appendChild(q); nav.appendChild(sv); out.appendChild(nav);
  }

  form.addEventListener("submit", function (e) {
    e.preventDefault();
    var t = $("w-t"), u = $("w-u"), title = t.value.trim(), link = u.value.trim(), er = $("w-err"), m = "";
    if (/^https?:\/\//i.test(title) && !link) { link = title; title = ""; }
    if (link && !safe(link)) m = "Не похоже на ссылку. Скопируйте адрес страницы товара целиком.";
    else if (!title) m = "Напишите, что это за вещь, чтобы друзья поняли без ссылки.";
    er.textContent = m; er.hidden = !m;
    if (m) { if (link && !u.value) { u.value = link; t.value = ""; } (title ? u : t).focus(); return; }
    var v = D.load(); v.i.push({ t: title, u: link ? safe(link).href : "" }); D.save(v); t.value = u.value = ""; t.focus(); draw();
  });
  $("w-n").addEventListener("input", function () { var v = D.load(); v.n = this.value.trim(); D.save(v); });
  $("w-n").addEventListener("change", draw);
  document.addEventListener("dz:wish", function () { if (!form.hidden) draw(); });
  window.addEventListener("hashchange", function () { location.reload(); });

  var m = /^#w=([\w-]+)/.exec(location.hash), w = m && D.unpack(m[1]);
  if (w && Array.isArray(w.i)) guest(w);
  else { $("w-n").value = D.load().n || ""; if (m) { $("w-err").textContent = "Ссылка скопировалась не полностью. Попросите прислать её ещё раз."; $("w-err").hidden = false; } draw(); }
})();
