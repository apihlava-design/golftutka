import json,re,html,traceback,lukijat as L,hae_hinnat as H
from concurrent.futures import ThreadPoolExecutor
M=r'pro.?v1|avx|tour.?soft|tru.?feel|velocity|tour.?speed|chrome.?(tour|soft)|supersoft|super.?soft|erc.?soft|warbird|reva|hex.?(tour|diablo)|tp5|tour.?response|distance\+?|soft.?response|speed.?soft|kalea|ad333|z.?star|q.?star|ulti.?soft|soft.?feel|tour.?b.?(x|rx|xs|rxs)|\be12|\be6|e9\b|lady.?precept|duo.?soft|staff.?model|triad|fifty.?elite|50.?elite|\btour.?velocity|pinnacle|\brush\b|vice|volvik|vivid|maxfli|kirkland|rb.?(566|tour|max)|noodle|snell|cut.?(blue|grey)|range.?ball|practice.?ball|golfball|golf.?ball|golfpall|pallo'
RE=re.compile(M,re.I);B=re.compile(r'ball|pallo|boll|/balls|dozen|tusina|dutzend',re.I)
NO=re.compile(r'mail|driver|draiveri|iron|rauta|wedge|putter|hybrid|fairway|vayla|shoe|kenk|shirt|paita|bag|bagi|glove|hanska|cap-|lippis|marker|retriever|kerai|holder|teline|monitor|shaft|grip|takki|housu|belt|towel|headcover|cart|karry|umbrella|sock|hood|vest|skirt|polo|jacket|pants|short',re.I)
def smap(k,u):
    t=k.lataa(u) or '';l=re.findall(r'<loc>\s*(?:<!\[CDATA\[)?\s*([^<\]\s]+)',t)
    if '<sitemapindex' in t:
        o=[]
        for x in l[:60]:
            if x.endswith('.gz'):continue
            try:o+=smap(k,x)
            except Exception as e:print('sm',x,e)
        return o
    return [html.unescape(x) for x in l]
J=json.load(open('raaka.json'))
def aja(a):
    os=H.KAUPAT[a][1];k=L.Kauppa(os);U=[];o=[]
    r=k.lataa(os+'/robots.txt') or ''
    for s in (re.findall(r'(?im)^sitemap:\s*(\S+)',r) or [os+'/sitemap.xml'])[:6]:
        try:U+=smap(k,s)
        except Exception as e:print(a,repr(e))
    on={x['u'] for x in J.get(a,[])};U=[u for u in dict.fromkeys(U) if u not in on]
    if a=='G':U=[u for u in U if '/fi/product/' in u and RE.search(u.split('/product/')[1].split('/')[0]) and not NO.search(u.split('/product/')[1].split('/')[0])]
    elif a=='U':U=[u for u in U if 'Ball' in u.split('/')[-1] and not NO.search(u.split('/')[-1])]
    else:U=[u for u in U if re.search('dozen|-dz|balls',u) and '/product/' in u and not re.search('logo|glove|gift|practice',u)]
    print(a,len(U),flush=True)
    for u in U[:170]:
        try:
            h=k.lataa(u) or '';m=re.search(r'<title>([^<]*)',h);s=[re.sub(r'\s+',' ',re.sub('<[^>]+>',' ',y)) for y in re.findall(r'<(?:s|del)\b[^>]*>(.*?)</(?:s|del)>',h,re.S)][:1]
            o.append(dict(u=u,n=html.unescape(m[1].strip()) if m else '',v=L.ld(h),s=s))
        except Exception as e:print(a,u,e)
    return a,o
with ThreadPoolExecutor(3) as x:
    for a,o in x.map(aja,'GUL'):J[a]=J.get(a,[])+o
json.dump(J,open('raaka.json','w'),ensure_ascii=False)
