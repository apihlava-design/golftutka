import json,re,html,traceback,lukijat as L,hae_hinnat as H
from concurrent.futures import ThreadPoolExecutor
M=r'pro.?v1|avx|tour.?soft|tru.?feel|velocity|tour.?speed|chrome.?(tour|soft)|supersoft|super.?soft|erc.?soft|warbird|reva|hex.?(tour|diablo)|tp5|tour.?response|distance\+?|soft.?response|speed.?soft|kalea|ad333|z.?star|q.?star|ulti.?soft|soft.?feel|tour.?b.?(x|rx|xs|rxs)|\be12|\be6|e9\b|lady.?precept|duo.?soft|staff.?model|triad|fifty.?elite|50.?elite|\btour.?velocity|pinnacle|\brush\b|vice|volvik|vivid|maxfli|kirkland|rb.?(566|tour|max)|noodle|snell|cut.?(blue|grey)|range.?ball|practice.?ball|golfball|golf.?ball|golfpall|pallo'
RE=re.compile(M,re.I);B=re.compile(r'ball|pallo|boll|/balls|dozen|tusina|dutzend',re.I)
NO=re.compile(r'mail|driver|draiveri|iron|rauta|wedge|putter|hybrid|fairway|vayla|shoe|kenk|shirt|paita|bag|bagi|glove|hanska|cap-|lippis|marker|retriever|kerai|holder|teline|monitor|shaft|grip|takki|housu|belt|towel|headcover|cart|karry|umbrella|sock|hood|vest|skirt|polo|jacket|pants|short',re.I)
def smap(k,u):
    t=k.lataa(u) or '';l=re.findall(r'<loc>\s*(?:<!\[CDATA\[)?\s*([^<\]\s]+)',t)
    if '<sitemapindex' in t:
        o=[]
        for x in l[:60]:
            if x.endswith('.gz'):continue
            try:o+=smap(k,x)
            except Exception as e:print('sm',x,e)
        return o
    return [html.unescape(x) for x in l]
def aja(a):
    nimi,os,lk,_=H.KAUPAT[a];o=[];l=''
    try:
        k=L.Kauppa(os)
        if a=='N':
            for s in('golf-balls','golf-balls/all','balls'):
                n=0
                for i in range(1,8):
                    t=k.lataa(f'{os}/{s}?page={i}') or '';c=re.findall(r'"customStockLabel":"([^"]*)","name":"((?:[^"\\]|\\.)*)"((?:(?!customStockLabel).)*?)"href":"(https://www\.nordicagolf\.com/[^"]+)"',t)
                    for s1,n1,x,u in c:
                        e=[float(y) for y in re.findall(r'"currency":"EUR","number":"([\d.]+)"',x)]
                        if e:o.append(dict(u=u,n=n1,t=s1,v=[[e[0],max(e),1 if s1.startswith('In stock') else 2,'']]));n+=1
                    if not c or f'page={i+1}' not in t:break
                l+=f' {s}:{n}'
            h=k.lataa(os+'/') or '';l+=' '.join(sorted(set(re.findall(r'href="([^"]*ball[^"]*)"',h)))[:20])
        elif lk in(L.shopify,L.woo):
            _,uu=lk(k,[])
            for t in uu:
                s=' '.join((t['nimi'],t['tagit'],t['tyyppi'],t['a']))
                if B.search(s) and not NO.search(t['nimi']):o.append(dict(u=os+'/products/'+t['a'] if lk is L.shopify else t['a'],n=t['nimi'],t=t['tagit'][:150]+'|'+t['tyyppi'],v=t['v']))
        else:
            U=[]
            if a=='E':
                h=k.lataa(os+'/fi/') or '';C=sorted({x for x in re.findall(r'href="([^"#?]+)"',h) if re.search('pallot|baelle|balls',x)});l+=' '.join(C)
                for c in C[:25]:
                    c=c if c[0]!='/' else os+c
                    for i in range(1,8):
                        t=k.lataa(c+(f'?p={i}' if i>1 else '')) or '';n=[x if x[0]!='/' else os+x for x in re.findall(r'href="((?:https://www\.all4golf\.com)?/fi/[^"#?]+-\d{6,7})"',t)];z=[x for x in dict.fromkeys(n) if x not in U]
                        if not z:break
                        U+=z
            else:
                r=k.lataa(os+'/robots.txt') or ''
                for s in (re.findall(r'(?im)^sitemap:\s*(\S+)',r) or [os+'/sitemap.xml'])[:6]:
                    try:U+=smap(k,s)
                    except Exception as e:l+=repr(e)
                l+=f' {len(U)}';U=[u for u in dict.fromkeys(U) if (B.search(u) if a in 'GBU' else RE.search(u.split('/fi/')[-1]) or B.search(u)) and not NO.search(u.split('/')[-1] if a!='G' else u) and not(a=='D' and '/fi/' not in u)]
                if a=='T':U=[u for u in U if '/product/' in u]
            l+=f' | {len(U)}'
            for u in U[:190]:
                try:
                    h=k.lataa(u) or '';m=re.search(r'<title>([^<]*)',h);d=re.search(r'data-gb-price>([^<]+)<',h);s=[re.sub(r'\s+',' ',re.sub('<[^>]+>',' ',y)) for y in re.findall(r'<(?:s|del)\b[^>]*>(.*?)</(?:s|del)>',h,re.S)][:1]
                    o.append(dict(u=u,n=html.unescape(m[1].strip()) if m else '',v=L.ld(h),s=s,d=d and d[1]))
                except Exception as e:l+=' '+str(e)[:40]
    except Exception as e:l+=' VIRHE '+repr(e);traceback.print_exc()
    print(a,nimi,len(o),l[:900],flush=True);return a,o
with ThreadPoolExecutor(13) as x:d=dict(x.map(aja,H.KAUPAT))
json.dump(d,open('raaka.json','w'),ensure_ascii=False)
