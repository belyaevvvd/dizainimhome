# Подарочный сертификат /podarochnyj-sertifikat/ и поздравления /pozdravleniya/. Выполняется внутри build.py после tools.py.
# Частоты Вордстата, декабрь 2026: «шаблон подарочного сертификата» 3 964, «генератор поздравлений» 4 024.
# Оформления сертификата рисует static/js/sertifikat.js, картинки для выбора и превью собирает tools/cert_img.py.

CERT_D = [("vetka", "Еловая ветка"), ("noch", "Зимняя ночь"), ("bant", "Красный бант"), ("konfetti", "Конфетти"), ("cvety", "Цветы"),
          ("mandarin", "Мандарины"), ("shary", "Шары"), ("serdce", "Сердце"), ("bilet", "Билет"), ("kletka", "Клетка"), ("klassika", "Классика"), ("kot", "Кот")]
CERT_W = ["Ужин при свечах", "Сеанс массажа", "Поездка на выходные", "Мастер-класс на двоих", "Исполнение одного желания", "День без домашних дел", "Поход в театр", "На сумму 3 000 ₽"]

def related(*items):
    return '<div class="mini">' + "".join(f'<a href="{h}"><b>{esc(t)}</b><span>{esc(d)}</span></a>' for h, t, d in items) + "</div>"

R_SANTA = ("/tajnyj-santa/", "Тайный Санта", "Жеребьёвка онлайн, каждому участнику своя ссылка")
R_WISH = ("/vishlist/", "Вишлист", "Список желаний, который открывается по ссылке")
R_CERT = ("/podarochnyj-sertifikat/", "Подарочный сертификат", "Двенадцать шаблонов: вписать текст, скачать или распечатать")
R_CONG = ("/pozdravleniya/", "Поздравления", "Короткие тексты для открытки и сообщения")
R_QUIZ = ("/chto-podarit/", "Подбор подарка", "Шесть вопросов и список вещей под ваш бюджет")

def build_sertifikat():
    path = "/podarochnyj-sertifikat/"
    desc = "Двенадцать шаблонов подарочного сертификата: выберите оформление, впишите имя, подарок и пожелание, скачайте картинку или распечатайте. Бесплатно и без регистрации."
    faq = [("Это бесплатно?", "Да. Все оформления доступны сразу, водяных знаков и адреса сайта на сертификате нет."),
           ("Как распечатать сертификат?", "Нажмите «Распечатать» и выберите лист А4. Горизонтальный сертификат займёт верхнюю половину листа, вертикальный почти весь лист. Поля можно обрезать."),
           ("Можно ли скачать пустой шаблон?", "Да. Оставьте поля незаполненными и нажмите «Скачать PNG»: на месте имени, подарка и подписи будут линии, чтобы дописать от руки."),
           ("Как сохранить сертификат в PDF?", "Нажмите «Распечатать» и в списке принтеров выберите сохранение в PDF. Такой пункт есть в большинстве браузеров на компьютере и телефоне."),
           ("Кто увидит то, что я напишу?", "Только вы. Картинка собирается в вашем браузере, текст на сайт не отправляется и после закрытия страницы не сохраняется."),
           ("Можно ли расплатиться таким сертификатом в магазине?", "Нет. Это красивая открытка с обещанием от вас. Если вы дарите услугу салона или мастера, оплатите её заранее и укажите в пожелании, как записаться.")]
    how = {"@context": "https://schema.org", "@type": "HowTo", "name": "Как сделать подарочный сертификат", "step": [{"@type": "HowToStep", "name": n, "text": t} for n, t in
          [("Выберите оформление", "Двенадцать шаблонов, горизонтальный или вертикальный лист."), ("Впишите текст", "Кому, что вы дарите, пожелание, подпись и срок. Любое поле можно пропустить."), ("Скачайте или распечатайте", "Готовый сертификат сохраняется картинкой PNG или сразу уходит на принтер.")]]}
    ds = "".join(f'<label class="cd"><input type="radio" name="d" value="{k}"{" checked" if i == 0 else ""}><img src="/img/sertifikat/{k}.webp" alt="Шаблон подарочного сертификата «{n}»" width="420" height="296"><span>{n}</span></label>' for i, (k, n) in enumerate(CERT_D))
    ws = "".join(f'<button type="button" data-what="{esc(w)}">{esc(w)}</button>' for w in CERT_W)
    page = head("Шаблон подарочного сертификата: заполнить онлайн и распечатать", desc, path, [crumbs_ld([("Главная", "/"), ("Подарочный сертификат", path)]), tool_ld("Конструктор подарочных сертификатов", desc, path), how, faq_ld(faq)], "/img/og/sertifikat.jpg") + f"""
<section class="hero tool-h" id="top"><div class="wrap hero-c"><h1>Шаблон подарочного сертификата</h1><p class="lead">Выберите оформление, впишите свой текст и скачайте картинку или сразу распечатайте. Бесплатно и без регистрации.</p>
<div class="picker cert ym-hide-content" id="cert"><noscript><p>Чтобы собрать сертификат, включите JavaScript в настройках браузера и обновите страницу.</p></noscript>
<div class="cert-v"><canvas id="c-cv" width="2100" height="1480" role="img" aria-label="Ваш сертификат"></canvas>
<div class="cta"><button class="btn btn-ac" type="button" id="c-dl">Скачать PNG</button><button class="btn btn-dk" type="button" id="c-pr">Распечатать</button><button class="btn" type="button" id="c-sh" hidden>Отправить</button></div>
<p class="q-hint">Текст остаётся в вашем браузере.</p></div>
<form id="c-form" action="#top" autocomplete="off">
<fieldset class="tq"><legend>Какое оформление?</legend><div class="cds">{ds}</div></fieldset>
<div class="seg" role="radiogroup" aria-label="Положение листа"><label><input type="radio" name="fmt" value="h" checked><span>Горизонтальный</span></label><label><input type="radio" name="fmt" value="v"><span>Вертикальный</span></label></div>
<fieldset class="tq"><legend>Что в подарок?</legend><input class="inp ym-disable-keys" id="c-what" maxlength="70" placeholder="Например, ужин при свечах" aria-label="Что в подарок"><div class="cw">{ws}</div></fieldset>
<div class="two"><label class="fld"><span>Кому</span><input class="inp ym-disable-keys" id="c-to" maxlength="40" placeholder="Любимой маме"></label><label class="fld"><span>От кого</span><input class="inp ym-disable-keys" id="c-from" maxlength="40" placeholder="Ваше имя"></label></div>
<label class="fld"><span>Пожелание</span><textarea class="inp ym-disable-keys" id="c-wish" maxlength="260" rows="3" placeholder="Пара тёплых слов или условия подарка"></textarea></label>
<p class="q-hint cw-h">Не знаете, что написать? Возьмите готовый текст в <a href="/pozdravleniya/">поздравлениях</a>.</p>
<div class="two"><label class="fld"><span>Заголовок</span><input class="inp ym-disable-keys" id="c-head" maxlength="40" value="Подарочный сертификат"></label><label class="fld"><span>Действует до</span><input class="inp" type="date" id="c-till"></label></div>
<label class="ck"><input type="checkbox" id="c-rule" checked><span>Оставить линии на месте пустых полей, чтобы дописать от руки</span></label>
</form></div></div></section>
<section class="steps-s"><div class="wrap"><h2>Как сделать сертификат?</h2><ol class="steps"><li><h3>Выберите шаблон</h3><p>Зимние, праздничные, строгие и смешные. Все работают в двух положениях листа.</p></li><li><h3>Впишите текст</h3><p>Имя, подарок, пожелание и срок. Размер букв подстраивается сам.</p></li><li><h3>Заберите готовое</h3><p>Скачайте картинку для мессенджера или распечатайте на плотной бумаге.</p></li></ol></div></section>
<section class="txt"><div class="wrap prose">
<h2>Что написать в подарочном сертификате?</h2>
<p>Хватает четырёх вещей: кому, что именно вы дарите, от кого и до какого числа действует подарок. Название пишите конкретно. «Ужин в твоём любимом кафе» звучит теплее, чем «ресторан», и сразу понятно, чего ждать.</p>
<p>В пожелание удобно вынести условия: «выбери любую субботу в феврале» или «запись по телефону мастера, всё оплачено». Срок ставьте с запасом, хотя бы три месяца, чтобы человек не подгадывал дату.</p>
<h2>Какой подарок можно оформить сертификатом?</h2>
<p>Всё, что нельзя завернуть в бумагу. Вот идеи, которые хорошо смотрятся на листе:</p>
<ul><li><b>Впечатления:</b> массаж, театр, гончарный мастер-класс, поездка на выходные.</li><li><b>Помощь:</b> день без домашних дел, вечер с детьми, сборка мебели, генеральная уборка.</li><li><b>Обещания:</b> завтрак в постель, исполнение одного желания, выбор фильмов на целый месяц.</li><li><b>Вещь, которая ещё едет:</b> напишите, что в посылке, и вручите сертификат вовремя.</li></ul>
<h2>Что делать, если подарок не успевает к празднику?</h2>
<p>Распечатайте сертификат с названием подарка и положите в конверт к чему-то маленькому: шоколаду, свече, варенью. Небольшую вещь для этого можно найти среди <a href="/budzhet/do-500/">подарков до 500 рублей</a>. Когда посылка придёт, у вас получится ещё один повод увидеться.</p>
<h2>На какой бумаге печатать?</h2>
<p>Возьмите плотную матовую бумагу от 160 г/м², она не просвечивает и не сворачивается. Подойдёт и фотобумага. Для домашнего принтера выгоднее светлые шаблоны «Классика», «Конфетти» и «Еловая ветка»: на тёмные уходит много краски. В копицентре удобнее показать скачанный файл, его размера хватает для листа А5.</p>
</div></section>
<section><div class="wrap"><h2>Частые вопросы</h2>{faq_html(faq)}</div></section>
<section><div class="wrap"><h2>Что ещё поможет с подарком?</h2>{related(R_CONG, R_QUIZ, R_WISH)}</div></section>
{tg_band()}
<script src="{ver("js/sertifikat.js")}" defer></script>""" + foot()
    write(path, page, "2026-12-24")

CONG_WHO = {"mame": "Маме", "pape": "Папе", "babushke": "Бабушке и дедушке", "lyubimym": "Любимым", "podruge": "Подруге", "drugu": "Другу", "kollegam": "Коллегам", "nachalniku": "Руководителю", "rebenku": "Ребёнку", "pare": "Паре", "vsem": "Всем"}
CONG_POVOD = {"ng": "Новый год", "dr": "День рождения", "yubilej": "Юбилей", "svadba": "Свадьба и годовщина", "novoselye": "Новоселье", "8marta": "8 Марта", "23fev": "23 Февраля", "14fev": "14 Февраля"}

def read_congrats():
    out, seen = [], set()
    for n, line in enumerate((ROOT / "content/pozdravleniya.txt").read_text(encoding="utf-8").splitlines(), 1):
        if line.startswith("## "):
            key, q, href, link = [x.strip() for x in line[3:].split("|")]
            out.append((key, q, href, link, []))
        elif line.strip() and not line.startswith("#"):
            who, _, text = line.partition("|"); who, text = who.strip(), text.strip()
            if who not in CONG_WHO or not text or text in seen or "!" in text:
                sys.exit(f"pozdravleniya.txt, строка {n}: проверьте получателя, повтор и восклицательный знак")
            seen.add(text); out[-1][4].append((who, text))
    return out

def build_pozdravleniya():
    path = "/pozdravleniya/"
    data = read_congrats(); total = sum(len(x[4]) for x in data)
    word = plural(total, "короткий текст", "коротких текста", "коротких текстов")
    desc = f"{total} {word} поздравлений своими словами: с Новым годом, днём рождения, юбилеем, свадьбой и другими праздниками. Выберите повод и кому, скопируйте и отправьте."
    faq = [("Можно ли менять текст?", "Нужно. Скопируйте, добавьте имя и одну деталь, которую знаете только вы. С ней поздравление сразу становится вашим."),
           ("Есть ли поздравления в стихах?", "Нет, здесь только проза. Короткий текст обычным языком проще прочитать вслух и легче дополнить от себя."),
           ("Где взять открытку к тексту?", "Соберите её в [конструкторе сертификатов](/podarochnyj-sertifikat/): поменяйте заголовок на «С Новым годом», вставьте текст в пожелание и скачайте картинку."),
           ("Кто написал эти тексты?", "Мы сами, специально для Дизайним. Пользуйтесь свободно в сообщениях, открытках и тостах.")]
    po = "".join(f'<option value="{k}">{CONG_POVOD[k]}</option>' for k, *_ in data)
    wo = "".join(f'<option value="{k}">{v}</option>' for k, v in CONG_WHO.items())
    secs = ""
    for key, q, href, link, items in data:
        groups = ""
        for w, name in CONG_WHO.items():
            ts = [t for who, t in items if who == w]
            if ts:
                groups += f'<h3>{name}</h3><ul class="cg">' + "".join(f'<li data-w="{w}"><p>{esc(t)}</p></li>' for t in ts) + "</ul>"
        secs += f'<section class="cg-s" id="{key}" data-p="{key}"><div class="wrap"><div class="sec-h"><h2>{q}</h2><a href="{href}">{link[0].upper() + link[1:]}</a></div>{groups}</div></section>'
    jump = "".join(f'<a href="#{k}">{CONG_POVOD[k]}</a>' for k, *_ in data)
    page = head(f"Генератор поздравлений: {total} {word} своими словами", desc, path, [crumbs_ld([("Главная", "/"), ("Поздравления", path)]), tool_ld("Генератор поздравлений", desc, path), faq_ld(faq)], "/img/og/pozdravleniya.jpg") + f"""
<section class="hero tool-h" id="top"><div class="wrap hero-c"><h1>Генератор поздравлений</h1><p class="lead">Выберите повод и человека, получите короткий живой текст. Его можно скопировать, поправить и отправить.</p>
<div class="picker tool" id="cong"><noscript><p>Подбор работает с включённым JavaScript. Все тексты есть ниже на странице.</p></noscript>
<div class="two"><label class="fld"><span>Повод</span><select class="inp" id="g-p">{po}</select></label><label class="fld"><span>Кому</span><select class="inp" id="g-w"><option value="">Любой получатель</option>{wo}</select></label></div>
<div class="cg-o"><p id="g-t" aria-live="polite">{esc(data[0][4][0][1])}</p></div>
<div class="cta"><button class="btn btn-ac" type="button" id="g-c">Скопировать</button><button class="btn btn-dk" type="button" id="g-n">Другой вариант</button><a class="btn" id="g-s" href="/podarochnyj-sertifikat/">Вписать в открытку</a></div>
<p class="q-hint" id="g-k"></p></div></div></section>
<section><div class="wrap"><h2>Какой повод?</h2><div class="chips"><div class="chip-row">{jump}</div></div></div></section>
{secs}
<section class="txt"><div class="wrap prose">
<h2>Как написать поздравление своими словами?</h2>
<p>Начните с повода, добавьте одну деталь про человека и закончите пожеланием, которое ему правда подходит. Трёх предложений достаточно. Деталь важнее всего: привычка, общая шутка, случай из прошедшего года.</p>
<h2>Как поздравить коллегу или руководителя?</h2>
<p>Обращайтесь так, как говорите в жизни. Если на работе вы на «вы», оставьте это и в открытке. Поблагодарите за что-то одно и конкретное, шутки про возраст и внешность лучше пропустить. Небольшой подарок к словам можно найти в разделах <a href="/komu/kollegam/">для коллег</a> и <a href="/komu/rukovoditelyu/">для руководителя</a>.</p>
<h2>Когда отправлять новогоднее поздравление?</h2>
<p>Коллегам и клиентам удобно написать в последний рабочий день, близким тридцать первого днём или вечером. Около полуночи сообщения приходят десятками, и ваше легко потеряется. Опоздали? Первого января у людей как раз есть время прочитать.</p>
</div></section>
<section><div class="wrap"><h2>Частые вопросы</h2>{faq_html(faq)}</div></section>
<section><div class="wrap"><h2>Что ещё поможет с подарком?</h2>{related(R_CERT, R_QUIZ, R_SANTA)}</div></section>
{tg_band()}
<script src="{ver("js/pozdravleniya.js")}" defer></script>""" + foot()
    write(path, page, "2026-12-24")
    return total
