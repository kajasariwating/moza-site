"""Maakt feeds/google-merchant.xml uit de Toko Buku van moza.nu.

Google Merchant Center haalt dit bestand elke dag op (gegevensbron 'Bestand' met een URL).
Zo staan alle fysieke producten met de actuele prijs, voorraad, foto en ISBN in Google Shopping.
Draait automatisch via .github/workflows/google-feed.yml.
"""
import html, json, re, sys, urllib.request
from xml.sax.saxutils import escape

SITE = 'https://www.moza.nu'
UIT = 'feeds/google-merchant.xml'
VERZENDING = '4.95 EUR'  # brievenbus PostNL, 1 boek
UITSLUITEN = re.compile(r'doneer|jaarsteun|vriend|abonnement|beschadigd', re.I)


def haal(url):
    req = urllib.request.Request(url, headers={'User-Agent': 'moza-feed/1.0 (+https://www.moza.nu)'})
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.load(r)


def alle_producten():
    url, items = SITE + '/store?format=json', []
    for _ in range(30):
        j = haal(url)
        items += j.get('items') or []
        p = j.get('pagination') or {}
        if not p.get('nextPage'):
            break
        url = p['nextPageUrl'] + '&format=json'
    return items


def tekst(h):
    h = re.sub(r'<ul[^>]*>.*?</ul>', ' ', h or '', flags=re.S)  # speclijst (taal, band, ISBN) niet in de omschrijving
    h = re.sub(r'</(p|li|h\d)>', '. ', h)
    t = html.unescape(re.sub(r'<[^>]+>', ' ', h))
    t = re.sub(r'\s+', ' ', t).strip()
    t = re.sub(r'(\.\s*){2,}', '. ', t)
    return t[:4900]


def geld(m):
    return '%.2f EUR' % float((m or {}).get('value') or 0)


def isbn_ok(g):
    g = re.sub(r'\D', '', g or '')
    if len(g) != 13:
        return None
    s = sum(int(c) * (1 if i % 2 == 0 else 3) for i, c in enumerate(g[:12]))
    return g if (10 - s % 10) % 10 == int(g[12]) else None


def beschikbaar(it, v):
    tags = [t.lower() for t in it.get('tags') or []]
    if any(re.match(r'label:\s*pre-?order', t) for t in tags):
        return 'preorder'
    return 'in_stock' if v.get('unlimited') or (v.get('qtyInStock') or 0) > 0 else 'out_of_stock'


def regel(naam, waarde):
    return '      <g:%s>%s</g:%s>\n' % (naam, escape(str(waarde)), naam) if waarde not in (None, '') else ''


def main():
    items = alle_producten()
    if len(items) < 20:
        sys.exit('Te weinig producten gevonden (%d); feed niet bijgewerkt.' % len(items))
    uit, n = [], 0
    for it in items:
        if it.get('productType') != 1 or UITSLUITEN.search(it.get('urlId', '') + ' ' + it.get('title', '')):
            continue
        vs = it.get('variants') or []
        if not vs:
            continue
        v = vs[0]
        fotos = [x.get('assetUrl') for x in it.get('items') or [] if x.get('assetUrl')] or [it.get('assetUrl')]
        fotos = [f.split('?')[0] for f in fotos if f and 'images.squarespace-cdn.com' in f]
        if not fotos:
            continue
        tags = it.get('tags') or []
        auteurs = [t.split(':', 1)[1].strip() for t in tags if t.lower().startswith('auteur:')]
        isbn = isbn_ok(v.get('gtin')) or isbn_ok(v.get('sku'))
        boek = bool(isbn and isbn.startswith(('978', '979')))
        titel = it['title'] + (' – ' + ' & '.join(auteurs) if auteurs else '')
        b = '    <item>\n'
        b += regel('id', it['id'])
        b += regel('title', titel[:150])
        b += regel('description', tekst(it.get('excerpt')) or it['title'])
        b += regel('link', SITE + it['fullUrl'])
        b += regel('image_link', fotos[0] + '?format=1500w')
        for f in fotos[1:10]:
            b += regel('additional_image_link', f + '?format=1500w')
        b += regel('availability', beschikbaar(it, v))
        b += regel('price', geld(v.get('priceMoney')))
        if v.get('onSale'):
            b += regel('sale_price', geld(v.get('salePriceMoney')))
        b += regel('condition', 'new')
        if isbn:
            b += regel('gtin', isbn)
        else:
            b += regel('identifier_exists', 'no')
        if boek:
            b += regel('google_product_category', '784')  # Media > Boeken
        b += '      <g:shipping><g:country>NL</g:country><g:price>%s</g:price></g:shipping>\n' % VERZENDING
        b += '    </item>\n'
        uit.append(b)
        n += 1
    xml = ('<?xml version="1.0" encoding="UTF-8"?>\n'
           '<rss version="2.0" xmlns:g="http://base.google.com/ns/1.0">\n  <channel>\n'
           '    <title>Toko Buku – MOZA.nu</title>\n    <link>%s/store</link>\n'
           '    <description>Boeken, muziek en prints over de Molukken</description>\n%s  </channel>\n</rss>\n'
           % (SITE, ''.join(uit)))
    open(UIT, 'w', encoding='utf-8').write(xml)
    print('%d producten in %s' % (n, UIT))


if __name__ == '__main__':
    main()
