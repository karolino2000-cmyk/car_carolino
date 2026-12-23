"""Главная: блоки действующего сайта в новой подаче. Только разметка."""
from html import escape as esc
from data import *
from parts import *
hy, to, au = WORKS
CROSS = '<svg width="26" height="26" viewBox="0 0 26 26" aria-hidden="true"><circle cx="13" cy="13" r="12" fill="none" stroke="#8d9296" stroke-width="2"/><path d="m9 9 8 8m0-8-8 8" stroke="#8d9296" stroke-width="2"/></svg>'

CAMERA = '<svg width="26" height="26" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M3 8.5A1.5 1.5 0 0 1 4.5 7h2.3l1.4-2h7.6l1.4 2h2.3A1.5 1.5 0 0 1 21 8.5v9a1.5 1.5 0 0 1-1.5 1.5h-15A1.5 1.5 0 0 1 3 17.5Z"/><circle cx="12" cy="13" r="3.5"/></svg>'


def quick():
    """Форма первого экрана: телефон только цифрами с кодом +375, письмо уходит на почту."""
    return f'''<form class="quick" data-lead data-multi data-default="Нужна оценка ремонта после ДТП. Перезвоните мне." method="post" action="mail.php" enctype="multipart/form-data" novalidate>
<input class="form__trap" type="text" name="check_val" tabindex="-1" autocomplete="off" aria-hidden="true">
<input type="hidden" name="pos-name" value="Быстрая оценка с первого экрана">
<label class="quick__drop"><input type="file" accept="image/jpeg,image/png,image/webp" multiple>{CAMERA}<span><strong>Добавить фото повреждений</strong><small>Можно без фото или 3–10 разных: JPG, PNG или WebP, до 10 МБ</small></span></label>
<ul class="thumbs" aria-label="Выбранные фото"></ul>
<div class="quick__row"><label class="quick__phone"><span class="vh">Телефон</span><input type="tel" name="phone" autocomplete="tel" inputmode="numeric" placeholder="+375 (__) ___-__-__" data-mask required aria-describedby="quick-status"></label>
<button class="btn" type="submit"><span class="btn__spin" aria-hidden="true"></span><span class="btn__text">Узнать стоимость ремонта</span></button></div>
<p class="form__status" id="quick-status" role="status" aria-live="polite"></p></form>'''


# зона, вкладка, заголовок, текст, пункты, ссылка, текст заявки
DAMAGE = [
    ('front', 'Перед', 'Ремонт после удара спереди', 'Снаружи видны бампер, капот и фары. Под ними могли пострадать лонжероны, радиаторы и контур кондиционера.', [
     'Дефектовка со снятием повреждённых деталей', 'Проверка геометрии кузова', 'Ремонт или замена деталей, покраска'], (hy['slug']+'.html', 'Как мы восстановили Hyundai'), 'Повреждена передняя часть.'),
    ('glass', 'Стекло', 'Трещина или скол на лобовом стекле', 'Подбираем стекло под модель: с датчиками, обогревом и креплением зеркала. После вклейки проверяем герметичность.',
        ['Демонтаж старого стекла', 'Подготовка проёма и вклейка', 'Проверка посадки и герметичности'], ('zamena-lobovogo-stekla.html', 'Замена лобового стекла'), 'Повреждено лобовое стекло.'),
    ('side', 'Бок', 'Удар в дверь, крыло или порог', 'Если двери закрываются с усилием или зазоры стали разными, мог сместиться проём. Это проверяют замером контрольных точек.', [
        'Рихтовка или замена двери, крыла, порога', 'Восстановление проёма, если он смещён', 'Покраска с подбором оттенка'], ('kuzovnoy-remont.html', 'Кузовной ремонт'), 'Повреждена боковая часть.'),
    ('rear', 'Зад', 'Проверка после удара сзади', 'За бампером и крышкой багажника могут скрываться деформация кузова и смещённые крепления.', [
        'Восстановление геометрии кузова', 'Замена повреждённых деталей', 'Покраска задней части'], (to['slug']+'.html', 'Как мы восстановили Toyota'), 'Повреждена задняя часть.'),
    ('paint', 'Краска', 'Полировка или покраска детали', 'Мелкие риски убирает полировка. Если царапина дошла до грунта, нужна локальная покраска или покраска детали.', [
        'Оценка состояния лака', 'Полировка или локальная покраска', 'Подбор цвета под фактический оттенок'], ('pokraska-avtomobilya.html', 'Покраска автомобиля'), 'Царапины или повреждения краски.'),
]
CAR = '''<svg viewBox="0 0 260 520" role="img" aria-label="Схема автомобиля, вид сверху. Выберите повреждённую часть">
<g fill="#0d0d0d"><rect x="20" y="92" width="26" height="72" rx="10"/><rect x="214" y="92" width="26" height="72" rx="10"/><rect x="20" y="364" width="26" height="72" rx="10"/><rect x="214" y="364" width="26" height="72" rx="10"/></g>
<path class="zone" data-zone="front" d="M34 150C30 80 44 34 78 22c32-11 72-11 104 0 34 12 48 58 44 128-58-20-134-20-192 0Z"/>
<path class="zone" data-zone="glass" d="M42 160c54-19 122-19 176 0l-20 56c-42-11-94-11-136 0Z"/>
<path class="zone" data-zone="side" d="M33 162 56 222v124l-21 46c-5-70-5-160-2-230Z"/><path class="zone" data-zone="side" d="M227 162l-23 60v124l21 46c5-70 5-160 2-230Z"/>
<path class="zone" data-zone="paint" d="M64 226c42-11 90-11 132 0v116c-42 9-90 9-132 0Z"/>
<path class="zone" data-zone="rear" d="M62 352c44 9 92 9 136 0l26 52c2 48-8 80-36 90-34 11-82 11-116 0-28-10-38-42-36-90Z"/>
<g fill="none" stroke="#85898d" stroke-width="2" pointer-events="none"><path d="M66 128c8-40 18-66 30-78M194 128c-8-40-18-66-30-78M60 420c44 12 96 12 140 0"/></g>
<g fill="#eceeef" pointer-events="none"><path d="M48 58c8-14 18-22 30-27l2 14c-12 4-20 10-28 22ZM212 58c-8-14-18-22-30-27l-2 14c12 4 20 10 28 22Z"/></g>
<g fill="#d5121e" pointer-events="none"><path d="M42 464c5 14 14 24 28 29l3-12c-11-4-18-12-22-22ZM218 464c-5 14-14 24-28 29l-3-12c11-4 18-12 22-22Z"/></g></svg>'''


def damage():
    tabs = ''.join(
        f'<button type="button" role="tab" id="t-{z}" aria-controls="p-{z}" aria-selected="{"true" if i == 0 else "false"}" data-tab="{z}">{t}</button>' for i, (z, t, *_) in enumerate(DAMAGE))
    panels = ''.join(f'<div class="panel" role="tabpanel" id="p-{z}" aria-labelledby="t-{z}"><h3>{h}</h3><p>{p}</p><ul>{"".join(f"<li>{x}</li>" for x in li)}</ul><div class="actions"><a class="btn" href="#ocenka" data-fill="{
                     fill}">Оценить по фото</a><a class="btn btn--line" href="{u[0]}">{u[1]}</a></div></div>' for z, t, h, p, li, u, fill in DAMAGE)
    return f'<div class="damage" data-tabs><div class="damage__car">{CAR}</div><div class="damage__body"><div class="tabs" role="tablist" aria-label="Что повреждено">{tabs}</div>{panels}</div></div>'


def works():
    tabs = ''.join(
        f'<button type="button" role="tab" id="t-{w["id"]}" aria-controls="p-{w["id"]}" aria-selected="{"true" if i == 0 else "false"}" data-tab="{w["id"]}">{w["brand"]}</button>' for i, w in enumerate((to, au, hy)))
    rows = ''.join(f'<article class="stage" role="tabpanel" id="p-{w["id"]}" aria-labelledby="t-{w["id"]}">{compare(w)}<div><p class="days">{w["days"]}</p><h3>{w["h"]}</h3><dl class="spec"><div><dt>Повреждения</dt><dd>{w["dmg"]}</dd></div><div><dt>Что сделали</dt><dd>{w["work"]}</dd></div></dl><div class="actions"><a class="btn" href="#ocenka" data-fill="Похожие повреждения, как у {w["brand"]} в примерах.">Хочу так же</a><a class="btn btn--line" href="{w["slug"]}.html">Подробнее</a></div></div></article>' for w in (to, au, hy))
    return f'<div data-tabs><div class="tabs" role="tablist" aria-label="Примеры работ">{tabs}</div>{rows}</div>'


ROAD = [('Оформление ДТП', 'Справка ГАИ или извещение о ДТП', 0), ('Заявление в страховую', 'Подаёте документы в свою компанию', 0), ('Осмотр и акт', 'Эксперт страховой осматривает автомобиль', 0), ('Приём автомобиля', 'Дефектовка, при необходимости дополнительный осмотр',
                                                                                                                                                                                                       1), ('Ремонт', 'Кузовные работы, геометрия, покраска', 1), ('Оплата и выдача', 'Вы забираете автомобиль и документы о ремонте', 1), ('Документы в страховую', 'Передаёте их для расчёта выплаты', 0), ('Готово', 'Автомобиль восстановлен', 0)]


def road():
    li = ''.join(
        f'<li{" class=is-acg" if a else ""}><strong>{t}</strong>{d}</li>' for t, d, a in ROAD)
    return f'''<div class="road"><div class="road__head"><h2>Страховой случай после ДТП</h2><div><p>В большинстве случаев по автогражданке укладываемся в сумму, которую выплачивает страховая. Со страховыми работаем по договорам, скрытые повреждения фиксируем до начала ремонта. Порядок, документы и отличие КАСКО от автогражданки собраны на странице <a href="remont-po-strahovke.html">ремонта авто по страховке</a>.</p></div></div>
<ol class="road__list">{li}</ol><p class="road__key">Белым отмечено то, что делаем мы</p>
<div class="actions" style="margin-top:28px"><a class="btn" href="#ocenka" data-insurance="нужна консультация">Спросить о своём случае</a><a class="btn btn--line" href="remont-po-strahovke.html">Порядок, документы, износ</a></div></div>'''


def P(
    key): return f'<span class="{"" if PRICES.get(key) else "price__empty"}">{price_text(key)}</span>'


def tile(photo, h, text, url, prices, cls=''):
    rows = ''.join(
        f'<p class="tile__price">{f"<span>{n}</span>" if n else ""}{P(k)}</p>' for k, n in prices)
    return f'<article class="tile {cls}">{img(photo, PHOTO_ALT[photo], "tile__img")}<div class="tile__text"><h3><a href="{url}">{h}</a></h3>{text}{rows}</div></article>'


def tiles():
    return '<div class="tiles">'+tile('ceh', 'Примеры восстановления после ДТП', 'Осмотр, дефектовка, кузовные работы и покраска.', 'primery-rabot.html', [('dtp', '')], 'tile--big')+tile('stapel', 'Геометрия кузова и стапель', 'Вытяжка кузова, ремонт и замена лонжеронов.', 'vosstanovlenie-geometrii-kuzova.html', [('geometriya', 'Восстановление геометрии'), ('stapel', 'Стапельные работы')], 'tile--big')+tile('kuzov', 'Кузовной ремонт после ДТП', 'Рихтовка, сварка, замена деталей.', 'kuzovnoy-remont.html', [('kuzov', '')])+tile('pokraska', 'Покраска автомобиля после ДТП', 'Компьютерный подбор цвета.', 'pokraska-avtomobilya.html', [('pokraska', '')])+tile('bamper', 'Ремонт бамперов после удара', 'Пайка, крепления, покраска.', 'remont-bamperov.html', [('bamper', '')])+tile('steklo', 'Замена лобового стекла', 'С учётом датчиков и обогрева.', 'zamena-lobovogo-stekla.html', [('steklo', '')], 'tile--low')+tile('polirovka', 'Полировка автомобиля', 'Убираем мелкие риски и помутнение лака.', 'polirovka-avtomobilya.html', [('polirovka', '')], 'tile--low')+'</div>'+PRICE_NOTE


# Иконки преимуществ: ключ → контур 24×24
ICON = {
    'tool': '<path d="M14.7 6.3a4 4 0 0 0-5.4 5.4L3.5 17.5l3 3 5.8-5.8a4 4 0 0 0 5.4-5.4l-2.6 2.6-2.4-.6-.6-2.4Z"/>',
    'shield': '<path d="M12 3 4.5 6v5.5c0 4.6 3.2 8.3 7.5 9.5 4.3-1.2 7.5-4.9 7.5-9.5V6Z"/><path d="m8.8 12 2.3 2.3 4.2-4.6"/>',
    'calc': '<rect x="5" y="3" width="14" height="18" rx="2.5"/><path d="M8.5 7.5h7M8.5 12h1M12 12h1M15.5 12h0M8.5 16h1M12 16h1M15.5 16h0"/>',
    'doc': '<path d="M7 3h7l4 4v14H7Z"/><path d="M14 3v4h4M10 12h5M10 16h5"/>',
    'truck': '<path d="M3 6h11v10H3ZM14 10h4l3 3v3h-7"/><circle cx="7" cy="17.5" r="1.8"/><circle cx="17" cy="17.5" r="1.8"/>',
}


def ic(
    k): return f'<span class="versus__ic"><svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{ICON[k]}</svg></span>'


# Строки сравнения идут парами по смыслу: оборудование, гарантия, цена. Тексты с действующего сайта.
US = [('tool', 'Своё оборудование', 'Стапель, подбор краски на компьютере'), ('shield', 'Гарантия', 'На все виды услуг'), ('calc', 'Расчёт по нормативам',
                                                                                                                           'Нормативы изготовителя в AudaTex'), ('doc', 'Документы для страховой', 'О ремонте и оплате'), ('truck', 'Запчасти', 'Доставка новых и б/у')]
THEM = [('Нет оборудования', 'Нечем точно определить повреждения'), ('Нет гарантии',
                                                                     'За ремонт никто не отвечает'), ('Цена ниже', 'Но и качество ей соответствует')]


def vs_row(icon, title,
           text): return f'<li>{icon}<span class="vs-card__text"><strong>{title}</strong>{text}</span></li>'


def vs_media(
    photo, alt, cls): return f'<div class="vs-card__media">{img(photo, alt, "vs-card__img "+cls, "(max-width:820px) 100vw, 55vw")}</div>'


def versus():
    good = ''.join(vs_row(ic(k), t, d) for k, t, d in US)
    bad = ''.join(vs_row(CROSS, t, d) for t, d in THEM)
    return f'''<div class="versus"><article class="vs-card vs-card--acg">{vs_media('kuzov', 'Мастер ACG в рабочей форме осматривает автомобиль в автосервисе', 'vs-card__img--acg')}
<div class="vs-card__head"><img class="vs-card__logo" src="img/logo-acg.png" width="110" height="51" alt="ACG"><h3>Кузовной ремонт в автосервисе ACG</h3></div>
<ul class="vs-card__list">{good}</ul>
<div class="vs-card__foot"><a class="btn" href="#ocenka">Оценить ремонт по фото</a><p class="vs-card__years"><b>Более 20 лет</b>работаем и берёмся за сложные случаи после аварий</p></div></article>
<span class="versus__vs" aria-hidden="true">vs</span>
<article class="vs-card vs-card--them">{vs_media('garazh', 'Повреждённый автомобиль после удара', '')}
<div class="vs-card__head"><h3>Гаражный ремонт без стапеля</h3></div>
<ul class="vs-card__list">{bad}</ul></article></div>'''


GOOGLE_G = '<svg class="rev__g" width="20" height="20" viewBox="0 0 48 48" aria-hidden="true"><path fill="#FFC107" d="M43.6 20.1H42V20H24v8h11.3C33.7 32.7 29.2 36 24 36c-6.6 0-12-5.4-12-12s5.4-12 12-12c3.1 0 5.8 1.2 7.9 3.1l5.7-5.7C34 6.1 29.3 4 24 4 13 4 4 13 4 24s9 20 20 20 20-9 20-20c0-1.3-.1-2.6-.4-3.9Z"/><path fill="#FF3D00" d="m6.3 14.7 6.6 4.8C14.7 15.1 19 12 24 12c3.1 0 5.8 1.2 7.9 3.1l5.7-5.7C34 6.1 29.3 4 24 4 16.3 4 9.7 8.3 6.3 14.7Z"/><path fill="#4CAF50" d="M24 44c5.2 0 9.9-2 13.4-5.2l-6.2-5.2c-2 1.5-4.5 2.4-7.2 2.4-5.2 0-9.6-3.3-11.3-8l-6.5 5C9.5 39.6 16.2 44 24 44Z"/><path fill="#1976D2" d="M43.6 20.1H42V20H24v8h11.3c-.8 2.2-2.2 4.2-4.1 5.6l6.2 5.2C37 39.2 44 34 44 24c0-1.3-.1-2.6-.4-3.9Z"/></svg>'
MONTHS = ['января', 'февраля', 'марта', 'апреля', 'мая', 'июня',
          'июля', 'августа', 'сентября', 'октября', 'ноября', 'декабря']


def ru_date(iso): y, m, d = iso.split(
    '-'); return f'{int(d)} {MONTHS[int(m)-1]} {y}'


def stars(n): return f'<span class="rev__stars" role="img" aria-label="Оценка {n} из 5">'+''.join(
    f'<span{" class=is-on" if i < n else ""}>★</span>' for i in range(5))+'</span>'


def review_card(r):
    r = {**r, 'author': esc(r['author']), 'text': esc(r['text']
                                                      ).replace('\n', '<br>'), 'url': esc(r.get('url', ''))}
    link = ('' if r.get('demo') else
            f'<a class="rev__src" href="{r["url"]}" target="_blank" rel="noopener nofollow">{GOOGLE_G}Отзыв в Google</a>' if r.get('url') else f'<span class="rev__src">{GOOGLE_G}Google</span>')
    badge = ''
    return f'''<li class="rev__card"><article><header class="rev__head"><span class="rev__avatar" aria-hidden="true">{r["author"][:1]}</span><div><p class="rev__author">{r["author"]}</p><time datetime="{r["date"]}">{ru_date(r["date"])}</time></div>{badge}</header>
{stars(r["rating"])}<div class="rev__text"><p>{r["text"]}</p></div><button class="rev__more" type="button" aria-expanded="false" hidden>Читать полностью</button>{link}</article></li>'''


def reviews():
    """Слайдер отзывов. Оценка Google и кнопки в карточке «Отзывы» рядом с «О нас», здесь их не повторяем."""
    demo = '<p class="rev__note">Примеры отзывов для предпросмотра дизайна</p>' if any(
        r.get('demo') for r in REVIEWS) else ''
    slider = demo+f'''<div class="rev" data-slider><div class="rev__viewport" tabindex="0" aria-label="Отзывы, листайте"><ul class="rev__track">{"".join(review_card(r) for r in REVIEWS)}</ul></div>
<div class="rev__nav"><button class="rev__arrow" type="button" data-dir="-1" aria-label="Предыдущие отзывы"><svg width="20" height="20" viewBox="0 0 20 20" fill="none" stroke="currentColor" stroke-width="2.2" aria-hidden="true"><path d="M12.5 4 6.5 10l6 6"/></svg></button><div class="rev__dots" role="group" aria-label="Страницы отзывов"></div><button class="rev__arrow" type="button" data-dir="1" aria-label="Следующие отзывы"><svg width="20" height="20" viewBox="0 0 20 20" fill="none" stroke="currentColor" stroke-width="2.2" aria-hidden="true"><path d="m7.5 4 6 6-6 6"/></svg></button></div></div>''' if REVIEWS else ''
    return f'<div class="block__head"><h2>Отзывы клиентов</h2></div>{slider}'


STAGES = [('Диагностика', 'Определяем сложность повреждений, ищем скрытые.'), ('Кузовные работы', 'Сварка, арматурные работы, рихтовка, геометрия кузова.'), ('Подготовка', 'Зачищаем, обезжириваем, грунтуем для защиты от коррозии.'),
          ('Покраска', 'Подбираем краску на компьютере и красим.'), ('Лак и переходы', 'Покрываем лаком, убираем напыл, доводим цвет до однородного.'), ('Защитная полировка', 'По согласованию с вами.')]

# Иконки этапов: осмотр, кузов, подготовка, покраска, лак, полировка.
STAGE_ICONS = [
    '<circle cx="10.5" cy="10.5" r="6"/><path d="m15.2 15.2 4.8 4.8"/>',
    '<path d="M3.5 14.5h17"/><path d="M5 14.5 6.6 9.2A2 2 0 0 1 8.5 8h7a2 2 0 0 1 1.9 1.2L19 14.5"/><circle cx="7.5" cy="16.6" r="1.6"/><circle cx="16.5" cy="16.6" r="1.6"/>',
    '<path d="M12 3.5 3.5 8 12 12.5 20.5 8Z"/><path d="m3.5 12 8.5 4.5L20.5 12"/><path d="m3.5 16 8.5 4.5L20.5 16"/>',
    '<rect x="8" y="8.5" width="8" height="12" rx="1.6"/><path d="M10 8.5V6.2h4v2.3M12 3.4v1.6M15.2 4.6h3.2M16.8 3.2v2.8"/>',
    '<path d="M12 3.2c2.8 4.2 6.2 7 6.2 10.4a6.2 6.2 0 1 1-12.4 0C5.8 10.2 9.2 7.4 12 3.2Z"/><path d="M9.2 14.2c.4 1.6 1.6 2.6 3.2 2.8"/>',
    '<path d="M12 2.8 13.3 8 18.5 9.3 13.3 10.6 12 15.8 10.7 10.6 5.5 9.3 10.7 8Z"/><path d="M18.2 14.2 18.8 16.4 21 17 18.8 17.6 18.2 19.8 17.6 17.6 15.4 17 17.6 16.4Z"/>',
]


def stage_icon(d):
    return f'<span class="nums__ic" aria-hidden="true"><svg width="30" height="30" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round">{d}</svg></span>'


def nums(items):
    li = ''.join(
        f'<li><span class="nums__top"><span class="nums__n" aria-hidden="true">{i+1:02d}</span>{stage_icon(STAGE_ICONS[i])}</span><strong>{t}</strong><span class="nums__d">{d}</span></li>' for i, (t, d) in enumerate(items))
    return f'<ol class="nums">{li}</ol>'


def promo():
    return f'''<div class="promo"><div class="promo__text"><h2>Диагностика подвески после ДТП</h2><p>Бесплатная диагностика подвески при условии ремонта у нас. После удара подвеску стоит проверить вместе с кузовом.</p>
<a class="promo__phone" href="tel:{TEL}">{PHONE}</a><div class="actions"><a class="btn" href="#ocenka" data-fill="Интересует бесплатная диагностика подвески при ремонте.">Записаться</a></div></div>{img('stapel', PHOTO_ALT['stapel'], 'promo__photo', '(max-width:760px) 100vw, 40vw')}</div>'''


def home_body(section, head):
    return f'''<section class="hero">{img('ceh', PHOTO_ALT['ceh'], 'hero__bg', '100vw', False)}<div class="wrap hero__grid"><div><p class="hero__kicker">Каролино, 2 км от Гродно</p><h1>Ремонт и восстановление автомобилей после ДТП в Гродно</h1>
<p class="hero__lead">Автосервис ACG в Каролино восстанавливает автомобили после аварии: дефектовка, стапель, кузов и покраска. Более 20 лет работы. Ремонт по КАСКО и автогражданке описан на странице ремонта авто по страховке.</p>
{quick()}</div>
<div class="hero__frame">{compare(hy, True)}<p class="compare-note"><a href="{hy['slug']}.html">Hyundai после лобового удара: ремонт занял 13 дней</a></p></div></div><div class="wrap"><ul class="facts"><li><span class="facts__ic" aria-hidden="true"><svg width="44" height="44" viewBox="0 0 48 48" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"><circle cx="24" cy="18" r="13"/><path d="m24 10 2.5 5 5.5.8-4 3.9.9 5.5-4.9-2.6-4.9 2.6.9-5.5-4-3.9 5.5-.8Z"/><path d="m15 28-5 15 9-4 5 5 3-13"/><path d="m33 28 5 15-9-4-5 5"/></svg></span><strong>Более 20 лет работы</strong><span>Берёмся за сложные случаи после аварий.</span></li><li><span class="facts__ic" aria-hidden="true"><svg width="44" height="44" viewBox="0 0 48 48" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"><path d="M25 5H10a3 3 0 0 0-3 3v32a3 3 0 0 0 3 3h16"/><path d="M25 5v10h10L25 5Z"/><path d="M35 15v6"/><path d="M13 21h14M13 27h10M13 33h8"/><path d="M34 23c3 2 6 3 10 4v6c0 6-4 10-10 13-6-3-10-7-10-13v-6c4-1 7-2 10-4Z"/><path d="m29 34 4 4 6-7"/></svg></span><strong>Договоры со страховыми</strong><span>КАСКО и автогражданка.</span></li><li><span class="facts__ic" aria-hidden="true"><svg width="44" height="44" viewBox="0 0 48 48" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"><path d="m8 20 5-10h22l5 10"/><path d="M9 20h30a4 4 0 0 1 4 4v8H5v-8a4 4 0 0 1 4-4Z"/><path d="M9 32v4h7v-4M32 32v4h7v-4"/><path d="M10 26h6M32 26h6M21 27h6"/><path d="M3 40h42v4H3z"/><path d="M7 36v4M41 36v4"/><path d="M2 12v23M46 12v23"/><path d="M2 16h7M39 16h7"/></svg></span><strong>Работаем на стапеле</strong><span>Восстанавливаем геометрию кузова.</span></li><li><span class="facts__ic" aria-hidden="true"><svg width="44" height="44" viewBox="0 0 48 48" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"><path d="M24 4c6 4 12 6 18 7v12c0 10-7 17-18 22C13 40 6 33 6 23V11c6-1 12-3 18-7Z"/><path d="m15 24 6 6 12-13"/></svg></span><strong>Гарантия</strong><span>На все виды услуг.</span></li></ul></div></section>
{section(head('Повреждения после ДТП', 'Нажмите на часть машины: покажем, что проверить и как это ремонтируют.')+damage())}
{section(head('Примеры восстановления после ДТП')+works(), 'block--dark', 'gallery')}
{section(road(), '', 'strahovka')}
{section(head('Услуги и цены')+tiles(), '', 'services')}
{section(head('Отличие от гаражного ремонта')+versus(), 'block--why')}
{section(head('Как восстанавливают автомобиль после ДТП', 'Шесть этапов, через которые проходит машина после ДТП. Скрытые повреждения ищем на первом, до начала работ.')+nums(STAGES))}
{section(promo(), '', 'stock')}
{section(f"""<div class="about"><div><h2>О компании ACG</h2><p style="margin-top:22px">Автосервис ООО «АЦГ» работает более 20 лет. Не экономим на запчастях, используем качественные материалы и берёмся за сложные случаи. Ремонтируем автомобили любого года выпуска.</p><p>После ДТП сначала ищем скрытые повреждения, при необходимости возвращаем геометрию кузова на стапеле, считаем работы по нормативам изготовителя в AudaTex и подбираем цвет на компьютере.</p><p>Мы находимся в деревне Каролино Гродненского района, в 2 км от города. Если нужен ремонт по КАСКО или автогражданке, откройте страницу <a href="remont-po-strahovke.html">ремонта авто по страховке</a>.</p></div>
<div><h2>Отзывы наших клиентов</h2><div class="rating"><b>4,6</b><span>оценка в Google, 61 отзыв<br>на 16 декабря 2026 года</span></div><div class="actions actions--reviews"><a class="btn" href="{GMAP}" target="_blank" rel="noopener">Google</a><a class="btn btn--line" href="{YMAP}" target="_blank" rel="noopener">Яндекс</a><a class="btn btn--line" href="{REVIEW_URL}" target="_blank" rel="noopener">Оставить отзыв</a></div></div></div>""", '', 'about')}
{section(reviews(), '', 'otzyvy') if REVIEWS else ''}
{section(f"""<div class="faq-grid"><div class="block__head" style="margin:0"><h2>Частые вопросы</h2><p>Не нашли ответ? Позвоните: <a class="nowrap" href="tel:{TEL}">{PHONE}</a></p></div>{faq(HOME_FAQ)}</div>""", '', 'faq')}
{quote('Ремонт авто после ДТП')}
{section(head('Контакты', 'Свяжитесь с нами или приезжайте в автосервис — всего 2 км от Гродно')+f"""<div class="contacts"><div class="contacts__info">
<ul class="contacts__list">
<li class="contacts__item contacts__item--phone"><span class="contacts__ic" aria-hidden="true"><svg width="26" height="26" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"><path d="M7.2 3.8h2.4l1.2 3.1-1.6 1.1a12.4 12.4 0 0 0 6.8 6.8l1.1-1.6 3.1 1.2v2.4c0 .7-.6 1.3-1.3 1.3C10.4 18.1 5.9 13.6 5.9 5.1c0-.7.6-1.3 1.3-1.3Z"/></svg></span><div><span class="contacts__label">Телефон для связи</span><a class="contacts__phone" href="tel:{TEL}">{PHONE}</a></div></li>
<li class="contacts__item"><span class="contacts__ic" aria-hidden="true"><svg width="26" height="26" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"><path d="M12 21s-7-6.2-7-11.5a7 7 0 0 1 14 0C19 14.8 12 21 12 21Z"/><circle cx="12" cy="9.5" r="2.5"/></svg></span><div><a class="contacts__addr" href="{YMAP}" target="_blank" rel="noopener"><strong>д. Каролино, 60А</strong><span>Подлабенский сельсовет, Гродненский район</span></a><p class="contacts__near">Всего 2 км от Гродно</p></div></li>
<li class="contacts__item"><span class="contacts__ic" aria-hidden="true"><svg width="26" height="26" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="9"/><path d="M12 7v5l3.5 2"/></svg></span><div><div class="contacts__hours-head"><span class="contacts__label">Режим работы</span><p class="contacts__status" data-open-status hidden></p></div><dl class="contacts__hours"><div><dt>Пн–Пт</dt><dd>9:00–19:00</dd></div><div><dt>Сб</dt><dd>9:00–14:00</dd></div><div><dt>Вс</dt><dd>выходной</dd></div></dl></div></li>
<li class="contacts__item contacts__item--mail"><span class="contacts__ic" aria-hidden="true"><svg width="26" height="26" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"><rect x="3.5" y="5.5" width="17" height="13" rx="2"/><path d="m4.2 7.2 7.8 6.1 7.8-6.1"/></svg></span><a class="contacts__mail" href="mailto:{MAIL}">{MAIL}</a></li>
</ul>
<div class="contacts__actions"><a class="btn" href="tel:{TEL}"><svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M7.2 3.8h2.4l1.2 3.1-1.6 1.1a12.4 12.4 0 0 0 6.8 6.8l1.1-1.6 3.1 1.2v2.4c0 .7-.6 1.3-1.3 1.3C10.4 18.1 5.9 13.6 5.9 5.1c0-.7.6-1.3 1.3-1.3Z"/></svg>Позвонить</a><a class="btn btn--line" href="{ROUTE}" target="_blank" rel="noopener" data-goal="route_click"><svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 21s-7-6.2-7-11.5a7 7 0 0 1 14 0C19 14.8 12 21 12 21Z"/><circle cx="12" cy="9.5" r="2.5"/></svg>Построить маршрут</a></div></div>
<div class="map is-on"><iframe src="{MAPFRAME}" title="ACG на Яндекс Картах: д. Каролино, 60А" loading="lazy" allowfullscreen></iframe></div></div>""", 'block--dark', 'contacts')}'''
