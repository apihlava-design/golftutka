import json,re,html,lukijat as L
p=lambda x:re.sub(r'\s+',' ',html.unescape(re.sub('<[^>]+>',' ',re.sub(r'(?s)<(style|script|svg).*?</\1>','',x or '')))).strip()
o='https://customclubs.fi';k=L.Kauppa(o,2)
def lista(c):
    x=k.lataa(o+f'/fi/golfmailat/{c}/') or '';T=p(x)
    U=sorted(set(re.findall(r'href="(/fi/golfmailat/[^"?#]+/[^"?#/]+/?)"',x)))
    print('KAT',c,len(x),len(U),set(re.findall(r'href="([^"]*(?:page|sivu|offset)[^"]*)"',x)) or '');return x,U
for c in('mailat-varastossa','draiverit','wedget'):
    x,U=lista(c);print('U',U[:200])
    i=x.find(U[5]) if len(U)>5 else 0;print('HTML',repr(x[max(0,i-300):i+1800]))
    print('T',p(x)[1800:4200])
    if U:
        u=[a for a in U if a.count('/')>=5][-1:]or U[-1:];y=k.lataa(o+u[0]) or '';print('TUOTE',u,len(y));print('LD',[z[:900] for z in re.findall(r'<script[^>]*ld\+json[^>]*>(.*?)</script>',y,re.S)[:3]]);print('OFF',L.ld(y)[:8]);print('TT',p(y)[1500:5500])
x=k.lataa(o+'/');A=[(a,p(b)) for a,b in re.findall(r'<a[^>]*href="([^"]+)"[^>]*>(.*?)</a>',x,re.S) if re.search(r'(?i)toimitusehd|faq|yleisi',b)];print('EHDOT',A)
for a in {a for a,_ in A}:
    y=p(k.lataa(a if a.startswith('http') else o+a));print('EHTO',a,' ... '.join(y[max(0,m.start()-150):m.start()+300] for m in list(re.finditer(r'(?i)toimitusk|shipping c|freight|rahti|toimitusmaks|€',y))[:8]))
