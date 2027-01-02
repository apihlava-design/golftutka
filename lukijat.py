"""Kauppojen lukijat: palauttavat {osoite: [[hinta, ovh, saatavuus, versio], ...]} tai None, jos tuote on poistettu.
saatavuus: 1 varastossa, 0 loppu, 2 jälkitoimitus tai tilaustuote, -1 ei tietoa"""
import gzip, html, json, re, time, urllib.error, urllib.request, urllib.robotparser
from urllib.parse import unquote, urlsplit

UA = 'GolftutkaBot/1.0 (+https://golftutka.fi; info@golftutka.fi)'


class Ohita(Exception):
    pass


class Kauppa:
    def __init__(self, osoite, tauko=2.5):
        self.osoite, self.tauko, self.virheet = osoite, tauko, 0
        self.rp = urllib.robotparser.RobotFileParser(); self.rp.parse((self.lataa(osoite + '/robots.txt', False) or '').splitlines())
        self.tauko = max(tauko, float(self.rp.crawl_delay(UA) or 0))

    def lataa(self, url, tarkista=True):
        if tarkista and not self.rp.can_fetch(UA, url): raise Ohita('robots.txt kieltää haun')
        for yritys in (1, 2):
            time.sleep(self.tauko)
            try:
                r = urllib.request.Request(url, headers={'User-Agent': UA, 'Accept': '*/*', 'Accept-Language': 'fi,en;q=0.8', 'Cookie': 'localization=FI'})
                with urllib.request.urlopen(r, timeout=60) as v: d = v.read()
                return (gzip.decompress(d) if d[:2] == b'\x1f\x8b' else d).decode('utf-8', 'replace')
            except urllib.error.HTTPError as e:
                if e.code in (404, 410): return None
                if e.code in (401, 403, 429): raise Ohita(f'kauppa esti haun (HTTP {e.code})')
                virhe = f'HTTP-virhe {e.code}'
            except (urllib.error.URLError, TimeoutError, ConnectionError, OSError) as e: virhe = f'ei yhteyttä ({e})'
            time.sleep(15)
        raise ConnectionError(virhe)


def shopify(k, urlit):
    T = {}
    for sivu in range(1, 41):
        try: era = json.loads(k.lataa(f'{k.osoite}/products.json?limit=250&page={sivu}') or '')['products']
        except (ValueError, KeyError): raise Ohita('tuotelista ei auennut')
        for q in era:
            T[q['handle']] = dict(nimi=q['title'], tagit=' '.join(q.get('tags') or []), tyyppi=q.get('product_type') or '', merkki=q.get('vendor') or '', a=q['handle'],
                v=[[float(v['price']), float(v.get('compare_at_price') or 0), int(bool(v['available'])), v['title']] for v in q['variants']])
        if not era: break  # Gripsterin sivut voivat olla vajaita, vaikka lista jatkuu
    r, puuttuu = {}, [u for u in urlit if unquote(u.split('/products/')[1]) not in T]
    if len(T) < 20 or len(puuttuu) > 60: raise Ohita(f'tuotelista näyttää vajaalta ({len(T)} tuotetta, {len(puuttuu)} sivun mailaa puuttuu)')
    for u in urlit:
        a = unquote(u.split('/products/')[1])
        if a in T: r[u] = T[a]['v']; continue
        x = k.lataa(u + '.js')
        r[u] = None if x is None else [[v['price'] / 100, (v.get('compare_at_price') or 0) / 100, int(bool(v['available'])), v['title']] for v in json.loads(x)['variants']]
    sivulla = {unquote(u.split('/products/')[1]) for u in urlit}
    return r, [t for a, t in T.items() if a not in sivulla]


def gripster(k, urlit):
    """Enemmistö kaupan mailoista on käytettyjä, joten uusiksi ehdotetaan vain Uudet mailat -kokoelmaa"""
    r, muut = shopify(k, urlit); uudet = set()
    for sivu in range(1, 11):
        era = json.loads(k.lataa(f'{k.osoite}/collections/uudet-mailat-1/products.json?limit=250&page={sivu}') or '{}').get('products')
        if not era: break
        uudet |= {q['handle'] for q in era}
    return r, [t for t in muut if t['a'] in uudet]


def woo(k, urlit):
    T = {}
    for sivu in range(1, 81):
        x = k.lataa(f'{k.osoite}/wp-json/wc/store/v1/products?per_page=100&page={sivu}')
        try: era = json.loads(x or '')
        except ValueError: raise Ohita('tuotelista ei auennut')
        if not isinstance(era, list): raise Ohita('tuotelista ei auennut')
        for q in era:
            h = q['prices']; j = 10 ** h.get('currency_minor_unit', 2); hv = h.get('price_range') or {}
            s = 0 if not q.get('is_in_stock') else 2 if q.get('is_on_backorder') or not q.get('is_purchasable', True) else 1
            lisa = ' '.join([q.get('type', ''), 'osto' if q.get('is_purchasable') else 'eiosto', (q.get('stock_availability') or {}).get('text', ''), (q.get('add_to_cart') or {}).get('text', '')])
            p = float(h['price'] or 0) / j; v = [[p, float(h['regular_price'] or 0) / j, s, lisa]]
            if hv and hv['max_amount'] != hv['min_amount']: v.append([float(hv['max_amount']) / j, 0, s, 'ylin'])
            T[unquote(q['slug'])] = dict(nimi=html.unescape(q['name']), tagit=' '.join(c['name'] for c in q.get('categories') or []), tyyppi='', merkki='', a=q['permalink'], v=v)
        if len(era) < 100: break
    av = lambda u: unquote(u.rstrip('/').split('/')[-1]); puuttuu = [u for u in urlit if av(u) not in T]
    if len(T) < 20 or len(puuttuu) > 60: raise Ohita(f'tuotelista näyttää vajaalta ({len(T)} tuotetta, {len(puuttuu)} sivun mailaa puuttuu)')
    sivulla = {av(u) for u in urlit}
    return {u: T[av(u)]['v'] if av(u) in T else None for u in urlit}, [t for a, t in T.items() if a not in sivulla]


def saat(x):
    x = str(x or '').split('/')[-1].lower()
    return 1 if x in ('instock', 'limitedavailability', 'onlineonly', 'instoreonly') else 0 if x in ('outofstock', 'soldout', 'discontinued') else 2 if x else -1


def ld(t):
    """Tuotesivun schema.org-tarjoukset euroissa"""
    ulos = []

    def kay(x, nimi=''):
        if isinstance(x, list): [kay(y, nimi) for y in x]; return
        if not isinstance(x, dict): return
        ty = x.get('@type', ''); nimi = str(x.get('name') or nimi) if 'Product' in str(ty) else nimi
        if 'Offer' in str(ty) and ('price' in x or 'priceSpecification' in x):
            e = x.get('priceSpecification') or {}; e = e[0] if isinstance(e, list) and e else e if isinstance(e, dict) else {}
            try: p = float(str(x.get('price', e.get('price'))).replace(',', '.'))
            except ValueError: p = 0
            if p and (x.get('priceCurrency') or e.get('priceCurrency') or 'EUR') == 'EUR': ulos.append([p, 0, saat(x.get('availability')), str(x.get('name') or x.get('sku') or nimi)[:90]])
        for a, y in x.items():
            if a not in ('isRelatedTo', 'isSimilarTo', 'itemListElement', 'priceSpecification', 'shippingDetails'): kay(y, nimi)
    for j in re.findall(r'<script[^>]*ld\+json[^>]*>(.*?)</script>', t, re.S):
        try: kay(json.loads(j, strict=False))
        except ValueError: pass
    return [list(y) for y in dict.fromkeys(map(tuple, ulos))]


def tuotesivut(k, urlit):
    r, virheita = {}, 0
    for u in urlit:
        try: t = k.lataa(u)
        except ConnectionError:
            virheita += 1
            if virheita > 8: raise Ohita('liian monta virhettä')
            continue
        r[u] = None if t is None else ld(t)
        # Golf Brothers: kampanjahinta näkyy vain sivulla, ei aina versioiden tiedoissa
        m = re.search(r'data-gb-price-old>([^<]*)</s>(?:(?!data-gb-price>).)*data-gb-price>([^<]+)<|data-gb-price>([^<]+)<', t or '', re.S)
        if m:
            e = lambda s: float(re.sub(r'[^\d.]', '', (s or '').replace('&nbsp;', '').replace(',', '.')) or 0)
            if e(m[2] or m[3]): r[u] = (r[u] or []) + [[e(m[2] or m[3]), e(m[1]), -1, 'näkyvä']]
    return r, []


NL = 'drivers fairwaywoods hybrids iron-sets wedges putters utility-irons'.split() + ['/gps-tech/gps-watches', '/gps-tech/rangefinders', '/gps-tech/gps-systems', '/indoor-golf/launch-monitors', '/golf-balls', '/golf-grips', '/golf-clothes-shoes/shoes/mens-shoes', '/golf-clothes-shoes/shoes/womens-shoes', '/golf-trolleys']


def nordica(k, urlit):
    """Tuotesivut ovat raskaita (8 Mt), joten luetaan vain listat"""
    L, N = {}, {}
    for c in NL:
        for sivu in range(1, 12):
            t = k.lataa(f"{k.osoite}{c if c[0] == '/' else '/golf-clubs/' + c}?page={sivu}") or ''
            kortit = re.findall(r'"customStockLabel":"([^"]*)","name":"((?:[^"\\\\]|\\\\.)*)"((?:(?!customStockLabel).)*?)"href":"(https://www\.nordicagolf\.com/[^"]+)"', t)
            for tila, nimi, x, u in kortit:
                e = [float(y) for y in re.findall(r'"currency":"EUR","number":"([\d.]+)"', x)]
                if e: L[u] = [[e[0], max(e) if max(e) > e[0] else 0, 1 if tila.startswith('In stock') else 0 if re.match('Out|Sold', tila) else 2, tila]]; N[u] = nimi
            if not kortit or f'page={sivu + 1}' not in t: break
    if len(L) < 100: raise Ohita(f'listoilta löytyi vain {len(L)} mailaa')
    return {u: L.get(u) for u in urlit}, [dict(nimi=N[u], tagit='', tyyppi='iron', merkki='', a=u, v=v) for u, v in L.items() if u not in set(urlit)]
