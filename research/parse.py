import re,sys,html,glob,json
for f in sorted(glob.glob('*.html')):
    s=open(f,encoding='utf-8',errors='replace').read()
    print('\n=====',f)
    g=lambda r:[re.sub(r'\s+',' ',re.sub('<[^>]+>',' ',x)).strip() for x in re.findall(r,s,re.S|re.I)]
    print('TITLE',g(r'<title>(.*?)</title>')); print('DESC',re.findall(r'name="description" content="([^"]*)',s)); print('CANON',re.findall(r'rel="canonical" href="([^"]*)',s))
    b=re.sub(r'<(script|style|noscript)\b.*?</\1>|<!--.*?-->',' ',s,flags=re.S|re.I)
    for t,x in re.findall(r'<(h[1-6])\b[^>]*>(.*?)</\1>',b,re.S|re.I): print(' ',t,re.sub(r'\s+',' ',re.sub('<[^>]+>',' ',x)).strip())
    txt=html.unescape(re.sub(r'\s+',' ',re.sub('<[^>]+>',' ',b.split('<body',1)[-1])))
    print('WORDS',len(txt.split())); print('TEXT',txt[:9000] if f=='home.html' else txt[:4500])
    print('JSONLD',re.findall(r'<script[^>]*ld\+json[^>]*>(.*?)</script>',s,re.S))
    im=re.findall(r'<img[^>]*>',s); print('IMG',len(im),'noalt',sum('alt=' not in i or 'alt=""' in i for i in im),'lazy',sum('loading=' in i for i in im)); print(im[:60])
    print('SCRIPTS',re.findall(r'<script[^>]*src="([^"]*)',s)); print('FORMS',re.findall(r'<(?:form|input|select|textarea)[^>]*>',s))
    print('ANALYTICS',sorted(set(re.findall(r'(?:UA-[\d-]+|G-[A-Z0-9]{6,}|GTM-\w+|ym\(\d+|mc\.yandex[^"\' ]*)',s))))
