import json,re,gzip,sys,traceback,lukijat as L,hae_hinnat as H
from concurrent.futures import ThreadPoolExecutor
RE=re.compile(r'garmin|bushnell|shot.?scope|voice.?caddie|blue.?tees|nikon|coolshot|rapsodo|flight.?scope|mevo|full.?swing|track.?man|sky.?trak|foresight|leupold|zeiss|precision.?pro|golf.?buddy|swing.?caddie|range.?finder|laser|et(ä|a)isyys|[-/ ]gps|gps[-/ ]|tutka|launch.?monitor|entfernung|izzo|mileseey|caddy.?talk|tec.?tec|golf.?kello|golf.?watch|golf.?uhr|simulaattor|simulator|sure.?shot|phigolf|square.?golf|sonocaddie|uneekor|optishot|swinglogic|arccos|kamera',re.I)
def smap(k,u,d=0,n=[0]):
    t=k.lataa(u) or ''
    l=re.findall(r'<loc>\s*(?:<!\[CDATA\[)?\s*([^<\]\s]+)',t)
    if '<sitemapindex' in t:
        o=[]
        for x in l[:60]:
            if x.endswith('.gz'): print('gz',x,flush=True);continue
            try:o+=smap(k,x,d+1)
            except Exception as e:print('sm virhe',x,e,flush=True)
        return o
    return l
def aja(a):
    nimi,os,lk,_=H.KAUPAT[a];ulos=[];lisa=''
    try:
        k=L.Kauppa(os)
        if lk in (L.shopify,L.woo):
            if a=='L': # vain lista, hinnat erikseen
                pass
            _,uu=lk(k,[])
            for t in uu:
                if RE.search(' '.join((t['nimi'],t['tagit'],t['tyyppi'],t['a']))):
                    u=os+'/products/'+t['a'] if lk is L.shopify else t['a'];ulos.append(dict(u=u,n=t['nimi'],t=t['tagit'][:200]+'|'+t['tyyppi'],v=t['v']))
            if a=='L':
                for t in ulos:
                    x=k.lataa(t['u']);t['v']=L.ld(x or '')
        else:
            r=k.lataa(os+'/robots.txt') or '';sm=re.findall(r'(?im)^sitemap:\s*(\S+)',r) or [os+'/sitemap.xml'];U=[]
            for s in sm[:10]:
                try:U+=smap(k,s)
                except Exception as e:lisa+=f' {s}:{e}'
            lisa+=f' sitemap {sm[:4]} {len(U)} osoitetta'
            e=t=k.lataa(os+('/fi/' if a in 'EDG' else '/')) or ''
            lisa+=' | valikko: '+' '.join(sorted({x for x in re.findall(r'href="([^"#?]+)"',e) if RE.search(x) or 'elektroniik' in x or 'electronic' in x})[:60])
            U=[u for u in dict.fromkeys(U) if RE.search(u)]
            lisa+=f' | osumia {len(U)}'
            ulos=[dict(u=u) for u in U]
            pr=[x for x in ulos if not(a=='D' and '/fi/' not in x['u']) and not(a=='E' and '/fi/' not in x['u'])][:140]
            if a!='N':
                for x in pr:
                    try:
                        h=k.lataa(x['u']) or '';x['v']=L.ld(h);m=re.search(r'<title>([^<]*)',h);x['n']=m and m[1].strip()
                    except Exception as e2:x['e']=str(e2)
    except Exception as e:lisa+=' VIRHE '+repr(e);traceback.print_exc()
    print(a,nimi,len(ulos),lisa[:1500],flush=True);return a,dict(lisa=lisa,r=ulos)
with ThreadPoolExecutor(13) as x:d=dict(x.map(aja,H.KAUPAT))
json.dump(d,open('raaka.json','w'),ensure_ascii=False)
