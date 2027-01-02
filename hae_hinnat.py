#!/usr/bin/env python3
"""Golftutkan hintahaku.

Lukee kauppojen julkiset tuotetiedot (lukijat.py), vertaa niitä sivun (index.html) hintoihin ja
kirjoittaa erot tiedostoon hinnat.json sekä sivun AUTO-kohtaan. Alkuperäisiä hintarivejä ei
muuteta. Tulos näkyy tiedostossa raportti.md ja uudet mailat tiedostossa uudet.json.

  python3 hae_hinnat.py            hae ja päivitä
  python3 hae_hinnat.py --upota    upota vanha hinnat.json sivulle, ei hakua

Haku on kohtelias: robots.txt ja sen viive luetaan ensin, latausten välissä on tauko, eikä estoja
kierretä. Jos kauppa ei vastaa tai tulos on epäilyttävä, vanhat hinnat jäävät voimaan.
"""
import json, re, subprocess, sys, traceback
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
from zoneinfo import ZoneInfo
import lukijat as L

# nimi, osoite, lukija, säännöt: l = loppuneen voi piilottaa, t = loppunut voi palata näkyviin, v = haku vahvistaa varaston
KAUPAT = {
    'S': ('Sippula Pro Shop', 'https://sippulaproshop.fi', L.shopify, 'lt'),
    'A': ('Golf Balata', 'https://golfbalata.fi', L.shopify, 'lt'),
    'H': ('Golfshop.de', 'https://golfshop.de', L.shopify, 'lt'),
    'R': ('Golfproffa', 'https://golfproffa.fi', L.woo, 'lt'),
    'P': ('Golf Plus', 'https://golfplus.fi', L.woo, 'l'),
    'F': ('Golfin', 'https://www.golfin.fi', L.shopify, 'lt'),
    'K': ('Gripster', 'https://gripster.fi', L.gripster, 'lt'),
    'V': ('Vili Custom Golf', 'https://vilicustomgolf.fi', L.shopify, 'lt'),
    'Y': ('Birdieman', 'https://birdieman.fi', L.woo, 'lt'),
    'J': ('Golftiimi', 'https://www.golftiimi.fi', L.woo, 'lt'),
    'L': ('GolfLifeShop', 'https://golflifeshop.eu', L.tuotesivut, 'lt'),
    'N': ('NordicaGolf', 'https://www.nordicagolf.com', L.nordica, 'lt'),
    'G': ('Golf Center', 'https://golfcenter.fi', L.tuotesivut, 'l'),
    'T': ('Suomen Golftalo', 'https://shop.suomengolftalo.fi', L.tuotesivut, 'lt'),
    'B': ('Golf Brothers', 'https://www.golfbrothers.eu', L.tuotesivut, 'l'),
    'D': ('Dormy', 'https://www.dormy.com', L.tuotesivut, 'lv'),
    'E': ('all4golf', 'https://www.all4golf.com', L.tuotesivut, 'l'),
    'U': ('Clubhouse Golf', 'https://www.clubhousegolf.co.uk', L.tuotesivut, 'l'),
}
EI_HAETA = {'Golf-rea': 'kauppa estää automaattisen haun', 'Customclubs': 'kauppa estää automaattisen haun'}
ISO_MUUTOS = 0.35   # tätä suurempi hinnanmuutos jää odottamaan tarkistusta
MASSA = 0.6         # jos näin suuri osa kaupan hinnoista muuttuisi, kauppa ohitetaan
MERKIT = 'callaway odyssey taylormade titleist scotty ping cobra mizuno srixon cleveland wilson pxg garmin bushnell nikon rapsodo mileseey flightscope skytrak golfbuddy'.split() + ['shot scope', 'blue tees', 'square golf', 'voice caddie', 'precision pro']
TYYPIT = re.compile(r'draiver|driver|puumail|väyläpu|fairway|hybrid|rauta|iron|eisen|wedge|putter|holz|chipper|rangefinder|entfernungs|etäisyys|golfkello|golfälykello|launch.?monitor|gps.?(watch|handheld)', re.I)
POIS = re.compile(r'used|käytet|demo|junior|gebraucht|kids|headcover|huppu|bag\b|bägi|einzeleisen|griff|suoja|suojus|grip|varsi|shaft|pre-owned|glove|case\b|cable|kaapeli|band\b|laturi|adapter|enclosure|simulator|screen|ranneke|charge|package|setti\b|customfit|tilaustuote|shoe|kenkä|keng|trolley|kärry|holder|accessor|seat|logopallo', re.I)
VASEN = re.compile(r'\b(vasen\w*|left|lh|links\w*)\b', re.I)
OIKEA = re.compile(r'\b(oikea\w*|right|rh|rechts\w*)\b', re.I)
ALKU, LOPPU = '/*AUTO*/', '/*LOPPU*/'


# Kaupan tiedot eivät kerro lisähintaa (grafiittivarsi +100 €), joten hinta pidetään käsin luettuna
KASIN = {('R', 'Qi Max (grafiitti)')}
# Kaupan listassa varastossa, mutta jokainen versio on tuotesivulla "vain jälkitoimituksena" (tarkistettu 1.1.2027)
KASIN |= {('P', n) for n in ('CB12', 'DS-Adapt X', 'DS-Adapt Max-K', 'Vintage Nova', 'Vintage Stingray')}


def vertaa(k, rivit, T, uudet_tuotteet):
    saannot, e, r, muuttui, n = KAUPAT[k][3], {}, defaultdict(list), 0, 0
    sama = lambda a, b: abs(a - b) < .011
    for x in rivit:
        if (k, x['n']) in KASIN: continue
        if x['u'] not in T: r['Sivu ei auennut, vanha hinta jäi voimaan'].append(f"{x['n']} ({x['c']}), {x['u']}"); continue
        n += 1; vasen = x['h'] == 'L'; avain = x['u'] + ('#L' if vasen else '')
        kuka = f"{x['n']} ({x['c']}{', vasen' if vasen else ''})"; vs = T[x['u']]; p, o = x['p'], x['o']
        poistettu = vs is None; vs = vs or []
        if x['c'] == 'pa': vs = [v for v in vs if not re.search(r'\b(3|4|6) ?(palloa|ball|er)', v[3])]  # hinta on tusinalta, ei 3 pallon pakkaukselta
        if not poistettu and not vs: r['Hintaa ei löytynyt sivulta'].append(f"{kuka}, {x['u']}"); continue
        omat = [v for v in vs if not (OIKEA if vasen else VASEN).search(v[3])]; vs = omat if vasen and any(OIKEA.search(v[3]) for v in vs) else omat or vs
        varasto = [v for v in vs if v[2] == 1]; tietoa = any(v[2] >= 0 for v in vs) and not (k == 'B' and x['b'] == 'P')
        if poistettu or tietoa and not varasto:
            if x['v'] != 0 and 'l' in saannot: e[avain] = [p, o, 0]; r['Loppunut tai vain jälkitoimituksena'].append(f'{kuka}, {p:g} €' + (' (poistettu kaupasta)' if poistettu else ''))
            continue
        if x['v'] == 0 and 't' not in saannot and not varasto: continue
        if x['v'] == 0 and 't' not in saannot:
            r['Ehkä taas varastossa, tarkista käsin'].append(f"{kuka}, {min(v[0] for v in varasto or vs):g} €, {x['u']}"); continue
        hinnat = {}
        nakyva = [v for v in vs if v[3] == 'näkyvä']
        for v in nakyva + (varasto or vs): hinnat.setdefault(v[0], v[1])
        np = nakyva[0][0] if nakyva else min(hinnat); tila = 2 if 'v' in saannot and x['v'] == -1 else 1
        vali = any(v[3] == 'ylin' for v in vs) and np <= p <= max(hinnat)
        if vali or any(sama(p, h) for h in hinnat):
            if np < p - .011: r['Jokin versio on halvempi kuin sivulla'].append(f'{kuka}: {np:g} €, sivulla {p:g} €')
        elif abs(np - p) / p > ISO_MUUTOS:
            r['Iso muutos, vanha hinta jäi voimaan'].append(f"{kuka}: {p:g} € → {np:g} €, {x['u']}"); e[avain] = [p, o, tila, 1]; continue
        else:
            muuttui += 1; r['Hinta muuttui'].append(f'{kuka}: {p:g} € → {np:g} €')
            o = hinnat[np] if hinnat[np] > np else o if o > np else 0; p = np
        if x['v'] == 0: r['Taas varastossa'].append(f'{kuka}, {p:g} €')
        if p != x['p'] or x['v'] == 0 or tila == 2: e[avain] = [p, o, tila]
    if muuttui > 10 and muuttui / len(rivit) > MASSA: raise L.Ohita(f'{muuttui}/{len(rivit)} hintaa muuttuisi kerralla, tarkista käsin. Esim. ' + '; '.join(r['Hinta muuttui'][:5]))
    if len(r['Hintaa ei löytynyt sivulta']) > len(rivit) / 3: raise L.Ohita('kaupan sivujen rakenne näyttää muuttuneen')
    uu = []
    for t in uudet_tuotteet:
        v = [y for y in t['v'] if y[2] == 1 and y[0] > 0]; s = (t['merkki'] + ' ' + t['nimi']).lower()
        if v and any(m in s for m in MERKIT) and TYYPIT.search(t['tyyppi'] + ' ' + t['nimi'] + ' ' + t['tagit']) and not POIS.search(' '.join((t['nimi'], t['tagit'], t['tyyppi']))):
            uu.append(dict(k=k, a=t['a'], nimi=t['nimi'], tyyppi=t['tyyppi'], tagit=t['tagit'], v=[[y[3], y[0], y[1]] for y in v]))
            r['Ei vielä sivulla'].append(f"{t['nimi']}, {min(y[0] for y in v):g} €")
    return e, {a: b for a, b in r.items() if b}, n, uu


def upota(t, d):
    i, j = t.index(ALKU) + len(ALKU), t.index(LOPPU)
    return t[:i] + 'const AUTO=' + json.dumps(d, ensure_ascii=False, separators=(',', ':')).replace('<', '\\u003c') + ';' + t[j:]


def hae(k, rivit):
    try:
        T, uu = KAUPAT[k][2](L.Kauppa(KAUPAT[k][1]), list(dict.fromkeys(x['u'] for x in rivit)))
        return vertaa(k, rivit, T, uu)
    except L.Ohita as e: return f'**Ohitettiin:** {e}. Vanhat hinnat jäivät voimaan.'
    except Exception as e: traceback.print_exc(); return f'**Virhe:** {type(e).__name__}: {e}. Vanhat hinnat jäivät voimaan.'


def main():
    t = open('index.html', encoding='utf-8', newline='').read()
    try: d = json.load(open('hinnat.json', encoding='utf-8'))
    except FileNotFoundError: d = {'t': {}, 'h': {}}
    if '--upota' not in sys.argv:
        nyt = datetime.now(ZoneInfo('Europe/Helsinki')); rivit = json.loads(subprocess.check_output(['node', 'rivit.js', 'index.html']))
        with ThreadPoolExecutor(len(KAUPAT)) as x: tulos = dict(zip(KAUPAT, x.map(lambda k: hae(k, [y for y in rivit if y['s'] == k]), KAUPAT)))
        yht, osat, uudet = [], [], []
        for k, q in tulos.items():
            osat += ['', f'## {KAUPAT[k][0]}', '']
            if isinstance(q, str): osat += [q]; yht += [f'| {KAUPAT[k][0]} | ohitettu | | | |']; continue
            d['h'][k], r, n, uu = q; d['t'][k] = f'{nyt.day}.{nyt.month}.{nyt.year}'; uudet += uu; m = lambda a: len(r.get(a, []))
            yht += [f"| {KAUPAT[k][0]} | {n} | {m('Hinta muuttui')} | {m('Loppunut tai vain jälkitoimituksena')} | {m('Taas varastossa')} |"]
            osat += [f'Tarkistettu {n} hintaa.']
            for a, rr in r.items(): osat += ['', f'### {a} ({len(rr)})', ''] + ['- ' + z for z in sorted(rr)[:200]]
        for a, b in EI_HAETA.items(): yht += [f'| {a} | ei haeta: {b} | | | |']
        ulos = ['# Hintahaun raportti', '', f'Aloitettu {nyt.day}.{nyt.month}.{nyt.year} klo {nyt:%H.%M}', '', '| Kauppa | Tarkistettu | Hinta muuttui | Loppunut | Taas varastossa |', '|---|---|---|---|---|'] + yht + osat
        open('raportti.md', 'w', encoding='utf-8').write('\n'.join(ulos) + '\n'); print('\n'.join(ulos[:25]))
        json.dump(d, open('hinnat.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1, sort_keys=True)
        json.dump(uudet, open('uudet.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
    open('index.html', 'w', encoding='utf-8', newline='').write(upota(t, d))


if __name__ == '__main__': main()
