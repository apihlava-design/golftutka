import re,lukijat as L
k=L.Kauppa('https://www.nordicagolf.com');t=k.lataa('https://www.nordicagolf.com/golf-clubs/putters?page=1');print(len(t),t.count('In stock'),t.count('odyssey-trtl-ch-putter'),'page=2' in t)
for s in('odyssey-trtl-ch-putter','In stock','358'):
    for m in list(re.finditer(s,t))[:2]:print('@@',s,re.sub(r'\s+',' ',t[max(0,m.start()-500):m.end()+700]))
g=L.Kauppa('https://golflifeshop.eu')
for u in('cobra-optm-max-k-mrh-driver','taylormade-hi-toe-5-ats-wedge'):
    t=g.lataa('https://golflifeshop.eu/product/'+u+'/');print(u,L.ld(t),re.findall(r'display_price&quot;:([\d.]+)',t)[:4],re.sub(r'<[^>]+>',' ',(re.search(r'<p class="price">.*?</p>',t,re.S)or[''])[0])[:200])
