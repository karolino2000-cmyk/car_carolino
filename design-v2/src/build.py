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

BUSINESS={"@type":["AutoBodyShop","AutoRepair","LocalBusiness"],"@id":BASE+"#autoservice","name":"ACG","legalName":"ООО «АЦГ»","url":BASE,"logo":BASE+"img/logo-acg.png","image":BASE+"img/og.jpg","telephone":TEL,"email":MAIL,
 "description":"Восстановление автомобилей после ДТП: кузовной ремонт, геометрия кузова на стапеле, покраска, ремонт по страховке.",
 "address":{"@type":"PostalAddress","streetAddress":"д. Каролино, 60а","addressLocality":"Гродненский район","addressRegion":"Гродненская область","addressCountry":"BY"},
 "geo":{"@type":"GeoCoordinates","latitude":53.6284143,"longitude":23.7050005},"areaServed":[{"@type":"City","name":"Гродно"},{"@type":"AdministrativeArea","name":"Гродненский район"}],
 "openingHoursSpecification":[{"@type":"OpeningHoursSpecification","dayOfWeek":["Monday","Tuesday","Wednesday","Thursday","Friday"],"opens":"09:00","closes":"19:00"},{"@type":"OpeningHoursSpecification","dayOfWeek":"Saturday","opens":"09:00","closes":"14:00"}],"sameAs":[YMAP]}
ORG={"@id":BASE+"#autoservice"}
# Каталог услуг с ценами для разметки организации: страница услуги → ключ цены
CATALOG={'kuzovnoy-remont':'kuzov','vosstanovlenie-geometrii-kuzova':'geometriya','pokraska-avtomobilya':'pokraska','remont-bamperov':'bamper','zamena-lobovogo-stekla':'steklo','polirovka-avtomobilya':'polirovka'}
BUSINESS["hasOfferCatalog"]={"@type":"OfferCatalog","name":"Услуги и цены","itemListElement":[{**price_ld(k),"itemOffered":{"@type":"Service","name":PAGES[s][0],"url":f"{BASE}{s}.html"},"description":price_text(k)} for s,k in CATALOG.items()]}
def faq_ld(items): return {"@type":"FAQPage","mainEntity":[{"@type":"Question","name":q,"acceptedAnswer":{"@type":"Answer","text":plain(a)}} for q,a in items]}
def trail_ld(trail,url): return {"@type":"BreadcrumbList","itemListElement":[{"@type":"ListItem","position":i+1,"name":t,"item":url if i==len(trail)-1 else BASE+u.lstrip('/')} for i,(u,t) in enumerate(trail)]}
def service_ld(name,kind,desc,url,key=None):
    ld={"@type":"Service","@id":url+"#service","name":name,"serviceType":kind,"description":desc,"provider":ORG,"areaServed":{"@type":"City","name":"Гродно"},"url":url}
    offer=price_ld(key)
    if offer: ld["offers"]={**offer,"url":url,"description":f"{price_text(key)}. {PRICE_FINAL}"}
    return ld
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
<link rel="preload" href="fonts/unbounded-cyrillic.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="fonts/onest-cyrillic.woff2" as="font" type="font/woff2" crossorigin>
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
<script src="js/settings.js?v={VER}" defer></script><script src="js/phone.js?v={VER}" defer></script>{'<script src="js/reviews.js?v='+VER+'" defer></script>' if slug=='index' else ''}<script src="js/app.js?v={VER}" defer></script><script src="js/form.js?v={VER}" defer></script>
</body>
</html>
''')

section=lambda inner,cls='',id_='':f'<section class="block {cls}"{f' id="{id_}"' if id_ else ""}><div class="wrap">{inner}</div></section>'
head=lambda h,p='':f'<div class="block__head"><h2>{h}</h2>{f"<p>{p}</p>" if p else ""}</div>'
def home():
    s=original('index'); title=re.search('<title>(.*?)</title>',s)[1]; desc=re.search('name="description" content="(.*?)"',s)[1]
    page('index',title,desc,home_body(section,head),[{"@type":"WebSite","@id":BASE+"#website","url":BASE,"name":"ACG","inLanguage":"ru-BY","publisher":ORG},faq_ld(HOME_FAQ)])

def service_stages(slug):
    t=plain(original(slug).split('Этапы работы',1)[1]); return [re.sub(r'\s+',' ',x).strip() for x in re.findall(r'\n\s*\d\.\s*\n?\s*([^\n]+(?:\n(?!\s*\d\.)\s*[^\n]+)*?)(?=\s*\n\s*(?:\d\.|Другие услуги))',t)]
MORE=['remont-po-strahovke','primery-rabot','chto-delat-posle-dtp','kuzovnoy-remont','vosstanovlenie-geometrii-kuzova','pokraska-avtomobilya','remont-bamperov']
def more(slug,n=6): return section(head('Читайте также')+cards([m for m in MORE if m!=slug][:n]))
def aside(key=None):
    price=f'<div><h3>Стоимость</h3><p class="aside__price{"" if PRICES.get(key) else " price__empty"}" style="margin-top:10px">{price_text(key)}</p></div><p>{PRICE_FINAL}</p>' if key else '<h3>Пострадала машина?</h3><p>Пришлите фото повреждений, назовём предварительную стоимость ремонта.</p>'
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
    page(slug,title,desc,body,[trail_ld(trail,url),service_ld(h1,trail[1][1],desc,url,key),faq_ld(c['faq'])])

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
    others=[x['slug'] for x in WORKS if x is not w]+[w['service'][0].removesuffix('.html')]
    body=f'<section class="hero"><div class="wrap hero__grid"><div>{crumbs(trail)}<h1 style="margin-top:22px">{w["h"]}</h1><p class="hero__lead">Срок ремонта: {w["days"]}.</p><div class="actions"><a class="btn" href="#ocenka">Оценить свою машину по фото</a></div></div>{compare(w,True)}</div></section>'+layout(spec(w)+w['body'])+section(f'<div class="pair">{pair}</div>','block--primer')+quote(f'Похожий ремонт: {w["h"]}','Похожие повреждения?')+section(head('Другие работы и услуги')+cards(others))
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
for stale in ('send.php','send-config.example.php','send-config.php','mail-config.php'):
    old=OUT/stale
    if old.exists(): old.unlink()
legacy=OUT/'PHPMailer'
if legacy.exists(): shutil.rmtree(legacy)
shutil.copy(HERE/'mail.php',OUT/'mail.php')
shutil.copy(HERE/'lead-guard.php',OUT/'lead-guard.php')
shutil.copy(HERE.parent/'cacert.pem',OUT/'cacert.pem')
vendor_src=HERE.parent/'vendor'/'phpmailer'/'phpmailer'
vendor_out=OUT/'vendor'/'phpmailer'/'phpmailer'
if (OUT/'vendor').exists(): shutil.rmtree(OUT/'vendor')
shutil.copytree(vendor_src,vendor_out)
print('собрано',len(slugs))
if any(r.get('demo') for r in REVIEWS): print('ВНИМАНИЕ: на главной демонстрационные отзывы. Перед публикацией выключите SHOW_DEMO_REVIEWS в src/data.py')
