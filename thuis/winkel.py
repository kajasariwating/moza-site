"""Maakt lijst-winkel.json: het hele aanbod van de Toko Buku als klein lijstje (zo'n 18 kB in plaats van 1,2 MB).
De winkelpagina (mz-blok moza-v3r-js in de code-injectie) bouwt zich hiermee meteen op en haalt daarna de actuele
prijzen en voorraad uit Squarespace. Draait elk uur mee in dorp.yml. Kopieert ook de kleine omslagen uit thuis/winkel/."""
import argparse, json, pathlib, re, shutil, time, urllib.request
HIER = pathlib.Path(__file__).parent
W = 'https://www.moza.nu'

def js(u, tries=4):
    for k in range(tries):
        try:
            r = urllib.request.Request(u, headers={'User-Agent': 'Mozilla/5.0 (moza-winkel)', 'Accept': '*/*'})
            return json.loads(urllib.request.urlopen(r, timeout=60).read().decode('utf-8'))
        except Exception:
            if k == tries - 1: raise
            time.sleep(10 * (k + 1))

def getal(m):
    try: return float((m or {}).get('value'))
    except (TypeError, ValueError): return None

def regel(i):
    vs = i.get('variants') or []; v = vs[0] if vs else {}
    img = (((i.get('items') or [{}])[0].get('assetUrl')) or i.get('assetUrl') or '').split('?')[0]
    lab = next((m[1] for m in (re.match(r'label:\s*(.+)$', t, re.I) for t in i.get('tags') or []) if m), '')
    isbn = re.search(r'97[89][\d\-\s]{10,14}', (i.get('excerpt') or '') + ' ' + (i.get('body') or ''))
    return {'id': i['id'], 't': i['title'], 'u': i['fullUrl'], 'img': img, 'tags': i.get('tags') or [], 'cats': i.get('categoryIds') or [],
            'ex': 'ISBN ' + isbn[0].strip() if isbn else '', 'p': getal(v.get('priceMoney')), 'sp': getal(v.get('salePriceMoney')) if v.get('onSale') else None,
            'un': any(x.get('unlimited') for x in vs), 'q': sum(x.get('qtyInStock') or 0 for x in vs), 'lab': lab, 'added': i.get('addedOn') or 0}

def main():
    a = argparse.ArgumentParser(); a.add_argument('--uit', default='_site'); uit = pathlib.Path(a.parse_args().uit)
    (uit / 'winkel').mkdir(parents=True, exist_ok=True)
    for f in (HIER / 'winkel').glob('*.webp'): shutil.copy(f, uit / 'winkel' / f.name)
    out, u = [], W + '/store?format=json'
    for _ in range(20):
        j = js(u); out += [regel(i) for i in j.get('items') or []]; p = j.get('pagination') or {}
        if not p.get('nextPage'): break
        u = W + p['nextPageUrl'] + ('&' if '?' in p['nextPageUrl'] else '?') + 'format=json'; time.sleep(1)
    if len(out) < 20: raise SystemExit('te weinig producten: niets geschreven')
    s = json.dumps({'t': int(time.time() * 1000), 'items': out}, ensure_ascii=False, separators=(',', ':'))
    (uit / 'lijst-winkel.json').write_text(s); print('lijst-winkel.json', len(out), 'producten', len(s))
def veilig():
    """Lukt het ophalen niet, neem dan het vorige lijstje mee. De winkel gebruikt het alleen als het jonger is dan 12 uur."""
    try: main()
    except (Exception, SystemExit) as x:
        print('LET OP:', x); uit = pathlib.Path(next((s for a, s in zip(__import__('sys').argv, __import__('sys').argv[1:]) if a == '--uit'), '_site'))
        (uit / 'lijst-winkel.json').write_text(json.dumps(js('https://live.moza.nu/lijst-winkel.json', 1), ensure_ascii=False, separators=(',', ':')))
if __name__ == '__main__': veilig()
