import json,subprocess,traceback,random
from concurrent.futures import ThreadPoolExecutor
import lukijat as L,hae_hinnat as H,uutuudet as U
R=json.loads(subprocess.check_output(['node','rivit.js','index.html']));random.seed(3)
def aja(k):
    try:
        K=L.Kauppa(H.KAUPAT[k][1]);f=H.KAUPAT[k][2]
        if k not in U.TUOTE:
            _,m=f(K,[]);return (*U.keraa(k,K,m,{}),len(m))
        m=U.kartta(k,K);h={U.tiiviste(u) for u in m}
        hyv=[u for u in m if not U.OHI.search(u)];U_=set(random.sample(hyv,min(14,len(hyv))))
        orig=U.kartta;t=[]
        for u in U_:
            x=U.sivu(k,K,u)
            if x and x['v']:t.append({**x,'u':u,'uusi':True})
        return t,h,f'kartta {len(m)}, kiinnostavia {len(hyv)}',len(m)
    except Exception as e:traceback.print_exc();return [],set(),repr(e),0
with ThreadPoolExecutor(18) as x:D=dict(zip(H.KAUPAT,x.map(aja,H.KAUPAT)))
for k,d in D.items():print('##',k,d[3],len(d[1]),d[2])
M=U.T.Mallisto(R)
for k in U.TUOTE:
    for t in D[k][0]:print('S|',k,t['nimi'][:70],'|',t['tagit'][:60],'|',M.tunnista(k,t['nimi'],t['tagit']),t['v'][0][:3])
u,l=U.kasittele({k:d[0] for k,d in D.items()},R,[],[],set(),'2.1.2027')
for r in u:print('L|'+json.dumps(r,ensure_ascii=False))
for r in l:print('O|'+json.dumps(r,ensure_ascii=False))
json.dump({k:sorted(d[1]) for k,d in D.items()},open('nahdyt_koe.json','w'));print('koko',len(open('nahdyt_koe.json').read()))
