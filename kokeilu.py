import re,lukijat as L,hae_hinnat as H,uutuudet as U
K=L.Kauppa(H.KAUPAT['E'][1]);r=K.lataa(K.osoite+'/robots.txt',False);print('\n'.join(x for x in r.splitlines() if 'itemap' in x and '/f' in x))
for q in ['https://api.all4golf.com/fi/sitemap.xml']:
    try:
        t=K.lataa(q,False) or '';loc=re.findall(r'<loc>\s*([^<]+)',t);print(q,len(t),len(loc),loc[:6],loc[-3:])
        for z in loc[:12]:
            if 'xml' in z or 'sitemap' in z:y=K.lataa(z,False) or '';l2=re.findall(r'<loc>\s*([^<]+)',y);print('  ',z,len(l2),l2[:2],l2[-1:])
    except Exception as e:print(q,repr(e))
