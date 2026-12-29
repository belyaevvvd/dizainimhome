// Поиск номеров карточек Маркета без открытия реферальных ссылок /cc/.
// Запускать на вкладке https://market.yandex.ru. Перед запуском задать:
//   window.FIND_ITEMS = [{ym:"YM…", t:"название товара", img:"код фото из поля img (часть после слэша)"}, …]
// Для каждого товара грузит поиск Маркета в скрытый iframe и ищет плитку с тем же фото.
// Итог: window.FIND_OUT = {ym: "номер" | null}, прогресс window.FIND_DONE, копия в localStorage "dz_cards".
(function () {
  const items = window.FIND_ITEMS || []; window.FIND_OUT = {}; window.FIND_DONE = 0;
  const fr = document.createElement('iframe'); fr.setAttribute('sandbox', 'allow-scripts allow-same-origin'); /* без sandbox выдача в iframe иногда уводит саму вкладку на другую страницу и обрывает скрипты */ fr.style.cssText = 'position:fixed;left:-3000px;width:1300px;height:2000px'; document.body.appendChild(fr);
  const find = async (q, code) => {
    fr.src = '/search?text=' + encodeURIComponent(q);
    await new Promise(r => { fr.onload = r; setTimeout(r, 15000); });
    for (let k = 0; k < 10; k++) {
      await new Promise(r => setTimeout(r, 800));
      const d = fr.contentDocument; if (!d) continue;
      const im = [...d.querySelectorAll('img')].find(i => i.src.includes(code));
      if (im) { let el = im, a = null; for (let j = 0; j < 14 && el; j++) { a = (el.querySelector && el.querySelector('a[href*="/card/"]')) || (el.closest && el.closest('a[href*="/card/"]')); if (a) break; el = el.parentElement; }
        if (a) return (new URL(a.href).pathname.match(/\/(\d+)$/) || [])[1] || null; }
    }
    return null;
  };
  (async () => {
    for (const it of items) {
      let id = await find(it.t, it.img);
      if (!id) id = await find(it.t.split(' ').slice(0, 6).join(' '), it.img);
      window.FIND_OUT[it.ym] = id; window.FIND_DONE++;
      try { localStorage.setItem('dz_cards', JSON.stringify(window.FIND_OUT)); } catch (e) {}
      await new Promise(r => setTimeout(r, 2000));
    }
    fr.remove();
  })();
  return 'started ' + items.length;
})();
