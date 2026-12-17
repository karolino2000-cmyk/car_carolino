"""Собирает site/upload из site/original. Запуск: python3 build.py"""
import html,json,re,pathlib
from content import SERVICES,NEW,HOME_FAQ4
ROOT=pathlib.Path(__file__).resolve().parent.parent; SRC=ROOT/'original'; OUT=ROOT/'upload'
BASE='https://carolino.by/'; TODAY='2026-12-16'
HOURS='Пн-Пт с 9:00 до 19:00, Сб с 9:00 до 14:00, Вс - выходной'

def once(s,old,new,count=1):
    n=s.count(old)
    if n<1 or (count and n!=count): raise SystemExit(f'ожидал {count}, нашёл {n}: {old[:70]!r}')
    return s.replace(old,new)
def sub(s,pat,new):
    s,n=re.subn(pat,lambda m:new,s,count=1,flags=re.S)
    if n!=1: raise SystemExit(f'не найдено: {pat[:70]}')
    return s
def plain(t): return html.unescape(re.sub('<[^>]+>','',t))
def ld(data): return '<script type="application/ld+json">\n'+json.dumps(data,ensure_ascii=False,indent=2)+'\n    </script>'

BUSINESS={"@type":["AutoBodyShop","AutoRepair"],"@id":BASE+"#autoservice","name":"ACG","legalName":"ООО «АЦГ»","url":BASE,
 "logo":BASE+"img/logo.png","image":BASE+"img/soc.png","telephone":"+375336225222","email":"karolino2000@gmail.com",
 "description":"Ремонт и восстановление автомобилей после ДТП: кузовной ремонт, геометрия кузова, покраска, ремонт по страховке.",
 "address":{"@type":"PostalAddress","streetAddress":"д. Каролино, 60а","addressLocality":"Гродненский район","addressRegion":"Гродненская область","addressCountry":"BY"},
 "geo":{"@type":"GeoCoordinates","latitude":53.6284143,"longitude":23.7050005},
 "areaServed":[{"@type":"City","name":"Гродно"},{"@type":"AdministrativeArea","name":"Гродненский район"}],
 "openingHoursSpecification":[{"@type":"OpeningHoursSpecification","dayOfWeek":["Monday","Tuesday","Wednesday","Thursday","Friday"],"opens":"09:00","closes":"19:00"},{"@type":"OpeningHoursSpecification","dayOfWeek":"Saturday","opens":"09:00","closes":"14:00"}],
 "sameAs":["https://yandex.by/maps/org/acg/1771540135/"]}

def faq_ld(faq): return {"@type":"FAQPage","mainEntity":[{"@type":"Question","name":q,"acceptedAnswer":{"@type":"Answer","text":plain(a)}} for q,a in faq]}
def crumbs(name,url): return {"@type":"BreadcrumbList","itemListElement":[{"@type":"ListItem","position":1,"name":"Главная","item":BASE},{"@type":"ListItem","position":2,"name":name,"item":url}]}
def faq_html(faq,title):
    rows=''.join(f'<div class="item{" active" if i==0 else ""}"><div class="visible"><div class="number">{i+1}.</div><div class="question">{q}</div><div class="flag"></div></div><div class="answer">{a}</div></div>\n' for i,(q,a) in enumerate(faq))
    return f'<section class="faq service-faq">\n<h2 class="sec_title">{title}</h2><img class="small_img" src="img/small_car1.png" alt="">\n<div class="container">\n{rows}</div>\n</section>'
def text_block(body): return f'<section class="seo-text"><div class="container">\n{body}\n</div></section>\n' if body else ''
BAR='<div class="mobile-bar"><a href="tel:+375336225222">Позвонить</a><a href="{href}">Оценка по фото</a></div>\n'

def common(s,form_href):
    """Правки, одинаковые для всех страниц."""
    s=s.replace('tel:+375(29)69-69-686','tel:+375336225222').replace('tel:+375(33)62-25-222','tel:+375336225222')
    s=re.sub(r', maximum-scale= ?1"','"',s)
    s=s.replace('<span>Адрес: </span>Адрес: ','<span>Адрес: </span>')
    s=s.replace('alt="car"','alt=""').replace('Sample text','Заявка')
    s=re.sub(r'<h3 class="sec_title">(.*?)</h3>',r'<h2 class="sec_title">\1</h2>',s,flags=re.S)
    s=re.sub(r'<div class="preloader">.*?(?=<link href="https://fonts)','',s,flags=re.S)
    s=s.replace('href="index.html#','href="/#').replace('href="index.html"','href="/"')
    s=s.replace('<link rel="stylesheet" href="css/service-pages.css">','<link rel="stylesheet" href="css/service-pages.css">\n    <link rel="stylesheet" href="css/seo-blocks.css">')
    s=re.sub(r'<option selected disable>.*?</option>','<option selected disabled value="">Выберите услугу (необязательно)</option>',s)
    if 'form-guard' not in s: s=once(s,'<script src="js/libs.min.js">','<script src="js/form-guard.js?v=20261113"></script><script src="js/libs.min.js">')
    s=re.sub(r'<script src="js/common\.js[^"]*"></script>','<script src="js/common.js?v=20261113"></script><script src="js/analytics-events.js"></script>',s)
    return s.replace('</body>',BAR.format(href=form_href)+'</body>')

def meta(s,title=None,desc=None):
    if title:
        s=sub(s,r'<title>.*?</title>',f'<title>{title}</title>')
        for p in ('property="og:title"','name="twitter:title"'): s=sub(s,rf'<meta {p} content="[^"]*">',f'<meta {p} content="{title}">')
    if desc:
        for p in ('name="description"','property="og:description"','name="twitter:description"'): s=sub(s,rf'<meta {p} content="[^"]*">',f'<meta {p} content="{desc}">')
    return s

def home():
    s=(SRC/'index.html').read_text()
    s=once(s,'content="img/soc.png"','content="https://carolino.by/img/soc.png"')
    s=re.sub(r'Пн-Пт с 9:00 до 19:00,\s*Сб-Вс - выходной',HOURS,s)
    s=once(s,' РЕМОНТ АВТО ПОСЛЕ ДТП       ','Ремонт авто после ДТП в Гродно')
    s=once(s,'<h2 class="h2"> Восстанавливаем по страховому полису</h2>','<p class="h2">Кузовной ремонт, геометрия кузова и покраска по страховке и за свой счёт</p>')
    s=once(s,'<form class="form ajax-form" enctype="multipart/form-data"> \n            <input type="text" name="check_val" style="display:none !important;" tabindex="-1" autocomplete="off">\n            <h3 class="h3">заполните форму и','<form id="ocenka" class="form ajax-form" enctype="multipart/form-data"> \n            <input type="text" name="check_val" style="display:none !important;" tabindex="-1" autocomplete="off">\n            <h3 class="h3">заполните форму и')
    s=once(s,'Услуги</h3><img','Услуги по восстановлению автомобиля</h3><img')
    s=once(s,'Работаем со всеми страховыми компаниями(автокаско, обязательное страхование)','Ремонт по страховке: КАСКО и автогражданка')
    s=once(s,'''повреждения животными.
          </p>''','''повреждения животными.
          </p>
          <p><a href="remont-po-strahovke.html"><strong>Как проходит ремонт по страховке: порядок, документы, износ</strong></a></p>
          <p><a href="chto-delat-posle-dtp.html"><strong>Что делать сразу после ДТП</strong></a></p>''')
    for a,b in (('соответвует','соответствует'),('отсветственности','ответственности'),('Завление','Заявление'),('осмота','осмотра'),('штапеле','стапеле'),('а так же','а также')): s=s.replace(a,b)
    s=once(s,'вкладывается в деньги','укладывается в деньги')
    s=once(s,'data-target="popup-container">Хочу так же</button>','data-target="popup-container">Хочу так же</button>\n        <p class="more-cases"><a href="primery-rabot.html">Все примеры работ: повреждения, ремонт, сроки</a></p>')
    for i,brand in enumerate(('Hyundai','Hyundai','Toyota','Toyota','Audi','Audi'),1):
        when=('после','до')[i%2]; s=once(s,f'<img src="img/gallery/{i}.jpg" alt="{when}">',f'<img src="img/gallery/{i}.jpg" alt="{brand} {when} ремонта">')
    dup='<li>Гарантии нет. Мастера не несут ответственности за ремонт.</li>'
    s=sub(s,re.escape(dup)+r'\s*'+re.escape(dup),dup)
    s=once(s,'<div class="sec_title">Организация работ по восстановлению автомобиля после ДТП и получение возмещения за ремонт от страховой компании</div>','<h2 class="sec_title">Порядок действий после ДТП: от оформления до возмещения</h2>')
    # Блок о страховке поднимаем выше списка услуг.
    info=re.search(r'      <section class="info">.*?</section>\n',s,re.S).group(0)
    s=once(s,info,''); s=once(s,'      <div class="anchor" id="services"></div>',info+'      <div class="anchor" id="services"></div>')
    qs=re.findall(r'<div class="question">(.*?)</div>.*?<div class="answer">(.*?)</div>',s,re.S); assert len(qs)==4
    s=once(s,qs[3][0],HOME_FAQ4[0],2); s=s.replace(qs[3][1],HOME_FAQ4[1])
    faq=qs[:3]+[HOME_FAQ4]
    blocks=re.findall(r'<script type="application/ld\+json">.*?</script>',s,re.S); assert len(blocks)==2
    site={"@type":"WebSite","@id":BASE+"#website","url":BASE,"name":"ACG","inLanguage":"ru-BY","publisher":{"@id":BASE+"#autoservice"}}
    s=s.replace(blocks[0],ld({"@context":"https://schema.org","@graph":[BUSINESS,site,faq_ld(faq)]})).replace(blocks[1],'')
    s=common(s,'#ocenka')
    return re.sub(r'(<img src="img/(?:serv|gallery|about)[^>]*?)>',r'\1 loading="lazy">',s)

def service(slug,c):
    s=(SRC/f'{slug}.html').read_text(); url=f'{BASE}{slug}.html'
    s=meta(s,c['title']); s=sub(s,r'<h1 class="pos-name">.*?</h1>',f'<h1 class="pos-name">{c["h1"]}</h1>')
    old,new=c['img']
    s=once(s,f"url('img/serv-new/{old}')",f"url('img/serv-new/{new}')")
    s=once(s,'<link rel="stylesheet" href="css/main.css">',f'<link rel="preload" as="image" href="img/serv-new/{new}" fetchpriority="high">\n    <link rel="stylesheet" href="css/main.css">')
    graph=json.loads(re.search(r'<script type="application/ld\+json">(.*?)</script>',s,re.S).group(1))['@graph']
    svc=[g for g in graph if g['@type']=='Service'][0]; bc=[g for g in graph if g['@type']=='BreadcrumbList'][0]
    s=sub(s,r'<script type="application/ld\+json">.*?</script>',ld({"@context":"https://schema.org","@graph":[BUSINESS,svc,bc,faq_ld(c['faq'])]}))
    s=sub(s,r'<section class="faq service-faq">.*?</section>',text_block(c['body'])+faq_html(c['faq'],'Частые вопросы'))
    s=once(s,'<div class="service-more">','<div class="service-more"><a href="remont-po-strahovke.html">Ремонт по страховке</a><a href="primery-rabot.html">Примеры работ</a>')
    return common(s,'#ocenka').replace('<form class="form ajax-form"','<form id="ocenka" class="form ajax-form"',1)

def new_page(slug,c):
    """Новая страница на каркасе страницы «Геометрия кузова»."""
    s=(SRC/'vosstanovlenie-geometrii-kuzova.html').read_text(); url=f'{BASE}{slug}.html'
    s=meta(s,c['title'],c['desc']).replace(BASE+'vosstanovlenie-geometrii-kuzova.html',url)
    s=sub(s,r'\s*<meta name="keywords"[^>]*>','')
    for p in ('property="og:image"','name="twitter:image"'): s=sub(s,rf'<meta {p} content="[^"]*">',f'<meta {p} content="{BASE}img/soc.png">')
    s=sub(s,r"url\('img/serv-new/[^']*'\)",f"url('img/serv-new/{c['img']}')")
    s=sub(s,r'<h1 class="pos-name">.*?</h1>',f'<h1 class="pos-name">{c["h1"]}</h1>')
    s=sub(s,r'<p class="service-hero__lead">.*?</p>',f'<p class="service-hero__lead">{c["lead"]}</p>')
    s=once(s,'<span>Геометрия кузова</span>',f'<span>{c["crumb"]}</span>')
    s=once(s,'data-pos-name="Восстановление геометрии кузова"',f'data-pos-name="{c["form"]}"')
    s=once(s,'name="pos-name" value="Восстановление геометрии кузова"',f'name="pos-name" value="{c["form"]}"')
    s=once(s,'Узнайте стоимость вытяжки кузова','Пришлите фото повреждений')
    more=re.search(r'<section class="service-section service-section--white">.*?</section>',s,re.S).group(0)
    links=[('remont-po-strahovke','Ремонт по страховке'),('kuzovnoy-remont','Кузовной ремонт'),('vosstanovlenie-geometrii-kuzova','Восстановление геометрии кузова'),('pokraska-avtomobilya','Покраска автомобиля'),('remont-bamperov','Ремонт бамперов'),('primery-rabot','Примеры работ'),('chto-delat-posle-dtp','Что делать после ДТП')]
    more=re.sub(r'<div class="service-more">.*?</div>','<div class="service-more">'+''.join(f'<a href="{a}.html">{t}</a>' for a,t in links if a!=slug)+'</div>',more,flags=re.S)
    faq='<div class="anchor" id="faq"></div>\n'+faq_html(c['faq'],'Частые вопросы') if c['faq'] else ''
    s=sub(s,r'<main>.*?</main>',f'<main>\n{text_block(c["body"])}{faq}\n{more}\n</main>')
    graph=[BUSINESS,crumbs(c['crumb'],url)]
    if c['service']: graph.append({"@type":"Service","@id":url+"#service","name":c['h1'],"serviceType":c['service'],"description":c['desc'],"provider":{"@id":BASE+"#autoservice"},"areaServed":{"@type":"City","name":"Гродно"},"url":url})
    elif c.get('page_type'): graph.append({"@type":c['page_type'],"name":c['h1'],"description":c['desc'],"url":url,"about":{"@id":BASE+"#autoservice"},"image":[BASE+i for i in c['images']]})
    else: graph.append({"@type":"Article","headline":c['h1'],"description":c['desc'],"datePublished":TODAY,"dateModified":TODAY,"inLanguage":"ru","image":BASE+"img/soc.png","author":{"@id":BASE+"#autoservice"},"publisher":{"@id":BASE+"#autoservice"},"mainEntityOfPage":url})
    if c['faq']: graph.append(faq_ld(c['faq']))
    s=sub(s,r'<script type="application/ld\+json">.*?</script>',ld({"@context":"https://schema.org","@graph":graph}))
    return common(s,'#ocenka').replace('<form class="form ajax-form"','<form id="ocenka" class="form ajax-form"',1)

def sitemap():
    rows=''.join(f'  <url><loc>{BASE}{p}</loc><lastmod>{TODAY}</lastmod></url>\n' for p in ['']+[f'{k}.html' for k in (*SERVICES,*NEW)])
    return f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n{rows}</urlset>\n'

pages={'index':home(),**{k:service(k,c) for k,c in SERVICES.items()},**{k:new_page(k,c) for k,c in NEW.items()}}
for k,v in pages.items(): (OUT/f'{k}.html').write_text(v)
(OUT/'sitemap.xml').write_text(sitemap())
print('собрано',len(pages))
