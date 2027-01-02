import json,re,html,subprocess,threading,lukijat as L
from hae_hinnat import KAUPAT
D=json.loads(subprocess.run(['node','rivit.js','index.html'],capture_output=True,text=True,check=True).stdout)
if isinstance(D,dict): D=[dict(x,s=s) for s,v in D.items() for x in v]
p=lambda x:re.sub(r'\s+',' ',html.unescape(re.sub('<[^>]+>',' ',x or ''))).strip()
def aja(s):
    U={}
    for x in D:
        if x['s']==s and (s=='G' or x['c'] in('pa','em','gp','lm')): U.setdefault(x['u'],x)
    try:
        k=L.Kauppa(KAUPAT[s][1],1.5)
        for u,x in U.items():
            try: t=k.lataa(u) or ''
            except ConnectionError as e: print('VIRHE|',s,u,flush=True);continue
            ti=p((re.search(r'(?s)<title[^>]*>(.*?)</title>',t) or [0,''])[1])[:110];h=p((re.search(r'(?s)<h1[^>]*>(.*?)</h1>',t) or [0,''])[1])[:90]
            k2=re.findall(r'"category"\s*:\s*"([^"]{2,90})"',t)[:1];mu=p(' > '.join(re.findall(r'"@type":\s*"ListItem".{0,160}?"name":\s*"([^"]+)"',t,re.S)[:6]))[:120]
            print('R|'+json.dumps([s,x['c'],x['n'],ti,h,k2,mu,u],ensure_ascii=False),flush=True)
    except Exception as e: print('VIRHE|',s,repr(e),flush=True)
T=[threading.Thread(target=aja,args=(s,)) for s in KAUPAT]
[t.start() for t in T];[t.join() for t in T]
k=L.Kauppa('https://golfcenter.fi',1.5)
t=k.lataa('https://golfcenter.fi/fi/product/wilson-triad-25-valkoinen/137949')
K=sorted({u for u in re.findall(r'href="([^"]+)"',t) if re.search('pallo|ball|category|tuotteet',u)});print('GL|',K[:40])
for u in K[:12]:
    u=u if u.startswith('http') else 'https://golfcenter.fi'+u
    try: z=k.lataa(u) or ''
    except Exception as e: print('GV|',u,repr(e));continue
    print('GW|',u,sorted(set(re.findall(r'href="([^"]*staff-model[^"]*)"',z))))
for u in('/fi/search?q=wilson+staff+model','/sitemap.xml'):
    try: z=k.lataa('https://golfcenter.fi'+u) or '';print('GS|',u,len(z),sorted(set(re.findall(r'[^"<>\s]*staff-model[^"<>\s]*',z)))[:60],re.findall(r'<loc>([^<]+sitemap[^<]*)',z)[:20])
    except Exception as e: print('GS|',u,repr(e))
