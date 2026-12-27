# Дизайним: dizainimhome.ru

Сайт с подборками товаров для дома и подарков. Те же подборки, что выходят в Telegram-канале [dizainim](https://t.me/dizainim) и во ВКонтакте: у каждого товара номер, цена на дату проверки, рейтинг, уникальный артикул YM и реферальная ссылка на Яндекс Маркет.

## Как устроено

- `content/podborki/<адрес>.md`: подборка. В шапке заголовки для поиска, раздел (`hub: podarki`, `dom` или `muzhchinam`), дата и список товаров `- YMxxxxxxxx | описание`. Ниже текст с подзаголовками-вопросами и после `<!--FAQ-->` вопросы `### вопрос` с ответами.
- `data/products.json`: товары по артикулу YM (название, цена, рейтинг, ссылка `market.yandex.ru/cc/…`, код фото Маркета) и дата проверки `checked`.
- `build.py`: собирает сайт в `dist/`: главная, страницы подборок, разделы «Подарки» и «Для дома», sitemap, robots, llms.txt. Проверки в конце не пропустят длинное тире и встроенные скрипты и стили (их заблокирует CSP).
- Фото товаров берутся по прямой ссылке с avatars.mds.yandex.net, это разрешено в CSP в `deploy/nginx.conf`.

Сборка: `pip install markdown && python3 build.py`.

SEO-проверка собранного сайта: `python3 tools/seo_check.py` (title, description, H1, ссылки и якоря, сироты, sitemap, canonical, JSON-LD, alt). Перед выкладкой должно быть 0 ошибок.

## Выкладка

Сайт живёт на общем сервере 85.198.81.5 рядом с kurerim.ru, schetomer.ru и sverimobmen.ru. Код в `/opt/dizainimhome-src`, версии в `/var/www/dizainimhome/releases`, nginx смотрит на `/var/www/dizainimhome/current`. Таймер `dizainimhome-update.timer` каждые 15 минут проверяет main, собирает сайт и сообщает Яндексу о новых страницах (IndexNow).

Первый запуск, один раз из консоли сервера от root:

    install -d -m 755 -o deploy -g deploy /opt/dizainimhome-src && sudo -u deploy git clone -q https://github.com/belyaevvvd/dizainimhome.git /opt/dizainimhome-src && bash /opt/dizainimhome-src/deploy/add_site.sh

Бронь подарков в вишлисте (`server/bron.py`) ставится отдельно, тоже один раз от root. Скрипт проверяет службу и конфиг nginx, при ошибке возвращает всё как было:

    bash /opt/dizainimhome-src/deploy/add_bron.sh

После запуска: Вебмастер, счётчик Метрики, вписать `metrika_id` и `yandex_verification` в `config.json`.
