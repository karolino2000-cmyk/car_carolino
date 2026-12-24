"""Переиспользуемые блоки страниц. Только разметка, без записи файлов."""
from data import *
VER='v2.1'
def img(name,alt,cls='',sizes='(max-width:760px) 100vw, 50vw',lazy=True):
    load='loading="lazy"' if lazy else 'fetchpriority="high"'
    return f'<img class="{cls}" src="img/photo/{name}.webp" srcset="img/photo/{name}-720.webp 720w, img/photo/{name}.webp 1400w" sizes="{sizes}" width="1400" height="{503 if name=="ceh" else 700}" alt="{alt}" {load}>'

def compare(w,intro=False):
    load='fetchpriority="high"' if intro else 'loading="lazy"'
    def pic(t,alt,cls=''): return f'<img class="compare__img{cls}" src="img/works/{w["id"]}-{t}.webp" srcset="img/works/{w["id"]}-{t}-640.webp 640w, img/works/{w["id"]}-{t}.webp 1120w" sizes="(max-width:760px) 100vw, 640px" width="1120" height="840" alt="{alt}" {load}>'
    return f'''<figure class="compare"{" data-intro" if intro else ""}>
{pic('posle',w['alt'][1])}
{pic('do',w['alt'][0],' compare__top')}
<span class="compare__line"></span>
<span class="compare__knob"><svg width="26" height="16" viewBox="0 0 26 16" fill="none" stroke="#000" stroke-width="3" aria-hidden="true"><path d="M8 1 2 8l6 7M18 1l6 7-6 7"/></svg></span>
<span class="compare__tag compare__tag--a">До</span><span class="compare__tag compare__tag--b">После</span>
<input class="compare__range" type="range" min="0" max="100" value="50" aria-label="Сравнить фото до и после ремонта, {w['brand']}">
</figure>'''

def spec(w): return f'<dl class="spec"><div><dt>Повреждения</dt><dd>{w["dmg"]}</dd></div><div><dt>Что сделали</dt><dd>{w["work"]}</dd></div><div><dt>Срок ремонта</dt><dd>{w["days"]}</dd></div></dl>'
def work(w,level='h3'):
    return f'<article class="work"><div class="work__media">{compare(w)}</div><div><{level}>{w["h"]}</{level}>{spec(w)}<a class="btn btn--line" href="{w["slug"]}.html">Подробнее о ремонте {w["brand"]}</a></div></article>'

PRICE_NOTE=f'<p class="price-note">{PRICE_FINAL} Часть повреждений после ДТП скрыта за бампером, крыльями и обшивкой. По фото даём предварительную оценку.</p>'

def faq(items): return '<div class="faq">'+''.join(f'<details{" open" if i==0 else ""}><summary>{q}</summary><div class="faq__body"><p>{a}</p></div></details>' for i,(q,a) in enumerate(items))+'</div>'
def steps(items,cls=''): return f'<ol class="steps {cls}">'+''.join(f'<li><strong>{t}</strong>{d}</li>' for t,d in items)+'</ol>'

def form(pos,insurance=True):
    ins='''<label class="field form__half">Страховой случай
<select name="insurance"><option value="">Не выбрано</option><option>автогражданка</option><option>КАСКО</option><option>нет, за свой счёт</option><option>нужна консультация</option></select></label>''' if insurance else ''
    half=' form__half' if insurance else ''
    return f'''<form class="form" data-lead method="post" action="mail.php" enctype="multipart/form-data" novalidate>
<input class="form__trap" type="text" name="check_val" tabindex="-1" autocomplete="off" aria-hidden="true">
<input type="hidden" name="csrf" value="">
<input type="hidden" name="pos-name" value="{pos}">
<div><label class="drop"><input type="file" accept="image/jpeg,image/png,image/webp,.jpg,.jpeg,.png,.webp" multiple><strong>Добавить фото повреждений</strong><span>Минимум 3 фото: JPG, PNG или WebP</span></label></div>
<ul class="thumbs" aria-label="Выбранные фото"></ul>
<p class="form__files" hidden></p>
<label class="field form__half">Имя<input type="text" name="name" autocomplete="name" maxlength="80"></label>
<label class="field form__half">Телефон<input type="tel" name="phone" autocomplete="tel" inputmode="numeric" placeholder="+375 (__) ___-__-__" data-mask required></label>
<label class="field{half}">Марка и модель<input type="text" name="car_brand" maxlength="80"></label>
{ins}
<label class="field">Что случилось с машиной<textarea name="message" maxlength="850" placeholder="Опишите повреждение"></textarea></label>
<button class="btn btn--yellow" type="submit"><span class="btn__spin" aria-hidden="true"></span><span class="btn__text">Отправить на оценку</span></button>
<p class="form__status" role="status" aria-live="polite"></p>
</form>'''
def quote(pos,h='Оценка ремонта по фото',p='Пришлите фото повреждений. Посмотрим, перезвоним и назовём предварительную стоимость.'):
    return f'''<section class="block" id="repair-estimate"><div class="wrap"><div class="quote"><div class="quote__main"><h2>{h}</h2><p class="quote__lead">{p}</p>{form(pos)}</div>
<div class="quote__side">{img('kuzov',PHOTO_ALT['kuzov'],'quote__photo','(max-width:760px) 100vw, 40vw')}<div class="quote__card"><p>Если ремонт по страховке, приложите акт осмотра: сверим его с повреждениями и подскажем порядок действий.</p>
<p>Или позвоните: <a class="nowrap" href="tel:{TEL}"><strong>{PHONE}</strong></a></p><div class="actions" data-messengers data-class="btn btn--light" hidden></div></div></div></div></div></section>'''

ARROW='<svg width="18" height="18" viewBox="0 0 18 18" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><path d="M4 14 14 4M6 4h8v8"/></svg>'
CHEVRON='<svg width="12" height="8" viewBox="0 0 12 8" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><path d="m1 1.5 5 5 5-5"/></svg>'
SUB='services'  # место выпадающего списка услуг в меню
NAV=[('primery-rabot.html','Примеры работ'),('remont-po-strahovke.html','По страховке'),SUB,('chto-delat-posle-dtp.html','Что делать после ДТП'),('./#contacts','Контакты')]
cur=lambda u,current:' aria-current="page"' if u==current else ''
def services_menu(current):
    items=''.join(f'<li><a href="{s}.html"{cur(s+".html",current)}><img src="{PAGES[s][2]}" width="96" height="64" alt="" loading="lazy"><span><strong>{PAGES[s][0]}</strong><small>{PAGES[s][1]}</small></span></a></li>' for s in SERVICE_MENU)
    on=' is-current' if current in [s+'.html' for s in SERVICE_MENU] else ''
    return f'<div class="sub{on}"><button class="sub__btn" type="button" aria-expanded="false" aria-controls="sub-services">Услуги{CHEVRON}</button><div class="sub__panel" id="sub-services"><ul class="sub__list">{items}</ul><a class="sub__all" href="./#services">Все услуги и цены {ARROW}</a></div></div>'
ICO=lambda d:f'<svg class="infobar__ic" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{d}</svg>'
PIN=ICO('<path d="M12 21s-7-6.2-7-11.5a7 7 0 0 1 14 0C19 14.8 12 21 12 21Z"/><circle cx="12" cy="9.5" r="2.5"/>')
CLOCK=ICO('<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3.5 2"/>')
def infobar():
    return f'<div class="infobar"><div class="wrap infobar__row"><a class="infobar__item" href="{YMAP}" target="_blank" rel="noopener">{PIN}<span>Каролино, 60а</span></a><p class="infobar__item">{CLOCK}<span class="infobar__long">{HOURS_TEXT}, {CLOSED_TEXT}</span><span class="infobar__short">{HOURS_SHORT}</span></p></div></div>'
def header(current):
    links=''.join(services_menu(current) if x==SUB else f'<a href="{x[0]}"{cur(x[0],current)}>{x[1]}</a>' for x in NAV)
    return f'''<a class="skip" href="#main">К содержанию</a>
{infobar()}
<header class="top"><div class="wrap top__row"><a class="top__logo" href="./" aria-label="Автосервис ACG (ООО «АЦГ»), на главную"><img src="img/logo-acg.png" width="110" height="51" alt="Автосервис ACG (ООО «АЦГ»)"></a>
<nav class="top__nav" id="menu" aria-label="Главное меню">{links}<p class="top__place"><a href="{YMAP}" target="_blank" rel="noopener">{PIN}<span>{ADDR}<br>2 км от Гродно</span></a></p></nav><a class="top__phone" href="tel:{TEL}">{PHONE}</a>
<button class="top__menu" type="button" aria-label="Меню" aria-expanded="false" aria-controls="menu"><svg class="top__menu-open" width="28" height="20" viewBox="0 0 28 20" stroke="currentColor" stroke-width="3" aria-hidden="true"><path d="M0 2h28M0 10h28M0 18h28"/></svg><svg class="top__menu-close" width="28" height="28" viewBox="0 0 28 28" fill="none" stroke="currentColor" stroke-width="3" stroke-linecap="round" aria-hidden="true"><path d="M6 6l16 16M22 6 6 22"/></svg></button></div></header>'''
def footer():
    col=lambda t,ls:f'<div><p class="foot__title">{t}</p><ul>'+''.join(f'<li><a href="{u}">{n}</a></li>' for u,n in ls)+'</ul></div>'
    return f'''<footer class="foot"><div class="wrap foot__grid"><div><a class="foot__logo" href="./" aria-label="Автосервис ACG (ООО «АЦГ»), на главную"><img src="img/logo-acg.png" width="110" height="51" alt="Автосервис ACG (ООО «АЦГ»)"></a><p style="margin-top:16px">Ремонт автомобилей после ДТП в Гродно.<br>{BRAND}<br>УНП 590720306</p></div>
{col('После ДТП',[('primery-rabot.html','Примеры работ'),('remont-po-strahovke.html','Ремонт по страховке'),('chto-delat-posle-dtp.html','Что делать после ДТП'),('vosstanovlenie-geometrii-kuzova.html','Геометрия кузова')])}
{col('Услуги',[('kuzovnoy-remont.html','Кузовной ремонт'),('pokraska-avtomobilya.html','Покраска автомобиля'),('remont-bamperov.html','Ремонт бамперов'),('zamena-lobovogo-stekla.html','Замена лобового стекла'),('polirovka-avtomobilya.html','Полировка автомобиля')])}
<div class="foot__contacts"><p class="foot__title">Контакты</p><ul><li><span>Телефон</span><a href="tel:{TEL}">{PHONE}</a></li><li><span>Почта</span><a href="mailto:{MAIL}">{MAIL}</a></li><li><span>Адрес</span><a href="{YMAP}" target="_blank" rel="noopener">{ADDR}<br>2 км от Гродно</a></li><li><span>Время работы</span>{HOURS_TEXT}<br>{CLOSED_TEXT}</li></ul><a class="btn btn--line foot__route" href="{ROUTE}" target="_blank" rel="noopener" data-goal="route_click">Построить маршрут</a></div></div></footer>
<nav class="bar" aria-label="Быстрая связь"><a href="tel:{TEL}">Позвонить</a><a class="bar__main" href="#repair-estimate">Оценить по фото</a><span data-messengers="1" data-place="before" hidden></span><a href="remont-po-strahovke.html">По страховке</a></nav>'''
def cards(slugs):
    return '<ul class="cards">'+''.join(f'<li><a class="card" href="{s}.html"><span class="card__img"><img src="{PAGES[s][2]}" width="640" height="400" alt="{PAGES[s][0]}" loading="lazy"></span><span class="card__text"><strong>{PAGES[s][0]}</strong><span>{PAGES[s][1]}</span></span><span class="card__go">{ARROW}</span></a></li>' for s in slugs)+'</ul>'
def crumbs(trail): return '<nav aria-label="Путь"><ol class="crumbs">'+''.join(f'<li><a href="{"./" if u=="/" else u}">{t}</a></li>' for u,t in trail[:-1])+f'<li aria-current="page">{trail[-1][1]}</li></ol></nav>'
def page_hero(h1,lead,trail,photo=None):
    pic=img(photo,PHOTO_ALT[photo],'page-hero__photo',lazy=False) if photo else ''
    return f'<section class="page-hero{"" if photo else " page-hero--plain"}"><div class="page-hero__grid"><div class="page-hero__text">{crumbs(trail)}<h1>{h1}</h1><p class="hero__lead" style="margin:0">{lead}</p><div class="actions"><a class="btn" href="#repair-estimate">Оценить стоимость ремонта</a><a class="btn btn--line" href="tel:{TEL}">Позвонить</a></div></div>{pic}</div></section>'
