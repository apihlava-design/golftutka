import json,random,re,html,subprocess,lukijat as L,hae_hinnat as H
X=json.loads(subprocess.check_output(['node','rivit.js','index.html']));A=json.load(open('hinnat.json'))['h']
random.seed(20270102);R=[]
for s in H.KAUPAT:
    if s=='N':continue
    r=[x for x in X if x['s']==s and (A.get(s,{}).get(x['u']+('#L' if x['h']=='L' else '')) or [0,0,1])[2]!=0 and x['v']!=0];R+=random.sample(r,2)
def teksti(t):
    t=re.sub(r'(?is)<(script|style|noscript|svg|template)\b.*?</\1>',' ',t);return re.sub(r'\s+',' ',html.unescape(re.sub(r'<[^>]+>',' ',t)))
K={}
def sivu(s,u):
    k=K.setdefault(s,L.Kauppa(H.KAUPAT[s][1]));return teksti(k.lataa(u) or 'EI SIVUA')
def muodot(p):
    e,c=f'{p:.2f}'.split('.');o=set()
    for m in({e,e[:-3]+' '+e[-3:],e[:-3]+'.'+e[-3:],e[:-3]+','+e[-3:]} if len(e)>3 else {e}):
        o|={m+','+c,m+'.'+c}|({m+' €','€'+m,m+'€',m+',-'} if c=='00' else set())
    return o
for x in R:
    a=A.get(x['s'],{}).get(x['u']+('#L' if x['h']=='L' else ''));p=a[0] if a else x['p']
    try:t=sivu(x['s'],x['u'])
    except Exception as e:print('PISTO',x['s'],x['n'],'virhe',e);continue
    f=[m for m in muodot(p) if m in t];q=re.search('|'.join(map(re.escape,f)),t) if f else None
    print('PISTO',x['s'],x['c'],x['n'],p,'OK' if f else 'EI LÖYDY',x['u'],'|',t[max(0,q.start()-60):q.end()+40] if q else ' ; '.join(re.findall(r'.{25}€.{10}',t)[:6]),flush=True)
for l in open('raportti.md',encoding='utf-8'):
    m=re.match(r'- (.*?) \((\w\w).*?\), ([\d.]+) €, (https?://\S+)',l)
    if not m:continue
    s=next(k for k in H.KAUPAT if m[4].startswith(H.KAUPAT[k][1]))
    try:t=sivu(s,m[4])
    except Exception as e:t=str(e)
    i=[z.start() for z in re.finditer(r'(?i)varasto|saatav|toimitusaika|loppu|ei ole|lisää ostoskoriin|tilattavissa|jälkitoim',t)]
    print('VAR',s,m[2],m[1],m[3],m[4],'|',' // '.join(t[max(0,j-60):j+70] for j in i[:9]),flush=True)
