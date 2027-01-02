import json,subprocess,traceback
from concurrent.futures import ThreadPoolExecutor
import lukijat as L,hae_hinnat as H,uutuudet as U
R=json.loads(subprocess.check_output(['node','rivit.js','index.html']))
def aja(k):
    try:
        K=L.Kauppa(H.KAUPAT[k][1]);f=H.KAUPAT[k][2]
        if k=='E':print('E kartta',len(U.kartta(k,K)))
        if k in U.TUOTE:return [],set(),''
        _,m=f(K,[]);return U.keraa(k,K,m,{})
    except Exception as e:traceback.print_exc();return [],set(),repr(e)
with ThreadPoolExecutor(18) as x:D=dict(zip(H.KAUPAT,x.map(aja,H.KAUPAT)))
u,l=U.kasittele({k:d[0] for k,d in D.items()},R,[],[],set(),'2.1.2027');B={t['u']:t for d in D.values() for t in d[0]}
for r in u:t=B[r['u']];print('L|'+json.dumps([r['k'],r['nimi'],r['c'],r['n'],r['h'],r['p'],r['o'],t['tagit'][:150],t['tyyppi'],[y[3][:40] for y in t['v'] if y[2]==1][:4],r['u']],ensure_ascii=False))
