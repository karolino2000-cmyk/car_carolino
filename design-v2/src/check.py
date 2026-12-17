"""Проверка собранных страниц. Запуск: python3 check.py"""
import re,json,html,pathlib,sys
OUT=pathlib.Path(__file__).resolve().parent.parent/'dist'; bad=0; seen={}
def err(*a):
    global bad; bad+=1; print('ERR',*a)
plain=lambda t:html.unescape(re.sub('<[^>]+>','',t))
pages={p.name:p.read_text() for p in OUT.glob('*.html')}
OLD={'index','kuzovnoy-remont','vosstanovlenie-geometrii-kuzova','pokraska-avtomobilya','remont-bamperov','polirovka-avtomobilya','zamena-lobovogo-stekla'}
for o in OLD:
    if o+'.html' not in pages: err('нет прежнего адреса',o)
ids={n:re.findall(r'\sid="([^"]+)"',s) for n,s in pages.items()}; linked=set()
for n,s in sorted(pages.items()):
    t=re.search('<title>(.*?)</title>',s)[1]; d=re.search('name="description" content="(.*?)"',s)[1]
    for k in (t,d):
        if k in seen: err(n,'дубль',k)
        seen[k]=n
    if s.count('<h1')!=1: err(n,'H1')
    url='https://carolino.by/'+('' if n=='index.html' else n)
    if f'canonical" href="{url}"' not in s or f'og:url" content="{url}"' not in s: err(n,'canonical')
    g=json.loads(re.search(r'ld\+json">(.*?)</script>',s,re.S)[1])['@graph']
    ld=[(q['name'],q['acceptedAnswer']['text']) for f in g if f['@type']=='FAQPage' for q in f['mainEntity']]
    vis=[(a,plain(b)) for a,b in re.findall(r'<summary>(.*?)</summary><p>(.*?)</p>',s,re.S)]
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
    if not {'G-0EE5H21BQ1','109160425'}<=set(re.findall(r'G-0EE5H21BQ1|109160425',s)): err(n,'счётчики')
    print(f'{n:40} T{len(t)} D{len(d)} слов {len(plain(re.sub(r"<script.*?</script>","",s[s.find("<main"):s.find("</main")],flags=re.S)).split())}')
for n in set(pages)-linked: err('нет входящих ссылок',n)
print('ошибок:',bad); sys.exit(bool(bad))
