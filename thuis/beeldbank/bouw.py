"""Bouwt beeldbank.js (met de eerste foto's erin) en beeldbank.json (alle foto's, compact) voor de nieuwe beeldbank.
python3 thuis/beeldbank/bouw.py --uit _site   (--items items.json: gebruik eerder opgehaalde gegevens)"""
import argparse, datetime, html, json, pathlib, re, time, urllib.request, collections
HIER = pathlib.Path(__file__).parent
W = 'https://www.moza.nu'
PRE = 'https://images.squarespace-cdn.com/content/v1/628d431ddfd99d21e74e153d/'
EERSTE = 36

def js(u, tries=4):
    for k in range(tries):
        try:
            r = urllib.request.Request(u, headers={'User-Agent': 'Mozilla/5.0 (moza-thuis)'})
            return json.loads(urllib.request.urlopen(r, timeout=90).read())
        except Exception:
            if k == tries - 1: raise
            time.sleep(10 * (k + 1))
def haal():
    out, u, cats = [], '/beeldbank?format=json', None
    for _ in range(40):
        j = js(W + u); out += j.get('items') or []
        cats = cats or [(c['id'], c['shortSlug'], c['displayName']) for c in (j.get('nestedCategories') or {}).get('categories') or []]
        p = j.get('pagination') or {}
        if not p.get('nextPage'): break
        u = p['nextPageUrl'] + '&format=json'; time.sleep(1)
    return out, cats
def kaal(s): return re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', s or ''))).strip()
def datum(ex, i):
    m = re.search(r'datum:\s*(\d{1,2})-(\d{1,2})-(\d{4})', ex, re.I) or re.search(r'verschenen op MOZA\.nu:\s*(\d{1,2})-(\d{1,2})-(\d{4})', ex, re.I)
    if m: return int(m[3]) * 10000 + int(m[2]) * 100 + int(m[1])
    m = re.search(r'expositie MENA,\s*(\d{4})', ex) or re.search(r'\((20\d\d)\)', i['title'])
    return int(m[1]) * 10000 if m else 0
KOP = r'(?=\s+(?:datum|plek|verschenen|gemaakt|MOZA|formaat|beeldnummer|Prijs|deze foto|Beeldinf|Omschrijving|Over deze)|\s*$)'

def bouw(items, cats):
    weg = {'basis', 'premium', 'speciaal', 'archief'}
    cats = [c for c in cats if c[1] not in weg]
    ci = {c[0]: n for n, c in enumerate(cats)}
    M, F = [], []
    for i in items:
        if 'test' in (i.get('tags') or []): continue
        b = (i.get('items') or [{}])[0]; src = (b.get('assetUrl') or i.get('assetUrl') or '').split('?')[0]
        if not src or src.endswith('/'): continue
        ex = kaal(i.get('excerpt')); m = re.search(r'fotograaf:\s*(.+?)' + KOP, ex)
        mk = m[1].strip() if m else 'Kaja Sariwating'
        if mk not in M: M.append(mk)
        v = (i.get('variants') or [{}])[0]; p = float((v.get('priceMoney') or i.get('priceMoney') or {}).get('value') or 0)
        if re.search('niet beschikbaar', ex, re.I): p = 0
        try: w, h = map(int, (b.get('originalSize') or i.get('originalSize') or '3x2').split('x'))
        except Exception: w, h = 3, 2
        r = round(w / h, 3) if h else 1.5
        F.append([i['title'].strip(), i['fullUrl'].split('/p/')[-1], src.replace(PRE, ''), r, M.index(mk), datum(ex, i), p,
                  [ci[c] for c in i.get('categoryIds') or [] if c in ci], ' '.join(i.get('tags') or [])])
    # om in rond te kijken: reeksen om en om, zodat je geen veertig foto's van dezelfde dag achter elkaar ziet
    F.sort(key=lambda f: -f[5])
    G = collections.OrderedDict()
    for f in F: G.setdefault(re.sub(r'\s*\d+$', '', f[0]) if re.search(r'\s\d+$', f[0]) else (f[5], f[4]), []).append(f)
    L, rij = [], list(G.values())
    while rij:
        for g in rij: L.append(g.pop(0))
        rij = [g for g in rij if g]
    n = collections.Counter(c for f in L for c in f[7])
    # thema's met de meeste foto's vooraan; bijna lege thema's laten we weg uit de rij (de pagina zelf blijft werken)
    volg = sorted(range(len(cats)), key=lambda k: -n[k]); nr = {k: x for x, k in enumerate(volg)}
    for f in L: f[7] = [nr[c] for c in f[7]]
    C = [[cats[k][1], cats[k][2], n[k]] for k in volg]
    return dict(m=M, c=C, n=len(L), f=L)

if __name__ == '__main__':
    a = argparse.ArgumentParser(); a.add_argument('--uit', required=True); a.add_argument('--items'); a.add_argument('--cats'); a = a.parse_args()
    if a.items: it = json.load(open(a.items)); ct = json.load(open(a.cats))
    else: it, ct = haal()
    D = bouw(it, ct)
    assert D['n'] > 1000, 'te weinig foto\'s, niets geschreven'
    uit = pathlib.Path(a.uit); uit.mkdir(parents=True, exist_ok=True)
    (uit / 'beeldbank.json').write_text(json.dumps(D, ensure_ascii=False, separators=(',', ':')))
    kort = dict(D, f=D['f'][:EERSTE])
    css = re.sub(r'\s*\n\s*', '', (HIER / 'stijl.css').read_text())
    s = (HIER / 'script.js').read_text().replace('/*DATA*/null', json.dumps(kort, ensure_ascii=False, separators=(',', ':'))).replace('/*CSS*/""', json.dumps(css, ensure_ascii=False))
    (uit / 'beeldbank.js').write_text(s)
    print('beeldbank', D['n'], 'foto\'s,', len(s), 'tekens js')
