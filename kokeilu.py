import json,re,gzip,urllib.request,concurrent.futures as cf
import lukijat as L, hae_hinnat as H
G=re.compile(r'grip|griff|griffe|lamkin|superstroke|super stroke',re.I)
def lista(k):
    n,o,f,_=H.KAUPAT[k];out=[f'## {k} {n}']
    try:
        K=L.Kauppa(o)
        if f in(L.shopify,L.gripster,L.woo):
            g=L.shopify if f is not L.woo else L.woo
            r,m=g(K,[])
            for t in m:
                if G.search(t['nimi']+' '+t['tyyppi']+' '+t['tagit']+' '+t['a']):out.append('T|'+k+'|'+json.dumps([t['a'],t['merkki'],t['nimi'],t['tyyppi'],t['tagit'][:120],t['v'][:60]],ensure_ascii=False))
            out.append(f'   kaikkiaan {len(m)}')
        else:
            x=K.lataa(o+('/fi' if k in 'DE' else '/')) or ''
            l=sorted({y for y in re.findall(r'href="([^"#]+)"',x) if G.search(y)});out+=['L|'+k+'|'+y for y in l[:80]]
            sm=list(K.rp.site_maps() or [o+'/sitemap.xml']);seen=0;S=set()
            while sm and seen<60:
                u=sm.pop(0);seen+=1
                try:
                    r=urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':L.UA}),timeout=60).read()
                    if r[:2]==b'\x1f\x8b':r=gzip.decompress(r)
                    r=r.decode('utf8','ignore')
                except Exception as e:out.append(f'   kartta {u}: {e}');continue
                loc=[z.strip().replace('&amp;','&') for z in re.findall(r'<loc>(?:<!\[CDATA\[)?(.*?)(?:\]\]>)?</loc>',r,re.S)]
                if '<sitemapindex' in r:sm+=loc
                else:S|={z for z in loc if G.search(z)}
            out.append(f'   karttoja {seen}, grip-osoitteita {len(S)}');out+=['S|'+k+'|'+z for z in sorted(S)[:1200]]
    except Exception as e:out.append(f'   VIRHE {type(e).__name__} {e}')
    return out
with cf.ThreadPoolExecutor(17) as ex:
    for o in ex.map(lista,H.KAUPAT):print('\n'.join(o),flush=True)
