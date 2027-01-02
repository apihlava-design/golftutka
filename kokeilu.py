import json,re,html,lukijat as L
p=lambda x:re.sub(r'\s+',' ',html.unescape(re.sub('<[^>]+>',' ',re.sub(r'(?s)<(style|script).*?</\1>','',x or '')))).strip()
def sh(u,m):
    k=L.Kauppa(u,1.5);n=0
    for s in range(1,15):
        e=json.loads(k.lataa(f'{u}/products.json?limit=250&page={s}'))['products']
        if not e: break
        for q in e: n+=1; print(m+'|'+json.dumps([q['handle'],q['title'],q['vendor'],q['product_type'],q['tags'],[[float(v['price']),float(v['compare_at_price'] or 0),int(v['available']),v['title']] for v in q['variants']],p(q['body_html'])[:200]],ensure_ascii=False))
    print('MAARA',u,n)
def woo(u,m):
    k=L.Kauppa(u,2);n=0
    for s in range(1,40):
        e=json.loads(k.lataa(f'{u}/wp-json/wc/store/v1/products?per_page=100&page={s}'))
        for q in e:
            n+=1;h=q['prices'];print(m+'|'+json.dumps([html.unescape(q['slug']),html.unescape(q['name']),q['permalink'],q['type'],[c['name'] for c in q['categories']],[h['price'],h['regular_price'],(h.get('price_range') or {})],[q['is_in_stock'],q.get('is_on_backorder'),q.get('is_purchasable'),(q.get('stock_availability') or {}).get('text')],[[t['name'],[x['name'] for x in t['terms']]] for t in q.get('attributes',[])],p(q.get('short_description') or q.get('description'))[:260]],ensure_ascii=False))
        if len(e)<100: break
    print('MAARA',u,n)
def yrita(f,*a):
    try: f(*a)
    except Exception as e: print('VIRHE',a,repr(e))
yrita(woo,'https://birdieman.fi','Y'); yrita(sh,'https://vilicustomgolf.fi','V')
for u in('https://customclubs.fi','https://www.customclubs.fi'):
    try:
        k=L.Kauppa(u,1);t=k.lataa(u+'/') or '';print('C|',u,len(t),[x for x in('mycashflow','woocommerce','cdn.shopify','vilkas','magento','prestashop','wixstatic','squarespace') if x in t.lower()],p(t)[:800]);print('CL|',sorted(set(re.findall(r'href="([^"#]+)"',t)))[:90])
    except Exception as e: print('VIRHE',u,repr(e));continue
    yrita(sh,u,'X'); yrita(woo,u,'X'); break
def sivu(u,o,m=2600):
    try:
        k=L.Kauppa(o,1);t=p(k.lataa(u));i=[x.start() for x in re.finditer(r'(?i)toimituskul|postikul|rahti|ilmai',t)];print('TK|',u,' ... '.join(t[max(0,a-160):a+260] for a in i[:7])[:m])
    except Exception as e: print('VIRHE',u,repr(e))
sivu('https://birdieman.fi/toimitusehdot/','https://birdieman.fi')
sivu('https://vilicustomgolf.fi/policies/shipping-policy','https://vilicustomgolf.fi'); sivu('https://vilicustomgolf.fi/pages/toimitusehdot','https://vilicustomgolf.fi')
for x in('/policies/shipping-policy','/toimitusehdot/','/pages/toimitusehdot'): sivu('https://customclubs.fi'+x,'https://customclubs.fi')
