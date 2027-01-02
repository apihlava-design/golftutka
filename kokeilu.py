import json,re,html,lukijat as L
p=lambda x:re.sub(r'\s+',' ',html.unescape(re.sub('<[^>]+>',' ',x or ''))).strip()
def kaikki(k,polku):
    r=[]
    for s in range(1,12):
        e=json.loads(k.lataa(f'{k.osoite}{polku}/products.json?limit=250&page={s}') or '{"products":[]}')['products']; r+=e
        if len(e)<250: break
    return r
k=L.Kauppa('https://gripster.fi')
T=kaikki(k,''); print('MAARA',len(T))
C=json.loads(k.lataa(k.osoite+'/collections.json?limit=250'))['collections']
print('KOKOELMAT',[(c['handle'],c['products_count']) for c in C])
J={}
for c in C:
    if c['products_count'] and c['handle'] not in('all','frontpage'):
        for q in kaikki(k,'/collections/'+c['handle']): J.setdefault(q['handle'],[]).append(c['handle'])
for q in T: print('T|'+json.dumps([q['handle'],q['title'],q['vendor'],q['product_type'],q['tags'],J.get(q['handle'],[]),[[float(v['price']),float(v['compare_at_price'] or 0),int(v['available']),v['title']] for v in q['variants']],p(q['body_html'])[:260]],ensure_ascii=False))
x=k.lataa(k.osoite+'/policies/shipping-policy') or ''; i=x.find('shopify-policy__body'); print('TOIMITUS',p(x[i:])[:2000])
g=L.Kauppa('https://www.golfin.fi')
for q in kaikki(g,''):
    if q['product_type'] in 'Draiverit,Rautamailat,Väyläpuut,Mallet Putterit,Wedget,Hybridit,Putterit,Blade Putterit,Mid-Mallet Putterit,Utility'.split(',') and any(v['available'] for v in q['variants']): print('G|'+json.dumps([q['handle'],p(q['body_html'])[:420]],ensure_ascii=False))
