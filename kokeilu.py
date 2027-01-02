import json,re,html,concurrent.futures as cf
import lukijat as L, hae_hinnat as H
KR=r'kärry|karry|karry|trolley|push ?cart|golfwagen|\bcart\b|caddy|vagn'
LIS={'D':['/fi/vaatteet-kengat','/fi/karryt-ja-bagit'],'E':['/fi/kengaet/miehet','/fi/kengaet/naiset','/fi/kaerryt'],'G':['/fi/category/golfkengat/803'],'B':['/mens-golf-shoes','/ladies-golf-shoes','/golf-trolleys','/trolleys'],'L':['/product-category/golf-footwear/mens-footwear/','/product-category/golf-footwear/ladies-footwear/'],'U':['/acatalog/Golf-Shoes.html','/acatalog/Ladies-Golf-Shoes.html','/acatalog/Golf-Trolleys.html'],'N':[],'T':[]}
def hr(x):return sorted({html.unescape(y) for y in re.findall(r'href="([^"]+)"',x)})
def aja(k):
    o=['## '+k]
    try:
        K=L.Kauppa(H.KAUPAT[k][1]);f=H.KAUPAT[k][2]
        if f in(L.shopify,L.gripster,L.woo):
            _,m=(L.shopify if f is L.gripster else f)(K,[])
            for t in m:
                s=' '.join([t['nimi'],t['tagit'],t['tyyppi']])
                if re.search(KR,s,re.I):
                    v=t['v'];on=[x for x in v if x[2]==1];w=on or v
                    if w:b=min(w,key=lambda x:x[0]);o.append('C|'+k+'|'+json.dumps([t['a'],t['merkki'],t['nimi'],t['tyyppi'],t['tagit'][:160],b[0],b[1],int(bool(on)),[x[3] for x in on][:8]],ensure_ascii=False))
        else:
            x=K.lataa(K.osoite+('/fi' if k in'DEG' else '/')) or ''
            o+=['L|'+k+'|'+y for y in hr(x) if re.search(r'k[aä]e?rry|trolley|cart\b',y,re.I)][:25]
            for c in LIS[k]:
                try:x=K.lataa(K.osoite+c) or ''
                except Exception as e:o.append(f'   {c} {e}');continue
                h=hr(x);o.append(f'## {k} {c} {len(x)} linkkejä {len(h)}');o+=['H|'+k+'|'+y[:170] for y in h if not re.search(r'\.(css|js|png|svg|woff2?|jpg|webp|ico)|^#|^mailto|^tel|facebook|instagram|youtube',y)][:260]
            if k in 'NTGB':
                s=K.lataa(K.osoite+'/robots.txt',False) or '';Q=re.findall(r'(?im)^sitemap: *(\S+)',s);n=0;nah=set()
                while Q and n<14:
                    q=Q.pop(0);n+=1
                    if q in nah:continue
                    nah.add(q)
                    try:t=K.lataa(q) or ''
                    except Exception as e:o.append(f'   {q} {e}');continue
                    loc=[html.unescape(y) for y in re.findall(r'<loc>\s*([^<\s]+)',t)];ali=[y for y in loc if re.search(r'\.xml',y)];Q+=[y for y in ali if y not in nah and (k!='G' or 'fi' in y)]
                    o+=['S|'+k+'|'+y for y in loc if re.search(r'keng|kenk|shoe|karry|kärry|trolley|cart',y,re.I) and not('.xml' in y)][:900]
                    o.append(f'   {q} {len(loc)}')
    except Exception as e:o.append(f'   VIRHE {type(e).__name__} {e}')
    return o
with cf.ThreadPoolExecutor(17) as ex:
    for o in ex.map(aja,H.KAUPAT):print('\n'.join(o),flush=True)
