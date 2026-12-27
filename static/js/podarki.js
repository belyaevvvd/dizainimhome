// Вещи вишлиста: строки списка и бронь подарков. Общее для /vishlist/ и /priglashenie/vam/, подключается после gifts.js.
(function () {
  var D = window.DZ; if (!D) return;
  var el = D.el, G = {}, KEY = "dz_bron", ABC = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789-_";
  (window.GIFTS || []).forEach(function (g) { G[g.ym] = g; });
  D.safe = function (u) { try { var x = new URL(/^https?:\/\//i.test(u) ? u : "https://" + u); return /^https?:$/.test(x.protocol) && /\./.test(x.hostname) ? x : null; } catch (e) { return null; } };
  D.rnd = function (n) { return Array.prototype.map.call(crypto.getRandomValues(new Uint8Array(n)), function (b) { return ABC[b & 63]; }).join(""); };
  // вещи в ссылке и обратно: артикул строкой, своё желание парой «название, ссылка»
  D.packItems = function (i) { return i.slice(0, 60).map(function (x) { return x.y ? x.y.replace(/^YM/, "") : [x.t, x.u || ""]; }); };
  D.items = function (a) { return (Array.isArray(a) ? a : []).slice(0, 60).map(function (x) { return typeof x === "string" ? { y: /^\d/.test(x) ? "YM" + x : x } : Array.isArray(x) && x[0] ? { t: String(x[0]).slice(0, 90), u: String(x[1] || "").slice(0, 400) } : null; }).filter(function (x) { return x && (x.t || G[x.y]); }); };
  // ключ подарка зависит только от него самого, поэтому бронь остаётся, когда хозяин меняет список
  D.giftKey = function (it) { if (it.y) return it.y.replace(/^YM/, ""); var s = it.t + "|" + (it.u || ""), h = 2166136261, q = 5381, i; for (i = 0; i < s.length; i++) { h = Math.imul(h ^ s.charCodeAt(i), 16777619); q = Math.imul(q, 33) ^ s.charCodeAt(i); } return "s" + (h >>> 0).toString(36) + (q >>> 0).toString(36); };

  D.giftRow = function (it) { // картинка, название, цена или магазин, ссылка
    var g = it.y && G[it.y]; if (it.y && !g) return null;
    var li = el("li", "wi"), title = g ? g.t : it.t, im = el("span", "wi-im"), tx = el("div", "wi-tx"), act = el("div", "wi-a");
    if (g) { var i = el("img"); i.src = g.i; i.alt = ""; i.width = i.height = 96; i.loading = "lazy"; im.appendChild(i); } else im.appendChild(el("b", "", (title || "?").charAt(0).toUpperCase()));
    tx.appendChild(el("h3", "", title));
    var x = g ? null : it.u && D.safe(it.u), note = g ? (g.o ? "Сейчас нет в продаже" : D.rub(g.p)) : x ? x.hostname.replace(/^www\./, "") : "";
    if (note) tx.appendChild(el("p", "", note));
    if ((g && !g.o) || x) { var a = el("a", "btn sm", g ? "На Маркет" : "Открыть"); a.href = g ? g.l : x.href; a.target = "_blank"; a.rel = g ? "sponsored nofollow noopener" : "nofollow ugc noopener noreferrer"; act.appendChild(a); }
    li.appendChild(im); li.appendChild(tx); li.appendChild(act); return { li: li, act: act, tx: tx, title: title };
  };

  function read() { try { return JSON.parse(localStorage.getItem(KEY)) || {}; } catch (e) { return D.bronMem || {}; } }
  function keep(v) { D.bronMem = v; try { localStorage.setItem(KEY, JSON.stringify(v)); } catch (e) {} }
  D.bronAsk = function (id, body) { // ответ: { ok: получилось ли, t: занятые подарки }
    return fetch("/bron/" + id, body ? { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(body) } : { cache: "no-store" }).then(function (r) {
      if (r.status !== 200 && r.status !== 409) throw new Error(r.status);
      return r.json().then(function (j) { if (!j || !Array.isArray(j.t)) throw new Error("bron"); var t = {}; j.t.forEach(function (k) { t[k] = 1; }); return { ok: r.status === 200, t: t }; });
    });
  };

  // список глазами гостя: с номером списка работает бронь, без него кнопка готовит сообщение для чата
  D.guestList = function (box, items, name, id) {
    var on = false, taken = {}, busy = "", said = {};
    function tell(title, li, b) { D.goal("wish_take"); D.send("Беру на себя подарок" + (name ? " для «" + name + "»" : "") + ": " + title + ". Остальное из вишлиста свободно: " + location.href, "Сообщение скопировано, отправьте его в чат гостей").then(function (ok) { if (ok) { said[title] = 1; draw(); } }); }
    function act(k, off) {
      if (busy) return; busy = k; draw(); var v = read(), my = v[id] || {}, t = off ? my[k] : D.rnd(20);
      D.bronAsk(id, off ? { k: k, t: t, x: 1 } : { k: k, t: t }).then(function (r) {
        taken = r.t; v = read(); my = v[id] = v[id] || {}; if (off) delete my[k]; else if (r.ok) my[k] = t; keep(v);
        if (!off) { D.goal(r.ok ? "wish_bron" : "wish_zanyato"); D.toast(r.ok ? "Подарок за вами. Другие гости увидят, что он занят" : "Этот подарок только что забронировал другой гость"); }
      }, function () { D.toast("Не получилось связаться с сайтом. Попробуйте ещё раз"); }).then(function () { busy = ""; draw(); });
    }
    function draw() {
      var ul = el("ul", "wl"), my = (id && read()[id]) || {};
      items.forEach(function (it) {
        var r = D.giftRow(it); if (!r) return; var k = D.giftKey(it), b;
        if (on && my[k]) { r.li.classList.add("mine"); r.tx.appendChild(el("p", "wi-s", "Вы берёте это")); b = el("button", "btn sm", "Отменить"); b.addEventListener("click", function () { act(k, true); }); }
        else if (on && taken[k]) { r.li.classList.add("gone"); r.act.textContent = ""; r.act.appendChild(el("span", "wi-s", "Уже занято")); }
        else { b = el("button", "btn sm btn-dk", on ? "Забронировать" : said[r.title] ? "Вы берёте это" : "Беру на себя"); if (!on && said[r.title]) r.li.classList.add("mine"); b.addEventListener("click", function () { if (on) act(k); else tell(r.title); }); }
        if (b) { b.type = "button"; b.disabled = busy === k; r.act.appendChild(b); } ul.appendChild(r.li);
      });
      box.textContent = ""; box.appendChild(ul);
    }
    draw(); if (!id || !/^[\w-]{10,22}$/.test(id)) return;
    function load() { D.bronAsk(id).then(function (r) { on = true; taken = r.t; box.dispatchEvent(new CustomEvent("dz:bron")); draw(); }, function () {}); }
    load(); document.addEventListener("visibilitychange", function () { if (!document.hidden && !busy) load(); });
  };
})();
