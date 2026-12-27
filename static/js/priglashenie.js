// Приглашение на праздник: сборка на /priglashenie/ и открытка гостя на /priglashenie/vam/.
// Всё, что написал хозяин, лежит в ссылке после # и на сервер не уходит. Открытки рисует prig-art.js.
(function () {
  var D = window.DZ, P = window.PRIG; if (!D || !P) return;
  var el = D.el, $ = function (i) { return document.getElementById(i); }, root = $("prig"), view = $("vam"), KEY = "dz_prig";
  function cut(s, n) { return String(s == null ? "" : s).replace(/[ \t]+/g, " ").trim().slice(0, n); }
  function norm(o) { // чужая ссылка может содержать что угодно, поэтому берём только свои поля и обрезаем
    o = o && typeof o === "object" ? o : {}; var w = o.w && typeof o.w === "object" ? o.w : null;
    return { k: P.keys.indexOf(o.k) < 0 ? "tort" : o.k, h: cut(o.h, 60), n: cut(o.n, 40), d: /^\d{4}-\d\d-\d\d$/.test(o.d) ? o.d : "", m: /^\d\d:\d\d$/.test(o.m) ? o.m : "", a: cut(o.a, 90), c: cut(o.c, 160), w: w && Array.isArray(w.i) && w.i.length ? { n: cut(w.n, 40), i: w.i, b: /^[\w-]{10,22}$/.test(w.b) ? w.b : "" } : null };
  }
  function days(d) { var p = d.split("-"), n = new Date(); return Math.round((Date.UTC(p[0], p[1] - 1, p[2]) - Date.UTC(n.getFullYear(), n.getMonth(), n.getDate())) / 864e5); }
  function pic(cv, cb) { cv.toBlob(function (b) { cb(new File([b], "priglashenie.jpg", { type: "image/jpeg" })); }, "image/jpeg", .93); }
  function get(name, type, data) { var u = URL.createObjectURL(data instanceof Blob ? data : new Blob([data], { type: type })), a = el("a"); a.href = u; a.download = name; document.body.appendChild(a); a.click(); a.remove(); setTimeout(function () { URL.revokeObjectURL(u); }, 4000); }
  function phrase(o) { var T = P.when(o); return [T.date, T.time && "в " + T.time].filter(Boolean).join(" "); }

  // ---------- сборка
  if (root) {
    var F = { h: "p-h", n: "p-n", d: "p-d", m: "p-m", a: "p-a", c: "p-c" }, cv = $("p-cv"), BRON = root.hasAttribute("data-bron"), fresh = true, heads = [], wl = $("p-wl"), tick;
    root.querySelectorAll("[data-h]").forEach(function (b) { heads.push(b.getAttribute("data-h")); });
    var radio = function () { return (root.querySelector('input[name="k"]:checked') || {}).value || "tort"; };
    var form = function () { var o = { k: radio() }; for (var i in F) o[i] = $(F[i]).value; return norm(o); };
    // пока хозяин ничего не вписал, показываем пример
    var sample = function (o) { var t = new Date(); t.setDate(t.getDate() + 14 + (6 - t.getDay() + 7) % 7); return { k: o.k, h: o.h, n: "Аня", d: t.getFullYear() + "-" + ("0" + (t.getMonth() + 1)).slice(-2) + "-" + ("0" + t.getDate()).slice(-2), m: "18:00", a: "Кафе «Весна», Ленина, 24", c: "" }; };
    var wish = function () { var v = D.load(); return v.i.length && $("p-wc") && $("p-wc").checked ? v : null; };
    var link = function (o) {
      var q = {}, v = wish(); for (var i in o) if (o[i]) q[i] = o[i];
      if (v) { if (BRON && !v.b) { v.b = D.rnd(12); D.save(v); } q.w = { n: v.n || o.n, i: D.packItems(v.i) }; if (BRON) q.w.b = v.b; }
      return location.origin + "/priglashenie/vam/#p=" + D.pack(q);
    };
    var draw = function () { var o = form(); fresh = !(o.n || o.d || o.m || o.a || o.c); P.paint(cv, o.k, fresh ? sample(o) : o); $("p-ex").hidden = !fresh; var u = link(o); root.querySelectorAll("[data-see]").forEach(function (a) { a.hidden = fresh; a.href = u; }); };
    var later = function () { cancelAnimationFrame(tick); tick = requestAnimationFrame(draw); };
    var store = function () { try { localStorage.setItem(KEY, JSON.stringify(form())); } catch (e) {} };
    var list = function () { // вишлист из этого же браузера
      var v = D.load(), was = $("p-wc") ? $("p-wc").checked : true; wl.textContent = "";
      if (v.i.length) {
        var l = el("label", "ck"), c = el("input"), s = el("span", "", "Приложить мой вишлист: " + D.plural(v.i.length, "желание", "желания", "желаний")); c.type = "checkbox"; c.id = "p-wc"; c.checked = was; l.appendChild(c); l.appendChild(s); wl.appendChild(l);
      } else wl.appendChild(el("p", "q-hint", "Гости всё равно спросят, что подарить. Соберите список желаний, и он откроется вместе с приглашением."));
      var a = el("a", "btn sm", v.i.length ? "Изменить список" : "Собрать вишлист"); a.href = "/vishlist/"; a.target = "_blank"; wl.appendChild(a);
    };
    var check = function () { var o = form(), e = $("p-err"), m = !o.h ? "Напишите, на что вы зовёте гостей." : !o.d ? "Впишите дату, иначе гости не узнают, когда приходить." : ""; e.textContent = m; e.hidden = !m; if (m) { var i = $(o.h ? "p-d" : "p-h"); i.scrollIntoView({ block: "center" }); i.focus({ preventScroll: true }); } return m ? null : o; };
    var send = function () { var o = check(); if (!o) return; D.goal("prig_share"); D.send(o.h + (o.n ? ", " + o.n : "") + ", " + phrase(o) + ". " + (wish() ? "Место, карта и список подарков" : "Место и карта") + " по ссылке: " + link(o), "Ссылка скопирована, отправьте её гостям"); };
    var save = function () { var o = check(); if (!o) return; draw(); D.goal("prig_png"); pic(cv, function (f) { try { if (D.touch && navigator.canShare({ files: [f] })) return void navigator.share({ files: [f] }).catch(function () {}); } catch (e) {} get(f.name, "", f); D.toast("Картинка сохранена в загрузки"); }); };

    try { var old = JSON.parse(localStorage.getItem(KEY)); if (old) { old = norm(old); if (old.d && days(old.d) < 0) old.d = ""; for (var i in F) if (old[i]) $(F[i]).value = old[i]; root.querySelector('input[name="k"][value="' + old.k + '"]').checked = true; } } catch (e) {}
    root.querySelectorAll("[data-h]").forEach(function (b) {
      b.addEventListener("click", function () { var h = $("p-h"); if (!h.value.trim() || heads.indexOf(h.value.trim()) >= 0) h.value = b.getAttribute("data-h"); root.querySelector('input[name="k"][value="' + b.getAttribute("data-k") + '"]').checked = true; root.querySelectorAll("[data-h]").forEach(function (x) { x.setAttribute("aria-pressed", String(x === b)); }); draw(); store(); });
    });
    root.addEventListener("input", function (e) { if (e.target.id === "p-d" || e.target.id === "p-h") $("p-err").hidden = true; later(); store(); });
    root.addEventListener("change", function () { later(); store(); });
    $("p-form").addEventListener("submit", function (e) { e.preventDefault(); send(); });
    root.querySelectorAll("[data-send]").forEach(function (b) { b.textContent = D.touch ? "Отправить гостям" : "Скопировать ссылку для гостей"; b.addEventListener("click", send); });
    root.querySelectorAll("[data-save]").forEach(function (b) { b.addEventListener("click", save); });
    ["pageshow", "storage", "focus"].forEach(function (n) { window.addEventListener(n, function () { list(); later(); }); });
    list(); draw(); P.ready.then(draw);
  }

  // ---------- гость
  if (view) {
    var z = /^#p=([\w-]+)/.exec(location.hash), raw = z && D.unpack(z[1]), g = raw && norm(raw);
    window.addEventListener("hashchange", function () { location.reload(); });
    if (!g || !(g.h || g.d)) { $("v-no").hidden = false; return; }
    var T = P.when(g), c2 = $("v-cv"), box = $("v-tx"), hello = g.n ? g.n + ", " : ""; $("v-h").textContent = g.h || "Вас приглашают на праздник"; document.title = (g.h || "Приглашение") + (g.n ? ", " + g.n : ""); view.hidden = false; $("v-h").classList.add("off");
    c2.setAttribute("aria-label", [g.h, g.n, phrase(g), g.a, g.c].filter(Boolean).join(". ")); P.paint(c2, g.k, g); P.ready.then(function () { P.paint(c2, g.k, g); });
    if (g.d) { var n = days(g.d), b1 = el("div", "v-b"); b1.appendChild(el("p", "v-d", T.date)); b1.appendChild(el("p", "v-s", [T.dow, T.time && "начало в " + T.time].filter(Boolean).join(", "))); b1.appendChild(el("p", "v-c", n < 0 ? "Праздник уже прошёл" : n === 0 ? "Уже сегодня" : n === 1 ? "Уже завтра" : "Через " + D.plural(n, "день", "дня", "дней"))); box.appendChild(b1); }
    if (g.a) { var b2 = el("div", "v-b"), mp = el("a", "", "Открыть на карте"); b2.appendChild(el("p", "v-a", g.a)); mp.href = "https://yandex.ru/maps/?text=" + encodeURIComponent(g.a); mp.target = "_blank"; mp.rel = "noopener noreferrer nofollow"; b2.appendChild(mp); box.appendChild(b2); }
    if (g.c) { var b3 = el("div", "v-b"); b3.appendChild(el("p", "v-n", g.c)); box.appendChild(b3); }
    var nav = el("div", "cta"), yes = el("button", "btn btn-ac", "Приду"), no = el("button", "btn", "Не получится"); yes.type = no.type = "button";
    yes.addEventListener("click", function () { D.goal("prig_yes"); D.send((hello ? hello + "приду" : "Приду") + "!" + (T.date ? " Увидимся " + phrase(g) + "." : ""), "Ответ скопирован, отправьте его хозяевам"); });
    no.addEventListener("click", function () { D.goal("prig_no"); D.send(hello ? hello + "спасибо за приглашение! К сожалению, прийти не получится." : "Спасибо за приглашение! К сожалению, прийти не получится.", "Ответ скопирован, отправьте его хозяевам"); });
    nav.appendChild(yes); nav.appendChild(no); box.appendChild(nav);
    if (g.d && days(g.d) >= 0) { // календарь: ссылка для Google и файл для остальных
      var a = g.d.replace(/-/g, ""), tm = g.m && g.m.replace(":", "") + "00", e = new Date(Date.UTC(+g.d.slice(0, 4), g.d.slice(5, 7) - 1, +g.d.slice(8), tm ? +g.m.slice(0, 2) + 3 : 24, tm ? +g.m.slice(3) : 0)).toISOString().replace(/[-:]/g, ""), s0 = tm ? a + "T" + tm : a, s1 = tm ? e.slice(0, 15) : e.slice(0, 8), name = (g.h || "Праздник") + (g.n ? ", " + g.n : "");
      var esc = function (s) { return s.replace(/\\/g, "\\\\").replace(/\n/g, "\\n").replace(/[,;]/g, "\\$&"); }, dt = el("details", "more"), sm = el("summary", "", "Добавить в календарь"), row = el("div", "cta"), go = el("a", "btn sm", "Google Календарь"), ics = el("button", "btn sm", "Файл для Apple и других"); ics.type = "button";
      go.href = "https://calendar.google.com/calendar/render?action=TEMPLATE&text=" + encodeURIComponent(name) + "&dates=" + s0 + "/" + s1 + (g.a ? "&location=" + encodeURIComponent(g.a) : "") + (g.c ? "&details=" + encodeURIComponent(g.c) : ""); go.target = "_blank"; go.rel = "noopener noreferrer nofollow";
      ics.addEventListener("click", function () { var q = tm ? ":" : ";VALUE=DATE:"; get("prazdnik.ics", "text/calendar", ["BEGIN:VCALENDAR", "VERSION:2.0", "PRODID:-//dizainimhome.ru//ru", "BEGIN:VEVENT", "UID:" + a + "-" + D.rnd(10) + "@dizainimhome.ru", "DTSTAMP:" + new Date().toISOString().replace(/[-:]|\.\d+/g, ""), "DTSTART" + q + s0, "DTEND" + q + s1, "SUMMARY:" + esc(name)].concat(g.a ? ["LOCATION:" + esc(g.a)] : [], g.c ? ["DESCRIPTION:" + esc(g.c)] : [], ["END:VEVENT", "END:VCALENDAR", ""]).join("\r\n")); });
      row.appendChild(go); row.appendChild(ics); dt.appendChild(sm); dt.appendChild(row); box.appendChild(dt);
    }
    var items = g.w ? D.items(g.w.i) : [], W = $("v-w");
    if (items.length) { W.hidden = false; var lst = $("v-wl"), tx = $("v-wt"); lst.addEventListener("dz:bron", function () { tx.textContent = "Выберите подарок и нажмите «Забронировать». Другие гости увидят, что он занят, а кто его берёт, не узнает никто."; }); D.guestList(lst, items, g.w.n || g.n, view.hasAttribute("data-bron") && g.w.b); }
    else $("v-q").hidden = false;
  }
})();
