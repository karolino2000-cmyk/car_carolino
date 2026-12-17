"""Собирает новую версию сайта в ../dist. Запуск: python3 build.py"""
import html,json,re,pathlib,shutil
from data import *
from parts import *
from texts import SERVICES,NEW
HERE=pathlib.Path(__file__).resolve().parent; OUT=HERE.parent/'dist'; SRC=HERE.parent.parent/'site/original'
plain=lambda t:html.unescape(re.sub('<[^>]+>','',t))
original=lambda slug:(SRC/f'{slug}.html').read_text()
def counters():
    s=original('index'); ga=re.search(r'<script async src="https://www\.googletagmanager.*?</script>\s*<script>.*?</script>',s,re.S).group(0)
    ym=[b for b in re.findall(r'<script[^>]*>(?:(?!</script>).)*</script>',s,re.S) if 'mc.yandex.ru/metrika' in b]; assert len(ym)==1
    return ga+'\n'+ym[0]+'\n<noscript><div><img src="https://mc.yandex.ru/watch/109160425" style="position:absolute;left:-9999px" alt=""></div></noscript>'
COUNTERS=counters()

BUSINESS={"@type":["AutoBodyShop","AutoRepair","LocalBusiness"],"@id":BASE+"#autoservice","name":"ACG","legalName":"ООО «АЦГ»","url":BASE,"logo":BASE+"img/logo-acg.png","image":BASE+"img/og.jpg","telephone":TEL,"email":MAIL,
 "description":"Восстановление автомобилей после ДТП: кузовной ремонт, геометрия кузова на стапеле, покраска, ремонт по страховке.",
 "address":{"@type":"PostalAddress","streetAddress":"д. Каролино, 60а","addressLocality":"Гродненский район","addressRegion":"Гродненская область","addressCountry":"BY"},
 "geo":{"@type":"GeoCoordinates","latitude":53.6284143,"longitude":23.7050005},"areaServed":[{"@type":"City","name":"Гродно"},{"@type":"AdministrativeArea","name":"Гродненский район"}],
 "openingHoursSpecification":[{"@type":"OpeningHoursSpecification","dayOfWeek":["Monday","Tuesday","Wednesday","Thursday","Friday"],"opens":"09:00","closes":"19:00"},{"@type":"OpeningHoursSpecification","dayOfWeek":"Saturday","opens":"09:00","closes":"14:00"}],"sameAs":[YMAP]}
ORG={"@id":BASE+"#autoservice"}
def faq_ld(items): return {"@type":"FAQPage","mainEntity":[{"@type":"Question","name":q,"acceptedAnswer":{"@type":"Answer","text":plain(a)}} for q,a in items]}
def trail_ld(trail,url): return {"@type":"BreadcrumbList","itemListElement":[{"@type":"ListItem","position":i+1,"name":t,"item":url if i==len(trail)-1 else BASE+u.lstrip('/')} for i,(u,t) in enumerate(trail)]}
def service_ld(name,kind,desc,url): return {"@type":"Service","@id":url+"#service","name":name,"serviceType":kind,"description":desc,"provider":ORG,"areaServed":{"@type":"City","name":"Гродно"},"url":url}
def article_ld(h,desc,url,images): return {"@type":"Article","headline":h,"description":desc,"datePublished":TODAY,"dateModified":TODAY,"inLanguage":"ru","image":images,"author":ORG,"publisher":ORG,"mainEntityOfPage":url}

def page(slug,title,desc,body,graph,og='img/og.jpg',og_type='website'):
    file='' if slug=='index' else slug+'.html'; url=BASE+file
    ld=json.dumps({"@context":"https://schema.org","@graph":[BUSINESS,*graph]},ensure_ascii=False)
    (OUT/f'{slug}.html').write_text(f'''<!DOCTYPE html>
<html lang="ru">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<meta name="description" content="{desc}">
<link rel="canonical" href="{url}">
<meta name="theme-color" content="#000000">
<meta property="og:type" content="{og_type}"><meta property="og:locale" content="ru_BY"><meta property="og:site_name" content="ACG">
<meta property="og:title" content="{title}"><meta property="og:description" content="{desc}"><meta property="og:url" content="{url}"><meta property="og:image" content="{BASE}{og}">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="img/icon.png" type="image/png">
<link rel="preload" href="fonts/sofia-sans-extra-condensed-cyrillic.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="css/site.css?v={VER}">
<script type="application/ld+json">{ld}</script>
{COUNTERS}
</head>
<body>
{header(file)}
<main id="main">
{body}
</main>
{footer()}
<script src="js/settings.js?v={VER}" defer></script><script src="js/app.js?v={VER}" defer></script><script src="js/form.js?v={VER}" defer></script>
</body>
</html>
''')

section=lambda inner,cls='',id_='':f'<section class="block {cls}"{f' id="{id_}"' if id_ else ""}><div class="wrap">{inner}</div></section>'
head=lambda h,p='':f'<div class="block__head"><h2>{h}</h2>{f"<p>{p}</p>" if p else ""}</div>'
STAGES=[('Диагностика','Определяем сложность повреждений, ищем скрытые.'),('Кузовные работы','Сварка, арматурные работы, рихтовка, восстановление геометрии.'),('Подготовка','Зачищаем, обезжириваем, наносим грунт для защиты от коррозии.'),('Покраска','Подбираем краску на компьютере и красим.'),('Лак и переходы','Покрываем лаком, убираем напыл, доводим цвет до однородного.'),('Защитная полировка','Выполняем по согласованию с вами.')]

def home():
    s=original('index'); title=re.search('<title>(.*?)</title>',s)[1]; desc=re.search('name="description" content="(.*?)"',s)[1]; hy,to,au=WORKS
    body=f'''<section class="hero"><div class="wrap hero__grid"><div><h1>Ремонт авто после ДТП в Гродно</h1>
<p class="hero__lead">Восстанавливаем машины после аварий: геометрия кузова на стапеле, кузовной ремонт, покраска. По КАСКО, автогражданке и за свой счёт.</p>
<div class="actions"><a class="btn" href="#ocenka">Оценить ремонт по фото</a><a class="btn btn--line" href="tel:{TEL}">Позвонить</a></div>
<p class="hero__meta">Каролино, 60а, 2 км от Гродно. <span class="nowrap">Пн–Пт 9:00–19:00,</span> <span class="nowrap">Сб 9:00–14:00</span></p></div>
<div>{compare(hy,True)}<p class="compare-note"><a href="{hy['slug']}.html">Hyundai после лобового удара: ремонт занял 13 дней</a></p></div></div></section>
<section class="wrap"><ul class="facts"><li><strong>Более 15 лет работы</strong>Берёмся за сложные случаи после аварий</li><li><strong>Договоры со страховыми</strong>Ремонт по КАСКО и автогражданке</li><li><strong>Работаем на стапеле</strong>Возвращаем кузов к заводским размерам</li><li><strong>Гарантия на работы</strong>На все виды услуг</li></ul></section>
{section(head('Машины, которые мы восстановили','Проведите по фото, чтобы сравнить автомобиль до и после ремонта.')+work(to)+work(au)+'<div class="actions" style="margin-top:48px"><a class="btn" href="primery-rabot.html">Все примеры работ</a></div>','block--primer','gallery')}
{section(f"""<div class="split"><div><h2>Ремонт по страховке: КАСКО и автогражданка</h2><p style="margin-top:22px">В большинстве случаев по автогражданке укладываемся в сумму, которую выплачивает страховая. Скрытые повреждения фиксируем до начала ремонта, чтобы их учли в выплате.</p><p>После ремонта выдаём документы о работах и оплате. Решение о выплате принимает страховая.</p><div class="actions" style="margin-top:28px"><a class="btn" href="remont-po-strahovke.html">Как проходит ремонт по страховке</a></div></div>{steps([('Оформите ДТП','Справка ГАИ или извещение о ДТП.'),('Подайте заявление в страховую','Дождитесь осмотра и получите акт.'),('Привезите машину и акт к нам','Проведём дефектовку, при необходимости нужен дополнительный осмотр.'),('Заберите машину после ремонта','Документы о ремонте передайте в страховую.')])}</div>""")}
{section(head('Услуги и цены')+price_table()+PRICE_NOTE,'block--primer','services')}
{quote('Ремонт авто после ДТП')}
{section(f"""<div class="split split--photo">{img('stapel',PHOTO_ALT['stapel'],'split__photo')}<div><h2>Берёмся за машины после серьёзных аварий</h2><p style="margin-top:22px">После сильного удара могут сместиться лонжероны и проёмы. Если сразу поставить новые детали, зазоры останутся неровными. Поэтому сначала восстанавливаем размеры кузова на стапеле, потом ремонтируем и красим.</p><p>Что можно восстановить, а что придётся менять, показывает дефектовка. Решение согласуем с вами до начала работ.</p><div class="actions" style="margin-top:28px"><a class="btn btn--line" href="vosstanovlenie-geometrii-kuzova.html">Как восстанавливают геометрию</a></div></div></div>""")}
{section(head('Как мы ремонтируем автомобиль')+steps(STAGES,'steps--wide'),'block--primer')}
{section(head('Чем работаем')+'<dl class="spec"><div><dt>Стапель</dt><dd>Стенд для вытяжки кузова и контроля размеров после смещения силовых элементов</dd></div><div><dt>AudaTex</dt><dd>Программа с нормативами изготовителя, по ней считаем трудоёмкость кузовных работ</dd></div><div><dt>Подбор краски</dt><dd>Компьютерный подбор с учётом фактического оттенка автомобиля</dd></div></dl>')}
{section(f"""<div class="split"><div><h2>О компании ACG</h2><p style="margin-top:22px">Автосервис ООО «АЦГ» работает более 15 лет. Восстанавливаем автомобили любого года выпуска, работаем с качественными материалами.</p><p>Берём на себя доставку запчастей, новых и б/у. При ремонте у нас диагностика подвески бесплатно.</p></div>
<div><h2>Отзывы клиентов</h2><div class="rating" style="margin:22px 0"><b>4,6</b><span>средняя оценка в Google,<br>61 отзыв на 16 декабря 2026 года</span></div><div class="actions"><a class="btn btn--line" href="{GMAP}" target="_blank" rel="noopener">Отзывы в Google</a><a class="btn btn--line" href="{YMAP}" target="_blank" rel="noopener">Отзывы в Яндексе</a></div></div></div>""",'block--primer','about')}
{section(head('Вопросы о ремонте после ДТП')+faq(HOME_FAQ),'','faq')}
{section(f"""<div class="contacts"><div><h2>Контакты</h2><dl class="spec"><div><dt>Телефон</dt><dd><a href="tel:{TEL}">{PHONE}</a></dd></div><div><dt>Адрес</dt><dd>Гродненский район, д. Каролино, 60а. 2 км от Гродно</dd></div><div><dt>Время работы</dt><dd>Пн–Пт 9:00–19:00<br>Сб 9:00–14:00<br>Вс выходной</dd></div><div><dt>Почта</dt><dd><a href="mailto:{MAIL}">{MAIL}</a></dd></div></dl><div class="actions"><a class="btn" href="https://yandex.by/maps/?rtext=~53.6284143,23.7050005&amp;rtt=auto" target="_blank" rel="noopener" data-goal="route_click">Построить маршрут</a></div></div><div class="map"><button class="btn" type="button" data-map="{MAPFRAME}">Показать карту</button></div></div>""",'block--primer','contacts')}'''
    page('index',title,desc,body,[{"@type":"WebSite","@id":BASE+"#website","url":BASE,"name":"ACG","inLanguage":"ru-BY","publisher":ORG},faq_ld(HOME_FAQ)])

def service_stages(slug):
    t=plain(original(slug).split('Этапы работы',1)[1]); return [re.sub(r'\s+',' ',x).strip() for x in re.findall(r'\n\s*\d\.\s*\n?\s*([^\n]+(?:\n(?!\s*\d\.)\s*[^\n]+)*?)(?=\s*\n\s*(?:\d\.|Другие услуги))',t)]
MORE=[('remont-po-strahovke.html','Ремонт по страховке'),('primery-rabot.html','Примеры работ до и после'),('chto-delat-posle-dtp.html','Что делать после ДТП'),('kuzovnoy-remont.html','Кузовной ремонт'),('vosstanovlenie-geometrii-kuzova.html','Восстановление геометрии кузова'),('pokraska-avtomobilya.html','Покраска автомобиля'),('remont-bamperov.html','Ремонт бамперов')]
def more(slug,n=6): return section(head('Читайте также')+links([m for m in MORE if m[0]!=slug+'.html'][:n]))
def aside(key=None):
    price=f'<div><h3>Стоимость</h3><p class="aside__price price__empty" data-price="{key}" style="margin-top:10px">по оценке</p></div><p>Точную сумму называем после осмотра и дефектовки.</p>' if key else '<h3>Пострадала машина?</h3><p>Пришлите фото повреждений, назовём предварительную стоимость ремонта.</p>'
    return f'<aside class="aside">{price}<a class="btn" href="#ocenka">Оценить по фото</a><a class="btn btn--line" href="tel:{TEL}">{PHONE}</a></aside>'
def layout(body,key=None): return section(f'<div class="layout"><div class="prose">{body}</div>{aside(key)}</div>')

def service(slug,c):
    s=original(slug); url=f'{BASE}{slug}.html'; key,photo,case,intro=INTRO[slug]; h1=c['h1']
    title=c['title'] or re.search('<title>(.*?)</title>',s)[1]; desc=re.search('name="description" content="(.*?)"',s)[1]; lead=re.search(r'service-hero__lead">(.*?)</p>',s,re.S)[1].strip()
    trail=[('/','Главная'),(slug+'.html',h1.replace(' в Гродно',''))]
    body_text=c['body'].replace('<h2>Стапельные работы','<h2 id="stapel">Стапельные работы')
    st=service_stages(slug); assert len(st)>=4,(slug,st)
    stages='<ol class="steps">'+''.join(f'<li>{x}</li>' for x in st)+'</ol>'
    w=[x for x in WORKS if x['id']==case]
    body=page_hero(h1,lead,trail,photo)+layout(intro+body_text+'<h2>Этапы работы</h2>'+stages,key)+(section(head('Пример ремонта')+work(w[0]),'block--primer') if w else '')+section(head('Частые вопросы')+faq(c['faq']),'','faq')+quote(trail[1][1])+more(slug)
    page(slug,title,desc,body,[trail_ld(trail,url),service_ld(h1,trail[1][1],desc,url),faq_ld(c['faq'])])

def info(slug,c,og_type='website'):
    url=f'{BASE}{slug}.html'; trail=[('/','Главная'),(slug+'.html',c['crumb'])]
    graph=[trail_ld(trail,url),service_ld(c['h1'],c['service'],c['desc'],url) if c['service'] else article_ld(c['h1'],c['desc'],url,BASE+'img/og.jpg')]
    if c['faq']: graph.append(faq_ld(c['faq']))
    body=page_hero(c['h1'],c['lead'],trail,'ceh' if c['service'] else None)+layout(c['body'])+(section(head('Частые вопросы')+faq(c['faq']),'block--primer','faq') if c['faq'] else '')+quote(c['form'])+more(slug)
    page(slug,c['title'],c['desc'],body,graph,og_type='website' if c['service'] else 'article')

def works_list():
    slug='primery-rabot'; c=NEW[slug]; url=f'{BASE}{slug}.html'; trail=[('/','Главная'),(slug+'.html',c['crumb'])]
    body=page_hero(c['h1'],'Проведите по фото, чтобы сравнить автомобиль до и после ремонта.',trail)+section(''.join(work(w,'h2') for w in WORKS))+quote(c['form'],'Похожие повреждения?')+more(slug)
    page(slug,c['title'],c['desc'],body,[trail_ld(trail,url),{"@type":"CollectionPage","name":c['h1'],"description":c['desc'],"url":url,"about":ORG,"hasPart":[{"@type":"Article","headline":w['h'],"url":f"{BASE}{w['slug']}.html"} for w in WORKS]}],og='img/works/hyundai-posle.jpg')

def work_page(w):
    url=f"{BASE}{w['slug']}.html"; trail=[('/','Главная'),('primery-rabot.html','Примеры работ'),(w['slug']+'.html',w['h'])]
    pics=[f"img/works/{w['id']}-{t}" for t in ('do','posle')]
    pair=''.join(f'<figure><img src="{p}.webp" srcset="{p}-640.webp 640w, {p}.webp 1120w" sizes="(max-width:760px) 50vw, 600px" width="1120" height="840" alt="{a}" loading="lazy"><figcaption>{t}</figcaption></figure>' for p,a,t in zip(pics,w['alt'],('До ремонта','После ремонта')))
    others=[(x['slug']+'.html',x['h']) for x in WORKS if x is not w]+[(w['service'][0],w['service'][1])]
    body=f'<section class="hero"><div class="wrap hero__grid"><div>{crumbs(trail)}<h1 style="margin-top:22px">{w["h"]}</h1><p class="hero__lead">Срок ремонта: {w["days"]}.</p><div class="actions"><a class="btn" href="#ocenka">Оценить свою машину по фото</a></div></div>{compare(w,True)}</div></section>'+layout(spec(w)+w['body'])+section(f'<div class="pair">{pair}</div>','block--primer')+quote(f'Похожий ремонт: {w["h"]}','Похожие повреждения?')+section(head('Другие работы и услуги')+links(others))
    page(w['slug'],w['title'],w['desc'],body,[trail_ld(trail,url),article_ld(w['h'],w['desc'],url,[BASE+p+'.jpg' for p in pics])],og=pics[1]+'.jpg',og_type='article')

home()
for k,c in SERVICES.items(): service(k,c)
for k in ('remont-po-strahovke','chto-delat-posle-dtp'): info(k,NEW[k])
works_list()
for w in WORKS: work_page(w)
(OUT/'css/site.css').write_text((HERE/'fonts.css').read_text()+(HERE/'site.css').read_text())
slugs=['']+[f'{k}.html' for k in (*SERVICES,*[n for n in NEW],*[w['slug'] for w in WORKS])]
(OUT/'sitemap.xml').write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'+''.join(f'  <url><loc>{BASE}{p}</loc><lastmod>{TODAY}</lastmod></url>\n' for p in slugs)+'</urlset>\n')
shutil.copy(SRC/'robots.txt',OUT/'robots.txt')
print('собрано',len(slugs))
