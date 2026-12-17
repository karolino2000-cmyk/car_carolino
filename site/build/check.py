"""Проверка собранных страниц: теги, разметка, ссылки, совпадение FAQ."""
import re,json,html,pathlib,sys
OUT=pathlib.Path(__file__).resolve().parent.parent/'upload'; bad=0; titles={}; descs={}
def err(*a):
    global bad; bad+=1; print('ERR',*a)
names={p.name for p in OUT.glob('*.html')}
for p in sorted(OUT.glob('*.html')):
    s=p.read_text(); n=p.name
    t=re.search('<title>(.*?)</title>',s).group(1); d=re.search('name="description" content="(.*?)"',s).group(1)
    if t in titles or d in descs: err(n,'дубль title/description')
    titles[t]=descs[d]=n
    if len(re.findall('<h1',s))!=1: err(n,'H1')
    can=re.search('rel="canonical" href="(.*?)"',s).group(1); want='https://carolino.by/'+('' if n=='index.html' else n)
    if can!=want or f'og:url" content="{want}"' not in s: err(n,'canonical/og:url',can)
    L=re.findall(r'<script type="application/ld\+json">(.*?)</script>',s,re.S); g=[x for l in L for x in json.loads(l)['@graph']]
    q=[x['name'] for f in g if f['@type']=='FAQPage' for x in f['mainEntity']]; a=[x['acceptedAnswer']['text'] for f in g if f['@type']=='FAQPage' for x in f['mainEntity']]
    vq=re.findall(r'class="question">(.*?)</div>',s); va=[html.unescape(re.sub('<[^>]+>','',x)) for x in re.findall(r'class="answer">(.*?)</div>',s,re.S)]
    if q!=vq or a!=va: err(n,'FAQ не совпадает с видимым текстом')
    for h in re.findall(r'href="([^"#:?]+\.html)"',s):
        if h not in names: err(n,'битая ссылка',h)
    ids=re.findall(r'\bid="([^"]+)"',s); dup={i for i in ids if ids.count(i)>1}
    if dup: err(n,'дубли id',dup)
    for h in re.findall(r'href="#([^"]+)"',s):
        if h not in ids: err(n,'нет якоря',h)
    tel=set(re.findall(r'tel:([^"]+)',s))
    if tel-{'+375336225222','140'}: err(n,'телефон',tel)
    for w in ('preloader','Sample text','maximum-scale','69-69-686'):
        if w in s: err(n,'осталось',w)
    body=re.sub(r'<(script|style|noscript)\b.*?</\1>','',s.split('<body',1)[1],flags=re.S)
    print(f"{n:42} T{len(t)} D{len(d)} слов {len(re.sub('<[^>]+>',' ',body).split())} схема {[x['@type'] if isinstance(x['@type'],str) else 'AutoRepair' for x in g]}")
print('ошибок:',bad); sys.exit(bool(bad))
