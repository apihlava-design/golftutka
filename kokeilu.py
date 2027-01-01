import json,re,subprocess,lukijat as L,hae_hinnat as H
b=L.Kauppa(H.KAUPAT['B'][1])
for u in ('ping-g440-lst-mens-driver','callaway-apex-ai150-mens-irons-steel','taylormade-qi4d-ls-driver'):
    t=b.lataa('https://www.golfbrothers.eu/'+u)
    print('=====',u,len(t))
    for m in list(re.finditer(r'incl\. VAT|Winter Sale\s*[−-]|WINTER|470|912',t))[:8]:print('--',m.start(),re.sub(r'\s+',' ',t[max(0,m.start()-500):m.end()+120]))
X=json.loads(subprocess.check_output(['node','rivit.js','index.html']))
r=[x for x in X if x['s']=='N']
T,uu=L.nordica(L.Kauppa(H.KAUPAT['N'][1]),list(dict.fromkeys(x['u'] for x in r)))
print(len(T),sum(v is None for v in T.values()),len(uu))
e,rr,n,u2=H.vertaa('N',r,T,uu);print(n)
for a,b in rr.items():print('##',a,len(b));print('\n'.join(b[:40]))
