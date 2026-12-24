"""Проверка собранных страниц. Запуск: python3 check.py"""
import re,json,html,pathlib,sys
OUT=pathlib.Path(__file__).resolve().parent.parent/'dist'; bad=0; seen={}
def err(*a):
    global bad; bad+=1; print('ERR',*a)
plain=lambda t:html.unescape(re.sub('<[^>]+>','',t))
VERIFY={'google6b970e7789a6ff8e.html','yandex_f0b99accf344ae1a.html'}
pages={p.name:p.read_text() for p in OUT.glob('*.html') if p.name not in VERIFY}
def types_of(node):
    t=node.get('@type'); return t if isinstance(t,list) else [t] if t else []
def walk(obj):
    if isinstance(obj,dict):
        yield obj
        for v in obj.values(): yield from walk(v)
    elif isinstance(obj,list):
        for v in obj: yield from walk(v)
NEED={'Organization','AutoRepair','LocalBusiness','PostalAddress','GeoCoordinates','OpeningHoursSpecification','ContactPoint','WebSite','WebPage','OfferCatalog','Offer','Service'}
OLD={'index','kuzovnoy-remont','vosstanovlenie-geometrii-kuzova','pokraska-avtomobilya','remont-bamperov','polirovka-avtomobilya','zamena-lobovogo-stekla'}
for o in OLD:
    if o+'.html' not in pages: err('нет прежнего адреса',o)
for verify in VERIFY:
    if not (OUT/verify).exists(): err('нет файла подтверждения',verify)
ids={n:re.findall(r'\sid="([^"]+)"',s) for n,s in pages.items()}; linked=set()
for n,s in sorted(pages.items()):
    t=re.search('<title>(.*?)</title>',s)[1]; d=re.search('name="description" content="(.*?)"',s)[1]
    for k in (t,d):
        if k in seen: err(n,'дубль',k)
        seen[k]=n
    if s.count('<h1')!=1: err(n,'H1')
    url='https://carolino.by/'+('' if n=='index.html' else n)
    if f'canonical" href="{url}"' not in s or f'og:url" content="{url}"' not in s: err(n,'canonical')
    if 'twitter:title' not in s or 'twitter:description' not in s or 'twitter:image' not in s: err(n,'twitter')
    if n=='404.html' and 'noindex' not in s: err(n,'404 должна быть noindex')
    g=json.loads(re.search(r'ld\+json">(.*?)</script>',s,re.S)[1])['@graph']
    found=set(); schema_ids=[]
    for node in walk(g):
        found.update(types_of(node))
        if '@id' in node and set(node)=={'@id'}: continue
        if '@id' in node: schema_ids.append(node['@id'])
        if 'AggregateRating' in types_of(node) or 'Review' in types_of(node): err(n,'запрещённый рейтинг или отзыв в разметке')
    if len(schema_ids)!=len(set(schema_ids)): err(n,'дубль @id',sorted({i for i in schema_ids if schema_ids.count(i)>1}))
    missing=NEED-found
    if missing: err(n,'нет типов',sorted(missing))
    if n!='index.html' and n!='404.html' and 'BreadcrumbList' not in found: err(n,'нет BreadcrumbList')
    if n=='primery-rabot.html' and 'CollectionPage' not in found: err(n,'нет CollectionPage')
    if n=='index.html' and not {'Ремонт и восстановление автомобилей после ДТП в Гродно','Ремонт автомобилей после ДТП по страховке в Гродно'}<={x.get('name') for x in g if 'Service' in types_of(x)}: err(n,'нет двух главных услуг')
    if n=='remont-po-strahovke.html' and 'Service' not in found: err(n,'нет Service')
    if n=='chto-delat-posle-dtp.html' and 'BlogPosting' not in found: err(n,'нет BlogPosting')
    if n.startswith('rabota-') and not {'Article','ImageObject'}<=found: err(n,'нет Article или ImageObject')
    if n=='kuzovnoy-remont.html' and 'UnitPriceSpecification' not in found: err(n,'нет UnitPriceSpecification')
    ld=[(q['name'],q['acceptedAnswer']['text']) for f in g if f['@type']=='FAQPage' for q in f['mainEntity']]
    vis=[(a,plain(b)) for a,b in re.findall(r'<summary>(.*?)</summary><div class="faq__body"><p>(.*?)</p></div>',s,re.S)]
    if ld!=vis: err(n,'FAQ')
    if len(ids[n])!=len(set(ids[n])): err(n,'дубли id')
    for h in re.findall(r'href="([^"]+)"',s):
        if re.match(r'(https?:|tel:|mailto:)',h): continue
        f,_,a=h.partition('#'); f=f.split('?')[0]; target=n if not f else 'index.html' if f in ('/','./') else f
        if target.endswith('.html'):
            if target not in pages: err(n,'ссылка',h); continue
            if target!=n: linked.add(target)
            if a and a not in ids[target]: err(n,'якорь',h)
        elif not (OUT/target).exists(): err(n,'файл',h)
    for f in re.findall(r'src="([^"]+)"',s)+[x.split()[0] for m in re.findall(r'srcset="([^"]+)"',s) for x in m.split(',')]:
        if not f.startswith('http') and not (OUT/f.split('?')[0]).exists(): err(n,'файл',f)
    if set(re.findall(r'tel:([^"]+)',s))-{'+375336225222','140'}: err(n,'телефон')
    if re.search(r'<img(?![^>]*alt=)',s): err(n,'нет alt')
    lv=[int(x) for x in re.findall(r'<h([1-4])',s)]
    if any(b-a>1 for a,b in zip(lv,lv[1:])): err(n,'пропуск уровня заголовка',lv)
    if s.count('<form')!=1 or s.count('data-lead')!=1: err(n,'на странице должна быть одна форма заявки')
    if 'id="repair-estimate"' not in s: err(n,'нет блока оценки ремонта')
    if '#ocenka' in s or 'class="quick"' in s: err(n,'осталась старая форма или якорь')
    if not {'G-0EE5H21BQ1','109160425'}<=set(re.findall(r'G-0EE5H21BQ1|109160425',s)): err(n,'счётчики')
    print(f'{n:40} T{len(t)} D{len(d)} слов {len(plain(re.sub(r"<script.*?</script>","",s[s.find("<main"):s.find("</main")],flags=re.S)).split())}')
for n in set(pages)-linked-{'404.html','index.html'}: err('нет входящих ссылок',n)
for need in ('robots.txt','sitemap.xml','llms.txt','.htaccess','404.html','mail.php','lead-guard.php','form-token.php',*VERIFY):
    if not (OUT/need).exists(): err('нет файла',need)
robots=(OUT/'robots.txt').read_text(); sitemap=(OUT/'sitemap.xml').read_text(); ht=(OUT/'.htaccess').read_text(); llms=(OUT/'llms.txt').read_text()
if '404.html' in sitemap: err('404 в sitemap')
if sitemap.count('<loc>')!=13: err('в sitemap должно быть 13 адресов',sitemap.count('<loc>'))
for bot in ('GPTBot','Google-Extended','CCBot','ClaudeBot'):
    if f'User-agent: {bot}' not in robots: err('robots не отделяет',bot)
for bot in ('Googlebot','OAI-SearchBot','PerplexityBot','YandexBot','Bingbot','YandexAdditionalBot'):
    if f'User-agent: {bot}' in robots: err('отдельная группа может отключить общие правила',bot)
if 'Disallow: /mail.php' not in robots or 'Sitemap: https://carolino.by/sitemap.xml' not in robots: err('robots без служебных запретов или sitemap')
if 'ErrorDocument 404 /404.html' not in ht or 'carolino.by' not in ht: err('htaccess')
if 'Ремонт авто по страховке' not in llms or 'Каролино' not in llms: err('llms.txt')
if 'Сб 9' in llms or '80 BYN' in llms or 'Автосервис ACG (ООО «АЦГ»)' not in llms: err('llms: название, стекло или график')
for n,s in pages.items():
    if 'Сб 9:00–14:00' in s or 'субботу с 9:00 до 14:00' in s: err(n,'старый график субботы')
    if '"Saturday"' in s: err(n,'суббота осталась в Schema.org')
    if 'Автосервис ACG (ООО «АЦГ»)' not in s: err(n,'нет единого названия')
if 'от 110 BYN' not in pages['index.html'] or 'от 110 BYN' not in pages['zamena-lobovogo-stekla.html']: err('стекло не от 110 BYN')
if 'Сб–Вс' not in pages['index.html']: err('контакты без выходных')
print('ошибок:',bad); sys.exit(bool(bad))
