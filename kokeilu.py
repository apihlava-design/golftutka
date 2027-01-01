import json,re,html,lukijat as L
k=L.Kauppa('https://golfplus.fi')
for s in 'callaway-cb12-wedge cobra-ds-adapt-max-k-draiveri cobra-ds-adapt-x-draiveri cobra-vintage-nova-putteri cobra-stingray-vintage-putteri'.split():
    t=k.lataa(f'https://golfplus.fi/tuote/{s}/') or '';m=re.search(r'data-product_variations="([^"]*)"',t)
    v=json.loads(html.unescape(m[1])) if m else []
    print('P',s,[(list(x['attributes'].values()),x['display_price'],x['is_in_stock'],x.get('backorders_allowed'),re.sub('<[^>]+>','',x['availability_html']).strip()) for x in v] if v else re.findall(r'class="stock[^>]*>[^<]*',t),flush=True)
k=L.Kauppa('https://sippulaproshop.fi')
print('S',[(v['title'],v['price'],v['available']) for v in json.loads(k.lataa('https://sippulaproshop.fi/products/cobra-king-tour-miesten-rautamailat-5-p.js'))['variants']])
k=L.Kauppa('https://www.clubhousegolf.co.uk')
for u in('Cobra-Premium-Milled-Mallet-Golf-Putter','TaylorMade-TP-Black-Palisades-3-Small-Slant-Golf-Putter','Callaway-Paradym-Ai-Smoke-MAX-Golf-Driver-Left-Handed'):
    t=k.lataa(f'https://www.clubhousegolf.co.uk/acatalog/{u}.html') or 'EI';t2=html.unescape(t);print('U',u,len(t),L.ld(t),[re.sub(r'\s+',' ',x) for x in re.findall(r'.{70}(?:114\.99|174\.99|379\.99).{30}',t2)[:5]])
