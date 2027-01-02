import json,re,html,concurrent.futures as cf
import lukijat as L, hae_hinnat as H
def aja(k):
    K=L.Kauppa(H.KAUPAT[k][1]);o=['## '+k];S={}
    KAT=['https://www.dormy.com/fi/lisavarusteet/gripit/golfgripit','https://www.dormy.com/fi/lisavarusteet/gripit/putterin-gripit'] if k=='D' else ['https://www.all4golf.com/fi/mailat/tarvikkeet/gripit']
    for c in KAT:
        for s in range(1,8):
            x=(K.lataa(c+(f'?page={s}' if s>1 else '') if k=='D' else c+(f'?p={s}' if s>1 else '')) or '').replace('\\/','/').replace('\\u002F','/')
            n=set(re.findall(r'/fi/lisavarusteet/gripit/[\w-]+/[\w%.-]+-\d{6,}[a-z0-9]*' if k=='D' else r'(?:https://www\.all4golf\.com)?/(?:fi/)?[\w%.-]+-\d{7}\b',x))-set(S)
            o.append(f'   {c[-30:]} s{s} {len(x)} uusia {len(n)}')
            if s==1:
                i=x.find('Golf Pride');o.append('   NÄYTE '+' '.join(x[max(0,i-700):i+900].split()));o.append('   HREF '+' '.join(list(dict.fromkeys(re.findall(r'href="([^"]*)"',x)))[-60:])[:3500])
            if not n:break
            S.update(dict.fromkeys(n))
    o.append(f'   sivuja {len(S)}')
    for u in S:
        y=u if u[:4]=='http' else H.KAUPAT[k][1]+u
        try:t=K.lataa(y)
        except Exception as e:o.append(f'   {y} {e}');continue
        if t is None:continue
        h=re.search(r'<h1[^>]*>(.*?)</h1>',t,re.S);h=' '.join(html.unescape(re.sub('<[^>]+>',' ',h[1])).split()) if h else ''
        o.append('P|'+k+'|'+json.dumps([y,h[:110],L.ld(t)[:12],0],ensure_ascii=False))
    return o
with cf.ThreadPoolExecutor(2) as ex:
    for o in ex.map(aja,'D'):print('\n'.join(o),flush=True)
