import urllib.request,re,concurrent.futures as cf
U='FJ footjoy.com;FJ footjoy.eu;AD adidas.fi/golf;AD adidas.com;EC ecco.com;EC ecco.com/golf;NK nike.com/fi/;NK nike.com/golf;PM cobragolf.com/en-eu/pumagolf;PM eu.puma.com;UA underarmour.eu;UA underarmour.com;SX skechers.com;SX skechers.fi;NB newbalance.eu;NB newbalance.com;GF gfore.com;JL jlindeberg.com;DC ducadelcosma.com;PY payntr.com;PY payntrgolf.com;TV travismathew.com;CU cuater.com;RE reebok.com;RE reebok.eu;SB stuburt.com;GL goatlane.com;LC lacoste.com;CG clicgear.com;CG clicgeareurope.com;RV rovicgolf.com;MG mgigolf.com;MG mgigolf.eu;MO motocaddy.com;PK powakaddy.com;WB wishbonegolf.com;WB wishbone-golf.com;FF fastfold.com;FF fastfoldgolf.com;IC icartgolf.com;BB bagboy.com;SI score-industries.com;SI scoreindustries.de;EZ ezeglide.co.uk;EZ ezeglide.com;AX axglo.com;AX axglo.eu;SN snipergolf.com;LR longridgegolf.com;LR longridge-golf.co.uk;DV daviescaddy.com;CY cryogolf.fi;CY cryogolf.com;FK flatcat.de;FK flat-cat.com;FK flatcat-golf.de;NV naveegolf.com;NV naveetech.com;LE leisure-gmbh.de;LE golf-leisure.de;TC ticad.de;JS justar.de;JS justar-golf.de;JC jucad.de;CB cubegolfcart.com;CB cubecart.com'.split(';')
def f(l):
    k,d=l.split();x=''
    for p in('https://www.','https://'):
        try:
            with urllib.request.urlopen(urllib.request.Request(p+d+('' if '/' in d else '/'),headers={'User-Agent':'GolftutkaBot/1.0 (+https://golftutka.fi; info@golftutka.fi)','Accept-Language':'en'}),timeout=25) as v:
                t=v.read(400000).decode('utf-8','replace');m=re.search(r'<title[^>]*>(.*?)</title>',t,re.S);return f'M| {k} {d} {v.status} {v.url[:80]} | {" ".join(m[1].split())[:100] if m else "-"} | golf {len(re.findall("golf",t,re.I))}'
        except Exception as e:x=str(e)[:50]
    return f'M| {k} {d} VIRHE {x}'
with cf.ThreadPoolExecutor(14) as ex:
    for r in ex.map(f,U):print(r)
