// Проверка товаров на Маркете без открытия реферальных ссылок /cc/.
// Запускать на вкладке https://market.yandex.ru (javascript_tool). Перед запуском задать:
//   window.CHECK_ITEMS = [{ym:"YM…", card:"229143202308579328", price:967}, …]
// Скрипт сам идёт по списку в фоне (пауза 1,5 с), результат копит в window.CHECK_OUT и localStorage "dz_check".
// Прогресс: window.CHECK_DONE / CHECK_ITEMS.length. Читать итог: CHECK_SUMMARY() (только изменения, коротко).
(function () {
  const items = window.CHECK_ITEMS || [];
  window.CHECK_OUT = {}; window.CHECK_DONE = 0;
  const parse = (h) => {
    const sold = /Товар распродан|Разобрали в магазине|Нет в наличии|Такой страницы нет/.test(h);
    const rat = (h.match(/Рейтинг товара: ([\d.]+) из 5/) || [])[1];
    const price = (h.match(/"price":\{"value":"?(\d+)/) || [])[1];
    return { sold: sold ? 1 : 0, rating: rat ? +rat : null, price: price ? +price : null };
  };
  (async () => {
    for (const it of items) {
      try {
        const r = await fetch('/card/x/' + it.card, { credentials: 'include' });
        if (r.status === 404) window.CHECK_OUT[it.ym] = { sold: 1, rating: null, price: null, err: '404' };
        else window.CHECK_OUT[it.ym] = parse(await r.text());
      } catch (e) { window.CHECK_OUT[it.ym] = { err: String(e).slice(0, 60) }; }
      window.CHECK_DONE++;
      if (window.CHECK_DONE % 20 === 0) try { localStorage.setItem('dz_check', JSON.stringify(window.CHECK_OUT)); } catch (e) {}
      await new Promise(r => setTimeout(r, 1500));
    }
    try { localStorage.setItem('dz_check', JSON.stringify(window.CHECK_OUT)); } catch (e) {}
  })();
  window.CHECK_SUMMARY = () => {
    const by = Object.fromEntries(items.map(i => [i.ym, i]));
    const rows = [];
    for (const [ym, r] of Object.entries(window.CHECK_OUT)) {
      const old = by[ym] || {};
      if (r.err && !r.sold) rows.push(ym + ' ERR ' + r.err);
      else if (r.sold) rows.push(ym + ' SOLD');
      else if (r.rating !== null && r.rating < 4.5) rows.push(ym + ' LOWRATE ' + r.rating);
      else if (r.price && old.price && r.price !== old.price) rows.push(ym + ' P ' + old.price + '>' + r.price + (r.rating ? ' R ' + r.rating : ''));
    }
    return 'done ' + window.CHECK_DONE + '/' + items.length + '\n' + rows.join('\n');
  };
  return 'started ' + items.length;
})();
