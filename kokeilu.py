import json,re,traceback,lukijat as L,hae_hinnat as H
from concurrent.futures import ThreadPoolExecutor
def nk(k,s):
    o=[]
    for i in range(1,8):
        t=k.lataa(f'{k.osoite}/{s}?page={i}') or ''
        c=re.findall(r'"customStockLabel":"([^"]*)","name":"((?:[^"\\]|\\.)*)"((?:(?!customStockLabel).)*?)"href":"(https://www\.nordicagolf\.com/[^"]+)"',t)
        for a,n,x,u in c:
            e=[float(y) for y in re.findall(r'"currency":"EUR","number":"([\d.]+)"',x)];o.append(dict(u=u,n=n,s=a,e=e))
        if not c or f'page={i+1}' not in t:break
    return o
def aja(a):
    o=[];l=''
    try:
        k=L.Kauppa(H.KAUPAT[a][1])
        if a=='N':
            for s in('gps-tech/gps-watches','gps-tech/rangefinders','gps-tech/gps-systems','indoor-golf/launch-monitors','gps-tech/golf-simulators','gps-tech'):
                try:x=nk(k,s)
                except Exception as e:x=[];l+=repr(e)
                l+=f' {s}:{len(x)}';o+=x
        if a=='E':
            U=[]
            m=k.lataa(k.osoite+'/fi/') or '';C=sorted({x for x in re.findall(r'href="([^"#?]+)"',m) if '/tekniikka' in x});l+=' '.join(C)
            for c in C:
                c=c if c[0]!='/' else k.osoite+c
                for i in range(1,5):
                    t=k.lataa(c+(f'?p={i}' if i>1 else '')) or '';n=[x for x in re.findall(r'href="((?:https://www\.all4golf\.com)?/fi/[^"#?]+-\d{6,7})"',t)]
                    n=[x if x[0]!='/' else k.osoite+x for x in n];z=[x for x in dict.fromkeys(n) if x not in U]
                    if not z:break
                    U+=z
            l+=f' | {len(U)}'
            for u in U[:150]:
                h=k.lataa(u) or '';t=re.search(r'<title>([^<]*)',h);o.append(dict(u=u,n=t and t[1].strip(),v=L.ld(h)))
        if a=='U':
            U=[]
            
            for c in('Golf-GPS-Watches','Golf-Handheld-GPS','Golf-Launch-Monitors','Golf-Rangefinders','Golf-GPS-And-Rangefinders'):
                h=k.lataa(f'{k.osoite}/acatalog/{c}.html') or '';x=[H.L.html.unescape(y) for y in re.findall(r'href="([^"?]+?(?:\.|&#46;)html)"',h)];l+=f' {c}:{len(x)}'
                U+=[y for y in x if re.search(r'Rangefinder|GPS|Watch|Launch|Monitor|Laser|Garmin|Shot-Scope|Rapsodo|Bushnell|Blue-Tees',y)]
            U=[('https://www.clubhousegolf.co.uk/'+(x.lstrip('/') if 'acatalog' in x else 'acatalog/'+x.lstrip('/'))) if not x.startswith('http') else x for x in dict.fromkeys(U)];l+=f' | {len(U)}'
            U=[u for u in U if not re.search('And-Rangefinders|Trolle|Golf-Rangefinders.html|Golf-Launch-Monitors.html|Handheld-GPS.html|Golf-GPS-Watches.html|Golf-Golf|Bag|Holder',u)]
            for u in U[:170]:
                h=k.lataa(u) or '';t=re.search(r'<title>([^<]*)',h);o.append(dict(u=u,n=t and t[1].strip(),v=L.ld(h)))
            l+=' ESIM '+' '.join(re.findall(r'<script[^>]*ld\+json[^>]*>.*?</script>',h,re.S))[:1500]
        if a in 'BGTD':
            R=json.load(open('raaka.json'))[a]['r'];n=0
            for x in [y for y in R if y.get('v')]:
                if a=='D' and not re.search('approach|nikon|blue-tees|mileseey|bushnell|shot-scope|square|rapsodo|recon',x['u']):continue
                h=k.lataa(x['u']) or ''
                e=[re.sub(r'\s+',' ',re.sub('<[^>]+>',' ',y)) for y in re.findall(r'<(?:s|del)\b[^>]*>(.*?)</(?:s|del)>',h,re.S)][:4]
                q=sorted(set(re.findall(r'"(?:original|regular|old|list|before|recommended|rrp|ordinary)\w*Price"\s*:\s*\{?[^,}]{0,40}',h,re.I)))[:4]
                o.append(dict(u=x['u'],s=e,q=q))
    except Exception as e:l+=' VIRHE '+repr(e);traceback.print_exc()
    print(a,len(o),l[:2600],flush=True);return a,o
with ThreadPoolExecutor(8) as x:d=dict(x.map(aja,'U'))
q=json.load(open('raaka.json'));q['2'].update(d);json.dump(q,open('raaka.json','w'),ensure_ascii=False)
