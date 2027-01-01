#!/usr/bin/env python3
"""Golftutkan hintahaku.

Lukee kauppojen julkiset tuotelistat, vertaa niitä sivun (index.html) hintoihin ja
kirjoittaa erot tiedostoon hinnat.json sekä sivun AUTO-kohtaan. Alkuperäisiä
hintarivejä ei muuteta. Tulos näkyy tiedostossa raportti.md.

  python3 hae_hinnat.py            hae ja päivitä
  python3 hae_hinnat.py --upota    upota vanha hinnat.json sivulle, ei hakua

Haku on kohtelias: robots.txt luetaan ensin, sivujen välissä on tauko, eikä estoja
kierretä. Jos kauppa ei vastaa tai tulos on epäilyttävä, vanhat hinnat jäävät voimaan.
"""
import json, re, sys, time, urllib.request, urllib.error, urllib.robotparser
from collections import defaultdict
from datetime import datetime
from urllib.parse import unquote, quote
from zoneinfo import ZoneInfo

KAUPAT = {  # Shopify-kaupat
    'S': ('Sippula Pro Shop', 'https://sippulaproshop.fi'),
    'A': ('Golf Balata', 'https://golfbalata.fi'),
    'H': ('Golfshop.de', 'https://golfshop.de'),
}
UA = 'GolftutkaBot/1.0 (+https://golftutka.fi; info@golftutka.fi)'
TAUKO = 2.5            # sekuntia latausten välissä
ISO_MUUTOS = 0.35      # tätä suurempi hinnanmuutos jää odottamaan tarkistusta
MASSA = 0.6            # jos näin suuri osa kaupan hinnoista muuttuisi, kauppa ohitetaan
MAX_YKSITTAISET = 60   # listalta puuttuvien tuotteiden tarkistuksia kauppaa kohti
MERKIT = 'callaway odyssey taylormade titleist scotty ping cobra mizuno srixon cleveland wilson pxg'.split()
TYYPIT = re.compile(r'draiver|driver|puumail|väyläpu|fairway|hybrid|rauta|iron|eisen|wedge|putter|holz|chipper', re.I)
POIS = re.compile(r'used|käytet|demo|junior|gebraucht|kids|headcover|huppu|bag\b|bägi|einzeleisen|griff|suojus|grip|varsi|shaft', re.I)
ALKU, LOPPU = '/*AUTO*/', '/*LOPPU*/'


UUDET = []  # varastossa olevat mailat, joita sivulla ei vielä ole (uudet.json)


class Ohita(Exception):
    pass


def lataa(url, tyyppi='application/json'):
    time.sleep(TAUKO)
    for yritys in (1, 2):
        try:
            r = urllib.request.Request(url, headers={'User-Agent': UA, 'Accept': tyyppi, 'Accept-Language': 'fi,en;q=0.8', 'Cookie': 'localization=FI'})
            with urllib.request.urlopen(r, timeout=40) as v:
                return v.read().decode('utf-8', 'replace')
        except urllib.error.HTTPError as e:
            if e.code in (404, 410): return None
            if e.code in (401, 403, 429): raise Ohita(f'kauppa esti haun (HTTP {e.code})')
            if yritys == 2: raise Ohita(f'HTTP-virhe {e.code}')
        except (urllib.error.URLError, TimeoutError, ConnectionError) as e:
            if yritys == 2: raise Ohita(f'ei yhteyttä ({e})')
        time.sleep(15)


def lohko(t, nimi):
    i = t.index('const ' + nimi + '=`') + len(nimi) + 8
    return t[i:t.index('`', i)]


def sivun_rivit(t):
    """Kauppojen rivit sivulla"""
    ei, rivit, k, c = set(), [], None, None
    for l in lohko(t, 'STOCK').split('\n'):
        if l.startswith('@'): k, c = l[1:].split(' ')
        elif l.endswith('|-'): ei.add((k, c, *l.split('|')[:2]))
    for l in lohko(t, 'ADD').split('\n'):
        if l.startswith('@'): k, c = l[1:].split(' '); continue
        if k not in KAUPAT or '|' not in l: continue
        b, n, _, fl, hinta = l.split('|')[:5]
        if hinta == '-': continue
        p, o, polku = hinta.split('#')[0].split('/', 2)
        rivit.append(dict(k=k, c=c, malli=n, h='L' if 'L' in fl else 'R', avain=unquote(polku), p=float(p), o=float(o or 0), ei=(k, c, b, n) in ei))
    return rivit


def tuotelista(osoite):
    rp = urllib.robotparser.RobotFileParser(); rp.parse((lataa(osoite + '/robots.txt', 'text/plain') or '').splitlines())
    if not rp.can_fetch(UA, osoite + '/products.json'): raise Ohita('robots.txt kieltää haun')
    tuotteet = {}
    for sivu in range(1, 41):
        x = lataa(f'{osoite}/products.json?limit=250&page={sivu}')
        try: era = json.loads(x or '')['products']
        except (ValueError, KeyError): raise Ohita('tuotelista ei auennut')
        for q in era:
            tuotteet[q['handle']] = dict(nimi=q['title'], tagit=' '.join(q.get('tags') or []), tyyppi=q.get('product_type') or '', merkki=q.get('vendor') or '',
                versiot=[(v['title'], bool(v['available']), float(v['price']), float(v.get('compare_at_price') or 0)) for v in q['variants']])
        if len(era) < 250: break
    return tuotteet


def yksi(osoite, avain):
    """Listalta puuttuva tuote. None = poistettu kaupasta"""
    x = lataa(f'{osoite}/products/{quote(avain)}.js')
    if x is None: return None
    q = json.loads(x)
    return dict(versiot=[(v['title'], bool(v['available']), v['price'] / 100, (v.get('compare_at_price') or 0) / 100) for v in q['variants']])


VASEN = re.compile(r'\b(vasen\w*|left|lh|links\w*)\b', re.I)
OIKEA = re.compile(r'\b(oikea\w*|right|rh|rechts\w*)\b', re.I)


def kasittele(k, rivit):
    nimi, osoite = KAUPAT[k]; T = tuotelista(osoite); uudet, r = {}, defaultdict(list)
    puuttuu = sorted({x['avain'] for x in rivit} - set(T))
    if len(puuttuu) > MAX_YKSITTAISET or len(T) < 20: raise Ohita(f'tuotelista näyttää vajaalta ({len(T)} tuotetta, {len(puuttuu)} sivun mailaa puuttuu)')
    for a in puuttuu: T[a] = yksi(osoite, a)
    muuttui = 0
    for x in rivit:
        t, vasen = T[x['avain']], x['h'] == 'L'
        kuka = f"{x['malli']} ({x['c']}{', vasen' if vasen else ''})"
        avain = x['avain'] + ('#L' if vasen else '')
        vs = [v for v in t['versiot'] if v[1]] if t else []
        omat = [v for v in vs if not (OIKEA if vasen else VASEN).search(v[0])]
        vs = omat if vasen else omat or vs
        if not vs:
            if not x['ei']: uudet[avain] = [x['p'], x['o'], 0]; r['Loppunut'].append(f"{kuka}, {x['p']:g} €" + ('' if t else ' (poistettu kaupasta)'))
            continue
        p, o = x['p'], x['o']; hinnat = {}
        for v in vs: hinnat.setdefault(v[2], v[3])
        np = min(hinnat)
        if p in hinnat:
            if np < p: r['Jokin versio on halvempi kuin sivulla'].append(f'{kuka}: {np:g} €, sivulla {p:g} €')
        elif abs(np - p) / p > ISO_MUUTOS:
            r['Iso muutos, vanha hinta jäi voimaan'].append(f'{kuka}: {p:g} € → {np:g} €, {osoite}/products/{x["avain"]}')
            uudet[avain] = [p, o, 1, 1]; continue
        else:
            muuttui += 1; r['Hinta muuttui'].append(f'{kuka}: {p:g} € → {np:g} €')
            p, o = np, hinnat[np] if hinnat[np] > np else 0
        if x['ei']: r['Taas varastossa'].append(f'{kuka}, {p:g} €')
        if p != x['p'] or x['ei']: uudet[avain] = [p, o, 1]
    if muuttui > 10 and muuttui / len(rivit) > MASSA: raise Ohita(f'{muuttui}/{len(rivit)} hintaa muuttuisi kerralla, tarkista käsin. Esim. ' + '; '.join(r['Hinta muuttui'][:5]))
    sivulla = {x['avain'] for x in rivit}
    for a, t in T.items():
        if t and a not in sivulla and any(v[1] for v in t['versiot']):
            s = ' '.join((t['merkki'], t['nimi'])).lower()
            if any(m in s for m in MERKIT) and TYYPIT.search(t['tyyppi'] + ' ' + t['nimi']) and not POIS.search(' '.join((t['nimi'], t['tagit'], t['tyyppi'], a))):
                r['Ei vielä sivulla'].append(f"{t['nimi']}, {min(v[2] for v in t['versiot'] if v[1]):g} €, {osoite}/products/{a}")
                UUDET.append(dict(k=k, a=a, nimi=t['nimi'], tyyppi=t['tyyppi'], tagit=t['tagit'], v=[[v[0], v[2], v[3]] for v in t['versiot'] if v[1]]))
    return uudet, r, len(rivit), len(T)


def upota(t, d):
    i, j = t.index(ALKU) + len(ALKU), t.index(LOPPU)
    return t[:i] + 'const AUTO=' + json.dumps(d, ensure_ascii=False, separators=(',', ':')).replace('<', '\\u003c') + ';' + t[j:]


def main():
    t = open('index.html', encoding='utf-8', newline='').read()
    try: d = json.load(open('hinnat.json', encoding='utf-8'))
    except FileNotFoundError: d = {'t': {}, 'h': {}}
    if '--upota' not in sys.argv:
        nyt = datetime.now(ZoneInfo('Europe/Helsinki')); rivit = sivun_rivit(t)
        ulos = ['# Hintahaun raportti', '', f'Ajettu {nyt.day}.{nyt.month}.{nyt.year} klo {nyt:%H.%M}']
        for k, (nimi, _) in KAUPAT.items():
            ulos += ['', f'## {nimi}', '']
            try: d['h'][k], r, n, kaikki = kasittele(k, [x for x in rivit if x['k'] == k])
            except Ohita as e: ulos += [f'**Ohitettiin:** {e}. Vanhat hinnat jäivät voimaan.']; continue
            except Exception as e: ulos += [f'**Virhe:** {type(e).__name__}: {e}. Vanhat hinnat jäivät voimaan.']; continue
            d['t'][k] = f'{nyt.day}.{nyt.month}.{nyt.year}'
            ulos += [f'Tarkistettu {n} hintaa, kaupan listalla {kaikki} tuotetta.']
            for otsikko, rr in r.items(): ulos += ['', f'### {otsikko} ({len(rr)})', ''] + ['- ' + z for z in sorted(rr)]
        open('raportti.md', 'w', encoding='utf-8').write('\n'.join(ulos) + '\n'); print('\n'.join(ulos))
        json.dump(d, open('hinnat.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1, sort_keys=True)
        json.dump(UUDET, open('uudet.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
    open('index.html', 'w', encoding='utf-8', newline='').write(upota(t, d))


if __name__ == '__main__': main()
