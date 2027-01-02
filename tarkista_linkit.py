#!/usr/bin/env python3
"""Viikoittainen valmistajien linkkien tarkistus (GitHub Actions: linkit.yml).
Lukee linkit index.html:stä, avaa ne rauhallisesti ja kirjoittaa linkit.md:n.
Automaattisen haun estäviä valmistajia ei haeta."""
import re,sys,time,html,http.cookiejar,urllib.request,urllib.error,datetime,concurrent.futures as cf
from urllib.parse import urlparse
UA='GolftutkaBot/1.0 (+https://golftutka.fi)'
ESTO=('taylormadegolf.','titleist.','scottycameron.com','bridgestonegolf.com','canon.fi','pinnaclegolf.com')
t=open('index.html',encoding='utf-8').read()
i=t.index('const VML=');i=t.index('`',i)+1;v=t[i:t.index('`',i)]
L={};h=''
for l in v.split('\n'):
    if l[:1]=='@':h=l[1:];continue
    k,u=l.rsplit('|',1);L.setdefault(h+u.lstrip('*'),[]).append(k.split('|')[2])
m=re.search(r'const VME=\{(.*?)\};',t,re.S)[1]
ETU=set(re.findall(r"'\*?(https?://[^']+)'",m))
for u in ETU:L.setdefault(u,['valmistajan etusivu'])
assert len(L)>300,'linkkejä löytyi liian vähän, sivun rakenne on muuttunut'
pois=[u for u in L if any(e in urlparse(u).netloc for e in ESTO)];hae=[u for u in L if u not in pois]
def chk(u):
    er=''
    for n in range(3):
        try:
            o=urllib.request.build_opener(urllib.request.HTTPCookieProcessor(http.cookiejar.CookieJar()))
            r=o.open(urllib.request.Request(u,headers={'User-Agent':UA,'Accept':'text/html'}),timeout=30);r.read(2000)
            f=urlparse(r.geturl())
            if u not in ETU and len(urlparse(u).path.strip('/').split('/'))>1 and f.path.strip('/').count('/')==0 and not f.query:return 'rikki','ohjautuu etusivulle: '+r.geturl()
            return 'ok',''
        except urllib.error.HTTPError as e:
            if e.code in(404,410):return 'rikki',f'sivua ei löydy ({e.code})'
            er=f'HTTP {e.code}'
            if e.code in(401,403,429):return 'epävarma',er+', valmistaja esti tarkistuksen'
        except Exception as e:er=str(e)[:90]
        time.sleep(5)
    return 'epävarma',er
def jono(l):
    o=[]
    for u in l:o.append((u,*chk(u)));time.sleep(1)
    return o
g={}
for u in hae:g.setdefault(urlparse(u).netloc,[]).append(u)
with cf.ThreadPoolExecutor(12) as ex:R=[x for o in ex.map(jono,g.values()) for x in o]
rikki=[x for x in R if x[1]=='rikki'];ep=[x for x in R if x[1]=='epävarma']
d=datetime.date.today();rivi=lambda x:f"- {', '.join(L[x[0]][:6])}: {x[0]} – {x[2]}"
out=f"# Valmistajien linkit\n\nTarkistettu {d.day}.{d.month}.{d.year}\n\n- Toimii: {len(R)-len(rikki)-len(ep)}\n- Rikki: {len(rikki)}\n- Ei voitu varmistaa: {len(ep)}\n- Ei tarkisteta (valmistaja estää automaattisen haun): {len(pois)}\n"
if rikki:out+='\n## Rikki\n\n'+'\n'.join(map(rivi,rikki))+'\n'
if ep:out+='\n## Ei voitu varmistaa\n\n'+'\n'.join(map(rivi,ep))+'\n'
open('linkit.md','w',encoding='utf-8').write(out);print(out)
