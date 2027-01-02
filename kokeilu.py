import json,re,html,lukijat as L
k=L.Kauppa('https://www.golfin.fi')
_,T=L.shopify.__wrapped__(k,[]) if hasattr(L.shopify,'__wrapped__') else L.shopify(k,[])
print('MAARA',len(T))
for t in T: print('T|'+json.dumps([t['a'],t['nimi'],t['merkki'],t['tyyppi'],t['tagit'],t['v']],ensure_ascii=False))
x=k.lataa('https://www.golfin.fi/policies/shipping-policy') or ''
print('TOIMITUS',re.sub(r'\s+',' ',html.unescape(re.sub('<[^>]+>',' ',x[x.find('shopify-policy__body'):]))[:2500]))
