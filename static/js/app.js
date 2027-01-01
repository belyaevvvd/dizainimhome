// Общее для всех страниц: вишлист в браузере, сердечки на карточках, кнопка «Поделиться», подсказки.
(function () {
  var KEY = "dz_wish";
  var D = (window.DZ = {});
  D.load = function () {
    try { var v = JSON.parse(localStorage.getItem(KEY)); if (v && Array.isArray(v.i)) return v; } catch (e) {}
    return D.mem || { n: "", i: [] };
  };
  D.save = function (v) {
    D.mem = v;
    try { localStorage.setItem(KEY, JSON.stringify(v)); } catch (e) {}
    count();
  };
  D.has = function (ym) { return D.load().i.some(function (x) { return x.y === ym; }); };
  D.toggle = function (ym) {
    var v = D.load(), had = false;
    v.i = v.i.filter(function (x) { if (x.y === ym) { had = true; return false; } return true; });
    if (!had) v.i.push({ y: ym });
    D.save(v);
    return !had;
  };
  D.el = function (tag, cls, text) { var e = document.createElement(tag); if (cls) e.className = cls; if (text != null) e.textContent = text; return e; };
  D.rub = function (n) { return String(n).replace(/\B(?=(\d{3})+(?!\d))/g, "\u00a0") + "\u00a0₽"; };
  D.plural = function (n, a, b, c) { var d = n % 10, h = n % 100; return n + " " + (d === 1 && h !== 11 ? a : d > 1 && d < 5 && (h < 12 || h > 14) ? b : c); };

  // данные прячутся в ссылку после #, на сервер они не уходят
  function mix(b) { var k = [23, 91, 47, 118, 9, 64, 201]; for (var i = 0; i < b.length; i++) b[i] ^= (k[i % 7] + i) & 255; return b; }
  D.pack = function (o) {
    var b = mix(new TextEncoder().encode(JSON.stringify(o))), s = "";
    for (var i = 0; i < b.length; i++) s += String.fromCharCode(b[i]);
    return btoa(s).replace(/\+/g, "-").replace(/\//g, "_").replace(/=+$/, "");
  };
  D.unpack = function (s) {
    try {
      var t = atob(s.replace(/-/g, "+").replace(/_/g, "/")), b = new Uint8Array(t.length);
      for (var i = 0; i < t.length; i++) b[i] = t.charCodeAt(i);
      return JSON.parse(new TextDecoder().decode(mix(b)));
    } catch (e) { return null; }
  };

  // цели Метрики: fav_add, wish_share, wish_take, santa_draw, santa_open, quiz_done, catalog_filter
  D.goal = function (n) { var s = document.querySelector('script[src*="metrika/tag.js"]'), id = s && (s.src.match(/id=(\d+)/) || [])[1]; if (id && window.ym) window.ym(Number(id), "reachGoal", n); };

  function count() {
    var n = D.load().i.length;
    document.querySelectorAll("[data-count]").forEach(function (e) { e.textContent = n; e.hidden = !n; });
  }

  var tm;
  D.toast = function (text, href, link) {
    var t = document.querySelector(".toast");
    if (!t) { t = D.el("div", "toast"); t.setAttribute("role", "status"); document.body.appendChild(t); }
    t.textContent = text;
    if (href) { var a = D.el("a", "", link); a.href = href; t.appendChild(a); }
    t.classList.add("on");
    clearTimeout(tm);
    tm = setTimeout(function () { t.classList.remove("on"); }, 3200);
  };

  D.copy = function (text, ok) {
    function old() {
      var a = D.el("textarea", "off"); a.value = text; document.body.appendChild(a); a.select();
      try { document.execCommand("copy"); } catch (e) {}
      a.remove();
    }
    var p = navigator.clipboard && navigator.clipboard.writeText ? navigator.clipboard.writeText(text).catch(old) : Promise.resolve(old());
    return p.then(function () { D.toast(ok || "Скопировано"); });
  };
  // на телефоне открывается системное окно отправки, на компьютере текст копируется
  D.touch = !!(navigator.share && window.matchMedia && matchMedia("(pointer:coarse)").matches);
  D.send = function (text, ok) {
    if (D.touch) return navigator.share({ text: text }).then(function () { return true; }, function (e) { if (e && e.name === "AbortError") return false; return D.copy(text, ok).then(function () { return true; }); });
    return D.copy(text, ok).then(function () { return true; });
  };

  var HEART = "M12 20S4 15 4 9.3C4 6.700 6 5 8.200 5 10 5 11.300 6 12 7.300 12.700 6 14 5 15.800 5 18 5 20 6.700 20 9.300 20 15 12 20 12 20z";
  D.heart = function (ym, title) {
    var b = D.el("button", "fav"); b.type = "button"; b.setAttribute("data-fav", ym);
    var s = document.createElementNS("http://www.w3.org/2000/svg", "svg"), p = document.createElementNS("http://www.w3.org/2000/svg", "path");
    s.setAttribute("viewBox", "0 0 24 24"); s.setAttribute("class", "ic"); s.setAttribute("aria-hidden", "true"); p.setAttribute("d", HEART); s.appendChild(p); b.appendChild(s);
    set(b, D.has(ym), title);
    return b;
  };
  function set(b, on, title) {
    if (title) b.setAttribute("data-title", title);
    b.classList.toggle("on", on);
    b.setAttribute("aria-pressed", on ? "true" : "false");
    b.setAttribute("aria-label", (on ? "Убрать из вишлиста: " : "Добавить в вишлист: ") + (b.getAttribute("data-title") || "товар"));
  }
  D.sync = function () { document.querySelectorAll("[data-fav]").forEach(function (b) { set(b, D.has(b.getAttribute("data-fav"))); }); };
  document.addEventListener("click", function (e) {
    var b = e.target.closest && e.target.closest("[data-fav]");
    if (!b) return;
    var on = D.toggle(b.getAttribute("data-fav"));
    D.sync();
    if (on) D.goal("fav_add");
    if (on) D.toast("Добавлено в вишлист. ", "/vishlist/", "Открыть"); else D.toast("Убрано из вишлиста");
    document.dispatchEvent(new CustomEvent("dz:wish"));
  });
  document.querySelectorAll("li[data-ym]").forEach(function (li) {
    var h = li.querySelector("h3");
    (li.querySelector(".pc-act") || li).appendChild(D.heart(li.getAttribute("data-ym"), h && h.textContent));
  });

  document.querySelectorAll("[data-share]").forEach(function (b) {
    b.hidden = false;
    b.addEventListener("click", function () {
      var h = document.querySelector("h1");
      D.send((h ? h.textContent.trim() + ": " : "") + location.origin + location.pathname, "Ссылка скопирована");
    });
  });
  // список из прежнего «Избранного» переезжает в вишлист
  try {
    var old = JSON.parse(localStorage.getItem("dz_fav") || "[]");
    if (old.length) { var ow = D.load(); old.forEach(function (y) { if (!D.has(y)) ow.i.push({ y: y }); }); D.save(ow); }
    localStorage.removeItem("dz_fav");
  } catch (e) {}
  if (document.querySelector("[data-moved]")) {
    var sh = location.hash.slice(1).split(",").filter(function (x) { return /^[A-Za-z0-9]{4,24}$/.test(x); });
    location.replace("/vishlist/" + (sh.length ? "#w=" + D.pack({ n: "", i: sh.map(function (y) { return y.replace(/^YM/, ""); }) }) : ""));
  }

  // ближайшие праздники: дни считаются в браузере, чтобы блок не устаревал между сборками.
  // Вкладку держат открытой сутками без перезагрузки, поэтому пересчитываем при возврате на неё и раз в 10 минут
  var soon = document.querySelector("[data-soon]");
  function days() {
    var shown = 0, seen = {}, n = new Date(), t0 = Date.UTC(n.getFullYear(), n.getMonth(), n.getDate());
    soon.querySelectorAll(".soon-c").forEach(function (c) {
      var p = c.getAttribute("data-date").split("-"), h = c.getAttribute("href");
      var d = Math.round((Date.UTC(p[0], p[1] - 1, p[2]) - t0) / 864e5), ok = d >= 0 && shown < 3 && !seen[h];
      c.hidden = !ok; if (!ok) return;
      shown++; seen[h] = 1;
      c.querySelector(".soon-d").textContent = d === 0 ? "сегодня" : d === 1 ? "завтра" : "через " + D.plural(d, "день", "дня", "дней");
    });
  }
  if (soon) {
    days();
    document.addEventListener("visibilitychange", function () { if (!document.hidden) days(); });
    window.addEventListener("pageshow", days);
    setInterval(days, 6e5);
  }

  // картинка не дошла из-за обрыва связи: просим её ещё дважды, через 2 и 6 секунд, и при возврате на вкладку
  function again(i) {
    var n = +i.getAttribute("data-rt") || 0; if (n > 1) return;
    i.setAttribute("data-rt", n + 1);
    setTimeout(function () { i.src = i.src; }, n ? 6000 : 2000);
  }
  function broken() { return [].filter.call(document.images, function (i) { return i.getAttribute("src") && i.complete && !i.naturalWidth; }); }
  document.addEventListener("error", function (e) { if (e.target.tagName === "IMG" && e.target.getAttribute("src")) again(e.target); }, true);
  broken().forEach(again);
  document.addEventListener("visibilitychange", function () { if (!document.hidden) broken().forEach(function (i) { i.removeAttribute("data-rt"); again(i); }); });

  // активная вкладка нижнего меню
  document.querySelectorAll(".tabs a").forEach(function (a) {
    var p = a.getAttribute("href");
    if (p === "/" ? location.pathname === "/" : location.pathname.indexOf(p) === 0) a.setAttribute("aria-current", "page");
  });
  window.addEventListener("storage", function () { count(); D.sync(); });
  window.addEventListener("pageshow", function () { count(); D.sync(); });
  count();
})();
