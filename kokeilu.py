import json,re,html,concurrent.futures as cf
import lukijat as L, hae_hinnat as H
def aja(k):
    o=['## '+k]
    try:
        K=L.Kauppa(H.KAUPAT[k][1]);f=H.KAUPAT[k][2]
        if f in(L.shopify,L.gripster,L.woo):
            g=L.shopify if f is L.gripster else f
            _,m=g(K,[])
            n=0
            for t in m:
                s=' '.join([t['nimi'],t['tagit'],t['tyyppi']])
                if re.search(r'keng|kenkä|shoe|schuh|boa\b|spikeless',s,re.I):
                    n+=1;v=t['v'];on=[x for x in v if x[2]==1];w=on or v
                    if not w:continue
                    b=min(w,key=lambda x:x[0]);o.append('T|'+k+'|'+json.dumps([t['a'],t['merkki'],t['nimi'],t['tyyppi'],t['tagit'][:220],b[0],b[1],int(bool(on)),[x[3] for x in on][:14]],ensure_ascii=False))
            o.append(f'   kenkiä {n}/{len(m)}')
        else:
            x=K.lataa(K.osoite+('/fi' if k in'DEG' else '/')) or ''
            u=sorted({html.unescape(y) for y in re.findall(r'href="([^"]+)"',x) if re.search(r'keng|kenk|shoe|footwear|jalkine',y,re.I)})
            o+=['L|'+k+'|'+y for y in u[:90]]
            s=K.lataa(K.osoite+'/robots.txt',False) or '';o.append('   sitemap '+' '.join(re.findall(r'(?im)^sitemap: *(\S+)',s)))
    except Exception as e:o.append(f'   VIRHE {type(e).__name__} {e}')
    return o
with cf.ThreadPoolExecutor(17) as ex:
    for o in ex.map(aja,H.KAUPAT):print('\n'.join(o),flush=True)
