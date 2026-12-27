// Отметка «не считать мои визиты»: /#eto-ya ставит, /#eto-ne-ya снимает. С отметкой Метрика не загружается.
(function () {
  var KEY = "dz_ya";
  function get() { try { return localStorage.getItem(KEY) === "1"; } catch (e) { return false; } }
  function set(on) { try { if (on) localStorage.setItem(KEY, "1"); else localStorage.removeItem(KEY); } catch (e) {} return get() === on; }
  function say(t) {
    var d = document.createElement("div"); d.setAttribute("role", "status"); d.textContent = t;
    d.style.cssText = "position:fixed;left:16px;right:16px;top:16px;z-index:999;max-width:520px;margin:0 auto;padding:16px 20px;border-radius:16px;background:#1d1d1f;color:#fff;font-size:16px;line-height:1.4;text-align:center";
    document.body.appendChild(d); setTimeout(function () { d.remove(); }, 12000);
  }
  var h = location.hash, on = h === "#eto-ya";
  if (on || h === "#eto-ne-ya") {
    var ok = set(on);
    history.replaceState(null, "", location.pathname + location.search);
    say(!ok ? "Не получилось: браузер не даёт сохранить отметку. Откройте ссылку не в режиме инкогнито." : on ? "Готово. Визиты из этого браузера больше не считаются." : "Визиты из этого браузера снова считаются.");
  }
  window.DZ_YA = get();
  // ссылку открыли в уже загруженной вкладке: страница не перезагружается сама
  addEventListener("hashchange", function () { if (/^#eto-(ne-)?ya$/.test(location.hash)) location.reload(); });
  var box = document.querySelector("[data-ya]");
  if (box) {
    var b = document.createElement("button"); b.type = "button"; b.className = "btn sm";
    b.textContent = window.DZ_YA ? "Снова учитывать мои визиты" : "Не учитывать мои визиты";
    b.addEventListener("click", function () { location.hash = window.DZ_YA ? "eto-ne-ya" : "eto-ya"; });
    box.appendChild(b);
  }
})();
