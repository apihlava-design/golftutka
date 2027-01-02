"""Uutuuksien seuranta: mitä kaupassa on, mitä sivulla ei vielä ole.

Varma osuma (sama malli on jo sivulla, hinta uskottava, tuote varastossa, kaupalta puuttuu malli) lisätään
itsestään tiedostoon lisatyt.json. Kaikki muu jää listalle uutuudet.md tarkistettavaksi.
nahdyt.json muistaa jo nähdyt tuotteet, joten listalle tulevat vain aidosti uudet."""
import hashlib, html, json, re
from urllib.parse import quote, unquote
import lukijat as L, tunnista as T

RYHMA = dict(dr='Draiverit', fw='Väyläpuut', hy='Hybridit', di='Driving ironit', ir='Rautasetit', we='Wedget', pu='Putterit', pa='Pallot', ke='Kengät', gr='Gripit', pg='Putterigripit', tk='Työntökärryt', sk='Sähkökärryt', em='Etäisyysmittarit', gp='Kellot ja GPS', lm='Lyöntitutkat')
SIVUJA = 40      # uusia tuotesivuja enintään kauppaa ja yötä kohti, loput seuraavana yönä
OHI = re.compile(r'glove|hansk|paita|shirt|polo|housu|pants|trouser|shorts|skirt|hame|jacket|takki|vest|liivi|pullover|sweater|hoodie|midlayer|neule|lippis|\bcaps?\b|visor|hattu|\bhat\b|beanie|pipo|sock|sukat|belt|vyo|towel|pyyhe|umbrella|sateenvarjo|bag\b|bags\b|baegi|bagi|headcover|huppu|shaft|varsi|lahjakort|gift|junior|kids|tees?\b|spikes|solvent|tape|article|/blog|brand|categor|guide|tarvike|accessor|spare|used|kaytet|rukka|mitt|dress|mekko|lowers|leggings|base-?layer', re.I)
KAYTETTY = re.compile(r'k[aä]ytet|\bused\b|usato|pre-?owned|second.?hand|gebraucht|begagnad|\bdemo|poistodemo|outlet-?mail|esittely|refurb|vaihtomaila|kunto', re.I)
TUOTE = dict(D=r'/fi/[^?#]+-\d{5,}[a-z0-9]*$', E=r'all4golf\.com/fi/[^/?#]+-\d{5,8}$', G=r'golfcenter\.fi/fi/product/', T=r'/product/\d+', L=r'golflifeshop\.eu/product/[^/]+/?$', B=r'golfbrothers\.eu/[^/?#]+$', U=r'/acatalog/[^/?#]+\.html$')
DORMY = ['golfmailat/puumailat/draiverit', 'golfmailat/puumailat/vaylapuut', 'golfmailat/puumailat/hybridit', 'golfmailat/golfsetit/rautamailat', 'golfmailat/wedget-ja-chipperit/wedget', 'golfmailat/putterit', 'pallot', 'tekniikka', 'lisavarusteet/gripit/golfgripit', 'lisavarusteet/gripit/putterin-gripit', 'vaatteet-kengat/golfkengat/miesten-kengat', 'vaatteet-kengat/golfkengat/naisten-kengat', 'karryt-ja-bagit/karryt']
tiiviste = lambda u: hashlib.md5(unquote(u).rstrip('/').lower().encode()).hexdigest()[:8]


def kartta(k, K):
    """Kaupan kaikki tuoteosoitteet sen omasta sivukartasta (Dormylla myös listoilta)"""
    S, r = {}, K.lataa(K.osoite + '/robots.txt', False) or ''
    Q = [x for x in re.findall(r'(?im)^\s*sitemap:\s*(\S+)', r) if k != 'E' or '/fi/' in x] or [K.osoite + '/sitemap_index.xml', K.osoite + '/sitemap.xml']
    nahty = set()
    while Q and len(nahty) < 25:
        q = Q.pop(0)
        if q in nahty: continue
        nahty.add(q)
        try: t = K.lataa(q, False) or ''
        except (L.Ohita, ConnectionError): continue
        for u in map(html.unescape, re.findall(r'<loc>\s*(?:<!\[CDATA\[)?\s*([^<\s\]]+)', t)):
            if re.search(r'\.xml(\?|$|\.gz)', u):
                if not re.search(r'_(se|en|sv|de)\.xml|blog|post-sitemap|image|author|news|article|pages', u): Q.append(u)
            elif re.search(TUOTE[k], u): S[u] = 1
    if k == 'D':
        for c in DORMY:
            for s in range(1, 16):
                try: t = K.lataa(f'{K.osoite}/fi/{c}' + (f'?page={s}' if s > 1 else '')) or ''
                except ConnectionError: break
                n = [K.osoite + html.unescape(u) for u in re.findall(r'href="(/fi/[^"#?]+-\d{5,}[a-z0-9]*)"', t)]; n = [u for u in n if u not in S or S[u] != c]
                if not n: break
                for u in n: S[u] = c
    return list(S)


def sivu(k, K, u):
    t = K.lataa(u)
    if t is None: return None
    puhdas = lambda x: ' '.join(html.unescape(re.sub('<[^>]+>', ' ', x)).split())
    h = re.search(r'<h1[^>]*>(.*?)</h1>', t, re.S); ti = re.search(r'<title[^>]*>(.*?)</title>', t, re.S); h = puhdas(h[1]) if h else ''; ti = puhdas(ti[1]) if ti else ''
    polku = []
    for j in re.findall(r'<script[^>]*ld\+json[^>]*>(.*?)</script>', t, re.S):
        if 'BreadcrumbList' in j: polku += [html.unescape(re.sub(r'\\u([0-9a-fA-F]{4})', lambda m: chr(int(m[1], 16)), x)) for x in re.findall(r'"name"\s*:\s*"([^"]{2,90})"', j[j.index('BreadcrumbList'):])[:8]]
    v = L.ld(t); m = re.search(r'data-gb-price-old>([^<]*)</s>(?:(?!data-gb-price>).)*data-gb-price>([^<]+)<|data-gb-price>([^<]+)<', t, re.S)
    if m and v:
        e = lambda s: float(re.sub(r'[^\d.]', '', html.unescape(s or '').replace(',', '.')) or 0); v = [[e(m[2] or m[3]), e(m[1]), 1 if any(x[2] == 1 for x in v) else 0, '']]
    nimi = ti if k == 'D' else h or ti
    return dict(a=u, nimi=nimi, tagit=' '.join(polku[:-1]) + ' ' + re.sub(r'[-_/]', ' ', unquote(u.split('/', 3)[-1])), tyyppi='', merkki='', v=v)


def osoite(k, K, a): return a if a.startswith('http') else f'{K.osoite}/products/{quote(a)}'


def keraa(k, K, muut, nahdyt):
    """-> (tuotteet, nähdyt tiivisteet, huomautus). Ensimmäisellä kerralla kaupan nykyinen valikoima on lähtötilanne."""
    vanhat = set(nahdyt.get(k, [])); eka = not vanhat; huom = ''
    if k not in TUOTE:
        for t in muut: t['u'] = osoite(k, K, t['a']); t['uusi'] = not eka and tiiviste(t['u']) not in vanhat
        return muut, vanhat | {tiiviste(t['u']) for t in muut}, huom
    U = kartta(k, K)
    if len(U) < 30: return [], vanhat, f'tuoteluettelosta löytyi vain {len(U)} tuotetta, uutuuksia ei luettu'
    if eka: return [], {tiiviste(u) for u in U}, f'lähtötilanne: {len(U)} tuotetta'
    uudet = [u for u in U if tiiviste(u) not in vanhat]
    if len(uudet) > 600: return [], vanhat | {tiiviste(u) for u in U}, f'{len(uudet)} uutta osoitetta kerralla, kaupan osoitteet ovat luultavasti vaihtuneet. Otettiin uudeksi lähtötilanteeksi.'
    nahty, ulos = {tiiviste(u) for u in uudet if OHI.search(u)}, []; luettavat = [u for u in uudet if not OHI.search(u)]
    for u in luettavat[:SIVUJA]:
        try: t = sivu(k, K, u)
        except L.Ohita: break
        except ConnectionError: continue
        nahty.add(tiiviste(u))
        if t and t['v']: ulos.append({**t, 'u': u, 'uusi': True})
    return ulos, vanhat | nahty, huom + (f'{len(luettavat) - SIVUJA} uutta tuotetta luetaan seuraavana yönä' if len(luettavat) > SIVUJA else '')


def kasittele(tuotteet, rivit, lisatyt, odottaa, hylatyt, pv):
    """tuotteet = {kauppa: [...]}. -> (uudet lisäykset, odottavat)"""
    M = T.Mallisto(rivit); sivulla = {unquote(x['u']).rstrip('/') for x in rivit}; on = {(x['s'], x['c'], x['b'], x['n'], h) for x in rivit if x['v'] != 0 for h in ('RL' if x['h'] == 'B' else x['h'])}
    ehd, lista = {}, {x['u']: x for x in odottaa if unquote(x['u']).rstrip('/') not in sivulla and x['u'] not in hylatyt}
    for k, tt in tuotteet.items():
        for t in tt:
            u = t['u']; v = [y for y in t['v'] if y[2] == 1 and y[0] > 0]; arvoitus = not v and k == 'U'; v = v or [y for y in t['v'] if arvoitus and y[2] == -1 and y[0] > 0]
            if u in lista and not v: lista[u]['loppu'] = 1
            if not v or u in hylatyt or unquote(u).rstrip('/') in sivulla: continue
            if u in lista: lista[u].pop('loppu', 0)
            if KAYTETTY.search(unquote(u) + ' ' + t['tagit'] + ' ' + t['tyyppi'] + ' ' + t['nimi'] + ' ' + ' '.join(y[3] for y in v)): continue
            nimi = t['nimi'] if not t['merkki'] or t['merkki'].lower() in t['nimi'].lower() or 'oy' in t['merkki'].lower().split() else t['merkki'] + ' ' + t['nimi']
            m = M.tunnista(k, nimi, t['tagit'] + ' ' + t['tyyppi'])
            if not m: continue
            c, b, n, h = m; x = min(v, key=lambda y: y[0]); r = dict(k=k, c=c, u=u, nimi=nimi[:110], p=x[0], o=x[1] if x[1] > x[0] else 0, pv=pv)
            syy = ''
            if b:
                if (k, c, b, n, h) in on: continue  # toinen väri tai koko mallista, joka kaupalla on jo sivulla
                H = M.hinnat.get((c, b, n), []); r.update(b=b, n=n, h=h)
                if arvoitus: syy = f'sama malli kuin {n}, mutta kauppa ei kerro varastoa'
                elif not H: syy = f'sama malli kuin {n}, mutta sille ei ole nyt muita hintoja'
                elif not .55 * min(H) <= x[0] <= 1.5 * max(H): syy = f'sama malli kuin {n}? Hinta poikkeaa paljon muista ({min(H):g}–{max(H):g} €)'
                else:
                    a = (k, c, b, n, h)
                    if a not in ehd or x[0] < ehd[a]['p']: ehd[a] = r
                    continue
            if t.get('uusi') and u not in lista: lista[u] = {**r, 'syy': syy}
    uudet = list(ehd.values())
    for r in uudet: lista.pop(r['u'], 0)
    return uudet, sorted(lista.values(), key=lambda r: (list(RYHMA).index(r['c']), r['nimi'].lower()))


def raportti(uudet, lista, huom, kaupat, pv):
    o = ['# Uutuudet', '', f'Päivitetty {pv}', '', f'## Lisätty automaattisesti viime yönä ({len(uudet)})', '']
    o += [f"- {kaupat[r['k']][0]}: {r['nimi']}, {r['p']:g} € → {RYHMA[r['c']]}: {r['b']} {r['n']} {r['u']}" for r in uudet] or ['Ei lisäyksiä.']
    o += ['', f'## Odottaa tarkistusta ({len(lista)})', '', 'Uusia malleja tai epävarmoja tapauksia. Pyydä Claudea: "lisää uutuudet".']
    for c in RYHMA:
        q = [r for r in lista if r['c'] == c]
        if q: o += ['', f'### {RYHMA[c]} ({len(q)})', ''] + [f"- {r['nimi']}, {r['p']:g} €, {kaupat[r['k']][0]}, nähty {r['pv']}{', loppunut' if r.get('loppu') else ''}{' (' + r['syy'] + ')' if r.get('syy') else ''} {r['u']}" for r in q]
    return '\n'.join(o + ['', '## Seuranta', ''] + [f'- {kaupat[k][0]}: {h}' for k, h in huom.items() if h]) + '\n'
