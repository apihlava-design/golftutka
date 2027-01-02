import json,re,html,concurrent.futures as cf
import lukijat as L, hae_hinnat as H
U=json.load(open('grip_url.json'));KAT={'D':['https://www.dormy.com/fi/lisavarusteet/gripit/golfgripit','https://www.dormy.com/fi/lisavarusteet/gripit/putterin-gripit','https://www.dormy.com/fi/lisavarusteet/gripit'],'E':['https://www.all4golf.com/fi/mailat/tarvikkeet/gripit'],'G':['https://golfcenter.fi/fi/category/gripit/844']}
def kat(K,k):
    S=set();o=[]
    for c in KAT.get(k,[]):
        for s in range(1,9):
            x=K.lataa(c+(f'?page={s}' if k!='E' else f'?p={s}') if s>1 else c) or ''
            rx={'D':r'href="(/fi/tuotemerkit/[^"/]+/[^"#?]+-\d+[a-z0-9]*)"','E':r'href="(https://www\.all4golf\.com/fi/[^"/?#]+-\d{6,8})"','G':r'href="((?:https://golfcenter\.fi)?/fi/product/[^"#?]+)"'}[k]
            n={html.unescape(y) for y in re.findall(rx,x)};n={y if y[0]=='h' else H.KAUPAT[k][1]+y for y in n}
            o.append(f'   {c} s{s} {len(x)} uusia {len(n-S)}')
            if not n-S:break
            S|=n
    return S,o
def aja(k):
    out=[f'## {k}']
    try:
        K=L.Kauppa(H.KAUPAT[k][1])
        if k=='N':
            T={}
            for s in range(1,40):
                t=K.lataa(f'{K.osoite}/golf-grips?page={s}') or ''
                kk=re.findall(r'"customStockLabel":"([^"]*)","name":"((?:[^"\\\\]|\\\\.)*)"((?:(?!customStockLabel).)*?)"href":"(https://www\.nordicagolf\.com/[^"]+)"',t);n0=len(T)
                for tila,nimi,x,u in kk:
                    e=[float(y) for y in re.findall(r'"currency":"EUR","number":"([\d.]+)"',x)]
                    if e:T[u]=[nimi,e[0],max(e) if max(e)>e[0] else 0,tila]
                if not kk or len(T)==n0:break
            out+=['P|N|'+json.dumps([u]+v,ensure_ascii=False) for u,v in T.items()];out.append(f'   sivuja {s}, tuotteita {len(T)}');return out
        S,o=kat(K,k);out+=o;u=sorted(set(U.get(k,[]))|S);out.append(f'   sivuja {len(u)}')
        for y in u:
            try:t=K.lataa(y)
            except L.Ohita as e:out.append(f'   {y} {e}');break
            except Exception as e:out.append(f'   {y} {e}');continue
            if t is None:continue
            v=L.ld(t);m=re.search(r'data-gb-price-old>([^<]*)</s>(?:(?!data-gb-price>).)*data-gb-price>([^<]+)<|data-gb-price>([^<]+)<',t,re.S)
            h=re.search(r'<h1[^>]*>(.*?)</h1>',t,re.S);h=' '.join(html.unescape(re.sub('<[^>]+>',' ',h[1])).split()) if h else ''
            out.append('P|'+k+'|'+json.dumps([y,h[:110],v[:12],[html.unescape(z) for z in m.groups() if z] if m else 0],ensure_ascii=False))
    except Exception as e:out.append(f'   VIRHE {type(e).__name__} {e}')
    return out
with cf.ThreadPoolExecutor(8) as ex:
    for o in ex.map(aja,'NDEGLBU'):print('\n'.join(o),flush=True)
