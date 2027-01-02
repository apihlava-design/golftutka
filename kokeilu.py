# Tilapäinen: valmistajien julkisten sivukarttojen osoitteet (robots.txt luetaan ja estot kunnioitetaan)
import http.cookiejar,json,html,urllib.request,urllib.robotparser,re,gzip,time,concurrent.futures as cf
UA='GolftutkaBot/1.0 (+https://golftutka.fi)'
B={'TaylorMade':['https://www.taylormadegolf.com'],'Mizuno':['https://mizunogolf.com','https://mizunogolf.com/us','https://mizunogolf.com/eu','https://emea.mizuno.com','https://golf.mizuno.com']}
def get(u,o=None):
    o=o or urllib.request.build_opener(urllib.request.HTTPCookieProcessor(http.cookiejar.CookieJar()))
    r=o.open(urllib.request.Request(u,headers={'User-Agent':UA,'Accept':'*/*'}),timeout=25);d=r.read(30_000_000)
    return gzip.decompress(d) if d[:2]==b'\x1f\x8b' else d
def site(b,s):
    L=[];out=[]
    rp=urllib.robotparser.RobotFileParser()
    try:t=get(s+'/robots.txt').decode('utf8','ignore');rp.parse(t.splitlines())
    except Exception as e:
        if '404' not in str(e):return b,s,[f'robots: {e}'],[]
        t='';rp.parse([])
    sm=re.findall(r'(?im)^sitemap:\s*(\S+)',t) or [s+'/sitemap.xml'];seen=set();L.append(f'kartat {len(sm)}')
    while sm and len(seen)<45:
        u=sm.pop(0)
        if u in seen:continue
        seen.add(u)
        if not rp.can_fetch(UA,u):L.append('estetty '+u);continue
        try:x=get(u).decode('utf8','ignore')
        except Exception as e:L.append(f'{u}: {e}');continue
        l=[y.replace('&amp;','&').strip() for y in re.findall(r'<loc>\s*(?:<!\[CDATA\[)?(.*?)(?:\]\]>)?\s*</loc>',x,re.S)]
        if '<sitemapindex' in x:sm+=[y for y in l if not re.search(r'blog|article|news|image|video|store-loc',y)]
        else:out+=[y for y in l if rp.can_fetch(UA,y)]
        time.sleep(.5)
    return b,s,L,sorted(set(out))
with cf.ThreadPoolExecutor(12) as ex:
    for b,s,L,o in ex.map(lambda a:site(*a),[(b,s) for b in B for s in B[b]]):
        print('##',b,s,len(o),' ; '.join(L)[:500])
        o=[y for y in o if not re.search(r'/(blogs?|news|stories|policies|pages/(?!product)|support|help|careers|apparel|articles?)/|/(de|fr|es|it|ja|ko|zh|nl|sv|da|nb|pt)(-[a-z]{2})?/',y,re.I)]
        for y in o[:6000]:print('U|'+b+'|'+y)

L=sorted(set(json.load(open('vmehd.json')).values()))
def chk(u):
    for i in range(2):
        try:
            o=urllib.request.build_opener(urllib.request.HTTPCookieProcessor(http.cookiejar.CookieJar()))
            r=o.open(urllib.request.Request(u,headers={'User-Agent':UA,'Accept':'text/html'}),timeout=25);d=r.read(3_000_000)
            if d[:2]==b'\x1f\x8b':d=gzip.decompress(d)
            x=d.decode('utf8','ignore');m=re.search(r'<title[^>]*>(.*?)</title>',x,re.S);h=re.search(r'<h1[^>]*>(.*?)</h1>',x,re.S);c=lambda z:' '.join(html.unescape(re.sub('<[^>]+>',' ',z[1])).split())[:110] if z else ''
            return f'V|{u}|{r.status}|{r.geturl()}|{c(m)}|{c(h)}'
        except Exception as e:er=str(e);time.sleep(3)
    return f'V|{u}|VIRHE|{er[:80]}||'
from urllib.parse import urlparse
g={}
for u in L:g.setdefault(urlparse(u).netloc,[]).append(u)
def jono(l):
    o=[]
    for u in l:o.append(chk(u));time.sleep(1)
    return o
with cf.ThreadPoolExecutor(12) as ex:
    for o in ex.map(jono,g.values()):print('\n'.join(o))
