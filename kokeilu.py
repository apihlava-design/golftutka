"""Kertaluonteinen koe: mitkä kaupat sallivat haun ja missä muodossa hinta on."""
import json,re,time,urllib.request,urllib.error,urllib.robotparser
from urllib.parse import urlsplit
from hae_hinnat import UA
def get(u):
    time.sleep(2)
    try:
        with urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':UA,'Accept':'*/*','Accept-Language':'fi,en;q=0.8'}),timeout=40) as v:return v.status,v.geturl(),v.read().decode('utf-8','replace')
    except urllib.error.HTTPError as e:return e.code,u,''
    except Exception as e:return type(e).__name__,u,''
for k,(n,*ux) in json.load(open('kokeilu.json')).items():
    b='{0.scheme}://{0.netloc}'.format(urlsplit(ux[0][0]));st,_,t=get(b+'/robots.txt');rp=urllib.robotparser.RobotFileParser();rp.parse(t.splitlines())
    print(f'\n== {k} {b} tuotteita {n}, robots {st}, tuotesivu sallittu {[rp.can_fetch(UA,x[0]) for x in ux]}, viive {rp.crawl_delay(UA)}')
    a=b+'/wp-json/wc/store/v1/products?per_page=2'
    if rp.can_fetch(UA,a):
        st,_,t=get(a);print('  woo',st,len(t),re.sub(r'\s+',' ',t[:0]))
        if st==200 and t[:1]=='[':
            for q in json.loads(t):print('   ',q.get('slug'),q.get('prices',{}).get('price'),q.get('prices',{}).get('regular_price'),q.get('is_in_stock'),q.get('type'),len(q.get('variations') or []))
    for u,p,o in ux[:3]:
        if not rp.can_fetch(UA,u):continue
        st,v,t=get(u);print('  ',st,len(t),u[-70:],'sivulla',p,o,'' if v==u else '-> '+v[-60:])
        for j in re.findall(r'<script[^>]*ld\+json[^>]*>(.*?)</script>',t,re.S):
            if '"price' in j or 'lowPrice' in j:print('     LD',re.findall(r'"(?:price|lowPrice|highPrice|availability|priceCurrency)"\s*:\s*"?[^",}]+',j)[:8])
        print('     META',re.findall(r'<meta[^>]*(?:price|availability)[^>]*>',t)[:4]);print('     ITEMPROP',[x[:110] for x in re.findall(r'<[^>]*itemprop="(?:price|availability)"[^>]*>',t)[:4]])
        q=str(p).rstrip('0').rstrip('.');print('     hinta tekstissä',[re.sub(r'\s+',' ',t[max(0,m.start()-70):m.end()+25]) for m in re.finditer(r'(?<!\d)'+re.escape(q).replace(r'\.','[.,]')+r'(?!\d)',t)][:3])
