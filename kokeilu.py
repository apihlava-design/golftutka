import json,re,html,concurrent.futures as cf
import lukijat as L, hae_hinnat as H
BAD=re.compile(r'bag\b|bags|cover|junior|cartridge|towel|umbrella|kids|spikes?\b|lace|holder|accessor|battery|charger|seat|brush-trolley|used|\?|guide|brands|range-overview|generation|versus|-or-|bracket|handle|powerpack|maintenance|webbing|wheel-set|miniature|flight|kit|mitt|polo|brake|mount|bottle|sock|wipes|deodor|horn|insole|care|hook|\bcart-(1|lite)|category|strap|page-\d',re.I)
def hr(x):return [html.unescape(y) for y in re.findall(r'href="([^"]+)"',x)]
def lista(K,k,c,rx,sivu='?page='):
    S={}
    for s in range(1,16):
        x=(K.lataa(K.osoite+c+(f'{sivu}{s}' if s>1 else '')) or '')
        n=[y for y in dict.fromkeys(hr(x)) if re.search(rx,y)];n=[y for y in n if y not in S]
        if not n:break
        S.update(dict.fromkeys(n))
    return list(S)
def aja(k):
    o=['## '+k]
    try:
        K=L.Kauppa(H.KAUPAT[k][1]);U=[]
        if k=='N':
            for c in['/golf-clothes-shoes/shoes/mens-shoes','/golf-clothes-shoes/shoes/womens-shoes','/golf-trolleys','/golf-trolleys/electric-golf-trolleys']:
                for s in range(1,12):
                    t=K.lataa(f'{K.osoite}{c}?page={s}') or ''
                    kk=re.findall(r'"customStockLabel":"([^"]*)","name":"((?:[^"\\\\]|\\\\.)*)"((?:(?!customStockLabel).)*?)"href":"(https://www\.nordicagolf\.com/[^"]+)"',t)
                    for tila,n,x,u in kk:
                        e=[float(y) for y in re.findall(r'"currency":"EUR","number":"([\d.]+)"',x)]
                        if e:o.append('P|N|'+json.dumps([u,n,[[e[0],max(e) if max(e)>e[0] else 0,1 if tila.startswith('In stock') else 0 if re.match('Out|Sold',tila) else 2,tila]],0,c],ensure_ascii=False))
                    if not kk or f'page={s+1}' not in t:break
            return o
        if k=='E':
            for c in['/fi/kengaet/miehet','/fi/kengaet/naiset','/fi/kaerryt/manuaaliset','/fi/kaerryt/saehkoekaeyttoeiset']:
                nah=set()
                for s in range(1,26):
                    t=K.lataa(K.osoite+c+(f'?p={s}' if s>1 else '')) or '';n=0
                    for j in re.findall(r'<script[^>]*ld\+json[^>]*>(.*?)</script>',t,re.S):
                        try:d=json.loads(j)
                        except ValueError:continue
                        for q in (d.get('itemListElement') or [] if isinstance(d,dict) else []):
                            i=q.get('item') or {}
                            if isinstance(i,dict) and i.get('@type')=='Product' and i['url'] not in nah:
                                nah.add(i['url']);n+=1;f=i.get('offers') or {};o.append('P|E|'+json.dumps([i['url'],i['name'],[[float(f.get('price') or f.get('lowPrice') or 0),0,L.saat(f.get('availability')),'']],0,c],ensure_ascii=False))
                    if not n:break
                o.append(f'   {c} {len(nah)} s{s}')
            return o
        if k=='D':
            for c in['golfkengat/miesten-kengat','golfkengat/naisten-kengat']:U+=lista(K,k,'/fi/vaatteet-kengat/'+c,r'^/fi/vaatteet-kengat/golfkengat/[\w-]+/[\w%.-]+-\d{5,}')
            for c in['','/golfkarryt','/sahkokarryt']:U+=lista(K,k,'/fi/karryt-ja-bagit/karryt'+c,r'^/fi/karryt-ja-bagit/karryt/[\w-]+/[\w%.-]+-\d{5,}')
        if k=='G':
            for c in['miesten-kengat/846','naisten-kengat/847','tyontokarryt/852','sahkokarryt/853']:U+=[x+'@@'+c[:8] for x in lista(K,k,'/fi/category/'+c,r'/fi/product/')]
        if k=='T':
            for c in['95/miesten-kengat','96/naisten-kengat','98/karryt','99/tyontokarryt','100/sahkokarryt']:U+=[x+'@@'+c[:9] for x in lista(K,k,'/category/'+c,r'/product/\d+')]
        if k=='L':
            for c in['golf-footwear/mens-footwear','golf-footwear/ladies-footwear','golf-trolleys/electric-trolleys','golf-trolleys/push-pull-trolleys']:
                S={}
                for s in range(1,8):
                    x=K.lataa(f'{K.osoite}/product-category/{c}/'+(f'page/{s}/' if s>1 else '')) or ''
                    n=[y for y in dict.fromkeys(hr(x)) if re.search(r'golflifeshop\.eu/product/[^/?]+/$',y) and y not in S]
                    if not n:break
                    S.update(dict.fromkeys(n))
                U+=[x+'@@'+c[:20] for x in S]
        if k=='B':
            t=K.lataa('https://www.golfbrothers.eu/sitemap-products.xml') or ''
            U=[y for y in re.findall(r'<loc>\s*([^<\s]+)',t) if re.search(r'shoe|trolley',y,re.I) and not BAD.search(y)]
        if k=='U':
            S={}
            for c in['Golf-Shoes.html','Golf-Shoes-Page-2.html','Golf-Shoes-Page-3.html','Golf-Shoes-Page-4.html','Golf-Shoes-Page-5.html','Ladies-Golf-Shoes.html','Ladies-Golf-Shoes-Page-2.html','Golf-Trolleys.html','Golf-Trolleys-Page-2.html','Golf-Trolleys-Page-3.html']:
                x=K.lataa(K.osoite+'/acatalog/'+c) or ''
                for y in hr(x):
                    y=y.split('/')[-1]
                    if re.search(r'Golf-Shoes-\w|Trolley-\w|Shoes?-.*\.html|Trolley\.html',y) and not BAD.search(y):S[K.osoite+'/acatalog/'+y]=1
            U=list(S)
        U=list(dict.fromkeys(U));o.append(f'   sivuja {len(U)}');v=0
        for z in U:
            y,_,c=z.partition('@@');y=y if y[:4]=='http' else K.osoite+y
            try:t=K.lataa(y)
            except L.Ohita as e:o.append(f'   {y} {e}');break
            except Exception as e:o.append(f'   {y} {e}');continue
            if t is None:continue
            h=re.search(r'<h1[^>]*>(.*?)</h1>',t,re.S);h=' '.join(html.unescape(re.sub('<[^>]+>',' ',h[1])).split()) if h else ''
            ti=re.search(r'<title[^>]*>(.*?)</title>',t,re.S);ti=' '.join(html.unescape(ti[1]).split())[:110] if ti else ''
            m=re.search(r'data-gb-price-old>([^<]*)</s>(?:(?!data-gb-price>).)*data-gb-price>([^<]+)<|data-gb-price>([^<]+)<',t,re.S)
            o.append('P|'+k+'|'+json.dumps([y,h[:110],[[x[0],x[1],x[2],x[3][-25:]] for x in L.ld(t)[:25]],[html.unescape(w) for w in m.groups() if w] if m else 0,c,ti],ensure_ascii=False))
    except Exception as e:o.append(f'   VIRHE {type(e).__name__} {e}')
    return o
with cf.ThreadPoolExecutor(9) as ex:
    for o in ex.map(aja,'NEDGTLUB'):print('\n'.join(o),flush=True)
