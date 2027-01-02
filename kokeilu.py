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
J=http.cookiejar.CookieJar();OP=urllib.request.build_opener(urllib.request.HTTPCookieProcessor(J))
T='https://www.taylormadegolf.com'
for p in ['/home/?lang=en_US','/sitemap_index.xml','/drivers/?lang=en_US','/fairways/?lang=en_US','/taylormade-rescues/?lang=en_US','/irons/?lang=en_US','/wedges/?lang=en_US','/putters/?lang=en_US','/spider-page/?lang=en_US','/balls/?lang=en_US','/taylormade-ladies/?lang=en_US','/taylormade-clubs/?lang=en_US']:
    try:
        x=get(T+p,OP).decode('utf8','ignore');q=sorted({y.split('?')[0] for y in re.findall(r'(?:href="|<loc>)([^"<]*/[A-Z][\w%.-]+/(?:DW|[A-Z0-9-]{4,})[^"<]*?\.html)',x)})
        print('##T',p,len(x),len(q),x[:120].replace('\n',' ') if not q else '')
        for y in q:print('U|TaylorMade|'+(y if y.startswith('http') else T+y)+'|'+p.split('/')[1])
        for y in re.findall(r'<loc>(.*?)</loc>',x)[:20]:print('LOC',y)
    except Exception as e:print('##T',p,e)
    time.sleep(1)
if 1:raise SystemExit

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
