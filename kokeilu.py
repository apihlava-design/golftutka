# Tilapäinen: valmistajien julkisten sivukarttojen osoitteet (robots.txt luetaan ja estot kunnioitetaan)
import urllib.request,urllib.robotparser,re,gzip,time,concurrent.futures as cf
UA='GolftutkaBot/1.0 (+https://golftutka.fi)'
B={'Callaway':['https://www.callawaygolf.com','https://eu.callawaygolf.com','https://www.odysseygolf.com'],'TaylorMade':['https://www.taylormadegolf.com','https://www.taylormadegolf.eu'],'Titleist':['https://www.titleist.com','https://www.titleist.co.uk','https://www.scottycameron.com'],'Ping':['https://ping.com','https://pinggolf.com'],'Cobra':['https://www.cobragolf.com','https://eu.cobragolf.com'],'Mizuno':['https://mizunogolf.com','https://golf.mizunoeurope.com'],'Srixon':['https://us.dunlopsports.com','https://www.srixon.com','https://www.srixoneurope.com'],'Cleveland':['https://www.clevelandgolf.com','https://www.clevelandgolfeurope.com'],'Wilson':['https://www.wilson.com','https://eu.wilson.com'],'PXG':['https://www.pxg.com'],'Vice':['https://www.vicegolf.com'],'Volvik':['https://www.volvik.com','https://volvik.com'],'Bridgestone':['https://www.bridgestonegolf.com'],'Bushnell':['https://www.bushnellgolf.com','https://www.bushnellgolf.eu'],'Blue Tees':['https://blueteesgolf.com'],'Garmin':['https://www.garmin.com'],'Shot Scope':['https://shotscope.com'],'Precision Pro':['https://precisionprogolf.com'],'Rapsodo':['https://rapsodo.com'],'Voice Caddie':['https://www.voicecaddie.com'],'FlightScope':['https://flightscope.com'],'SkyTrak':['https://skytrakgolf.com'],'Square Golf':['https://squaregolf.com'],'Izzo':['https://www.izzo.com']}
def get(u):
    r=urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':UA,'Accept':'*/*'}),timeout=25);d=r.read(30_000_000)
    return gzip.decompress(d) if d[:2]==b'\x1f\x8b' else d
def site(b,s):
    L=[];out=[]
    rp=urllib.robotparser.RobotFileParser()
    try:t=get(s+'/robots.txt').decode('utf8','ignore');rp.parse(t.splitlines())
    except Exception as e:return b,s,[f'robots: {e}'],[]
    sm=re.findall(r'(?im)^sitemap:\s*(\S+)',t) or [s+'/sitemap.xml'];seen=set();L.append(f'kartat {len(sm)}')
    while sm and len(seen)<45:
        u=sm.pop(0)
        if u in seen:continue
        seen.add(u)
        if not rp.can_fetch(UA,u):L.append('estetty '+u);continue
        try:x=get(u).decode('utf8','ignore')
        except Exception as e:L.append(f'{u}: {e}');continue
        l=[y.replace('&amp;','&').strip() for y in re.findall(r'<loc>\s*(?:<!\[CDATA\[)?(.*?)(?:\]\]>)?\s*</loc>',x,re.S)]
        if '<sitemapindex' in x:sm+=[y for y in l if not re.search(r'blog|article|news|image|video|store-loc',y)]
        else:out+=[y for y in l if rp.can_fetch(UA,y)]
        time.sleep(.5)
    return b,s,L,sorted(set(out))
with cf.ThreadPoolExecutor(12) as ex:
    for b,s,L,o in ex.map(lambda a:site(*a),[(b,s) for b in B for s in B[b]]):
        print('##',b,s,len(o),' ; '.join(L)[:500])
        o=[y for y in o if not re.search(r'/(blogs?|news|stories|policies|pages/(?!product)|support|help|careers|apparel|articles?)/|/(de|fr|es|it|ja|ko|zh|nl|sv|da|nb|pt)(-[a-z]{2})?/',y,re.I)]
        for y in o[:6000]:print('U|'+b+'|'+y)
