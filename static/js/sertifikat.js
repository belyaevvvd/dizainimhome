// Подарочный сертификат: оформление рисуется на canvas в браузере, текст никуда не отправляется.
(function () {
  var root = document.getElementById("cert"); if (!root) return;
  var $ = function (i) { return document.getElementById(i); }, D = window.DZ || {}, cv = $("c-cv"), TAU = Math.PI * 2;
  var SER = 'Playfair, Inter, serif', SAN = 'Inter, sans-serif', HAND = 'Caveat, Inter, cursive';

  function seed(a) { return function () { a = (a + 0x6D2B79F5) | 0; var t = Math.imul(a ^ (a >>> 15), 1 | a); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; }
  function dot(c, x, y, r, f) { c.fillStyle = f; c.beginPath(); c.arc(x, y, r, 0, TAU); c.fill(); }
  function rr(c, x, y, w, h, r) { c.beginPath(); c.moveTo(x + r, y); c.arcTo(x + w, y, x + w, y + h, r); c.arcTo(x + w, y + h, x, y + h, r); c.arcTo(x, y + h, x, y, r); c.arcTo(x, y, x + w, y, r); c.closePath(); }
  function fill(c, W, H, f) { c.fillStyle = f; c.fillRect(0, 0, W, H); }
  function at(c, x, y, a, k, fn) { c.save(); c.translate(x, y); c.rotate(a); c.scale(k, k); fn(c); c.restore(); }
  function heart(c, f) { c.fillStyle = f; c.beginPath(); c.moveTo(0, 90); c.bezierCurveTo(-130, 0, -95, -95, -45, -95); c.bezierCurveTo(-15, -95, 0, -70, 0, -55); c.bezierCurveTo(0, -70, 15, -95, 45, -95); c.bezierCurveTo(95, -95, 130, 0, 0, 90); c.fill(); }

  // еловая ветка вдоль оси x: изогнутый стебель и иголки, которые короче к кончику
  function fir(c, len, a, b) {
    var n = Math.round(len / 9), i, s, t, x, y, l;
    c.lineCap = "round";
    for (i = 0; i < n; i++) for (s = -1; s < 2; s += 2) {
      t = i / n; x = t * len; y = Math.sin(t * 2.2) * len * 0.09; l = 34 + 62 * Math.sin(Math.PI * (0.18 + t * 0.78));
      c.strokeStyle = (i + (s > 0 ? 1 : 0)) % 3 ? a : b; c.lineWidth = 6;
      c.beginPath(); c.moveTo(x, y); c.quadraticCurveTo(x + l * 0.45, y + s * l * 0.35, x + l * 0.8, y + s * l * 0.78); c.stroke();
    }
    c.strokeStyle = "#6B4A32"; c.lineWidth = 9; c.beginPath();
    for (i = 0; i <= 20; i++) { t = i / 20; c.lineTo(t * len, Math.sin(t * 2.2) * len * 0.09); }
    c.stroke();
  }
  function berries(c) { [[0, 0], [44, 18], [14, 46]].forEach(function (p) { dot(c, p[0], p[1], 25, "#C3272B"); dot(c, p[0] - 8, p[1] - 8, 6, "#F1938F"); }); }
  function flake(c, col) { c.strokeStyle = col; c.lineWidth = 7; c.lineCap = "round"; for (var i = 0; i < 6; i++) { c.save(); c.rotate(i * TAU / 6); c.beginPath(); c.moveTo(0, 0); c.lineTo(0, -62); c.moveTo(-17, -56); c.lineTo(0, -38); c.lineTo(17, -56); c.stroke(); c.restore(); } }
  function tree(c, x, y, h, f) { c.fillStyle = f; for (var i = 0; i < 4; i++) { var w = h * (0.17 + i * 0.075), t = y - h + i * h * 0.21; c.beginPath(); c.moveTo(x, t); c.lineTo(x + w, t + h * 0.37); c.lineTo(x - w, t + h * 0.37); c.fill(); } }
  function flower(c, p, core, n) { for (var i = 0; i < n; i++) { c.save(); c.rotate(i * TAU / n); c.fillStyle = p[i % p.length]; c.beginPath(); c.moveTo(0, 0); c.bezierCurveTo(-78, -50, -62, -170, 0, -168); c.bezierCurveTo(62, -170, 78, -50, 0, 0); c.fill(); c.restore(); } dot(c, 0, 0, 36, core); for (i = 0; i < 9; i++) dot(c, Math.cos(i * TAU / 9) * 22, Math.sin(i * TAU / 9) * 22, 5, "#fff"); }
  function leaf(c, f) { c.fillStyle = f; c.beginPath(); c.moveTo(0, 0); c.quadraticCurveTo(80, -80, 230, -14); c.quadraticCurveTo(110, 66, 0, 0); c.fill(); c.strokeStyle = "rgba(255,255,255,.45)"; c.lineWidth = 4; c.beginPath(); c.moveTo(16, -2); c.quadraticCurveTo(110, -20, 205, -14); c.stroke(); }
  function bow(c) {
    [-1, 1].forEach(function (s) {
      c.save(); c.scale(s, 1);
      c.fillStyle = "#A81F24"; c.beginPath(); c.moveTo(10, 10); c.lineTo(150, 330); c.lineTo(196, 262); c.lineTo(262, 292); c.quadraticCurveTo(150, 120, 40, 0); c.fill();
      c.fillStyle = "#D8343A"; c.beginPath(); c.moveTo(0, 0); c.bezierCurveTo(110, -170, 330, -190, 318, -20); c.bezierCurveTo(324, 120, 120, 90, 0, 0); c.fill();
      c.fillStyle = "#8F171C"; c.beginPath(); c.moveTo(40, -8); c.bezierCurveTo(130, -92, 240, -96, 236, -22); c.bezierCurveTo(236, 42, 130, 38, 40, -8); c.fill(); c.restore();
    });
    c.fillStyle = "#E9484D"; rr(c, -50, -54, 100, 112, 34); c.fill();
  }
  function edge(W, H, rnd, d) { // точка у края листа: середина остаётся под текст
    var s = rnd() * (W + H) * 2, k = Math.pow(rnd(), 1.5) * d;
    return s < W ? [s, k] : s < 2 * W ? [s - W, H - k] : s < 2 * W + H ? [k, s - 2 * W] : [W - k, s - 2 * W - H];
  }

  // box: доли листа под текст (x, y, w, h) для горизонтального и вертикального листа
  var DS = {
    vetka: { ink: "#1F3B2D", ink2: "#5B6B5F", acc: "#B3262A", f: SER, l: [.15, .2, .7, .68], p: [.12, .21, .76, .62], art: function (c, W, H) {
      fill(c, W, H, "#F7F1E5"); var v = H > W, k = 1.05;
      [[-30, 40, .16], [-20, -10, .62], [60, -40, 1.15]].forEach(function (b, i) { at(c, b[0], b[1], b[2], k, function (c) { fir(c, [620, 520, 430][i], "#2F6148", "#4C8464"); }); });
      [[30, 40, .16], [20, -10, .62], [-60, -40, 1.15]].forEach(function (b, i) { at(c, W + b[0], b[1], Math.PI - b[2], k, function (c) { fir(c, [620, 520, 430][i], "#2F6148", "#4C8464"); }); });
      at(c, 150, 120, 0, 1.1, berries); at(c, W - 200, 130, .8, 1.1, berries);
      if (v) { at(c, -30, H - 40, -.35, .9, function (c) { fir(c, 560, "#2F6148", "#4C8464"); }); at(c, W + 30, H - 40, Math.PI + .35, .9, function (c) { fir(c, 560, "#2F6148", "#4C8464"); }); at(c, W / 2 - 20, H - 120, .3, .9, berries); }
    } },
    noch: { ink: "#FFFFFF", ink2: "#B9C7E2", acc: "#FFD98A", f: SER, l: [.13, .1, .74, .67], p: [.11, .13, .78, .62], art: function (c, W, H) {
      var g = c.createLinearGradient(0, 0, 0, H), r = seed(8), i, x; g.addColorStop(0, "#0F1C3F"); g.addColorStop(1, "#2B4A80"); fill(c, W, H, g);
      for (i = 0; i < 210; i++) { x = r() * W; var y = r() * H * .85; if (x > W * .1 && x < W * .9 && y > H * .1 && y < H * .76) continue; dot(c, x, y, 2 + r() * 5, "rgba(255,255,255," + (.25 + r() * .6) + ")"); }
      dot(c, W - 190, 190, 92, "#FFE9B8"); dot(c, W - 226, 168, 84, "#132149");
      for (i = 0; i < 12; i++) { var e = edge(W, H * .75, r, 120); if (e[1] > H * .5 && e[0] > 130 && e[0] < W - 130) continue; at(c, e[0], e[1], r(), .6 + r() * .5, function (c) { flake(c, "rgba(255,255,255,.55)"); }); }
      for (i = 0, x = -40; x < W + 80; i++, x += 92) tree(c, x, H - 60, 190 + r() * 130, "#1C3563");
      for (x = 0; x < W + 120; x += 176) tree(c, x, H + 10, 170 + r() * 120, "#0B1733");
      c.fillStyle = "#EDF3FF"; c.beginPath(); c.moveTo(0, H); c.lineTo(0, H - 46); c.bezierCurveTo(W * .3, H - 110, W * .6, H + 10, W, H - 66); c.lineTo(W, H); c.fill();
    } },
    bant: { ink: "#33191A", ink2: "#7E6562", acc: "#B9262B", f: SER, left: 1, l: [.36, .13, .56, .74], p: [.12, .34, .76, .57], art: function (c, W, H) {
      var v = H > W; fill(c, W, H, "#FBF3EC");
      c.strokeStyle = "#F1E0D3"; c.lineWidth = 3; for (var i = -H; i < W; i += 46) { c.beginPath(); c.moveTo(i, 0); c.lineTo(i + H, H); c.stroke(); }
      var x = v ? W / 2 : W * .165, y = v ? H * .16 : H * .46;
      c.fillStyle = "#CE2E34"; if (v) { c.fillRect(0, y - 58, W, 116); } c.fillRect(x - 58, 0, 116, v ? y : H);
      c.fillStyle = "rgba(255,255,255,.28)"; if (v) { c.fillRect(0, y - 42, W, 7); c.fillRect(0, y + 35, W, 7); } c.fillRect(x - 42, 0, 7, v ? y : H); c.fillRect(x + 35, 0, 7, v ? y : H);
      at(c, x, y, 0, v ? .92 : 1, bow);
    } },
    konfetti: { ink: "#141414", ink2: "#66666E", acc: "#FF5A36", f: SAN, l: [.15, .16, .7, .68], p: [.13, .17, .74, .66], art: function (c, W, H) {
      fill(c, W, H, "#FFFFFF"); var r = seed(21), col = ["#FF5A36", "#FFC02E", "#1FA187", "#4C6FFF", "#F58FB4"], i;
      for (i = 0; i < 230; i++) { var e = edge(W, H, r, 190); c.fillStyle = col[i % 5]; at(c, e[0], e[1], r() * TAU, .7 + r() * .7, function (c) { if (i % 4 === 0) { c.beginPath(); c.arc(0, 0, 15, 0, TAU); c.fill(); } else if (i % 4 === 1) { c.strokeStyle = c.fillStyle; c.lineWidth = 9; c.lineCap = "round"; c.beginPath(); c.moveTo(-34, 0); c.bezierCurveTo(-18, -30, -2, 30, 12, 0); c.bezierCurveTo(20, -18, 30, -8, 36, 4); c.stroke(); } else c.fillRect(-20, -8, 40, 16); }); }
    } },
    cvety: { ink: "#4A2338", ink2: "#8B6878", acc: "#B23A6B", f: SER, l: [.19, .17, .62, .66], p: [.13, .23, .74, .55], art: function (c, W, H) {
      fill(c, W, H, "#FCEDEE"); var a = ["#EE8FA8", "#F3A8BC"], b = ["#F7C7A8", "#FAD8C2"], d = ["#C95C86", "#D9759A"], g = "#7FA08A", g2 = "#5F8771";
      function corner(c) {
        [[60, 330, 1.1, g], [330, 70, .25, g2], [210, 250, .75, g], [330, 160, .62, g2], [120, 400, 1.45, g2]].forEach(function (l) { at(c, l[0], l[1], l[2], .95, function (c) { leaf(c, l[3]); }); });
        at(c, 110, 120, .2, 1.15, function (c) { flower(c, a, "#F2B63C", 6); }); at(c, 350, 70, .5, .72, function (c) { flower(c, b, "#D9822B", 5); }); at(c, 80, 350, 0, .72, function (c) { flower(c, d, "#F2B63C", 6); });
      }
      corner(c); at(c, W, H, Math.PI, 1, corner);
      at(c, W - 90, 90, .4, .5, function (c) { flower(c, d, "#F2B63C", 6); }); at(c, 90, H - 90, .4, .5, function (c) { flower(c, a, "#F2B63C", 6); });
    } },
    serdce: { ink: "#FFFFFF", ink2: "#FFD9D6", acc: "#FFFFFF", f: SAN, left: 1, l: [.08, .13, .53, .74], p: [.11, .41, .78, .52], art: function (c, W, H) {
      fill(c, W, H, "#D92B45"); var v = H > W, r = seed(5), i, x = v ? W / 2 : W * .81, y = v ? H * .2 : H * .47, col = ["#FFFFFF", "#FFB8C0", "#FF8093", "#FFE3E0"];
      for (i = 0; i < 1500; i++) { // большое сердце из маленьких
        var t = r() * TAU, k = Math.sqrt(r()), hx = 16 * Math.pow(Math.sin(t), 3) * k, hy = -(13 * Math.cos(t) - 5 * Math.cos(2 * t) - 2 * Math.cos(3 * t) - Math.cos(4 * t)) * k;
        if (i % 2) continue; at(c, x + hx * 21, y + hy * 21, (r() - .5) * .9, .11 + r() * .15, function (c) { heart(c, col[(i / 2) % 4]); });
      }
    } },
    bilet: { ink: "#FFFFFF", ink2: "#B5B5BC", acc: "#FF7A5C", f: SAN, left: 1, l: [.1, .16, .57, .68], p: [.14, .11, .72, .56], art: function (c, W, H) {
      fill(c, W, H, "#EFE9DF"); var v = H > W, m = 70, bg = "#EFE9DF", i, p;
      c.fillStyle = "#17171A"; rr(c, m, m, W - 2 * m, H - 2 * m, 56); c.fill();
      if (v) { p = H * .73; dot(c, m, p, 48, bg); dot(c, W - m, p, 48, bg); for (i = m + 90; i < W - m - 60; i += 44) dot(c, i, p, 8, bg); }
      else { p = W * .72; dot(c, p, m, 48, bg); dot(c, p, H - m, 48, bg); for (i = m + 90; i < H - m - 60; i += 44) dot(c, p, i, 8, bg); }
      at(c, v ? W / 2 : (p + W - m) / 2, v ? (p + H - m) / 2 : H / 2, v ? 0 : -Math.PI / 2, 1, function (c) { c.textAlign = "center"; c.textBaseline = "middle"; c.fillStyle = "#FF5A36"; c.font = "800 " + (v ? 150 : 178) + "px " + SAN; c.fillText("подарок", 0, -34); c.fillStyle = "#B5B5BC"; c.font = "600 46px " + SAN; c.fillText("вход для одного счастливчика", 0, 92); });
    } },
    kletka: { ink: "#16302B", ink2: "#5E716C", acc: "#A3342E", f: SER, left: 1, l: [.36, .13, .56, .74], p: [.12, .33, .76, .58], art: function (c, W, H) {
      fill(c, W, H, "#F6F2EA"); var v = H > W, w = v ? W : W * .29, h = v ? H * .27 : H, i, S = 208;
      c.save(); c.beginPath(); c.rect(0, 0, w, h); c.clip(); fill(c, W, H, "#1E4A40");
      function band(o, s, f) { c.fillStyle = f; for (i = -S; i < Math.max(w, h) + S; i += S) { c.fillRect(i + o, 0, s, h); c.fillRect(0, i + o, w, s); } }
      band(20, 76, "rgba(8,24,24,.5)"); band(112, 34, "rgba(8,24,24,.42)"); band(164, 14, "rgba(190,52,44,.85)"); band(52, 6, "rgba(240,205,120,.85)"); band(190, 5, "rgba(245,240,225,.55)");
      c.restore(); c.fillStyle = "#A3342E"; if (v) c.fillRect(0, h, W, 14); else c.fillRect(w, 0, 14, H);
    } },
    shary: { ink: "#17324D", ink2: "#5B7286", acc: "#D9482B", f: SAN, left: 1, l: [.08, .14, .54, .72], p: [.11, .42, .78, .5], art: function (c, W, H) {
      var v = H > W, x = v ? W / 2 : W * .81, y = v ? H * .2 : H * .4; fill(c, W, H, "#DCEEF7");
      [[-150, 40, 130, "#FFC02E"], [150, 20, 135, "#4C8FD9"], [-70, -150, 128, "#FF7A5C"], [90, -170, 120, "#F3A8BC"], [0, 60, 142, "#D9482B"]].forEach(function (b) {
        c.strokeStyle = "rgba(23,50,77,.45)"; c.lineWidth = 4; c.beginPath(); c.moveTo(x + b[0], y + b[1] + b[2] * 1.2); c.quadraticCurveTo(x + b[0] * .5, y + 330, x, y + (v ? 400 : 560)); c.stroke();
        c.fillStyle = b[3]; c.beginPath(); c.ellipse(x + b[0], y + b[1], b[2], b[2] * 1.2, 0, 0, TAU); c.fill(); c.beginPath(); c.moveTo(x + b[0] - 16, y + b[1] + b[2] * 1.2 + 20); c.lineTo(x + b[0], y + b[1] + b[2] * 1.18); c.lineTo(x + b[0] + 16, y + b[1] + b[2] * 1.2 + 20); c.fill();
        c.fillStyle = "rgba(255,255,255,.45)"; c.beginPath(); c.ellipse(x + b[0] - b[2] * .4, y + b[1] - b[2] * .5, b[2] * .13, b[2] * .28, .5, 0, TAU); c.fill();
      });
    } },
    mandarin: { ink: "#4A2A12", ink2: "#83664E", acc: "#C24E0A", f: SER, l: [.13, .1, .74, .64], p: [.12, .11, .76, .62], art: function (c, W, H) {
      fill(c, W, H, "#FFF4DF"); var r = seed(12), n = H > W ? 7 : 10, i;
      function fruit(x, y, s) {
        dot(c, x, y, s, "#F58A1F"); dot(c, x - s * .1, y - s * .1, s * .86, "#FA9D35"); c.fillStyle = "rgba(255,255,255,.4)"; c.beginPath(); c.ellipse(x - s * .42, y - s * .45, s * .2, s * .11, -.7, 0, TAU); c.fill();
        for (var k = 0; k < 9; k++) dot(c, x + (r() - .3) * s, y + (r() - .2) * s, 3.5, "rgba(194,78,10,.4)");
        at(c, x, y - s * .84, -.35, s / 175, function (c) { leaf(c, "#4F8A4B"); }); at(c, x, y - s * .84, Math.PI + .5, s / 235, function (c) { leaf(c, "#3B6F3D"); });
      }
      for (i = 0; i <= n; i++) fruit(i * W / n, H - 60 - (i % 2) * 34, 118 + (i % 3) * 14);
    } },
    klassika: { ink: "#1C1C1C", ink2: "#6D6A62", acc: "#8A6A24", f: SER, l: [.15, .16, .7, .69], p: [.14, .14, .72, .72], art: function (c, W, H) {
      fill(c, W, H, "#FFFFFF"); c.strokeStyle = "#A98638"; c.lineWidth = 7; c.strokeRect(80, 80, W - 160, H - 160); c.lineWidth = 2.5; c.strokeRect(104, 104, W - 208, H - 208);
      [[80, 80, 0], [W - 80, 80, 1], [W - 80, H - 80, 2], [80, H - 80, 3]].forEach(function (q) { at(c, q[0], q[1], q[2] * Math.PI / 2, 1, function (c) {
        c.fillStyle = "#fff"; c.fillRect(-14, -14, 150, 150); c.strokeStyle = "#A98638"; c.lineCap = "round"; c.lineWidth = 6;
        c.beginPath(); c.moveTo(136, 0); c.bezierCurveTo(60, 0, 40, 30, 58, 62); c.bezierCurveTo(72, 86, 104, 70, 92, 46); c.moveTo(0, 136); c.bezierCurveTo(0, 60, 30, 40, 62, 58); c.stroke(); dot(c, 24, 24, 13, "#A98638"); }); });
    } },
    kot: { ink: "#2B2440", ink2: "#6E678A", acc: "#5B3FBF", f: SAN, l: [.12, .09, .76, .6], p: [.11, .09, .78, .57], art: function (c, W, H) {
      fill(c, W, H, "#DDD3FA"); var r = seed(3), i, x = W / 2, y = H + 40, k = H > W ? 1.25 : 1;
      for (i = 0; i < 26; i++) { var e = edge(W, H * .8, r, 90); dot(c, e[0], e[1], 9 + r() * 12, ["#fff", "#FFD25E", "#B7A3F2"][i % 3]); }
      at(c, x, y, 0, k, function (c) { // кот выглядывает из-за нижнего края
        c.fillStyle = "#33294F"; c.beginPath(); c.moveTo(-300, 0); c.bezierCurveTo(-310, -170, -262, -230, -236, -372); c.lineTo(-112, -276); c.quadraticCurveTo(0, -302, 112, -276); c.lineTo(236, -372); c.bezierCurveTo(262, -230, 310, -170, 300, 0); c.fill();
        c.fillStyle = "#F58FB4"; [-1, 1].forEach(function (s) { c.beginPath(); c.moveTo(s * 218, -322); c.lineTo(s * 142, -262); c.lineTo(s * 222, -222); c.fill(); });
        [-1, 1].forEach(function (s) { dot(c, s * 112, -158, 50, "#FFD25E"); c.fillStyle = "#17112B"; c.beginPath(); c.ellipse(s * 112, -162, 17, 38, 0, 0, TAU); c.fill(); dot(c, s * 112 + 9, -178, 9, "#fff");
          c.strokeStyle = "#fff"; c.lineWidth = 6; c.lineCap = "round"; [-14, 14].forEach(function (d) { c.beginPath(); c.moveTo(s * 196, -92 + d); c.lineTo(s * 366, -112 + d * 2.6); c.stroke(); }); });
        c.fillStyle = "#F58FB4"; c.beginPath(); c.moveTo(-22, -112); c.lineTo(22, -112); c.lineTo(0, -88); c.fill();
      });
    } }
  };

  // короткие предлоги, числа и знак рубля не отрываются от соседнего слова
  function glue(t) { return t.replace(/(^|[ \n])([а-яё]{1,3}) (?=\S)/gi, "$1$2\u00a0").replace(/(\d) (?=[\d₽])/g, "$1\u00a0"); }
  function lines(c, text, w) {
    var out = [];
    text.split("\n").forEach(function (par) {
      var cur = "";
      par.split(/ +/).forEach(function (word) {
        while (c.measureText(word).width > w && word.length > 1) { // слово длиннее строки режем по буквам
          var n = word.length; while (n > 1 && c.measureText(word.slice(0, n)).width > w) n--;
          if (cur) { out.push(cur); cur = ""; } out.push(word.slice(0, n)); word = word.slice(n);
        }
        var t = cur ? cur + " " + word : word;
        if (c.measureText(t).width > w && cur) { out.push(cur); cur = word; } else cur = t;
      });
      out.push(cur);
    });
    return out;
  }
  // самый крупный кегль, при котором текст помещается в прямоугольник и слова не рвутся
  function fit(c, text, wt, fam, w, h, max, min, lh) {
    text = glue(text);
    for (var s = max; ; s -= 4) {
      c.font = wt + " " + s + "px " + fam;
      var whole = text.split(/[ \n]+/).every(function (x) { return c.measureText(x).width <= w; }), l = lines(c, text, w);
      if ((whole && l.length * s * lh <= h) || s <= min) return { s: s, l: l, h: l.length * s * lh, lh: s * lh, font: c.font };
    }
  }
  function put(c, b, x, y, col) { c.font = b.font; c.fillStyle = col; c.textBaseline = "alphabetic"; b.l.forEach(function (t, i) { c.fillText(t, x, y + b.lh * i + b.s * .82); }); return y + b.h; }

  function paint(canvas, key, v, o) {
    var d = DS[key], W = v ? 1480 : 2100, H = v ? 2100 : 1480, c = canvas.getContext("2d"), any = o.to || o.what || o.wish || o.from || o.till;
    canvas.width = W; canvas.height = H; d.art(c, W, H);
    var b = v ? d.p : d.l, x = b[0] * W, y = b[1] * H, w = b[2] * W, h = b[3] * H, ser = d.f === SER, wt = ser ? 600 : 800, ax = d.left ? x : x + w / 2, al = d.left ? "left" : "center";
    // нижняя строка: кому, от кого, срок
    var cols = [["Кому", o.to], ["От кого", o.from], ["Действует до", o.till]].filter(function (q, i) { return q[1] || (o.rule && (i < 2 || !any)); });
    var two = cols.length > 2 && w < 1240, rows = two ? [cols.slice(0, 2), cols.slice(2)] : cols.length ? [cols] : [], rh = 168, fy = y + h - rows.length * rh;
    rows.forEach(function (row, j) {
      var gap = 56, cw = row.length === 1 && !two ? Math.min(w, 760) : (w - gap * ((two ? 2 : row.length) - 1)) / (two ? 2 : row.length), tw = cw * row.length + gap * (row.length - 1), sx = d.left ? x : x + (w - tw) / 2;
      row.forEach(function (q, i) {
        var qx = sx + i * (cw + gap), qy = fy + j * rh; c.textAlign = "left";
        if (q[1]) put(c, fit(c, q[1].replace(/ /g, "\u00a0"), 600, HAND, cw, 88, 84, 26, 1), qx, qy + 14, d.ink);
        c.fillStyle = d.ink2; c.globalAlpha = .55; c.fillRect(qx, qy + 100, cw, 3); c.globalAlpha = 1;
        c.font = "400 36px " + SAN; c.textBaseline = "alphabetic"; c.fillText(q[0], qx, qy + 142);
      });
    });
    // верх: заголовок, подарок, пожелание
    c.textAlign = al; var free = fy - y - (rows.length ? 40 : 0), head = o.head || "Подарочный сертификат";
    var T = fit(c, head, wt, d.f, w, o.what ? 190 : 330, o.what ? 82 : 168, 40, 1.08), left = free - T.h - 44, wi = o.wish && fit(c, o.wish, 400, SAN, d.left ? w : w * .92, Math.max(120, left * (o.what ? .38 : .8)), o.what ? 46 : 66, 26, 1.42);
    if (wi) left -= wi.h + 40;
    var wh = o.what ? fit(c, o.what, wt, d.f, w, Math.max(120, left), 196, 40, 1.08) : null, lineH = o.what || !o.rule ? 0 : 190;
    var tot = T.h + (wh ? 44 + wh.h : lineH) + (wi ? 40 + wi.h : 0), cy = y + Math.max(0, (free - tot) / 2);
    cy = put(c, T, ax, cy, wh ? d.acc : d.ink);
    if (wh) cy = put(c, wh, ax, cy + 44, d.ink);
    else if (lineH) { var lw = d.left ? w : w * .8; c.fillStyle = d.ink2; c.globalAlpha = .55; c.fillRect(d.left ? x : x + (w - lw) / 2, cy + 142, lw, 3); c.globalAlpha = 1; c.font = "400 36px " + SAN; c.fillText("Что в подарок", ax, cy + 186); cy += lineH; }
    if (wi) put(c, wi, ax, cy + 40, d.ink2);
  }

  function val(i) { return $(i).value.replace(/[ \t]+/g, " ").trim(); }
  function date(s) { var m = "января февраля марта апреля мая июня июля августа сентября октября ноября декабря".split(" "), a = /^(\d{4})-(\d\d)-(\d\d)$/.exec(s); return a ? +a[3] + " " + m[a[2] - 1] + " " + a[1] : ""; }
  function pick(n) { return (root.querySelector('input[name="' + n + '"]:checked') || {}).value; }
  function draw() {
    var v = pick("fmt") === "v";
    paint(cv, pick("d") || "vetka", v, { head: val("c-head"), to: val("c-to"), what: val("c-what"), wish: val("c-wish"), from: val("c-from"), till: date($("c-till").value), rule: $("c-rule").checked });
    root.classList.toggle("vert", v);
  }
  var tick; function later() { cancelAnimationFrame(tick); tick = requestAnimationFrame(draw); }
  root.addEventListener("input", later); root.addEventListener("change", later);
  $("c-form").addEventListener("submit", function (e) { e.preventDefault(); });
  root.querySelectorAll("[data-what]").forEach(function (b) { b.addEventListener("click", function () { $("c-what").value = b.getAttribute("data-what"); draw(); if (/\s$/.test($("c-what").value)) $("c-what").focus(); }); });

  function file(cb) { draw(); cv.toBlob(function (b) { cb(new File([b], "podarochnyj-sertifikat.png", { type: "image/png" })); }, "image/png"); }
  $("c-dl").addEventListener("click", function () {
    file(function (f) { var u = URL.createObjectURL(f), a = document.createElement("a"); a.href = u; a.download = f.name; document.body.appendChild(a); a.click(); a.remove(); setTimeout(function () { URL.revokeObjectURL(u); }, 4000); if (D.toast) D.toast("Картинка сохранена в загрузки"); if (D.goal) D.goal("cert_png"); });
  });
  $("c-pr").addEventListener("click", function () { draw(); if (D.goal) D.goal("cert_print"); window.print(); });
  try { if (D.touch && navigator.canShare({ files: [new File([""], "a.png", { type: "image/png" })] })) {
    $("c-sh").hidden = false; $("c-sh").addEventListener("click", function () { file(function (f) { navigator.share({ files: [f] }).catch(function () {}); }); });
  } } catch (e) {}

  // текст из раздела поздравлений приходит в части адреса после #, на сервер она не уходит
  var m = /^#t=([^&]*)&h=(\w+)$/.exec(location.hash), HD = { ng: "С Новым годом", dr: "С днём рождения", yubilej: "С юбилеем", svadba: "С днём свадьбы", novoselye: "С новосельем", "8marta": "С 8 Марта", "23fev": "С 23 Февраля", "14fev": "С 14 Февраля" }, LK = { ng: "vetka", dr: "konfetti", yubilej: "klassika", svadba: "cvety", novoselye: "kot", "8marta": "cvety", "23fev": "kletka", "14fev": "serdce" };
  if (m && HD[m[2]]) try {
    $("c-wish").value = decodeURIComponent(m[1]).slice(0, 260); $("c-head").value = HD[m[2]]; $("c-rule").checked = false;
    root.querySelector('input[name="d"][value="' + LK[m[2]] + '"]').checked = true;
  } catch (e) {}

  // готовая идея из статьи: #w=что&z=заголовок&k=кому&o=от кого&p=пожелание&d=оформление
  if (/^#w=/.test(location.hash)) try {
    var q = new URLSearchParams(location.hash.slice(1).replace(/\+/g, "%2B"));
    [["w", "c-what", 70], ["z", "c-head", 40], ["k", "c-to", 40], ["o", "c-from", 40], ["p", "c-wish", 260]].forEach(function (f) { var t = q.get(f[0]); if (t) $(f[1]).value = t.slice(0, f[2]); });
    if (Object.prototype.hasOwnProperty.call(DS, q.get("d"))) root.querySelector('input[name="d"][value="' + q.get("d") + '"]').checked = true;
  } catch (e) {}

  document.body.classList.add("pr-cert");
  window.CERT = { paint: paint, keys: Object.keys(DS) };
  var F = ["600 40px Playfair", "600 40px Caveat", "400 40px Inter", "600 40px Inter", "800 40px Inter"];
  draw();
  if (document.fonts) Promise.all(F.map(function (f) { return Promise.all([document.fonts.load(f, "Аб"), document.fonts.load(f, "1a")]); })).then(draw, draw);
})();
