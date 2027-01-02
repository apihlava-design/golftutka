import json,re,html
import lukijat as L
K=L.Kauppa('https://www.golftiimi.fi')
A=json.load(open('grip_url.json'));A=A[13:]
for u,n,t in A:
    try:x=K.lataa(u) or ''
    except Exception as e:print('E|',u,e);continue
    m=re.search(r'data-product_variations="([^"]*)"',x);V=[]
    if m:
        for q in [y for y in (json.loads(html.unescape(m[1])) or []) if isinstance(y.get('attributes'),dict) or y.get('attributes')==[]]:V.append([' / '.join(str(y) for y in dict(q['attributes'] or {}).values()),q['display_price'],q['display_regular_price'],int(bool(q['is_in_stock'])),'bo' if q.get('backorders_allowed') else ''])
    o=re.findall(r'<option value="([^"]+)"',x)[:30]
    d=re.search(r'class="[^"]*short-description[^"]*"[^>]*>(.*?)</div>',x,re.S);d=' '.join(html.unescape(re.sub('<[^>]+>',' ',d[1])).split())[:260] if d else ''
    k=re.search(r'id="tab-description"[^>]*>(.*?)</div>',x,re.S);k=' '.join(html.unescape(re.sub('<[^>]+>',' ',k[1])).split())[:260] if k else ''
    print('V|'+json.dumps([u.split('/tuote/')[1],n,V,o if not V else [],d,k],ensure_ascii=False),flush=True)
