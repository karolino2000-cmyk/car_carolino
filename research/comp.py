import subprocess,re,html,json,concurrent.futures as cf
U="""https://color-boost.by/remont-posle-dtp-v-grodno-poshagovyi-plan-ot-color-boost
https://color-boost.by/
https://color-boost.by/stapelnye-raboty
https://pokraska-grodno.by/
https://autobogov.by/usligi/remont_po_strahovke/
https://autobogov.by/
https://grodnoauto.by/kuzovnoy-remont
https://help.grodnoauto.by/
https://kuzovgrodno.by/
https://autoferm.by/
https://na-ozerskom.by/uslugi/kuzovnoj-remont/
https://storakov.by/kuzovnoy-remont/stapelnyye-raboty-v-grodno
https://bigcargrodno.by/
https://crashcar.by/
https://krasimgrodno.by/
https://allvadi.by/
https://nexton.vip/grodno/usluga/vosstanovlenie-kitayskogo-avto
https://www.miura.by/vosstanovlenie-avtomobilya-posle-dtp.html
https://drive911.by/vosstanovlenie-avto-posle-dtp
https://drive911.by/remont_posle_dtp
https://100kuzovov.by/
https://100kuzovov.by/chto-delat-posle-dtp/
https://sto-pravda.by/remont-posle-dtp
https://rgb-service.by/vosstanovlenie-posle-dtp
https://favoritauto.by/remont-avto-po-strahovke.html
https://standartkuzov.by/remont-po-strakhovke
https://skymotors.by/uslugi/remont-avto-po-strakhovke
https://kuzov.sto-molodechno.by/strakhovoye-vozmeshcheniye-posle-dtp.php
https://atlantmzapad.by/kuzovnoj-remont-v-breste
https://autolinebrest.by/
https://carolino.by/""".split()
def f(u):
    r=subprocess.run(['curl','-sL','--compressed','-m','40','-A','Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 Chrome/130 Safari/537.36','-w','\n@@%{http_code} %{time_starttransfer} %{size_download}',u],capture_output=True)
    s=r.stdout.decode('utf-8','replace'); s,_,m=s.rpartition('\n@@')
    if re.search(r'charset=["\']?windows-1251',s[:3000],re.I): s=r.stdout.decode('cp1251','replace')
    b=re.sub(r'<(script|style|noscript|svg)\b.*?</\1>|<!--.*?-->',' ',s,flags=re.S|re.I)
    cl=lambda x:re.sub(r'\s+',' ',html.unescape(re.sub('<[^>]+>',' ',x))).strip()
    H=lambda t:[cl(x) for x in re.findall(rf'<{t}\b[^>]*>(.*?)</{t}>',b,re.S|re.I)]
    txt=cl(b.split('<body',1)[-1]); low=txt.lower(); hosts=re.sub('https?://(www.)?','',u).split('/')[0]
    return dict(url=u,meta=m,title=(H('title') or [''])[0] or cl(''.join(re.findall(r'<title[^>]*>(.*?)</title>',s,re.S)[:1])),desc=(re.findall(r'<meta[^>]+name=["\']description["\'][^>]+content=["\'](.*?)["\']',s,re.S|re.I) or [''])[0][:250],h1=H('h1')[:4],h2=H('h2')[:16],h3n=len(H('h3')),words=len(txt.split()),prices=len(re.findall(r'\d+\s*(?:руб|byn|р\.)',low)),types=sorted(set(re.findall(r'"@type"\s*:\s*"(\w+)"',s))),micro=sorted(set(re.findall(r'itemtype="https?://schema.org/(\w+)',s))),form='<form' in s.lower() or 'tilda' in s.lower(),file=bool(re.search(r'type=["\']file',s)),viber='viber' in s.lower(),tg='t.me/' in s,wa='wa.me' in s or 'whatsapp' in s.lower(),reviews='отзыв' in low,beforeafter=bool(re.search(r'до и после|до/после',low)),insur=sum(low.count(k) for k in('страхов','каско','автограждан')),dtp=low.count('дтп'),calc='калькулятор' in low,guar='гаранти' in low,links=len(set(re.findall(r'href=["\'](?:https?://(?:www\.)?'+re.escape(hosts)+r')?(/[^"\'#?]*)',s))),imgs=len(re.findall('<img',s)),text=txt)
with cf.ThreadPoolExecutor(8) as ex: R=list(ex.map(f,U))
json.dump(R,open('competitors.json','w'),ensure_ascii=False,indent=1)
for r in R:
    print('\n#',r['url'],'|',r['meta']); print(' T:',r['title'],'\n D:',r['desc'],'\n H1:',r['h1'],'\n H2:',[h[:70] for h in r['h2']])
    print(' ',{k:r[k] for k in('words','h3n','prices','types','micro','form','file','viber','tg','wa','reviews','beforeafter','insur','dtp','calc','guar','links','imgs')})
