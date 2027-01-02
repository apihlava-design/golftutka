import urllib.request,re,concurrent.futures as cf
U='GP golfpride.com;ZS superstrokeusa.com;LK lamkingrips.com;WN winngrips.com;JM jumbomax.com;JM jumbomaxgrips.com;GN garsengolf.com;P2G p2grips.com;P2G p2golf.com;2T 2thumb.com;2T 2thumbgrip.com;ST stargrip.com;KA karmagrips.com;IO iomicgolf.com;IO iomic.co.jp;TT truetempersports.com;MA mastersgolf.co.uk;MA masters-golf.co.uk;GM thegripmaster.com;GM thegripmaster.com.au;SR sweetrollz.com;SR sweetrollzgolf.com;LB labgolf.com;FC flatcatgolf.com;FC flatcatputtergrips.com;RO rosemarkgolf.com;RO rosemarkgrips.com;LO loudmouth.com;TM tackimac.com;AV avongrips.com;GE geotechgolf.com;BN ben-sayers.com;BN bensayers.co.uk;SP spalding.com'.split(';')
def f(l):
    k,d=l.split()
    for p in('https://www.','https://'):
        try:
            with urllib.request.urlopen(urllib.request.Request(p+d+'/',headers={'User-Agent':'GolftutkaBot/1.0 (+https://golftutka.fi; info@golftutka.fi)','Accept-Language':'en'}),timeout=25) as v:
                t=v.read(300000).decode('utf-8','replace');m=re.search(r'<title[^>]*>(.*?)</title>',t,re.S);return f'M| {k} {d} {v.status} {v.url} | {" ".join(m[1].split())[:110] if m else "-"} | grip {len(re.findall("grip",t,re.I))}'
        except Exception as e:x=str(e)[:60]
    return f'M| {k} {d} VIRHE {x}'
with cf.ThreadPoolExecutor(12) as ex:
    for r in ex.map(f,U):print(r)
