import json,re,html,lukijat as L
p=lambda x:re.sub(r'\s+',' ',html.unescape(re.sub('<[^>]+>',' ',re.sub(r'(?s)<(style|script|svg).*?</\1>','',x or '')))).strip()
o='https://customclubs.fi';k=L.Kauppa(o,2)
for c in'draiverit vaylapuut hybridit-utilityt rautamailat wedget putterit mailat-varastossa/draiverit mailat-varastossa/vaylapuut mailat-varastossa/hybridit-utilityt mailat-varastossa/rautamailat mailat-varastossa/wedget ../pallot'.split():
    x=k.lataa(o+('/fi/pallot/' if c[0]=='.' else f'/fi/golfmailat/{c}/')) or '';n=0
    x=x.split('Muut ostivat my')[0]
    for m in re.finditer(r'data-title="([^"]*)"\s*data-artno="([^"]*)" data-price="([^"]*)">(.*?)</li>',x,re.S):
        u=re.search(r'href="([^"?]+)"',m[4]);n+=1;print('L|'+json.dumps([c,html.unescape(m[1]),u and u[1],m[3],p(re.sub(r'.*?product-item__body','',m[4],flags=re.S))[-70:]],ensure_ascii=False))
    print('KAT',c,len(x),n,re.findall(r'(?i)<a[^>]+(?:load|next|seuraava|lisää)[^>]*>',x)[:3])
for u in('/fi/golfmailat/draiverit/taylormade-qi4d-driver/','/fi/golfmailat/draiverit/callaway-quantum-max-driver-custom/','/fi/golfmailat/draiverit/cobra-optm-ls-driver/'):
    y=k.lataa(o+u);a=p(y);i=a.find('ostoskoriin');print('TU',u,a[max(0,i-900):i+500]);print('HI',re.findall(r'(?i)[^<>]{0,60}(?:varasto|toimitusaika|arkipäiv|viikko|alv|moms)[^<>]{0,90}',y)[:14])
y=p(k.lataa(o+'/info/villkor/?lang=fi'));print('EH',y[1500:7500])
v=L.Kauppa('https://vilicustomgolf.fi',1)
for a in('/pages/toimitusehdot','/pages/faq','/policies/shipping-policy'):
    y=v.lataa('https://vilicustomgolf.fi'+a);b=p(y);i=b.find('Ostoskori');print('VI',a,b[i:i+2500])
