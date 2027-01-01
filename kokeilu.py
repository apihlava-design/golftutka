import json,subprocess,collections,time
from concurrent.futures import ThreadPoolExecutor
import lukijat as L
K={'S':L.shopify,'A':L.shopify,'H':L.shopify,'R':L.woo,'P':L.woo,'L':L.woo,'N':L.nordica,**{k:L.tuotesivut for k in 'DTEUGBQ'}}
U=collections.defaultdict(dict)
for x in json.loads(subprocess.check_output(['node','rivit.js','index.html'])):U[x['s']][x['u']]=1
def aja(k):
    a=time.time()
    try:
        u=list(U[k]);q='/'.join(u[0].split('/')[:3]);r,uu=K[k](L.Kauppa(q),u);return k,round(time.time()-a),r,len(uu),[[t['nimi'],t['a'],t['v'][:3]] for t in uu][:400]
    except Exception as e:return k,round(time.time()-a),repr(e),0,[]
with ThreadPoolExecutor(14) as x:T=list(x.map(aja,[k for k in K if k not in 'SAH']))
json.dump({k:dict(s=s,r=r,n=n,uu=uu) for k,s,r,n,uu in T},open('raaka.json','w'),ensure_ascii=False)
for k,s,r,n,_ in T:print(k,s,'s',r if isinstance(r,str) else (len(r),sum(v is None for v in r.values()),sum(v==[] for v in r.values())),n)
