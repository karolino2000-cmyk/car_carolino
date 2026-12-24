"""Собирает новую версию сайта в ../dist. Запуск: python3 build.py"""
import html,json,re,pathlib,shutil
from data import *
from parts import *
from home import home_body
from texts import SERVICES,NEW
HERE=pathlib.Path(__file__).resolve().parent; OUT=HERE.parent/'dist'; SRC=HERE.parent.parent/'site/original'
plain=lambda t:html.unescape(re.sub('<[^>]+>','',t))
original=lambda slug:(SRC/f'{slug}.html').read_text()
def counters():
    s=original('index'); ga=re.search(r'<script async src="https://www\.googletagmanager.*?</script>\s*<script>.*?</script>',s,re.S).group(0)
    ym=[b for b in re.findall(r'<script[^>]*>(?:(?!</script>).)*</script>',s,re.S) if 'mc.yandex.ru/metrika' in b]; assert len(ym)==1
    return ga+'\n'+ym[0]+'\n<noscript><div><img src="https://mc.yandex.ru/watch/109160425" style="position:absolute;left:-9999px" alt=""></div></noscript>'
COUNTERS=counters()
# Версия для ?v= в ссылках на CSS и JS: хеш их содержимого, чтобы браузер не показывал старые стили после обновления.
import hashlib
VER=hashlib.md5(b''.join(f.read_bytes() for f in [HERE/'fonts.css',HERE/'site.css',*sorted((OUT/'js').glob('*.js'))])).hexdigest()[:8]

AREA=[{"@type":"City","name":"Гродно"},{"@type":"AdministrativeArea","name":"Гродненский район"}]
ORG_ID,SHOP_ID,SITE_ID,CONTACT_ID,CATALOG_ID=BASE+"#organization",BASE+"#autoservice",BASE+"#website",BASE+"#contact",BASE+"#catalog"
ORG,SHOP,SITE={"@id":ORG_ID},{"@id":SHOP_ID},{"@id":SITE_ID}
HOURS=[{"@type":"OpeningHoursSpecification","dayOfWeek":["Monday","Tuesday","Wednesday","Thursday","Friday"],"opens":"09:00","closes":"19:00"}]
SAME=[YMAP,GMAP_URL,FIRMI,DATACAR]
ADDRESS={"@type":"PostalAddress","streetAddress":"д. Каролино, 60А","addressLocality":"Гродненский район, Подлабенский сельсовет","addressRegion":"Гродненская область","addressCountry":"BY"}
GEO={"@type":"GeoCoordinates","latitude":53.628315,"longitude":23.704986}
CONTACT={"@type":"ContactPoint","@id":CONTACT_ID,"telephone":TEL,"email":MAIL,"contactType":"customer service","areaServed":AREA,"availableLanguage":["Russian"],"hoursAvailable":HOURS}
ORGANIZATION={"@type":"Organization","@id":ORG_ID,"name":BRAND,"legalName":"ООО «АЦГ»","alternateName":["ACG","АЦГ","Автосервис ACG","carolino.by"],"url":BASE,"logo":{"@type":"ImageObject","@id":BASE+"#logo","url":BASE+"img/logo-acg.png","contentUrl":BASE+"img/logo-acg.png","caption":BRAND},"email":MAIL,"telephone":TEL,"taxID":"590720306","address":ADDRESS,"areaServed":AREA,"contactPoint":{"@id":CONTACT_ID},"sameAs":SAME}
AUTOSERVICE={"@type":["AutoRepair","AutoBodyShop","LocalBusiness"],"@id":SHOP_ID,"name":BRAND,"legalName":"ООО «АЦГ»","alternateName":["ACG","АЦГ","Автосервис ACG","carolino.by"],"url":BASE,"image":BASE+"img/og.jpg","logo":{"@id":BASE+"#logo"},"telephone":TEL,"email":MAIL,"description":"Кузовной ремонт и покраска автомобилей в Гродно — в 2 км от города, д. Каролино. Восстановление геометрии кузова на стапеле, ремонт автомобилей после ДТП по страховке, КАСКО и ОСГО. Более 20 лет работы.","address":ADDRESS,"geo":GEO,"areaServed":AREA,"hasMap":YMAP,"openingHoursSpecification":HOURS,"parentOrganization":ORG,"contactPoint":{"@id":CONTACT_ID},"knowsAbout":["ремонт автомобилей после ДТП","ремонт автомобилей по страховке","восстановление геометрии кузова","ремонт по ОСГО","ремонт по автогражданке","ремонт по КАСКО"],"hasOfferCatalog":{"@id":CATALOG_ID},"sameAs":SAME}
WEBSITE={"@type":"WebSite","@id":SITE_ID,"url":BASE,"name":BRAND,"alternateName":["ACG","carolino.by"],"inLanguage":"ru-BY","publisher":ORG,"about":SHOP}
# Каталог услуг: две главные услуги и страницы с ценами. Ссылки через @id, без повторного описания Service.
CATALOG_PAGES=[('','dtp','Ремонт и восстановление автомобилей после ДТП в Гродно'),('remont-po-strahovke',None,'Ремонт автомобилей после ДТП по страховке в Гродно'),('kuzovnoy-remont','kuzov','Кузовной ремонт после ДТП в Гродно'),('vosstanovlenie-geometrii-kuzova','geometriya','Восстановление геометрии кузова после ДТП в Гродно'),('pokraska-avtomobilya','pokraska','Покраска автомобиля после ДТП в Гродно'),('remont-bamperov','bamper','Ремонт пластиковых бамперов в Гродно'),('zamena-lobovogo-stekla','steklo','Замена лобового стекла в Гродно'),('polirovka-avtomobilya','polirovka','Полировка автомобиля в Гродно')]
def service_id(slug): return (BASE if not slug else f"{BASE}{slug}.html")+"#service"
CATALOG={"@type":"OfferCatalog","@id":CATALOG_ID,"name":"Услуги Автосервиса ACG (ООО «АЦГ»)","itemListElement":[{"@type":"Offer","itemOffered":{"@id":service_id(s)},"description":price_text(k) if k else "по оценке"} for s,k,_ in CATALOG_PAGES]}
CORE=[ORGANIZATION,CONTACT,AUTOSERVICE,WEBSITE,CATALOG]
def faq_ld(items,url): return {"@type":"FAQPage","@id":url+"#faq","mainEntity":[{"@type":"Question","name":q,"acceptedAnswer":{"@type":"Answer","text":plain(a)}} for q,a in items]}
def trail_ld(trail,url): return {"@type":"BreadcrumbList","@id":url+"#breadcrumb","itemListElement":[{"@type":"ListItem","position":i+1,"name":t,"item":url if i==len(trail)-1 else BASE+u.lstrip('/')} for i,(u,t) in enumerate(trail)]}
def offer_ld(url,key=None):
    offer=price_ld(key) if key else None
    if offer: return {**offer,"@id":url+"#offer","url":url,"description":f"{price_text(key)}. {PRICE_FINAL}","seller":SHOP}
    return {"@type":"Offer","@id":url+"#offer","url":url,"priceCurrency":"BYN","description":f"по оценке. {PRICE_FINAL}","seller":SHOP}
def service_ld(name,kind,desc,url,key=None):
    return {"@type":"Service","@id":url+"#service","name":name,"serviceType":kind,"description":desc,"provider":SHOP,"brand":ORG,"areaServed":AREA,"url":url,"offers":offer_ld(url,key)}
def image_ld(url,caption,w=None,h=None):
    ld={"@type":"ImageObject","@id":url+"#image","contentUrl":url,"url":url,"caption":caption,"name":caption}
    if w and h: ld.update(width=w,height=h)
    return ld
def article_ld(h,desc,url,images,kind='Article'):
    pics=images if isinstance(images,list) else [images]
    return {"@type":kind,"@id":url+"#article","headline":h,"description":desc,"datePublished":"2026-12-16","dateModified":TODAY,"inLanguage":"ru-BY","image":[image_ld(u,h) if isinstance(u,str) else u for u in pics],"author":ORG,"publisher":ORG,"mainEntityOfPage":{"@id":url+"#webpage"}}
def webpage_ld(url,title,desc,kind='WebPage',about=None,crumb=None,main=None):
    ld={"@type":["CollectionPage","WebPage"] if kind=="CollectionPage" else kind,"@id":url+"#webpage","url":url,"name":title,"description":desc,"isPartOf":SITE,"about":about or SHOP,"inLanguage":"ru-BY","publisher":ORG}
    if crumb: ld["breadcrumb"]={"@id":crumb}
    if main: ld["mainEntity"]={"@id":main}
    return ld

def page(slug,title,desc,body,graph,og='img/og.jpg',og_type='website',robots='index,follow,max-image-preview:large',webpage_type='WebPage',about=None,main=None):
    file='index.html' if slug=='index' else (slug if slug.endswith('.html') else slug+'.html'); url=BASE+('' if slug=='index' else file)
    crumb=next((n["@id"] for n in graph if n.get("@type")=="BreadcrumbList"),None)
    have={n.get("@id") for n in graph}
    extra=[service_ld(name,name,name,BASE if not s else f"{BASE}{s}.html",k) for s,k,name in CATALOG_PAGES if service_id(s) not in have]
    ld=json.dumps({"@context":"https://schema.org","@graph":[*CORE,webpage_ld(url,title,desc,webpage_type,about,crumb,main),*graph,*extra]},ensure_ascii=False)
    og_url=og if og.startswith('http') else BASE+og
    og_w,og_h=(1200,630) if og.endswith('og.jpg') else (1120,840)
    (OUT/file).write_text(f'''<!DOCTYPE html>
<html lang="ru">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<meta name="description" content="{desc}">
<link rel="canonical" href="{url}">
<link rel="alternate" hreflang="ru-BY" href="{url}">
<meta name="robots" content="{robots}">
<meta name="theme-color" content="#000000">
<meta property="og:type" content="{og_type}"><meta property="og:locale" content="ru_BY"><meta property="og:site_name" content="Автосервис ACG (ООО «АЦГ»)">
<meta property="og:title" content="{title}"><meta property="og:description" content="{desc}"><meta property="og:url" content="{url}"><meta property="og:image" content="{og_url}"><meta property="og:image:width" content="{og_w}"><meta property="og:image:height" content="{og_h}"><meta property="og:image:alt" content="{title}">
<meta name="twitter:card" content="summary_large_image"><meta name="twitter:title" content="{title}"><meta name="twitter:description" content="{desc}"><meta name="twitter:image" content="{og_url}">
<link rel="icon" href="img/icon.png" type="image/png">
<link rel="preload" href="fonts/unbounded-cyrillic.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="fonts/onest-cyrillic.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="css/site.css?v={VER}">
<script type="application/ld+json">{ld}</script>
{COUNTERS}
</head>
<body>
{header('' if slug=='index' else file)}
<main id="main">
{body}
</main>
{footer()}
<script src="js/settings.js?v={VER}" defer></script><script src="js/phone.js?v={VER}" defer></script>{'<script src="js/reviews.js?v='+VER+'" defer></script>' if slug=='index' else ''}<script src="js/app.js?v={VER}" defer></script><script src="js/form.js?v={VER}" defer></script>
</body>
</html>
''')

section=lambda inner,cls='',id_='':f'<section class="block {cls}"{f' id="{id_}"' if id_ else ""}><div class="wrap">{inner}</div></section>'
head=lambda h,p='':f'<div class="block__head"><h2>{h}</h2>{f"<p>{p}</p>" if p else ""}</div>'
def home():
    page('index',HOME_TITLE,HOME_DESC,home_body(section,head),[service_ld('Ремонт и восстановление автомобилей после ДТП в Гродно','Восстановление автомобиля после аварии',HOME_DESC,BASE,'dtp'),service_ld('Ремонт автомобилей после ДТП по страховке в Гродно','Ремонт автомобилей по страховке',NEW['remont-po-strahovke']['desc'],BASE+'remont-po-strahovke.html'),faq_ld(HOME_FAQ,BASE)],about={"@id":BASE+"#service"},main=BASE+"#service")

def service_stages(slug):
    t=plain(original(slug).split('Этапы работы',1)[1]); return [re.sub(r'\s+',' ',x).strip() for x in re.findall(r'\n\s*\d\.\s*\n?\s*([^\n]+(?:\n(?!\s*\d\.)\s*[^\n]+)*?)(?=\s*\n\s*(?:\d\.|Другие услуги))',t)]
MORE=['remont-po-strahovke','primery-rabot','chto-delat-posle-dtp','kuzovnoy-remont','vosstanovlenie-geometrii-kuzova','pokraska-avtomobilya','remont-bamperov']
def more(slug,n=6): return section(head('Другие страницы по ремонту после ДТП')+cards([m for m in MORE if m!=slug][:n]))
def aside(key=None):
    price=f'<div><h3>Стоимость</h3><p class="aside__price{"" if PRICES.get(key) else " price__empty"}" style="margin-top:10px">{price_text(key)}</p></div><p>{PRICE_FINAL}</p>' if key else '<h3>Оценка ремонта</h3><p>Пришлите фото повреждений, назовём предварительную стоимость ремонта.</p>'
    return f'<aside class="aside">{price}<a class="btn" href="#repair-estimate">Оценить по фото</a><a class="btn btn--line" href="tel:{TEL}">{PHONE}</a></aside>'
def layout(body,key=None): return section(f'<div class="layout"><div class="prose">{body}</div>{aside(key)}</div>')

def service(slug,c):
    s=original(slug); url=f'{BASE}{slug}.html'; key,photo,case,intro=INTRO[slug]; h1=c['h1']
    title=c['title'] or re.search('<title>(.*?)</title>',s)[1]; desc=c.get('desc') or re.search('name="description" content="(.*?)"',s)[1]; lead=re.search(r'service-hero__lead">(.*?)</p>',s,re.S)[1].strip()
    trail=[('/','Главная'),(slug+'.html',h1.replace(' в Гродно','').replace(' после ДТП',''))]
    body_text=c['body'].replace('<h2>Стапельные работы','<h2 id="stapel">Стапельные работы')
    st=service_stages(slug); assert len(st)>=4,(slug,st)
    stages='<ol class="steps">'+''.join(f'<li>{x}</li>' for x in st)+'</ol>'
    w=[x for x in WORKS if x['id']==case]
    body=page_hero(h1,lead,trail,photo)+layout(intro+body_text+f'<h2>{c["stage_h"]}</h2>'+stages,key)+(section(head(f'Пример: {w[0]["h"]}')+work(w[0]),'block--primer') if w else '')+section(head(c['faq_h'])+faq(c['faq']),'','faq')+quote(trail[1][1])+more(slug)
    page(slug,title,desc,body,[trail_ld(trail,url),service_ld(h1,trail[1][1],desc,url,key),faq_ld(c['faq'],url)],about={"@id":url+"#service"},main=url+"#service")

def info(slug,c,og_type='website'):
    url=f'{BASE}{slug}.html'; trail=[('/','Главная'),(slug+'.html',c['crumb'])]
    graph=[trail_ld(trail,url),service_ld(c['h1'],c['service'],c['desc'],url) if c['service'] else article_ld(c['h1'],c['desc'],url,image_ld(BASE+'img/og.jpg',c['h1'],1200,630),'BlogPosting')]
    if c['faq']: graph.append(faq_ld(c['faq'],url))
    body=page_hero(c['h1'],c['lead'],trail,'ceh' if c['service'] else None)+layout(c['body'])+(section(head('Частые вопросы')+faq(c['faq']),'block--primer','faq') if c['faq'] else '')+quote(c['form'])+more(slug)
    page(slug,c['title'],c['desc'],body,graph,og_type='website' if c['service'] else 'article',about={"@id":url+("#service" if c['service'] else "#article")},main=url+("#service" if c['service'] else "#article"))

def works_list():
    slug='primery-rabot'; c=NEW[slug]; url=f'{BASE}{slug}.html'; trail=[('/','Главная'),(slug+'.html',c['crumb'])]
    body=page_hero(c['h1'],'Проведите по фото, чтобы сравнить автомобиль до и после ремонта.',trail)+section(''.join(work(w,'h2') for w in WORKS))+quote(c['form'],'Оценка похожих повреждений по фото')+more(slug)
    page(slug,c['title'],c['desc'],body,[trail_ld(trail,url),{"@type":"CollectionPage","@id":url+"#collection","name":c['h1'],"description":c['desc'],"url":url,"about":SHOP,"hasPart":[{"@id":f"{BASE}{w['slug']}.html#article"} for w in WORKS]}],og='img/works/hyundai-posle.jpg',webpage_type='CollectionPage',main=url+"#collection")

def work_page(w):
    url=f"{BASE}{w['slug']}.html"; trail=[('/','Главная'),('primery-rabot.html','Примеры работ'),(w['slug']+'.html',w['h'])]
    pics=[f"img/works/{w['id']}-{t}" for t in ('do','posle')]
    pair=''.join(f'<figure><img src="{p}.webp" srcset="{p}-640.webp 640w, {p}.webp 1120w" sizes="(max-width:760px) 50vw, 600px" width="1120" height="840" alt="{a}" loading="lazy"><figcaption>{t}</figcaption></figure>' for p,a,t in zip(pics,w['alt'],('До ремонта','После ремонта')))
    others=[x['slug'] for x in WORKS if x is not w]+[w['service'][0].removesuffix('.html')]
    body=f'<section class="hero"><div class="wrap hero__grid"><div>{crumbs(trail)}<h1 style="margin-top:22px">{w["h"]}</h1><p class="hero__lead">Срок ремонта: {w["days"]}.</p><div class="actions"><a class="btn" href="#repair-estimate">Оценить стоимость ремонта</a><a class="btn btn--line" href="tel:{TEL}">Позвонить</a></div></div>{compare(w,True)}</div></section>'+layout(spec(w)+w['body'])+section(f'<div class="pair">{pair}</div>','block--primer')+quote(f'Похожий ремонт: {w["h"]}','Оценка похожих повреждений по фото')+section(head('Другие примеры восстановления после ДТП')+cards(others))
    page(w['slug'],w['title'],w['desc'],body,[trail_ld(trail,url),article_ld(w['h'],w['desc'],url,[image_ld(BASE+p+'.jpg',a,1120,840) for p,a in zip(pics,w['alt'])])],og=pics[1]+'.jpg',og_type='article',about={"@id":url+"#article"},main=url+"#article")

def not_found():
    body=f'''<section class="hero"><div class="wrap"><h1>Страница не найдена</h1>
<p class="hero__lead">Такого адреса на сайте Автосервиса ACG (ООО «АЦГ») нет. Откройте главную или одну из основных страниц.</p>
<div class="actions"><a class="btn" href="./">Ремонт авто после ДТП</a><a class="btn btn--line" href="remont-po-strahovke.html">Ремонт авто по страховке</a><a class="btn btn--line" href="chto-delat-posle-dtp.html">Что делать после ДТП</a></div></div></section>'''+quote('Страница не найдена')
    page('404','Страница не найдена | Автосервис ACG','Запрошенной страницы нет. Перейдите к ремонту авто после ДТП в Гродно или ремонту по страховке в Автосервисе ACG (ООО «АЦГ»).',body,[],robots='noindex,follow')

home()
for k,c in SERVICES.items(): service(k,c)
for k in ('remont-po-strahovke','chto-delat-posle-dtp'): info(k,NEW[k])
works_list()
for w in WORKS: work_page(w)
not_found()
(OUT/'css/site.css').write_text((HERE/'fonts.css').read_text()+(HERE/'site.css').read_text())
slugs=['']+[f'{k}.html' for k in (*SERVICES,*[n for n in NEW],*[w['slug'] for w in WORKS])]
(OUT/'sitemap.xml').write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'+''.join(f'  <url><loc>{BASE}{p}</loc><lastmod>{TODAY}</lastmod></url>\n' for p in slugs)+'</urlset>\n')
shutil.copy(SRC/'robots.txt',OUT/'robots.txt')
(OUT/'llms.txt').write_text(f'''# {BRAND} | carolino.by
> {BRAND}, УНП 590720306. Кузовной ремонт и покраска автомобилей в Гродно — в 2 км от города, д. Каролино. Восстановление геометрии кузова на стапеле, ремонт автомобилей после ДТП по страховке, КАСКО и ОСГО. Более 20 лет работы. Адрес: {ADDR}, в 2 км от Гродно. Телефон: {PHONE}. Почта: {MAIL}. Часы: {HOURS_TEXT}, {CLOSED_TEXT}.

Этот файл — дополнительная справка для систем, которые его читают. Основной источник — HTML-страницы сайта. Цены ниже предварительные; окончательную стоимость называют после осмотра.

## Главные страницы
- [Ремонт и восстановление автомобилей после ДТП в Гродно]({BASE}): главная страница услуги, дефектовка, стапель, кузов и покраска.
- [Ремонт авто по страховке в Гродно]({BASE}remont-po-strahovke.html): ремонт автомобилей после ДТП по КАСКО и ОСГО, документы, выбор СТО, скрытые повреждения.
- [Что делать после ДТП в Беларуси]({BASE}chto-delat-posle-dtp.html): порядок на месте аварии и подготовка к ремонту.
- [Примеры работ]({BASE}primery-rabot.html): Hyundai 13 дней, Toyota 17 дней, Audi 5 дней.

## Услуги и цены
- [Кузовной ремонт]({BASE}kuzovnoy-remont.html): {price_text('kuzov')}
- [Геометрия кузова]({BASE}vosstanovlenie-geometrii-kuzova.html): {price_text('geometriya')}
- [Покраска автомобиля]({BASE}pokraska-avtomobilya.html): {price_text('pokraska')}
- [Ремонт бамперов]({BASE}remont-bamperov.html): {price_text('bamper')}
- [Замена лобового стекла]({BASE}zamena-lobovogo-stekla.html): {price_text('steklo')}
- [Полировка автомобиля]({BASE}polirovka-avtomobilya.html): {price_text('polirovka')}
- Ремонт после ДТП и ремонт по страховке: по оценке. {PRICE_FINAL}

## Контакты
- Яндекс Карты: {YMAP}
- Google Maps: {GMAP_URL}
- Каталоги: {FIRMI} ; {DATACAR}
- Координаты: {LAT}, {LON}
- Зона обслуживания: Гродно и Гродненский район
''')
(OUT/'.htaccess').write_text('''# carolino.by: редиректы, 404 и защита служебных файлов.
# Перед Apache может стоять nginx. Если хостинг не передаёт X-Forwarded-Proto,
# возможен цикл HTTPS: тогда включите редирект в панели хостинга.
Options -Indexes
DirectoryIndex index.html
ErrorDocument 404 /404.html
RewriteEngine On
RewriteCond %{HTTP_HOST} ^www\\.carolino\\.by$ [NC]
RewriteRule ^(.*)$ https://carolino.by/$1 [R=301,L]
RewriteCond %{HTTPS} !=on
RewriteCond %{HTTP:X-Forwarded-Proto} !https [NC]
RewriteRule ^(.*)$ https://carolino.by/$1 [R=301,L]
RewriteCond %{THE_REQUEST} \\s/index\\.html[?\\s] [NC]
RewriteRule ^index\\.html$ https://carolino.by/ [R=301,L]
<FilesMatch "^(mail-config\\.php|lead-guard\\.php|cacert\\.pem)$">
  Require all denied
</FilesMatch>
''')
for verify in ('google6b970e7789a6ff8e.html','yandex_f0b99accf344ae1a.html'):
    shutil.copy(SRC/verify,OUT/verify)
for stale in ('send.php','send-config.example.php','send-config.php','mail-config.php'):
    old=OUT/stale
    if old.exists(): old.unlink()
legacy=OUT/'PHPMailer'
if legacy.exists(): shutil.rmtree(legacy)
shutil.copy(HERE/'mail.php',OUT/'mail.php')
shutil.copy(HERE/'lead-guard.php',OUT/'lead-guard.php')
shutil.copy(HERE/'form-token.php',OUT/'form-token.php')
shutil.copy(HERE.parent/'cacert.pem',OUT/'cacert.pem')
vendor_src=HERE.parent/'vendor'/'phpmailer'/'phpmailer'
vendor_out=OUT/'vendor'/'phpmailer'/'phpmailer'
if (OUT/'vendor').exists(): shutil.rmtree(OUT/'vendor')
shutil.copytree(vendor_src,vendor_out)
print('собрано',len(slugs))
if any(r.get('demo') for r in REVIEWS): print('ВНИМАНИЕ: на главной демонстрационные отзывы. Перед публикацией выключите SHOW_DEMO_REVIEWS в src/data.py')
