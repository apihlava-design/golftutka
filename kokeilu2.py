import json,re,html
import lukijat as L
K=L.Kauppa('https://www.golftiimi.fi')
print((K.lataa('https://www.golftiimi.fi/robots.txt',False) or '')[:800])
for u in ['https://www.golftiimi.fi/tilaus-ja-sopimusehdot/']:
    t=K.lataa(u) or '';t=re.sub(r'<(script|style).*?</\1>','',t,flags=re.S);print('EHDOT',' '.join(html.unescape(re.sub('<[^>]+>',' ',t)).split())[:9000])
try:
    r,m=L.woo(K,[])
    for t in m:print('T|'+json.dumps([t['a'],t['nimi'],t['tagit'],t['v']],ensure_ascii=False))
except Exception as e:print('VIRHE',type(e).__name__,e)
