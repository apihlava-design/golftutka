import json,re,html,lukijat as L,urllib.request,sys
p=lambda x:re.sub(r'\s+',' ',html.unescape(re.sub('<[^>]+>',' ',re.sub(r'(?s)<(style|script).*?</\1>','',x or '')))).strip()
def kaikki(k,polku):
    r=[]
    for s in range(1,15):
        e=json.loads(k.lataa(f'{k.osoite}{polku}/products.json?limit=250&page={s}') or '{"products":[]}')['products']; r+=e
        if not e: break
    return r
k=L.Kauppa('https://gripster.fi',1.5)
U={h:{q['handle'] for q in kaikki(k,'/collections/'+h)} for h in ('kaytetyt-mailat-1','demomailojen-poisto','uudet-mailat-1')}
T=kaikki(k,''); print('MAARA',len(T),{a:len(b) for a,b in U.items()})
for q in T:
    if q['handle'] in U['kaytetyt-mailat-1']: continue
    print('T|'+json.dumps([q['handle'],q['title'],q['vendor'],q['product_type'],q['tags'],[a for a in U if q['handle'] in U[a]],[[float(v['price']),float(v['compare_at_price'] or 0),int(v['available']),v['title']] for v in q['variants']],p(q['body_html'])[:260]],ensure_ascii=False))
for u in ('https://birdieman.fi','https://www.birdieman.fi','https://vilicustomgolf.fi','https://www.vilicustomgolf.fi'):
    for polku in ('/robots.txt','/','/products.json?limit=3','/wp-json/wc/store/v1/products?per_page=3','/sitemap.xml'):
        try:
            r=urllib.request.urlopen(urllib.request.Request(u+polku,headers={'User-Agent':L.UA}),timeout=40);t=r.read().decode('utf-8','replace');print('S|',u+polku,r.status,r.url,len(t),repr(t[:500]))
            if polku=='/': print('L|',sorted(set(re.findall(r'href="([^"#]+)"',t)))[:150]); print('GEN|',re.findall(r'<meta[^>]*generator[^>]*>',t),[x for x in('mycashflow','woocommerce','shopify','vilkas','magento','prestashop','wix','squarespace') if x in t.lower()]); print('P|',p(t)[:1500])
        except Exception as e: print('S|',u+polku,repr(e))
