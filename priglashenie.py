# Приглашение на праздник: /priglashenie/ (собрать) и /priglashenie/vam/ (открытка гостя, закрыта от поиска). Выполняется внутри build.py после remont.py.
# Частота Вордстата, 24.11–23.12.2026: «создать приглашение онлайн» 5 912.
# Открытки рисует static/js/prig-art.js, картинки для выбора и превью ссылок собирает tools/prig_img.py. Дата, место и вишлист лежат в ссылке после #.

PRIG_D = [("tort", "Торт"), ("shary", "Шары"), ("disko", "Диско"), ("kot", "Кот"), ("raketa", "Ракета"), ("cvety", "Цветы"), ("arka", "Арка"), ("zoloto", "Золото"), ("dom", "Домик"), ("piknik", "Шашлыки"), ("ng", "Ёлки"), ("plakat", "Плакат")]
PRIG_P = [("День рождения", "Приглашаю на день рождения", "tort"), ("Детский праздник", "Приходи на мой день рождения", "raketa"), ("Юбилей", "Приглашаю на юбилей", "zoloto"), ("Свадьба", "Приглашаем на нашу свадьбу", "cvety"),
          ("Новоселье", "Зовём на новоселье", "dom"), ("Вечеринка", "Приглашаю на вечеринку", "disko"), ("Новый год", "Встречаем Новый год вместе", "ng"), ("Дача и шашлыки", "Едем на шашлыки", "piknik"), ("Просто встреча", "Давайте соберёмся", "plakat")]
R_PRIG = ("/priglashenie/", "Приглашение на праздник", "Открытка, дата, карта и вишлист по одной ссылке")

def build_priglashenie():
    path = "/priglashenie/"; bron = " data-bron" if CFG.get("bron") else ""
    desc = "Соберите приглашение онлайн бесплатно и без регистрации: двенадцать открыток, дата, адрес с картой и вишлист. Гости открывают всё по одной ссылке и сразу отвечают."
    faq = [("Это бесплатно?", "Да. Все двенадцать открыток доступны сразу, водяных знаков и адреса сайта на картинке нет, регистрация не нужна."),
           ("Как отправить приглашение гостям?", "Скопируйте ссылку и вставьте её в сообщение или общий чат. У гостя откроется открытка с датой, картой и кнопкой ответа. Если удобнее картинка, скачайте её и отправьте как фото."),
           ("Можно ли приложить список подарков?", "Да. Соберите вишлист на этом же сайте, и он появится под открыткой. " + ("Гость бронирует подарок одной кнопкой, и второй такой же никто не купит." if bron else "Гость нажимает «Беру на себя» и пишет в чат, что занял.")),
           ("Кто увидит имена и адрес?", "Только те, кому вы отправите ссылку. Весь текст зашит в неё, на сервер сайта он не передаётся."),
           ("Как исправить приглашение после отправки?", "Поправьте текст и отправьте новую ссылку. Старая покажет то, что было написано в момент отправки."),
           ("Можно ли распечатать приглашение?", "Да. Скачайте картинку: её размер 1080 на 1350 точек, этого хватает для карточки 10 на 12 сантиметров.")]
    how = {"@context": "https://schema.org", "@type": "HowTo", "name": "Как создать приглашение онлайн", "step": [{"@type": "HowToStep", "name": n, "text": t} for n, t in
          [("Выберите открытку", "Двенадцать оформлений для дня рождения, свадьбы, юбилея, новоселья и вечеринки."), ("Впишите дату и место", "Открытка меняется сразу, размер букв подстраивается сам."), ("Отправьте ссылку", "Гости видят открытку, карту и список подарков и отвечают одной кнопкой.")]]}
    ds = "".join(f'<label class="cd"><input type="radio" name="k" value="{k}"{" checked" if i == 0 else ""}><img src="/img/prig/{k}.webp" alt="Открытка для приглашения «{n}»" width="360" height="450" loading="{"eager" if i < 6 else "lazy"}"><span>{n}</span></label>' for i, (k, n) in enumerate(PRIG_D))
    ps = "".join(f'<button type="button" data-h="{esc(h)}" data-k="{k}" aria-pressed="{"true" if i == 0 else "false"}">{esc(n)}</button>' for i, (n, h, k) in enumerate(PRIG_P))
    page = head("Создать приглашение онлайн бесплатно: день рождения, свадьба, юбилей", desc, path, [crumbs_ld([("Главная", "/"), ("Приглашение на праздник", path)]), tool_ld("Приглашение на праздник онлайн", desc, path), how, faq_ld(faq)], "/img/og/priglashenie.jpg") + f"""
<section class="hero tool-h" id="top"><div class="wrap hero-c"><h1>Создать приглашение онлайн</h1><p class="lead">Выберите открытку, впишите дату и место и отправьте гостям одну ссылку. К ней можно приложить вишлист, и гадать с подарком никому не придётся.</p>
<div class="picker cert vert prig ym-hide-content" id="prig"{bron}><noscript><p>Чтобы собрать приглашение, включите JavaScript в настройках браузера и обновите страницу.</p></noscript>
<div class="cert-v"><canvas id="p-cv" width="1080" height="1350" role="img" aria-label="Ваше приглашение"></canvas>
<p class="q-hint" id="p-ex">Это пример. Впишите своё, и открытка сразу изменится.</p>
<div class="cta"><button class="btn btn-ac" type="button" data-send>Скопировать ссылку для гостей</button><button class="btn btn-dk" type="button" data-save>Скачать картинку</button></div>
<p class="q-hint"><a data-see href="/priglashenie/vam/" target="_blank" hidden>Посмотреть глазами гостя</a></p></div>
<form id="p-form" action="#top" autocomplete="off">
<fieldset class="tq"><legend>Что празднуем?</legend><div class="cw">{ps}</div></fieldset>
<fieldset class="tq"><legend>Какая открытка?</legend><div class="cds">{ds}</div></fieldset>
<label class="fld"><span>Заголовок</span><input class="inp ym-disable-keys" id="p-h" maxlength="60" value="{esc(PRIG_P[0][1])}"></label>
<label class="fld"><span>Кто приглашает</span><input class="inp ym-disable-keys" id="p-n" maxlength="40" placeholder="Аня или Миша, 6 лет"></label>
<div class="rm-g g2 p-dt"><label class="fld"><span>Дата</span><input class="inp" type="date" id="p-d"></label><label class="fld"><span>Время</span><input class="inp" type="time" id="p-m"></label></div>
<label class="fld"><span>Где</span><input class="inp ym-disable-keys" id="p-a" maxlength="90" placeholder="Кафе «Весна», Ленина, 24"></label>
<label class="fld"><span>Что ещё сказать гостям</span><textarea class="inp ym-disable-keys" id="p-c" maxlength="160" rows="2" placeholder="Дресс-код, как пройти, до какого числа ответить"></textarea></label>
<fieldset class="tq"><legend>Вишлист</legend><div id="p-wl"></div></fieldset>
<p class="err" id="p-err" role="alert" hidden></p>
<div class="p-end"><div class="cta"><button class="btn btn-ac" type="button" data-send>Скопировать ссылку для гостей</button><button class="btn btn-dk" type="button" data-save>Скачать картинку</button></div><p class="q-hint"><a data-see href="/priglashenie/vam/" target="_blank" hidden>Посмотреть глазами гостя</a></p></div>
</form></div></div></section>
<section class="steps-s"><div class="wrap"><h2>Как сделать приглашение?</h2><ol class="steps"><li><h3>Выберите открытку</h3><p>Для дня рождения, свадьбы, юбилея, новоселья, вечеринки и шашлыков на даче.</p></li><li><h3>Впишите дату и место</h3><p>Открытка меняется на глазах, а адрес гости откроют на карте.</p></li><li><h3>Отправьте ссылку</h3><p>Гости ответят, придут ли, добавят праздник в календарь и посмотрят, что подарить.</p></li></ol></div></section>
<section class="txt"><div class="wrap prose">
<h2>Что написать в приглашении на день рождения?</h2>
<p>Гостю нужны четыре вещи: что празднуем, когда, где и надо ли что-то взять с собой. Всё остальное для настроения. Можно взять готовый текст и поправить под себя:</p>
<ul><li><b>Друзьям:</b> «Мне тридцать, и это надо отметить. С меня стол, с вас песни для общего плейлиста».</li><li><b>Родным:</b> «Собираемся всей семьёй. Будет мамин пирог и альбом со старыми фотографиями».</li><li><b>Коллегам:</b> «Угощаю в кафе напротив офиса. Заходите хотя бы на полчаса после работы».</li><li><b>Детям:</b> «Будет батут, торт и мыльные пузыри. Возьми с собой носки и хорошее настроение».</li></ul>
<h2>За сколько дней отправлять приглашения?</h2>
<p>На обычный день рождения хватает двух недель. На детский праздник лучше звать за три: родителям надо перестроить планы. На свадьбу приглашают за два или три месяца, а тем, кто едет из другого города, пишут ещё раньше. За пару дней до праздника напомните в чате время и адрес, их всё равно кто-нибудь потеряет.</p>
<h2>Как пригласить гостей на свадьбу онлайн?</h2>
<p>Отправьте каждому личное сообщение со ссылкой, это теплее общей рассылки. В комментарии укажите время регистрации, начало ужина и цвета праздника. Для бабушек и дедушек скачайте картинку и распечатайте на плотной бумаге: такое приглашение они сохранят.</p>
<h2>Как сказать гостям, что подарить?</h2>
<p>Приложите <a href="/vishlist/">вишлист</a>. Добавьте вещи разной цены и пару желаний без цены: «испечь торт», «помочь с музыкой». Если подарки не нужны, так и напишите в комментарии: «Приходите без подарков, мы просто соскучились». Гостям станет легче.</p>
<h2>Как узнать, кто придёт?</h2>
<p>В приглашении есть кнопки «Приду» и «Не получится». Они готовят ответ, который гость отправляет вам в чат. Попросите ответить до конкретного числа и впишите его в открытку, тогда вы успеете заказать стол и посчитать порции.</p>
</div></section>
<section><div class="wrap"><h2>Частые вопросы</h2>{faq_html(faq)}</div></section>
<section><div class="wrap"><h2>Что ещё пригодится к празднику?</h2>{related(R_WISH, R_CONG, R_CERT)}</div></section>
{tg_band()}
<script src="{ver("js/podarki.js")}" defer></script><script src="{ver("js/prig-art.js")}" defer></script><script src="{ver("js/priglashenie.js")}" defer></script>""" + foot()
    write(path, page, "2026-12-27")

    # открытка гостя: своё превью ссылки, от поиска закрыта
    g = head("Вам приглашение на праздник | Дизайним", "Откройте, чтобы узнать, когда и где праздник, ответить хозяевам и выбрать подарок.", "/priglashenie/vam/", [], "/img/og/vam.jpg").replace("</title>", '</title>\n<meta name="robots" content="noindex">', 1) + f"""
<section class="hero tool-h" id="top"><div class="wrap"><h1 class="v-h1" id="v-h">Вас приглашают на праздник</h1>
<noscript><p class="lead">Чтобы открыть приглашение, включите JavaScript в настройках браузера и обновите страницу.</p></noscript>
<div id="v-no" hidden><p class="lead">Ссылка скопировалась не полностью. Попросите хозяев прислать её ещё раз.</p><div class="cta"><a class="btn btn-dk" href="/priglashenie/">Создать своё приглашение</a></div></div>
<div class="vam ym-hide-content" id="vam"{bron} hidden><div class="vam-v"><canvas id="v-cv" width="1080" height="1350" role="img"></canvas></div><div class="vam-t" id="v-tx"></div></div></div></section>
<section id="v-w" class="ym-hide-content" hidden><div class="wrap v-wish"><h2>Что подарить?</h2><p class="lead" id="v-wt">Выберите подарок и нажмите «Беру на себя»: получится сообщение для чата гостей, и никто не подарит то же самое.</p><div id="v-wl"></div><p class="q-hint">Ничего не подошло? <a href="/chto-podarit/">Подберите другой подарок</a> за полминуты.</p></div></section>
<section id="v-q" hidden><div class="wrap"><h2>Не знаете, что подарить?</h2><div class="mini m4"><a href="/chto-podarit/"><b>Подобрать подарок</b><span>Шесть вопросов и список под человека и бюджет</span></a><a href="/budzhet/do-1000/"><b>До 1000 рублей</b><span>Недорогие вещи, которые приятно дарить</span></a><a href="/povod/den-rozhdeniya/"><b>На день рождения</b><span>Идеи с ценами для друзей и родных</span></a><a href="/podarochnyj-sertifikat/"><b>Сертификат</b><span>Подарить впечатление и распечатать открытку</span></a></div></div></section>
<section><div class="wrap"><div class="band-in"><div><h2>Тоже зовёте гостей?</h2><p>Соберите своё приглашение за пару минут, бесплатно и без регистрации.</p></div><a class="btn btn-lt" href="/priglashenie/">Создать приглашение</a></div></div></section>
{gifts_js()}<script src="{ver("js/podarki.js")}" defer></script><script src="{ver("js/prig-art.js")}" defer></script><script src="{ver("js/priglashenie.js")}" defer></script>""" + foot()
    write("/priglashenie/vam/index.html", g)
