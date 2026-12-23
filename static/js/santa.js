// Тайный Санта: жеребьёвка в браузере организатора, результат каждого участника лежит в его ссылке (#s=…).
(function () {
  var root = document.getElementById("santa"); if (!root || !window.DZ) return;
  var D = DZ, el = D.el, KEY = "dz_santa", $ = function (i) { return document.getElementById(i); };
  var form = $("s-form"), out = $("s-out"), ppl = [], ex = [], state = null;

  function rnd(n) { if (window.crypto && crypto.getRandomValues) { var a = new Uint32Array(1); crypto.getRandomValues(a); return a[0] % n; } return Math.floor(Math.random() * n); }
  function shuffle(a) { for (var i = a.length - 1; i > 0; i--) { var j = rnd(i + 1), t = a[i]; a[i] = a[j]; a[j] = t; } return a; }
  function store(v) { try { localStorage.setItem(KEY, JSON.stringify(v)); } catch (e) {} }
  function read() { try { return JSON.parse(localStorage.getItem(KEY)); } catch (e) { return null; } }
  function err(t) { var e = $("s-err"); e.textContent = t || ""; e.hidden = !t; }
  function banned(a, b) { return ex.some(function (p) { return (p[0] === a && p[1] === b) || (p[0] === b && p[1] === a); }); }

  // случайное распределение без «сам себе» и запретных пар; для каждого дарителя свой получатель
  function draw(names) {
    var n = names.length, order, res;
    function attempt() {
      res = []; order = shuffle(names.map(function (_, i) { return i; }));
      var steps = 0;
      var used = {};
      function go(k) {
        if (k === n) return true;
        if (++steps > 20000) return false;
        var g = order[k], c = shuffle(names.map(function (_, i) { return i; }));
        for (var i = 0; i < n; i++) {
          var r = c[i];
          if (r === g || used[r] || banned(names[g], names[r])) continue;
          used[r] = 1; res[g] = r;
          if (go(k + 1)) return true;
          delete used[r];
        }
        return false;
      }
      return go(0);
    }
    for (var t = 0; t < 30; t++) if (attempt()) return res;
    return null;
  }

  function rows() {
    var ol = $("s-ppl"); ol.textContent = "";
    ppl.forEach(function (name, i) {
      var li = el("li"); li.appendChild(el("span", "ppl-n", name));
      var b = el("button", "x", "\u00d7"); b.type = "button"; b.setAttribute("aria-label", "Убрать: " + name);
      b.addEventListener("click", function () { ppl.splice(i, 1); ex = ex.filter(function (p) { return p[0] !== name && p[1] !== name; }); rows(); });
      li.appendChild(b); ol.appendChild(li);
    });
    [$("s-e1"), $("s-e2")].forEach(function (s, k) {
      var v = s.value; s.textContent = "";
      ppl.forEach(function (n) { var o = el("option", "", n); o.value = n; s.appendChild(o); });
      s.value = ppl.indexOf(v) >= 0 ? v : ppl[k] || ppl[0] || "";
    });
    var ul = $("s-exl"); ul.textContent = "";
    ex.forEach(function (p, i) {
      var li = el("li", "", p[0] + " и " + p[1]); var b = el("button", "x", "\u00d7"); b.type = "button"; b.setAttribute("aria-label", "Снять запрет");
      b.addEventListener("click", function () { ex.splice(i, 1); rows(); }); li.appendChild(b); ul.appendChild(li);
    });
    store({ draft: 1, p: ppl, ex: ex });
  }

  function add(text) {
    var twice = [];
    text.split(/[\n,;]+/).forEach(function (t) {
      t = t.replace(/^\s*\d+[.)]\s*/, "").trim().slice(0, 40);
      if (!t) return;
      if (ppl.some(function (p) { return p.toLowerCase() === t.toLowerCase(); })) { twice.push(t); return; }
      if (ppl.length < 100) ppl.push(t);
    });
    err(twice.length ? "Имя «" + twice[0] + "» уже есть. Добавьте фамилию или букву, чтобы не перепутать." : "");
    rows();
  }
  function addName() { var i = $("s-name"); if (i.value.trim()) add(i.value); i.value = ""; i.focus(); }
  $("s-add").addEventListener("click", addName);
  $("s-name").addEventListener("keydown", function (e) { if (e.key === "Enter") { e.preventDefault(); addName(); } });
  $("s-name").addEventListener("paste", function (e) {
    var t = (e.clipboardData || window.clipboardData).getData("text");
    if (/[\n,;]/.test(t)) { e.preventDefault(); add(t); }
  });
  $("s-exa").addEventListener("click", function () {
    var a = $("s-e1").value, b = $("s-e2").value;
    if (!a || !b || a === b) { err("Выберите двух разных людей."); return; }
    if (!banned(a, b)) ex.push([a, b]);
    err(""); rows();
  });

  form.addEventListener("submit", function (e) {
    e.preventDefault();
    if ($("s-name").value.trim()) add($("s-name").value), $("s-name").value = "";
    if (ppl.length < 3) { err(ppl.length ? "Добавьте ещё хотя бы " + D.plural(3 - ppl.length, "человека", "человек", "человек") + "." : "Сначала впишите участников, минимум троих."); $("s-name").focus(); return; }
    var r = draw(ppl);
    if (!r) { err("С такими запретами распределить людей не получается. Снимите одну из пар или добавьте участников."); return; }
    err("");
    var b = (form.querySelector('input[name="b"]:checked') || {}).value || "0";
    state = { p: ppl.slice(), ex: ex.slice(), r: r, b: +b, ev: $("s-ev").value.trim(), d: $("s-date").value, sent: {} };
    store(state); D.goal("santa_draw"); board();
  });

  function link(i) { return location.origin + location.pathname + "#s=" + D.pack({ g: state.p[i], t: state.p[state.r[i]], b: state.b, d: state.d, e: state.ev }); }
  function msg(i) { return state.p[i] + ", ты играешь в Тайного Санту" + (state.ev ? " («" + state.ev + "»)" : "") + ". По ссылке имя человека, которому ты готовишь подарок. Никому не показывай: " + link(i); }
  function heads(h, l) { $("s-h1").textContent = h; $("s-lead").textContent = l; }

  function board() {
    form.hidden = true; out.hidden = false; out.textContent = "";
    heads("Готово, рассылайте ссылки", "Каждому участнику отправьте его строку личным сообщением. Чужие ссылки открывать не нужно, иначе сюрприз пропадёт.");
    var done = Object.keys(state.sent).length;
    out.appendChild(el("p", "sent-n", "Отправлено " + done + " из " + state.p.length));
    var ol = el("ol", "ppl send");
    state.p.forEach(function (n, i) {
      var li = el("li"); li.appendChild(el("span", "ppl-n", n));
      var b = el("button", "btn sm " + (state.sent[i] ? "" : "btn-dk"), state.sent[i] ? "Отправить ещё раз" : D.touch ? "Отправить" : "Скопировать"); b.type = "button";
      b.addEventListener("click", function () {
        D.send(msg(i), "Сообщение для «" + n + "» скопировано, вставьте его в чат").then(function (ok) { if (ok) { state.sent[i] = 1; store(state); board(); } });
      });
      li.appendChild(b); ol.appendChild(li);
    });
    out.appendChild(ol);
    var nav = el("div", "cta");
    var all = el("button", "btn", "Скопировать все сообщения"); all.type = "button";
    all.addEventListener("click", function () { D.copy(state.p.map(function (_, i) { return msg(i); }).join("\n\n"), "Все сообщения скопированы"); });
    var again = el("button", "btn", "Провести заново"); again.type = "button"; var sure = false;
    again.addEventListener("click", function () {
      if (!sure) { sure = true; again.textContent = "Точно заново? Старые ссылки станут не нужны"; return; }
      ppl = state.p.slice(); ex = state.ex.slice(); state = null; rows(); out.hidden = true; form.hidden = false;
      heads("Тайный Санта: жеребьёвка онлайн", "Поправьте список, если нужно, и проведите жеребьёвку ещё раз.");
    });
    nav.appendChild(all); nav.appendChild(again); out.appendChild(nav);
    out.appendChild(el("p", "q-hint", "Список сохранён в этом браузере. Можно закрыть страницу и вернуться позже."));
    if (done === 0) $("top").scrollIntoView({ behavior: "smooth", block: "start" });
  }

  function gift(g) {
    var li = el("li", "gift"), a = el("a", "gift-img"), im = el("img");
    a.href = g.l; a.rel = "sponsored nofollow noopener"; a.target = "_blank"; im.src = g.i; im.alt = g.t; im.width = im.height = 300; im.loading = "lazy"; a.appendChild(im); li.appendChild(a);
    li.appendChild(el("h3", "", g.t));
    var m = el("p", "gift-meta"); m.appendChild(el("b", "", D.rub(g.p))); if (g.r) m.appendChild(el("span", "", "★ " + String(g.r).replace(".", ","))); li.appendChild(m);
    var b = el("a", "btn btn-dk", "На Маркет"); b.href = g.l; b.rel = a.rel; b.target = "_blank"; li.appendChild(b); li.appendChild(D.heart(g.ym, g.t)); return li;
  }
  function ideas(b) {
    var hi = b || 3000, seen = {};
    return shuffle((window.GIFTS || []).filter(function (g) { return !g.o && g.p <= hi && g.p >= hi * 0.35 && (g.r || 0) >= 4.6 && ["himiya", "uborka-inventar", "igrushki", "pizhama", "kigurumi", "igra-para", "pamyat", "rostomer", "hranenie-kuhnya", "stolik"].indexOf(g.v) < 0 && (g.k.indexOf("kollegam") >= 0 || g.k.indexOf("podruge") >= 0 || g.k.indexOf("drugu") >= 0); }))
      .sort(function (a, b) { return b.w - a.w; }).filter(function (g) { if (seen[g.v]) return false; seen[g.v] = 1; return true; }).slice(0, 8);
  }
  function date(d) { var m = "января февраля марта апреля мая июня июля августа сентября октября ноября декабря".split(" "), a = /^(\d{4})-(\d\d)-(\d\d)$/.exec(d || ""); return a && m[a[2] - 1] ? +a[3] + " " + m[a[2] - 1] : ""; }

  function reveal(s) {
    var g = String(s.g).slice(0, 40), t = String(s.t).slice(0, 40), b = +s.b || 0;
    form.hidden = true; out.hidden = false; out.textContent = "";
    root.classList.add("rev");
    heads(g + ", вы Тайный Санта", (s.e ? "Вас позвали в игру «" + String(s.e).slice(0, 60) + "». " : "") + "Внутри имя человека, которому вы готовите подарок. Откройте, когда рядом никого нет.");
    var env = el("button", "env"); env.type = "button"; env.appendChild(el("span", "env-t", "Кому я дарю?")); env.appendChild(el("span", "env-s", "Нажмите, чтобы открыть"));
    out.appendChild(env);
    env.addEventListener("click", function () {
      D.goal("santa_open");
      out.textContent = ""; heads("Вы дарите подарок", "Запомните имя и держите его в секрете.");
      var c = el("div", "who-c pop"); c.appendChild(el("p", "who-n", t));
      var f = el("ul", "facts"), x;
      if (b) { x = el("li", "", "бюджет до "); x.appendChild(el("b", "", D.rub(b))); f.appendChild(x); }
      if (date(s.d)) { x = el("li", "", "обмен "); x.appendChild(el("b", "", date(s.d))); f.appendChild(x); }
      if (f.children.length) c.appendChild(f);
      out.appendChild(c);
      var list = ideas(b);
      if (list.length) {
        out.appendChild(el("h2", "res-h", b ? "Идеи до " + D.rub(b) : "Идеи подарка"));
        var ul = el("ul", "gifts g4"); list.forEach(function (q) { ul.appendChild(gift(q)); }); out.appendChild(ul);
      }
      var nav = el("div", "cta");
      [["/chto-podarit/", "Подобрать точнее", "btn btn-dk"], ["/vishlist/", "Собрать свой вишлист", "btn"], [location.pathname, "Провести свою жеребьёвку", "btn"]].forEach(function (q) { var a = el("a", q[2], q[1]); a.href = q[0]; nav.appendChild(a); });
      out.appendChild(nav);
    });
  }

  function start() {
    var m = /^#s=([\w-]+)/.exec(location.hash), s = m && D.unpack(m[1]);
    if (s && s.g && s.t) { reveal(s); return; }
    if (m) err("Ссылка скопировалась не полностью. Попросите организатора отправить её ещё раз.");
    var v = read();
    if (v && Array.isArray(v.p)) {
      if (v.r && v.r.length === v.p.length) { state = v; state.sent = v.sent || {}; board(); return; }
      ppl = v.p; ex = v.ex || [];
    }
    rows();
  }
  window.addEventListener("hashchange", function () { location.reload(); });
  start();
})();
