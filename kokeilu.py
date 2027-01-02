import json,re,html,lukijat as L
p=lambda x:re.sub(r'\s+',' ',html.unescape(re.sub('<[^>]+>',' ',re.sub(r'(?s)<(style|script|svg).*?</\1>','',x or '')))).strip()
o='https://customclubs.fi';k=L.Kauppa(o,2)
print('ROBOTS',repr((k.lataa(o+'/robots.txt',False) or '')[:600]))
t=k.lataa(o+'/');A=sorted(set(re.findall(r'href="(/[^"#?]*)"',t)));print('LINKIT',[a for a in A if a.count('/')<=3][:150])
i=t.find('VARASTOSSA');print('VAR',repr(t[i-400:i+60]))
for u in('/fi/draiverit/','/fi/faq/','/fi/shipping/','/fi/terms/','/contact/'):
    try: x=k.lataa(o+u)
    except Exception as e: print('VIRHE',u,repr(e));continue
    print('SIVU',u,len(x or ''),p(x)[:200])
    if x and u=='/fi/draiverit/':
        L1=sorted(set(re.findall(r'href="(/fi/draiverit/[^"?#]+)"',x)));print('TUOTTEET',len(L1),L1[:60]);print('SIVUTUS',set(re.findall(r'href="([^"]*page[^"]*)"',x)))
        print('TEKSTI',p(x)[3000:6500])
        y=k.lataa(o+L1[0]);print('LD',re.findall(r'<script[^>]*ld\+json[^>]*>(.*?)</script>',y,re.S)[:3]);print('OFF',L.ld(y)[:10]);print('TTEKSTI',p(y)[1200:6500])
x=k.lataa(o+'/sitemap.xml');print('SM',repr((x or '')[:600]))
for m in re.finditer(r'(?i)shipping|toimitus|deliver',p(t)): print('T~',p(t)[max(0,m.start()-100):m.start()+200])
