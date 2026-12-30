"""Bouwt live.moza.nu: een pagina per dorp, per eilandgroep, een zoekpagina en een sitemap.

Gebruik:  python3 dorp/bouw.py [--uit _site] [--alleen slug,slug] [--zonder-live]
"""
import argparse, heapq, html, json, math, re, shutil, sys
from urllib.parse import quote
from datetime import datetime, timedelta, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

sys.path.insert(0, str(Path(__file__).resolve().parent))
import data as D  # noqa: E402
import taal as T  # noqa: E402
import og as OG  # noqa: E402
import kalender as KAL  # noqa: E402
from shapely.geometry import Polygon, MultiPolygon, Point, box  # noqa: E402
from shapely.strtree import STRtree  # noqa: E402
from shapely.ops import unary_union  # noqa: E402

SITE = 'https://live.moza.nu'
HIER = Path(__file__).resolve().parent
WIT, NL = T.WIT, ZoneInfo('Europe/Amsterdam')


def tijd_nl(t, nu, waar='in het dorp', hoofd=True):
    """Tijd in Nederland voorop, met de tijd in de Molukken tussen haakjes."""
    tn, nn = t.astimezone(NL), nu.astimezone(NL)
    w = T.wanneer(tn, nn)
    if hoofd:
        w = w[0].upper() + w[1:]
    return f'{w} om {tn:%H:%M} ({t.astimezone(WIT):%H:%M} {waar})'
e = html.escape

# ---------------------------------------------------------------- geometrie

KM_LAT = 110.57


def km_xy(la, lo, la0, lo0):
    return ((lo - lo0) * 111.32 * math.cos(math.radians(la0)), (la - la0) * KM_LAT)


def poly_km(rings, la0, lo0):
    ps = []
    for r in rings:
        if len(r) >= 3:
            p = Polygon([km_xy(a, b, la0, lo0) for a, b in r])
            if not p.is_valid:
                p = p.buffer(0)
            if not p.is_empty:
                ps.append(p)
    if not ps:
        return None
    return unary_union(ps)


def poly_deg(rings):
    ps = []
    for r in rings or []:
        if len(r) >= 3:
            p = Polygon([(b, a) for a, b in r])
            if not p.is_valid:
                p = p.buffer(0)
            if not p.is_empty:
                ps.append(p)
    return unary_union(ps) if ps else None


# ---------------------------------------------------------------- per dorp: brand

def branden_bij(d, geo, punten, nu):
    """Branden binnen de grens of tot 5 km erbuiten, afgelopen 7 dagen."""
    if not punten:
        return []
    la0, lo0 = d['la'], d['lo']
    gk = poly_km(d['grens'], la0, lo0) if d['grens'] else Point(0, 0).buffer(1.0)
    uit = []
    for p in punten:
        if (nu - p['t']).total_seconds() > 7 * 86400:
            continue
        x, y = km_xy(p['la'], p['lo'], la0, lo0)
        pt = Point(x, y)
        dist = gk.distance(pt)
        if dist > 5 or math.hypot(x, y) > 40:  # niet: losse stukjes grond heel ver weg
            continue
        uit.append(dict(p, binnen=dist == 0, rand=dist, km=math.hypot(x, y),
                        richting=T.richting(la0, lo0, p['la'], p['lo'])))
    # tel hoe vaak dezelfde plek binnen 12 uur gezien is (andere satelliet of overkomst)
    for p in uit:
        p['keer'] = sum(1 for q in uit if abs((q['t'] - p['t']).total_seconds()) < 12 * 3600
                        and T.km_tussen(p['la'], p['lo'], q['la'], q['lo']) < 1.0)
    # voeg punten samen die binnen 1 km en 12 uur van elkaar liggen (een brand, meerdere metingen)
    uit.sort(key=lambda p: p['t'], reverse=True)
    groepen = []
    for p in uit:
        for g in groepen:
            if T.km_tussen(p['la'], p['lo'], g['la'], g['lo']) < 1.0 and abs((g['t'] - p['t']).total_seconds()) < 12 * 3600:
                g['keer'] = max(g['keer'], p['keer'])
                if p['conf'] == 'h':
                    g['conf'] = 'h'
                g['binnen'] = g['binnen'] or p['binnen']
                break
        else:
            groepen.append(dict(p))
    groepen.sort(key=lambda p: (not p['binnen'], -p['t'].timestamp()))
    return groepen


# ---------------------------------------------------------------- per dorp: bevingen

def bevingen_bij(d, lijst, nu):
    if lijst is None:
        return None
    gevoeld, klein = [], 0
    for q in lijst:
        km = T.km_tussen(d['la'], d['lo'], q['la'], q['lo'])
        if km > 600:
            continue
        i = min(T.mmi(q['mag'], km, q['diepte']), q.get('mmimax') or 99)
        if i >= T.VOELBAAR:
            gevoeld.append(dict(q, km=km, mmi=i))
        elif km < 150:
            klein += 1
    gevoeld.sort(key=lambda q: q['t'], reverse=True)
    return {'gevoeld': gevoeld, 'klein': klein, 'perjaar': len(gevoeld)}


# ---------------------------------------------------------------- per dorp: weer, lucht, zee

def uren(r, veld):
    h = r.get('hourly') or {}
    tijden = h.get('time') or []
    waarden = h.get(veld) or []
    return [(datetime.fromisoformat(t).replace(tzinfo=WIT), v) for t, v in zip(tijden, waarden)]


def weer_bij(r, nu):
    if not r:
        return None
    cur = r.get('current') or {}
    dag = r.get('daily') or {}
    regen = uren(r, 'precipitation')
    nu_regen = (cur.get('precipitation') or 0) >= 0.2
    vooruit = [(t, v) for t, v in regen if nu <= t + timedelta(hours=1) <= nu + timedelta(hours=12)]
    if nu_regen:
        eind = next((t for t, v in vooruit if (v or 0) < 0.2 and t > nu), None)
        regenzin = f'Regen tot ongeveer {eind.hour}:00' if eind else 'Regen de komende uren'
    else:
        start = next((t for t, v in vooruit if (v or 0) >= 0.3), None)
        regenzin = f'Regen vanaf ongeveer {start.hour}:00' if start else 'Droog de komende uren'
    dagen = []
    op = dag.get('sunrise') or []
    onder = dag.get('sunset') or []
    for i, (t, tmax, code) in enumerate(zip(dag.get('time') or [], dag.get('temperature_2m_max') or [], dag.get('weather_code') or [])):
        x = {'t': datetime.fromisoformat(t).replace(tzinfo=WIT), 'tmax': tmax, 'code': code,
             'tmin': (dag.get('temperature_2m_min') or [None] * 9)[i],
             'kans': (dag.get('precipitation_probability_max') or [None] * 9)[i]}
        if i < len(op) and op[i] and i < len(onder) and onder[i]:
            x['op'] = datetime.fromisoformat(op[i]).replace(tzinfo=WIT)
            x['onder'] = datetime.fromisoformat(onder[i]).replace(tzinfo=WIT)
        dagen.append(x)
    wind = uren(r, 'wind_speed_10m')
    wrichting = cur.get('wind_direction_10m')
    return {'temp': cur.get('temperature_2m'), 'code': cur.get('weather_code'), 'regenzin': regenzin,
            'dagen': dagen, 'wind': wind, 'wrichting': wrichting, 'wsnel': cur.get('wind_speed_10m')}


def lucht_bij(r, nu):
    if not r:
        return None
    per = {}
    for t, v in uren(r, 'pm2_5'):
        if v is None:
            continue
        per.setdefault(t.date(), []).append(v)
    dagen = []
    for dt in sorted(per):
        vs = per[dt]
        if len(vs) < 6:
            continue
        dagen.append({'d': dt, 'pm': sum(vs) / len(vs)})
    if not dagen:
        return None
    vandaag = next((x for x in dagen if x['d'] == nu.date()), None)
    return {'dagen': dagen, 'vandaag': vandaag}


def zee_bij(rz, rw, nu):
    if not rz or not rw:
        return None
    golf = uren(rz, 'wave_height')
    if not any(v is not None for _, v in golf):
        return None
    wind = rw['wind'] if rw else []
    morgen = (nu + timedelta(days=1)).date()
    delen = []
    for naam, a, b in (('Ochtend', 6, 12), ('Middag', 12, 18), ('Avond', 18, 22)):
        g = [v for t, v in golf if t.date() == morgen and a <= t.hour < b and v is not None]
        w = [v for t, v in wind if t.date() == morgen and a <= t.hour < b and v is not None]
        if not g:
            return None
        delen.append({'naam': naam, 'golf': max(g), 'wind': max(w) if w else None})
    return {'delen': delen}


# ---------------------------------------------------------------- nieuws

def nieuws_bij(d, items, dubbel=False, plekken=()):
    """Stukken op moza.nu die dit dorp noemen. Hebben meer dorpen deze naam (dubbel), dan moet het stuk
    ook de streek noemen (kecamatan, eiland of eilandgroep), zodat Waer op Banda niet bij Waer op Kei komt."""
    if not items:
        return []
    import re
    namen = {d['naam'], d['officieel']}
    pats = [re.compile(r'(?<![\w-])' + re.escape(n) + r'(?![\w-])', re.I) for n in namen if len(n) >= 3]
    uit = [it for it in items if any(p.search(it['tekst']) for p in pats)]
    if dubbel:
        streek = set()
        for s in plekken:
            s = re.sub(r'^(Kepulauan|Pulau-Pulau|Pulau|Kec\.?)\s+', '', (s or '').strip(), flags=re.I)
            s = re.sub(r'-eilanden$', '', s)
            if len(s) >= 3:
                streek.add(s)
        sp = [re.compile(r'(?<![\w-])' + re.escape(s) + r'(?![\w-])', re.I) for s in streek]
        uit = [it for it in uit if any(p.search(it['tekst']) for p in sp)]
    uit.sort(key=lambda x: x['t'], reverse=True)
    return uit[:2]



# ---------------------------------------------------------------- foto's uit de beeldbank

def fotos_bij(d, items, dubbel=False, plekken=()):
    """Foto's uit de beeldbank van dit dorp. Afspraak: de EERSTE tag van een foto is het dorp waar hij gemaakt is
    (Porto, Saparua, ...). Zo komt een foto uit Porto met een bordje 'Haria' niet bij Haria. Hebben meer dorpen
    deze naam (dubbel), dan moet de streek (kecamatan, eiland of eilandgroep) ook in de tags of de titel staan."""
    if not items:
        return []
    namen = {d['naam'].lower(), d['officieel'].lower()}
    uit = [it for it in items if it['tags'] and it['tags'][0].strip().lower() in namen]
    if dubbel:
        streek = set()
        for s in plekken:
            s = re.sub(r'^(Kepulauan|Pulau-Pulau|Pulau|Kec\.?)\s+', '', (s or '').strip(), flags=re.I)
            for v in (s, re.sub(r'-eilanden$', '', s)):
                if len(v) >= 3:
                    streek.add(v.lower())
        def heeft(it):
            if streek & {t.strip().lower() for t in it['tags']}:
                return True
            return any(re.search(r'(?<![\w-])' + re.escape(v) + r'(?![\w-])', it['titel'], re.I) for v in streek)
        uit = [it for it in uit if heeft(it)]
    uit.sort(key=lambda x: -(x.get('d') or 0))
    return uit


def foto_blok(naam, fotos):
    """Blok 'Foto's uit X' met hooguit 6 foto's uit de beeldbank en altijd de oproep om foto's in te sturen."""
    U = 'utm_source=kabar&utm_medium=dorpspagina&utm_campaign=fotos-uit-dorp'
    oproep = (f'<p class="foto-oproep"><b>Heb jij foto\'s uit {e(naam)}?</b> Stuur ze in voor de beeldbank van MOZA.nu. '
              f'Je naam staat er altijd bij. <a href="https://www.moza.nu/uploaden?{e(U)}" data-ev="Kabar: foto insturen">Foto\'s insturen voor de beeldbank</a></p>')
    if not fotos:
        return f'<section aria-labelledby="h-foto" class="fotos"><h2 id="h-foto">Foto\'s uit {e(naam)}</h2>{oproep}</section>'
    tegels = ''.join(
        f'<a class="foto" href="{e(x["url"])}?{e(U)}" data-ev="Kabar: foto beeldbank">'
        f'<img src="{e(x["img"])}?format=500w" alt="{e(x["titel"])}" loading="lazy" width="500" height="333"></a>'
        for x in fotos[:6])
    tag = next((t for t in fotos[0]['tags'] if t.strip().lower() == naam.lower()), naam)
    n = len(fotos)
    tekst = f'Alle {n} foto\'s uit {e(naam)} in de beeldbank' if n > 1 else f'De foto uit {e(naam)} in de beeldbank'
    meer = f'<p class="foto-meer"><a href="https://www.moza.nu/beeldbank?tag={quote(tag)}&amp;{e(U)}">{tekst}</a></p>'
    return (f'<section aria-labelledby="h-foto" class="fotos"><h2 id="h-foto">Foto\'s uit {e(naam)}</h2>'
            f'<div class="fotogrid">{tegels}</div>{meer}{oproep}</section>')


# ---------------------------------------------------------------- ligt het dorp aan zee?

_LAND = {}


# ---------------------------------------------------------------- per dorp: kennisbank en artikelen die het dorp noemen
# Zelfde regels als de dorpslinks op moza.nu (bron/footer.html, mz-dorp-js): een plaatswoord ervoor, of de streek
# staat in het stuk; nooit direct na een voornaam (familienaam); dubbele dorpsnamen alleen met de streek erbij.
DORP_STOP = set('batu air baru kota desa pasar kampung ambon maluku seram buru banda saparua haruku nusalaut kei aru tanimbar '
                'ternate tidore halmahera bacan obi sula morotai wetar kisar leti babar masohi tual namlea piru lease manusela '
                'leihitu salahutu leitimor jakarta java papua indonesia nederland holland bali makassar merdeka nusantara '
                'rajawali dwiwarna pattimura laha pela raja soa sopi kenari lola'.split())
PLAATS_RE = re.compile(r'(?:^|[\s(])(?:in|uit|naar|bij|nabij|vanuit|rond|dorp|dorpen|het dorp|negeri|kampong|kampongs|kampung|desa|ohoi|soa)\s+$', re.I)


def _hoofd(w):
    return bool(w) and w[0].isupper() and any(c.islower() for c in w[1:])


def noemt_dorp(tekst, naam, streek_ok):
    pat = re.compile(r'(?<![\w-])' + re.escape(naam) + r'(?![\w-])')
    for m in pat.finditer(tekst):
        voor, na = tekst[:m.start()], tekst[m.end():]
        plaats = bool(PLAATS_RE.search(voor))
        vm = re.search(r'(?:^|\s)(\S+)\s+$', voor)
        if vm and _hoofd(vm.group(1).strip('"\'(“‘')) and not plaats and not re.search(r'[.!?:]\s+\S+\s+$', voor):
            continue  # voornaam ervoor: familienaam
        nm = re.match(r'\s+(\S+)', na)
        if nm and _hoofd(nm.group(1)) and not plaats:
            continue  # gevolgd door een woord met hoofdletter: deel van een naam
        if plaats or streek_ok:
            return True
    return False


def moza_bij(d, lijsten, dubbel, plekken, al=()):
    """Kennisbank- en lezen-artikelen die dit dorp echt noemen. Hooguit 4, kennisbank eerst."""
    naam = d['naam']
    if len(naam) < 4 or naam.lower() in DORP_STOP or not naam[0].isupper():
        return []
    streek = set()
    for s in plekken:
        s = re.sub(r'^(Kepulauan|Pulau-Pulau|Pulau|Kec\.?)\s+', '', (s or '').strip(), flags=re.I)
        s = re.sub(r'-eilanden$', '', s)
        if len(s) >= 3:
            streek.add(s)
    sp = [re.compile(r'(?<![\w-])' + re.escape(s) + r'(?![\w-])') for s in streek]
    uit, gezien = [], set(al)
    for soort, items in lijsten:
        for it in items or []:
            if it['url'] in gezien or naam not in it['tekst']:
                continue
            tekst = it['titel'] + '. ' + it['tekst']
            streek_ok = any(p.search(tekst) for p in sp)
            if dubbel and not streek_ok:
                continue
            if noemt_dorp(tekst, naam, streek_ok):
                gezien.add(it['url'])
                uit.append(dict(it, soort=soort, keer=tekst.count(naam)))
    uit.sort(key=lambda x: (x['soort'] != 'kennisbank', -x['keer'], -x['t'].timestamp()))
    return uit[:4]


# ---------------------------------------------------------------- eilanden (voor het eilandkaartje op moza.nu)
# naam, sleutel, groep, regex op de kecamatan (None = hele groep), hoofdplaats (slug, naam; None = grootste dorp)
EILANDEN = [
    ('Ambon', 'ambon', 'ambon', None, ('honipopu', 'de stad Ambon')),
    ('Lease-eilanden', 'lease', 'lease', None, ('saparua', 'Saparua')),
    ('Saparua', 'saparua', 'lease', r'^Saparua', ('saparua', 'Saparua')),
    ('Haruku', 'haruku', 'lease', r'^Pulau Haruku', ('haruku', 'Haruku')),
    ('Nusalaut', 'nusalaut', 'lease', r'^Nusa ?Laut', None),
    ('Seram', 'seram', 'seram', None, ('namaelo', 'Masohi')),
    ('Buru', 'buru', 'buru', None, ('namlea', 'Namlea')),
    ('Banda', 'banda', 'banda', None, ('nusantara', 'Banda Neira')),
    ('Banda-eilanden', 'banda-eilanden', 'banda', None, ('nusantara', 'Banda Neira')),
    ('Kei', 'kei', 'zuidoost', r'^(Kei|Pulau Dullah|Kur|Pulau-Pulau Kur|Hoat Sorbay|Manyeuw|Tayando)', ('tual', 'Tual')),
    ('Aru', 'aru', 'zuidoost', r'^(Aru|Pulau-Pulau Aru|Sir-Sir)', ('siwa-lima', 'Dobo')),
    ('Tanimbar', 'tanimbar', 'zuidoost', r'^(Tanimbar|Selaru|Wermaktian|Wertamrian|Kormomolin|Nirunmas|Wuar Labobar|Fordata|Molu Maru)', ('saumlaki', 'Saumlaki')),
    ('Ternate', 'ternate', 'noord', r'^(Kota Ternate|Pulau Ternate|Ternate Barat)', ('gamalama', 'de stad Ternate')),
    ('Tidore', 'tidore', 'noord', r'^Tidore', None),
    ('Halmahera', 'halmahera', 'noord', r'^(Galela|Gane|Ibu|Jailolo|Kao|Kota Maba|Loloda(?! Kepulauan)|Maba|Malifut|Oba|Patani|Sahu|Tabona|Tobelo|Wasile|Weda)', ('sofifi', 'Sofifi')),
    ('Bacan', 'bacan', 'noord', r'^Bacan', ('labuha', 'Labuha')),
    ('Obi', 'obi', 'noord', r'^Obi', ('laiwui', 'Laiwui')),
    ('Morotai', 'morotai', 'noord', r'^Morotai', ('daruba', 'Daruba')),
    ('Sula', 'sula', 'noord', r'^(Sanana|Sulabesi|Mangoli)', None),
    ('Taliabu', 'taliabu', 'noord', r'^Taliabu', None),
    ('Makian', 'makian', 'noord', r'Makian', None),
    ('Wetar', 'wetar', 'zuidwest', r'^Wetar', ('ilwaki', 'Ilwaki')),
    ('Kisar', 'kisar', 'zuidwest', r'^Kisar', ('wonreli', 'Wonreli')),
    ('Leti', 'leti', 'zuidwest', r'^Pulau Leti', None),
    ('Babar', 'babar', 'zuidwest', r'Babar', ('tepa', 'Tepa')),
]


def eiland_kort(naam, sleutel, groep, rx, hoofd, rows, kort, brand_per, nu, begrip):
    lijst = [d for d in rows if d['groep'] == groep and (rx is None or re.search(rx, d['kec']))]
    if not lijst:
        return None
    inw = sum((d.get('inw') or {}).get('n') or 0 for d in lijst)
    if hoofd and any(d['slug'] == hoofd[0] for d in lijst):
        hs, hn = hoofd
    else:
        top = max(lijst, key=lambda d: (d.get('inw') or {}).get('n') or 0)
        hs, hn = top['slug'], top['naam']
    k = kort.get(hs) or {}
    streek = D.GROEPEN.get(groep, '')
    uit = {'n': naam, 'g': groep, 'w': streek if streek != naam else '', 'd': len(lijst), 'h': hn}
    if inw:
        uit['i'] = inw
    if k.get('t') is not None:
        uit['t'], uit['wt'] = k['t'], k.get('wt', '')
    if begrip.get(naam):
        uit['u'] = begrip[naam]
    bz = None
    if (k.get('b') or {}).get('s') == 'beving':
        bz = {'s': 'beving', 'x': k['b']['x'].replace(f"in {k.get('n', '')} kon voelen", f'op {naam} kon voelen')}
    if not bz:
        vers = [d['naam'] for d in lijst if any(p['binnen'] and (nu - p['t'].astimezone(WIT)) < timedelta(hours=48) for p in brand_per.get(d['code'], []))]
        if vers:
            namen = vers[:3]
            tekst = ', '.join(namen[:-1]) + ' en ' + namen[-1] if len(namen) > 1 else namen[0]
            rest = len(vers) - len(namen)
            bz = {'s': 'brand', 'x': f'De afgelopen twee dagen zag de satelliet brand bij {tekst}' + (f' en nog {rest} andere dorpen.' if rest else '.')}
    if not bz and (k.get('b') or {}).get('s') == 'weer':
        bz = {'s': 'weer', 'x': k['b']['x'].replace(f"in {k.get('n', '')}.", f'op {naam}.')}
    if bz:
        uit['b'] = bz
    return uit


def land(kust_alle):
    """Alle eilanden als één geheel, zodat grenzen tussen kabupaten niet als kust tellen."""
    if 'eilanden' not in _LAND:
        ps = []
        for polys in kust_alle.values():
            for poly in polys:
                if poly and len(poly[0]) >= 3:
                    try:
                        p = Polygon([(b, a) for a, b in poly[0]])
                        p = p if p.is_valid else p.buffer(0)
                        if not p.is_empty:
                            ps.append(p)
                    except Exception:
                        pass
        u = unary_union(ps).buffer(0.003).buffer(-0.003)
        eil = list(u.geoms) if hasattr(u, 'geoms') else [u]
        _LAND['eilanden'] = (eil, STRtree(eil))
    return _LAND['eilanden']


def eiland_van(d, kust_alle):
    """Het eiland waar het dorp op ligt (of het dichtstbijzijnde binnen 2 km)."""
    eil, boom = land(kust_alle)
    pt = Point(d['lo'], d['la'])
    kand = [eil[i] for i in boom.query(pt.buffer(0.02))]
    if not kand:
        return None
    best = min(kand, key=lambda g: g.distance(pt))
    return best if best.distance(pt) < 0.02 else None


def aan_kust(d, kust_alle, geo):
    """Dorp ligt aan zee als de huizen binnen 1,5 km van de kust staan
    (of, zonder plek van de huizen, als de grond van het dorp tot aan zee loopt)."""
    eil, boom = land(kust_alle)
    km = 1 / 111.0
    pt = Point(d['lo'], d['la'])
    h = d.get('hoogte')
    if h is not None and h > 60:  # dorp in de bergen
        return False
    if d.get('echt') or geo is None:
        bevat = [eil[i] for i in boom.query(pt) if eil[i].contains(pt)]
        if not bevat:
            return True
        return bevat[0].exterior.distance(pt) <= 1.5 * km
    rond = [eil[i] for i in boom.query(geo) if eil[i].intersects(geo)]
    if not rond:
        return True
    return any(geo.distance(p.exterior) <= 0.3 * km for p in rond)


# ---------------------------------------------------------------- kaart (svg)

def kaart_svg(d, geo, buren, kust, brandpunten, wrichting):
    la0, lo0 = d['la'], d['lo']
    g = poly_km(d['grens'], la0, lo0) if d['grens'] else Point(0, 0).buffer(0.8)
    minx, miny, maxx, maxy = g.buffer(2.5).bounds
    for p in brandpunten:
        x, y = km_xy(p['la'], p['lo'], la0, lo0)
        minx, miny, maxx, maxy = min(minx, x - 1), min(miny, y - 1), max(maxx, x + 1), max(maxy, y + 1)
    W, H = 360, 250
    w, h = maxx - minx, maxy - miny
    if w / h < W / H:
        extra = (h * W / H - w) / 2
        minx, maxx = minx - extra, maxx + extra
    else:
        extra = (w * H / W - h) / 2
        miny, maxy = miny - extra, maxy + extra
    s = W / (maxx - minx)
    vak = box(minx, miny, maxx, maxy)
    tol = 0.8 / s

    def pad(geom):
        geom = geom.intersection(vak).simplify(tol)
        if geom.is_empty:
            return ''
        polys = [geom] if isinstance(geom, Polygon) else [x for x in getattr(geom, 'geoms', []) if isinstance(x, Polygon)]
        out = []
        for p in polys:
            for ring in [p.exterior] + list(p.interiors):
                cs = list(ring.coords)
                if len(cs) < 3:
                    continue
                out.append('M' + 'L'.join(f'{(x - minx) * s:.1f} {(maxy - y) * s:.1f}' for x, y in cs) + 'Z')
        return ''.join(out)

    land = ''
    for poly in kust:
        if not poly or len(poly[0]) < 3:
            continue
        try:
            pk = Polygon([km_xy(a, b, la0, lo0) for a, b in poly[0]],
                         [[km_xy(a, b, la0, lo0) for a, b in r] for r in poly[1:] if len(r) >= 3])
            if not pk.is_valid:
                pk = pk.buffer(0)
        except Exception:
            continue
        if pk.intersects(vak):
            land += pad(pk)
    buurlijn = ''
    for b in buren:
        pk = poly_km(b['grens'], la0, lo0)
        if pk is not None and pk.intersects(vak):
            buurlijn += pad(pk)
    eigen = pad(g)
    stukken = [f'<svg viewBox="0 0 {W} {H}" role="img" aria-label="Kaart van de grond van {e(d["naam"])} met plekken waar brand is gezien">',
               f'<rect width="{W}" height="{H}" fill="var(--zee)"/>']
    if land:
        stukken.append(f'<path d="{land}" fill="var(--land)" fill-rule="evenodd"/>')
    if buurlijn:
        stukken.append(f'<path d="{buurlijn}" fill="none" stroke="var(--mut)" stroke-width="1" stroke-opacity=".6"/>')
    stukken.append(f'<path d="{eigen}" fill="var(--lijn)" fill-opacity=".16" stroke="var(--lijn)" stroke-width="3" fill-rule="evenodd"/>')
    x0, y0 = (0 - minx) * s, (maxy - 0) * s
    stukken.append(f'<rect x="{x0 - 6:.1f}" y="{y0 - 6:.1f}" width="12" height="12" fill="#1A1E45" stroke="#fff" stroke-width="1.5"/>')
    stukken.append(f'<text x="{x0 + 10:.1f}" y="{y0 + 4:.1f}" font-size="12" font-weight="800" fill="var(--inkt)" paint-order="stroke" stroke="var(--land)" stroke-width="3">{e(d["naam"])}</text>')
    for i, p in reversed(list(enumerate(brandpunten[:9], 1))):
        x, y = km_xy(p['la'], p['lo'], la0, lo0)
        px, py = (x - minx) * s, (maxy - y) * s
        kleur = '#8EE6C4' if i == 1 else '#EE6AA4'
        stukken.append(f'<circle cx="{px:.1f}" cy="{py:.1f}" r="{9 if i == 1 else 7}" fill="{kleur}" stroke="#1A1E45" stroke-width="2"/>')
        stukken.append(f'<text x="{px:.1f}" y="{py + 4:.1f}" font-size="10" font-weight="900" text-anchor="middle" fill="#1A1E45">{i}</text>')
    if wrichting is not None:
        naar = (wrichting + 180) % 360
        stukken.append(f'<g transform="translate({W - 30} {H - 34})"><circle r="20" fill="var(--papier)" stroke="var(--rand)" stroke-width="2"/>'
                       f'<g transform="rotate({naar:.0f})"><path d="M0 12V-11M-6 -4L0 -11L6 -4" fill="none" stroke="var(--lijn)" stroke-width="3"/></g></g>'
                       f'<text x="{W - 30}" y="{H - 4}" font-size="11" font-weight="800" text-anchor="middle" fill="var(--inkt)">Wind</text>')
    stukken.append('</svg>')
    return ''.join(stukken)


# ---------------------------------------------------------------- html-stukken

ICON_ZOEK = '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" aria-hidden="true"><circle cx="11" cy="11" r="7"/><path d="M20 20l-4-4"/></svg>'

PLAUSIBLE = ('<script>(function(){if(!/(^|\\.)moza\\.nu$/.test(location.hostname))return;'
             'if(/\\bClaude\\/\\d|ClaudeBot|Claude-(User|SearchBot|Web)|anthropic|HeadlessChrome|Lighthouse/i.test(navigator.userAgent||"")||navigator.webdriver===true)return;'
             'if(/(?:^|; )mz_noc=1/.test(document.cookie)){try{document.cookie="mz_noc=1; max-age=34560000; path=/; domain=.moza.nu; SameSite=Lax; Secure"}catch(e){}return}try{if(localStorage.getItem("plausible_ignore")==="true")return}catch(e){}'
             'var s=document.createElement("script");s.defer=true;s.setAttribute("data-domain","moza.nu");'
             's.src="https://plausible.io/js/script.js";document.head.appendChild(s)})();</script>')


# ---------------------------------------------------------------- menubalk onderin, delen en Meer (zoals op moza.nu)

_IC = {
    'home': '<path d="M3 11l9-7 9 7v10h-6v-6H9v6H3z"/>',
    'agenda': '<rect x="4" y="5" width="16" height="15"/><path d="M4 10h16M8 3v4M16 3v4"/>',
    'kaart': '<path d="M9 4L3 7v13l6-3 6 3 6-3V4l-6 3zM9 4v13M15 7v13"/>',
    'meer': '<path d="M4 6h16M4 12h16M4 18h16"/>',
    'deel': '<circle cx="18" cy="5" r="2.5"/><circle cx="6" cy="12" r="2.5"/><circle cx="18" cy="19" r="2.5"/><path d="M8.2 10.8l7.6-4.4M8.2 13.2l7.6 4.4"/>',
    'wa': '<path d="M4 20l1.4-4.2A8 8 0 1 1 8.4 19z"/>',
    'post': '<rect x="3" y="5" width="18" height="14"/><path d="M3 7l9 6 9-6"/>',
    'x': '<path d="M6 6l12 12M18 6L6 18"/>',
    'terug': '<path d="M19 12H5M11 6l-6 6 6 6"/>',
}


def kec_id(kec):
    """Anker voor een kecamatan op de eilandpagina, bv. 'kec-leitimur-selatan'."""
    return 'kec-' + D.slugify(kec)


def km_kort(km):
    """Afstand tussen twee dorpen, kort: '800 m', '3 km', '12 km'."""
    if km < 1:
        return f'{max(100, round(km * 10) * 100)} m'
    return f'{round(km)} km'


def ic(n, w='2.2'):
    return f'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{_IC[n]}</svg>'


MZ = 'https://www.moza.nu'
UTM = 'utm_source=kabar&utm_medium=balk'
MEER_LINKS = [('/lezen', 'Lezen', 'Nieuws en verhalen'), ('/weten', 'Kennisbank', 'Uitleg van MOZA'),
              ('/onderzoek', 'Onderzoek', 'Studies van anderen'), ('/organisaties', 'Organisaties', 'Zoek een organisatie'),
              ('/jaartallen', 'Jaartallen', 'Molukse geschiedenis tot nu'), ('/podium', 'Podium', 'Deel jouw verhaal'),
              ('/uploaden', 'Insturen', 'Tip de redactie'), ('/boekenplank', 'Boekenplank', 'Boekentips'),
              ('/store', 'Toko Buku', 'Boeken en prints')]


def onder_html(deel):
    t, x = deel
    balk = (f'<nav id="mz-onder" aria-label="Menu van MOZA">'
            f'<a href="{MZ}/?{UTM}">{ic("home")}Voorpagina</a>'
            f'<a href="{MZ}/evenementen?{UTM}"><span class="ag">{ic("agenda")}</span>Agenda</a>'
            f'<button type="button" class="deel" data-deel aria-label="Deel deze pagina"><span class="dl">{ic("deel")}</span>Deel</button>'
            f'<a href="{MZ}/kaarten?{UTM}">{ic("kaart")}<span class="ld" aria-hidden="true"></span>Kaarten</a>'
            f'<button type="button" data-meer aria-label="Meer: menu van MOZA" aria-expanded="false" aria-controls="mzk-meer">{ic("meer")}Meer</button></nav>')
    sluit = f'<button type="button" class="x" data-x aria-label="Sluiten">{ic("x", "2.4")}</button>'
    deelvel = (f'<div id="mzk-deel" class="vel"><div class="dk" data-x></div><section role="dialog" aria-modal="true" aria-labelledby="mzk-deel-h">'
               f'<div class="vkop"><h2 id="mzk-deel-h">Deel deze pagina</h2>{sluit}</div>'
               f'<span class="lbl">Dit bericht staat al klaar</span><div class="msg"></div>'
               f'<a class="wa" target="_blank" rel="noopener">{ic("wa")}Stuur via WhatsApp</a>'
               f'<div class="twee"><a class="fb" target="_blank" rel="noopener">Facebook</a><button type="button" class="kp">Kopieer link</button></div>'
               f'<button type="button" class="ander">Andere app kiezen</button></section></div>')
    def u(pad):
        return f'{MZ}{pad}?{UTM}'
    rijen = ''.join(f'<a href="{u(pad)}"><b>{n}</b><span>{o}</span></a>' for pad, n, o in MEER_LINKS)
    meervel = ('<div id="mzk-meer" aria-label="Menu" hidden><div class="mz-mm">'
               '<a class="mm-kabar" href="/"><span class="kb-mini" aria-hidden="true">KABAR<small><span>M</span><span>A</span><span>L</span><span>U</span><span>K</span><span>U</span></small></span><span class="kt"><b>Kabar Maluku</b><span>Check jouw dorp →</span></span></a>'
               f'<nav class="mm-main" aria-label="Menu">{rijen}</nav>'
               f'<a class="mm-acct" href="{u("/account")}"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="8" r="4"></circle><path d="M4 21a8 8 0 0 1 16 0"></path></svg><b>Mijn MOZA</b><span>Inloggen en bestellingen</span></a>'
               f'<button type="button" class="mm-lees" onclick="mzGroot()">{_AA}<span><b>Leeshulp</b><small>Grotere letters aan of uit</small></span></button>'
               f'<div class="mm-don"><p>Onze verhalen zijn gratis te lezen. Dat kan dankzij donaties.</p><a class="mm-btn" href="{u("/doneer")}">Doneer</a></div>'
               f'<div class="mm-over"><span class="mm-l">Over MOZA</span><p>Informatie over Molukkers in Nederland, voor en door Molukkers.</p><div class="mm-links"><a href="{u("/over-moza")}">Over MOZA</a><a href="{u("/team")}">Team</a><a href="{u("/verantwoording")}">Verantwoording</a></div></div>'
               '<a class="mm-wa" href="https://whatsapp.com/channel/0029VaA4StPIt5rs5FadnH1d" target="_blank" rel="noopener"><svg viewBox="0 0 24 24" fill="none" stroke="#1f8f4e" stroke-width="1.9" aria-hidden="true"><path d="M4 20l1.3-4A8 8 0 1 1 8 18.7z"></path></svg><span><b>Volg MOZA op WhatsApp.</b> Het laatste Molukse nieuws op je telefoon.</span></a>'
               f'<a class="mm-beeld" href="{u("/beeldbank")}"><b>Beeldbank</b><span>Foto’s van Molukkers in Nederland door de jaren heen</span></a>'
               '</div></div>')
    data = json.dumps({'t': t, 'e': x}, ensure_ascii=False).replace('</', '<\\/')
    return balk + deelvel + meervel + f'<script>window.MZK_DEEL={data}</script><script src="/onder.js?v={VERSIE}" defer></script><script src="/kop.js?v={VERSIE}" defer></script>'


DEEL_STANDAARD = ('Kabar Maluku Live', 'Check wat er speelt in jouw dorp in de Molukken: brand, weer, zee en aardbevingen. Ieder uur bijgewerkt.')


_AA = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M3 19 8 5l5 14M4.8 14h6.4"/><path d="M15 19l3.5-9 3.5 9M16 16.5h5"/></svg>'
_MAAN = '<svg class="maan-i" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M20 14.5A8 8 0 1 1 9.5 4a6.5 6.5 0 0 0 10.5 10.5z"/></svg>'
_ZON = '<svg class="zon-i" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" aria-hidden="true"><circle cx="12" cy="12" r="4.5"/><path d="M12 2v2.5M12 19.5V22M2 12h2.5M19.5 12H22M4.9 4.9l1.8 1.8M17.3 17.3l1.8 1.8M4.9 19.1l1.8-1.8M17.3 6.7l1.8-1.8"/></svg>'
_TAS = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linejoin="round" aria-hidden="true"><path d="M6 8h12l-1 13H7z"/><path d="M9 8V6a3 3 0 0 1 6 0v2"/></svg>'
_U = 'utm_source=kabar&utm_medium=kop'
MOZAKOP = ('<div class="mzkop"><a class="mzkb" href="/" aria-label="Kabar Maluku Live, naar de startpagina"><span class="kb">KABAR<small aria-hidden="true"><span>M</span><span>A</span><span>L</span><span>U</span><span>K</span><span>U</span></small><i></i></span></a>'
           '<a class="mzlogo" href="https://www.moza.nu/?' + _U + '" aria-label="MOZA, naar de voorpagina">MOZA</a>'
           '<nav class="mznav" aria-label="Menu van MOZA">' + ''.join(
               f'<a href="https://www.moza.nu{u}?{_U}">{n}</a>' for u, n in
               [('/lezen', 'Lezen'), ('/weten', 'Kennis'), ('/podium', 'Podium'), ('/evenementen', 'Agenda'), ('/boekenplank', 'Boekenplank'), ('/store', 'Toko Buku')]) + '</nav>'
           '<span class="mzik"><button type="button" class="mzib" aria-label="Grotere letters aan of uit" onclick="mzGroot()">' + _AA + '</button>'
           '<button type="button" class="mzib" aria-label="Nachtmodus aan of uit" onclick="mzThema()">' + _MAAN + _ZON + '</button>'
           '<a class="mztas" href="https://www.moza.nu/cart?' + _U + '" aria-label="Winkelmandje op moza.nu">' + _TAS + '</a></span>'
           '<a class="mzdon" href="https://www.moza.nu/doneer?' + _U + '">Doneer</a></div>')

# ---------- Kop op de computer: Kabar-logo met de tegels Delen, Ander dorp en Homepage MOZA ----------
_ZU = 'utm_source=kabar&utm_medium=kop'
MZD = ''


def _mz(pad):
    return f'{MZ}{pad}?{_ZU}'


def _sv(d, extra=''):
    return f'<svg viewBox="0 0 24 24" aria-hidden="true"{extra}>{d}</svg>'


_IC_KAL = '<rect x="4" y="5" width="16" height="15" rx="1"/><path d="M4 10h16M9 3v4M15 3v4"/>'
_IC_KAART = '<path d="M3 6l6-2 6 2 6-2v14l-6 2-6-2-6 2z"/><path d="M9 4v14M15 6v14"/>'
_IC_KRANT = '<path d="M4 5h13v14H6a2 2 0 0 1-2-2z"/><path d="M17 9h3v8a2 2 0 0 1-2 2"/><path d="M7 9h7M7 13h7"/>'
_IC_BOEK = '<path d="M4 5.5A2.5 2.5 0 0 1 6.5 3H20v15H6.5A2.5 2.5 0 0 0 4 20.5z"/><path d="M4 20.5A2.5 2.5 0 0 0 6.5 23H20"/>'
_IC_TAS = '<path d="M6 8h12l-1 12H7z"/><path d="M9 8V6.5a3 3 0 0 1 6 0V8"/>'
_IC_INFO = '<circle cx="12" cy="12" r="9"/><path d="M12 11v6M12 7.5v.5"/>'
_IC_AA = '<path d="M3 19 8 5l5 14M4.8 14h6.4"/><path d="M15 19l3.5-9 3.5 9M16 16.5h5"/>'
# Meer-menu zoals op moza.nu. Bij Kaarten staat geen Kabar-link, want je bent er al.
MEER_G = [
    ('Lezen', '/lezen', '#2A339C', '#2A339C', _IC_KRANT, [('Net binnen', '/lezen'), ('Nieuws uit Maluku', '/nieuws/maluku'), ('Van de redactie', '/lezen#categorie-van-de-redactie'), ('Erkenning', '/lezen#categorie-erkenning'), ('Molukse wijk', '/lezen#categorie-molukse-wijk'), ('Erfgoed', '/lezen#categorie-erfgoed'), ('Cultuur', '/lezen#categorie-cultuur')]),
    ('Rubrieken', '/lezen/tag/rubriek', '#1A1E45', '#FFDD57', _IC_KAL, [('Alle rubrieken', '/lezen/tag/rubriek'), ('Kabar Maluku Live', '/lezen/tag/Kabar+Maluku+Live'), ('Achter de foto', '/lezen/tag/Achter+de+foto'), ('Leeswijzer', '/lezen/tag/Leeswijzer'), ('Woord van de week', '/lezen/tag/Woord+van+de+week'), ('Dit weekend', '/lezen/tag/Dit+weekend'), ('Deze week toen', '/lezen/tag/Deze+week+toen'), ('Jullie zeiden', '/lezen/tag/Jullie+zeiden'), ('MOZA deze maand', '/lezen/tag/MOZA+deze+maand')]),
    ('Kennis', '/weten', '#D9468A', '#EE6AA4', _IC_BOEK, [('Kennisbank', '/weten'), ('Begrippenlijst', '/begrippen'), ('Sejarah Maluku', '/sejarah-maluku'), ('Jaartallen', '/jaartallen'), ('Onderzoek', '/onderzoek'), ('Organisaties', '/organisaties')]),
    ('Kaarten', '/kaarten', '#2E9E78', '#8EE6C4', _IC_KAART, [('Bosbranden', '/kaarten/bosbranden'), ('Weer en zee', '/kaarten/weer-en-zee'), ('Aardbevingen', '/kaarten/aardbevingen'), ('Luchtkwaliteit', '/kaarten/luchtkwaliteit'), ('Bos en ontbossing', '/kaarten/bos-en-ontbossing'), ('Rampen', '/kaarten/rampen'), ('Zeewater', '/kaarten/zeewater'), ('Satellietbeeld', '/kaarten/satelliet'), ('Vulkanen', '/kaarten/vulkanen'), ('Regen', '/kaarten/regen'), ('Eb en vloed', '/kaarten/getij'), ('Koraalriffen', '/kaarten/koraal'), ('Forten en specerijen', '/kaarten/forten'), ('Talen van de Molukken', '/kaarten/talen'), ('Overtochten 1951', '/kaarten/overtochten-1951'), ('Vluchten', '/kaarten/vluchten'), ('Molukse wijken', '/kaarten/molukse-wijken'), ('Grafstatus', '/kaarten/grafstatus')]),
    ('Agenda', '/evenementen', '#2E9E78', '#8EE6C4', _IC_KAL, [('Alle evenementen', '/evenementen'), ('Evenement aanmelden', '/uploaden')]),
    ('Doe mee', '/podium', '#1A1E45', '#FFDD57', _IC_KAL, [('Agenda', '/evenementen'), ('Podium', '/podium'), ('Insturen', '/uploaden'), ('Beeldbank', '/beeldbank')]),
    ('Winkel en steun', '/store', '#1A1E45', '#1A1E45', _IC_TAS, [('Toko Buku', '/store'), ('Boekenplank', '/boekenplank'), ('Doneer', '/doneer'), ('Maandelijks doneren', '/maandelijks-doneren')]),
    ('Over MOZA', '/over-moza', '#1A1E45', '#EDDCB8', _IC_INFO, [('Over MOZA', '/over-moza'), ('Team', '/team'), ('Verantwoording', '/verantwoording')]),
]


def mozakop_desktop():
    logo = ('<a class="dlogo" href="/" aria-label="Kabar Maluku Live, naar de startpagina"><span class="kb">KABAR<small aria-hidden="true">'
            '<span>M</span><span>A</span><span>L</span><span>U</span><span>K</span><span>U</span></small><span class="sr">Maluku</span><i></i></span><span class="lv">LIVE</span></a>')
    # Naast het logo: de tabs van moza.nu met Meer en de tegels Delen en Ander dorp. Rechts leesbaarheid en nachtmodus.
    tabs = (f'<nav class="tb" aria-label="Menu van MOZA"><a href="{_mz("/")}">Voorpagina MOZA</a><a href="{_mz("/lezen")}">Net binnen</a><a href="{_mz("/nieuws/maluku")}">Maluku</a>'
            '<button type="button" class="meer" aria-expanded="false" aria-controls="mzd-mp"><span>Meer</span><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M6 9l6 6 6-6"/></svg></button></nav>')
    tegels = ('<span class="dtgs">'
              f'<button type="button" class="dtg deel" data-deel aria-label="Deel deze pagina">{ic("deel")}<span>Delen</span></button>'
              f'<a class="dtg ander" href="/" aria-label="Ander dorp zoeken">{ICON_ZOEK}<span>Ander dorp</span></a></span>')
    rechts = ('<span class="dr">'
              '<button type="button" class="dlh" onclick="mzGroot()" aria-label="Grotere letters aan of uit" title="Leeshulp: grotere letters"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">' + _IC_AA + '</svg></button>'
              '<button type="button" class="dth" onclick="mzThema()" aria-label="Nachtmodus aan of uit" title="Nachtmodus"><svg class="i-moon" viewBox="0 0 24 24" aria-hidden="true"><path d="M21 12.8A9 9 0 1 1 11.2 3a7 7 0 0 0 9.8 9.8z"/></svg><svg class="i-sun" viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="12" r="4.5"/><path d="M12 2v2M12 20v2M4.9 4.9l1.4 1.4M17.7 17.7l1.4 1.4M2 12h2M20 12h2M4.9 19.1l1.4-1.4M17.7 6.3l1.4-1.4"/></svg></button>'
              f'<a class="mzlogo dmoza" href="{_mz("/")}" aria-label="MOZA, naar de voorpagina van moza.nu" title="Naar moza.nu">MOZA</a>'
              '</span>')
    def groep(naam, pad, kl, bg, ico, items):
        donker = bg not in ('#2A339C', '#1A1E45')
        lijst = ''.join(f'<li><a href="{_mz(u)}">{n}</a></li>' for n, u in items)
        return (f'<div class="mg"><span class="ico" style="background:{bg};color:{"#1A1E45" if donker else "#fff"}">{_sv(ico)}</span>'
                f'<h3><a href="{_mz(pad)}" style="color:{kl}">{naam}</a></h3><ul>{lijst}</ul></div>')
    # Zes kolommen; Winkel en steun onder Agenda en Over MOZA onder Doe mee, zodat ze niet ver naar beneden staan
    groepen = ''.join('<div class="mk">' + ''.join(groep(*MEER_G[k]) for k in kol) + '</div>' for kol in [[0], [1], [2], [3], [4, 6], [5, 7]])
    mp = f'<div class="mp" id="mzd-mp" hidden>{groepen}</div>'
    r1 = f'<div class="d1">{logo}{tabs}{tegels}{rechts}</div>{mp}'
    return f'<div id="mzd" data-nosnippet>{r1}</div>'


# Rustige stijl (30-12-2026). De rekenaar komt uit dist/roze/roze.js en staat als eerste script in de head, de blokkleuren
# (static/roze.css) staan achter de eigen opmaak. Ontbreekt het bestand, dan blijft de oude stijl staan. Terug: zet ROZE op ''.
try:
    ROZE = (HIER.parent / 'dist' / 'roze' / 'roze.js').read_text(encoding='utf8').strip()
    ROZE_CSS = (HIER / 'static' / 'roze.css').read_text(encoding='utf8')
    if '</script' in ROZE.lower():
        ROZE = ''
except OSError:
    ROZE = ROZE_CSS = ''
ROZE_KOP = f'<script id="mz-roze-js">{ROZE}</script>\n' if ROZE else ''
ROZE_STIJL = '<style id="mz-roze-live" data-kleur-vast>' + re.sub(r'\s*\n\s*', '', re.sub(r'/\*.*?\*/', '', ROZE_CSS, flags=re.S)) + '</style>\n' if ROZE else ''
DORPCSS = '/dorp.css'


def roze_css(uit):
    """Zet een al omgerekende dorp.css in roze/, zodat bezoekers de oude kleuren niet eerst even zien.
    Zonder node rekent roze.js het bestand in de browser om."""
    global DORPCSS
    if not ROZE:
        return
    import subprocess
    try:
        x = subprocess.run(['node', '-e', 'require(process.argv[1]);process.stdout.write(globalThis.css(require("fs").readFileSync(process.argv[2],"utf8")))',
                            str((HIER.parent / 'dist' / 'roze' / 'roze.js').resolve()), str((HIER / 'static' / 'dorp.css').resolve())],
                           capture_output=True, text=True, encoding='utf8', timeout=60, check=True).stdout
        if len(x) < 10000:
            raise ValueError('omgerekende css te kort')
        (uit / 'roze').mkdir(exist_ok=True)
        (uit / 'roze' / 'dorp.css').write_text(x, encoding='utf8')
        DORPCSS = '/roze/dorp.css'
    except Exception as ex:  # noqa
        print('  dorp.css niet vooraf omgerekend:', ex)


def pagina(titel, omschrijving, pad, body, extra_head='', robots='index,follow', deel=DEEL_STANDAARD, app_titel='Kabar',
           og='/og.png', og_alt='Kabar Maluku Live, powered by MOZA. Wat speelt er bij jouw dorp?'):
    return f'''<!doctype html>
<html lang="nl">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
{ROZE_KOP}<script>(function(){{var d=document.documentElement,t=null;try{{t=localStorage.getItem('moza-theme')}}catch(e){{}}if(t==='dark'||(!t&&window.matchMedia&&matchMedia('(prefers-color-scheme: dark)').matches))d.classList.add('moza-dark');
try{{if(localStorage.getItem('mzk-groot')==='1')d.classList.add('mzk-groot')}}catch(e){{}}
window.mzGroot=function(){{var g=d.classList.toggle('mzk-groot');try{{localStorage.setItem('mzk-groot',g?'1':'0')}}catch(e){{}}}};
window.mzThema=function(){{var dk=!d.classList.contains('moza-dark');d.classList.toggle('moza-dark',dk);try{{localStorage.setItem('moza-theme',dk?'dark':'light')}}catch(e){{}};var m=document.querySelector('meta[name=theme-color]');if(m)m.content=dk?'#16183A':'#2A339C'}}}})();</script>
<title>{e(titel)}</title>
<meta name="description" content="{e(omschrijving)}">
<link rel="canonical" href="{SITE}{pad}">
<meta name="robots" content="{robots}">
<meta name="google-site-verification" content="d_LFz6BhzOvggjPcIRrdEZJacTM0pHkf1FeWmQoROfk">
<meta property="og:title" content="{e(titel)}">
<meta property="og:description" content="{e(omschrijving)}">
<meta property="og:url" content="{SITE}{pad}">
<meta property="og:site_name" content="Kabar Maluku Live">
<meta property="og:type" content="website">
<meta property="og:image" content="{SITE}{og}">
<meta property="og:image:width" content="1200"><meta property="og:image:height" content="630">
<meta property="og:image:alt" content="{e(og_alt)}">
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#2A339C">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Hanken+Grotesk:wght@400;700;800;900&family=Fraunces:ital,wght@1,600&display=swap" rel="stylesheet">
<link rel="stylesheet" href="{DORPCSS}?v={VERSIE}">
<link rel="icon" href="/favicon.svg" type="image/svg+xml">
<link rel="apple-touch-icon" href="/apple-touch-icon.png">
<link rel="manifest" href="/manifest.webmanifest">
<meta name="theme-color" content="#2A339C">
<meta name="apple-mobile-web-app-title" content="{e(app_titel)}">
{extra_head}{ROZE_STIJL}{PLAUSIBLE}
</head>
<body>
{MOZAKOP}
{MZD}
<header class="kop"><a class="merk" href="/" aria-label="Kabar Maluku Live, naar de startpagina"><span class="kb">KABAR<small aria-hidden="true"><span>M</span><span>A</span><span>L</span><span>U</span><span>K</span><span>U</span></small><span class="sr">Maluku</span><i></i></span><span class="lv">LIVE</span></a><span class="rechts"><button class="knop deelk" type="button" data-deel aria-label="Deel deze pagina">{ic("deel")}<span class="kt">Delen</span></button><a class="knop ander" href="/" aria-label="Ander dorp zoeken">{ICON_ZOEK}<span class="kt">Ander dorp</span></a></span></header>
{body}
<footer class="voet"><div class="w"><p class="pw">Kabar Maluku Live, powered by <a class="mz" href="https://www.moza.nu" aria-label="MOZA">MOZA</a></p><p>Voor, door en met Molukkers. Bekijk ook <a href="https://www.moza.nu/kaarten">alle kaarten</a> en <a href="https://www.moza.nu/lezen">het laatste nieuws</a> op moza.nu.</p>
<nav class="vl" aria-label="Meer op moza.nu"><a href="https://www.moza.nu/weten?utm_source=kabar&amp;utm_medium=footer">Kennisbank</a><a href="https://www.moza.nu/begrippen?utm_source=kabar&amp;utm_medium=footer">Begrippenlijst</a><a href="https://www.moza.nu/jaartallen?utm_source=kabar&amp;utm_medium=footer">Jaartallen</a><a href="https://www.moza.nu/organisaties?utm_source=kabar&amp;utm_medium=footer">Molukse organisaties</a><a href="https://www.moza.nu/kaarten?utm_source=kabar&amp;utm_medium=footer">Kaarten</a><a href="https://www.moza.nu/evenementen?utm_source=kabar&amp;utm_medium=footer">Agenda</a></nav><p>Klopt er iets niet? <a href="https://www.moza.nu/contact">Laat het ons weten</a>.</p></div></footer>
{onder_html(deel)}
</body>
</html>'''


def klok_js(nu_nl_verschil):
    return ('<script>(function(){var el=document.getElementById("tijd");if(!el)return;function z(){try{el.textContent='
            'new Intl.DateTimeFormat("nl-NL",{timeZone:"Asia/Jayapura",hour:"2-digit",minute:"2-digit"}).format(new Date())}catch(e){}}'
            'z();setInterval(z,30000)})();</script>')


def uurtekst(t):
    return f'{t.hour} uur' if t.minute < 30 else f'half {(t.hour % 12) + 1}'


# ---------------------------------------------------------------- dorpspagina

def samenvatting(d, br, bv, wr, lu, nu):
    """Eén of twee zinnen bovenaan: het belangrijkste eerst."""
    naam = e(d['naam'])
    # zware beving in de afgelopen 3 dagen
    if bv and bv['gevoeld']:
        q = bv['gevoeld'][0]
        if q['mmi'] >= 4.5 and (nu - q['t'].astimezone(WIT)) < timedelta(days=3):
            return (f'{tijd_nl(q["t"], nu)} was er een aardbeving die je in {naam} '
                    f'<b>goed kon voelen</b>. Kijk hieronder hoe sterk.')
    vers = [p for p in br if (nu - p['t'].astimezone(WIT)) < timedelta(hours=48)]
    if vers:
        p = vers[0]
        waar = 'op de grond van het dorp' if p['binnen'] else 'vlak bij de grond van het dorp'
        zin = (f'{tijd_nl(p["t"], nu)} zag de satelliet een brand {waar}, '
               f'<b>{T.afstand(p["km"])}</b> naar {p["richting"]}.')
        if wr and wr.get('wrichting') is not None and (wr.get('wsnel') or 0) >= 5:
            naar = (wr['wrichting'] + 180) % 360
            x, y = km_xy(d['la'], d['lo'], p['la'], p['lo'])
            hoek = (math.degrees(math.atan2(x, y)) + 360) % 360
            verschil = abs((naar - hoek + 180) % 360 - 180)
            if verschil < 50:
                zin += ' De wind blaast de rook vandaag <b>richting het dorp</b>.'
            elif verschil > 130:
                zin += ' De wind blaast de rook vandaag <b>weg van het dorp</b>.'
        return zin
    if lu and lu['vandaag']:
        l = T.lucht(lu['vandaag']['pm'])
        if l and l['code'] in ('ongezond', 'zeerongezond'):
            return f'De lucht in {naam} is vandaag <b>ongezond</b> door rook. {l["advies"]}'
    if wr:
        heet = [x for x in wr['dagen'][:3] if T.hitte(x['tmax']) and T.hitte(x['tmax'])[0] == 'snikheet']
        if heet:
            dagnaam = 'Vandaag' if heet[0]['t'].date() == nu.date() else ('Morgen' if heet[0]['t'].date() == (nu + timedelta(days=1)).date() else T.DAGEN[heet[0]['t'].weekday()].capitalize())
            return f'{dagnaam} wordt het <b>snikheet</b> in {naam}. {T.HITTE_ADVIES}'
    if br:
        return f'Deze week zag de satelliet {"één keer" if len(br) == 1 else str(len(br)) + " keer"} brand in of rond {naam}. Niet in de afgelopen twee dagen.'
    return f'Het is rustig rond {naam}. De satelliet zag de afgelopen week <b>geen brand</b> in of rond het dorp.'



VEERHAVENS = []
VLIEGVELDEN = []
VLIEG_NAAM = {'Pattimura': 'Pattimura (Ambon)', 'Karel Sadsuitubun': 'Karel Sadsuitubun (Langgur)',
              'Mathilda Batlayeri': 'Mathilda Batlayeri (Saumlaki)', 'Sultan Babullah': 'Sultan Babullah (Ternate)',
              'Oesman Sadik': 'Oesman Sadik (Labuha)', 'Emalamo': 'Emalamo (Sanana)', 'Gamar Malamo': 'Gamar Malamo (Galela)',
              'Kuabang Kao': 'Kuabang (Kao)', 'John Becker': 'John Becker (Kisar)', 'Pitu Morotai': 'Pitu (Morotai)',
              'Taliabu Island': 'Taliabu', 'Bandaneira': 'Banda Neira'}
EXTRA_STEDEN = [('Saparua', 'Maluku Tengah'), ('Elat', 'Maluku Tenggara'), ('Tepa', 'Maluku Barat Daya'),
                ('Wonreli', 'Maluku Barat Daya'), ('Ilwaki', 'Maluku Barat Daya'), ('Geser', 'Seram Bagian Timur'),
                ('Kataloka', 'Seram Bagian Timur'), ('Dofa', 'Kepulauan Sula'), ('Benjina', 'Kepulauan Aru'),
                ('Guruapin', 'Halmahera Selatan')]


def rond(x):
    x = float(x)
    if x >= 1000:
        return f'{int(round(x, -2)):,}'.replace(',', '.')
    if x >= 100:
        return str(int(round(x, -1)))
    return str(max(1, int(round(x))))


def norm_naam(x):
    return re.sub(r'[^a-z]', '', x.lower())



ROUTES = {}


def vliegveld_voor(d, eiland=None):
    """Vliegveld op het eiland, of Pattimura/Babullah als die dichterbij ligt. Geeft (naam, la, lo, km hemelsbreed)."""
    if not VLIEGVELDEN:
        return None
    rond_eiland = eiland.buffer(0.03) if eiland is not None else None
    op = [v for v in VLIEGVELDEN if rond_eiland is not None and rond_eiland.contains(Point(v[2], v[1]))]
    groot = [v for v in VLIEGVELDEN if v[0].startswith(('Pattimura', 'Sultan Babullah'))
             and T.km_tussen(d['la'], d['lo'], v[1], v[2]) <= 150]
    kand = (op + groot) or VLIEGVELDEN
    km, v = min(((T.km_tussen(d['la'], d['lo'], v[1], v[2]), v) for v in kand), key=lambda x: x[0])
    return (v[0], v[1], v[2], km) if km < 400 else None


def reis_tekst(d, soort, naam, km):
    """'33 km over de weg', 'met de boot, 40 km hemelsbreed' of (zonder route) 'N km hemelsbreed'."""
    if km < 2:
        return 'vlakbij'
    r = ROUTES.get(d['code'], {}).get(soort)
    if r and r[0] == naam:
        if r[2]:
            return f'met de boot, {round(km)} km hemelsbreed'
        if r[1]:
            return f'{rond(r[1])} km over de weg'
    return f'{round(km)} km hemelsbreed'


def routes_berekenen(rows, kust):
    """Afstand over de weg (OSRM) van elk dorp naar zijn stad en vliegveld -> gegevens/routes.json."""
    import time
    import urllib.request
    taken = {}  # (la, lo) bestemming -> [(code, soort, naam, la, lo)]
    uit = {}
    for d in rows:
        eil = eiland_van(d, kust)
        stad, km = stad_voor(d, eil)
        sla = next(((a, b) for n, a, b in STEDEN if n == stad), None)
        vv = vliegveld_voor(d, eil)
        for soort, naam, dl in (('stad', stad, sla), ('vlieg', vv[0] if vv else None, (vv[1], vv[2]) if vv else None)):
            if not naam or not dl:
                continue
            boot = eil is None or not eil.buffer(0.03).contains(Point(dl[1], dl[0]))
            uit.setdefault(d['code'], {})[soort] = [naam, None, boot]
            if not boot:
                taken.setdefault(dl, []).append((d['code'], soort, d['la'], d['lo']))
    n = 0
    for (bla, blo), lijst in taken.items():
        for i in range(0, len(lijst), 90):
            deel = lijst[i:i + 90]
            coords = ';'.join(f'{lo:.5f},{la:.5f}' for _, _, la, lo in deel) + f';{blo:.5f},{bla:.5f}'
            url = (f'https://router.project-osrm.org/table/v1/driving/{coords}?sources={";".join(str(k) for k in range(len(deel)))}'
                   f'&destinations={len(deel)}&annotations=distance')
            for poging in range(4):
                try:
                    req = urllib.request.Request(url, headers={'User-Agent': 'live.moza.nu (MOZA)'})
                    j = json.load(urllib.request.urlopen(req, timeout=120))
                    break
                except Exception as fout:  # noqa: BLE001
                    print('  opnieuw:', fout)
                    time.sleep(10 * (poging + 1))
            else:
                continue
            for (code, soort, _, _), rij in zip(deel, j.get('distances', [])):
                afst = rij[0] if rij else None
                if afst is not None:
                    uit[code][soort][1] = round(afst / 1000, 1)
            n += 1
            time.sleep(1.2)
    (HIER / 'gegevens' / 'routes.json').write_text(json.dumps(uit, ensure_ascii=False))
    print('routes: verzoeken', n, 'dorpen', len(uit), 'met weg-afstand',
          sum(1 for v in uit.values() for x in v.values() if x[1]))


def kort_blok(d, kust_dorp, eiland=None):
    """Blok 'In het kort': inwoners (BPS), grond (BPS), hoogte, veerhaven of grote plaats."""
    tegels = []
    inw = d.get('inw')
    if inw and inw.get('n'):
        tegels.append(('Mensen', f'{inw["n"]:,}'.replace(',', '.'), f'BPS, {inw["jaar"]}'))
    if inw and inw.get('km2'):
        tegels.append(('Grond', rond(inw['km2'] / 0.00714), 'voetbalvelden groot'))
    h = d.get('hoogte')
    if h is not None:
        waar = ('laag gelegen' if h < 60 else 'in de heuvels' if h < 300 else 'in de bergen')
        tegels.append(('Hoogte', f'{rond(max(h, 1)) if h >= 50 else max(int(h), 1)} meter', waar))
    if eiland is not None:
        zkm = eiland.exterior.distance(Point(d['lo'], d['la'])) * 111.0
        if not eiland.contains(Point(d['lo'], d['la'])) or zkm <= 0.25:
            tegels.append(('Zee', 'Aan zee', 'het dorp ligt aan de kust'))
        elif T.afstand(zkm) == 'vlakbij':
            tegels.append(('Zee', 'Vlakbij', 'de kust is dichtbij'))
        else:
            tegels.append(('Zee', T.afstand(zkm).capitalize() if zkm <= 3 else f'{round(zkm)} km', 'tot de kust'))
    # alleen veerhavens op hetzelfde eiland (met wat ruimte voor steigers in zee)
    zelfde = eiland.buffer(0.015) if eiland is not None else None
    havens = sorted(((T.km_tussen(d['la'], d['lo'], a, b), n) for n, a, b in VEERHAVENS
                     if zelfde is None or zelfde.contains(Point(b, a))), key=lambda x: x[0])[:1]
    if False and kust_dorp and havens and havens[0][0] <= 30:  # veerhavens voorlopig uit: overal zijn steigers
        km, n = havens[0]
        tegels.append(('Veerhaven', n, T.afstand(km) if km >= 0.4 else 'in het dorp'))
    else:
        stad, km = stad_voor(d, eiland)
        if not (d.get('kabnaam', '').startswith('Kota ') or km <= 10):  # dorp ligt al in of bij de stad
            tegels.append(('Afstand tot stad', stad, reis_tekst(d, 'stad', stad, km)))
    v = vliegveld_voor(d, eiland)
    if v:
        vn, _, _, vkm = v
        m = re.match(r'^(.*) \((.*)\)$', vn)
        plaats, veld = (m.group(2), m.group(1)) if m else (vn, '')
        tekst = reis_tekst(d, 'vlieg', vn, vkm)
        tegels.append(('Vliegveld', plaats, f'{veld}, {tekst}' if veld else tekst))
    if len(tegels) < 2:
        return ''
    t = ''.join(f'<div class="tg"><span class="label">{e(l)}</span><b>{e(w)}</b><small>{e(sm)}</small></div>' for l, w, sm in tegels)
    bron = (f'<p class="nb">Bron {"inwoners en grond" if inw.get("km2") else "inwoners"}: BPS, {e(inw["bron"])}.</p>' if inw else '')
    return (f'<section class="overdorp" aria-labelledby="h-over"><p class="label">Over het dorp</p>'
            f'<h2 id="h-over">{e(d["naam"])} in het kort</h2><div class="tegels">{t}</div>{bron}</section>')

def kort_json(d, ctx, nu):
    """Klein bestand voor het dorpskaartje op moza.nu (hover op een dorpsnaam).
    Alleen een bijzonderheid als er echt iets is: beving, brand, zwaar weer of recent nieuws."""
    naam = d['naam']
    br, bv, wr, nw = ctx['br'], ctx['bv'], ctx['wr'], ctx['nw']
    groep = D.GROEPEN.get(d['groep'], '')
    uit = {'n': naam, 'w': ' · '.join(x for i, x in enumerate([d['kec'], groep]) if x and x not in [d['kec'], groep][:i])}
    inw = d.get('inw')
    if inw and inw.get('n'):
        uit['i'] = inw['n']
    if wr and wr.get('temp') is not None:
        uit['t'] = round(wr['temp'])
        uit['wt'] = T.weer_woord(wr['code']).lower() or ''
    bz = None
    if bv and bv['gevoeld']:
        q = bv['gevoeld'][0]
        if q['mmi'] >= 4 and (nu - q['t'].astimezone(WIT)) < timedelta(hours=48):
            bz = {'s': 'beving', 'x': f'{tijd_nl(q["t"], nu)} was er een aardbeving die je in {naam} kon voelen.'}
    if not bz:
        vers = [x for x in br if (nu - x['t'].astimezone(WIT)) < timedelta(hours=48)]
        if vers:
            x = vers[0]
            waar = 'op de grond van het dorp' if x['binnen'] else 'vlak bij het dorp'
            bz = {'s': 'brand', 'x': f'{tijd_nl(x["t"], nu)} zag de satelliet een brand {waar}.'}
    if not bz and wr:
        for dg in wr['dagen'][:2]:
            c = dg.get('code')
            if c in (95, 96, 99) or c in (65, 82):
                dag = 'Vandaag' if dg['t'].date() == nu.date() else 'Morgen'
                bz = {'s': 'weer', 'x': f'{dag} {"onweer" if c in (95, 96, 99) else "zware regen"} verwacht in {naam}.'}
                break
    nw_echt = [x for x in (nw or []) if 'kabar-maluku-live' not in x['url']]  # stukken over de site zelf tellen niet
    if not bz and nw_echt:
        x = nw_echt[0]
        if (nu - x['t'].astimezone(WIT)) < timedelta(days=31):
            bz = {'s': 'nieuws', 'x': html.unescape(x['titel']), 'u': x['url']}
    if bz:
        uit['b'] = bz
    return uit


FAM_EILAND = {'Ambon': 'Ambon', 'Haruku (Lease)': 'Haruku', 'Saparua (Lease)': 'Saparua', 'Nusalaut (Lease)': 'Nusalaut',
              'Seram dan sekitarnya': 'Seram en omgeving'}


def familienamen_koppelen(dorpen_lijst):
    """Familienamen per dorp uit dorp/familienamen_publiek.csv (afgeleid van de redactiesheet, zie
    tools/familienamen_publiek.py) plus losse namen uit Wikipedia (Daftar fam Maluku).
    Geeft (per slug: {'namen', 'bronnen'}, index voor de zoekers)."""
    import csv
    pad = HIER / 'familienamen_publiek.csv'
    if not pad.exists():
        return {}, None
    per_slug, namen, bronnen = {}, {}, {}
    # eigen tak: schrijfwijzen die de redactie als aparte familie ziet (bv. Noija naast Noya). Die staan op de
    # dorpspagina in hun eigen spelling, ook als de zoeker ze samenvoegt.
    ap = HIER / 'aparte_spelling.txt'
    apart = {r.strip().lower() for r in ap.read_text(encoding='utf8').splitlines()
             if r.strip() and not r.startswith('#')} if ap.exists() else set()
    rijen = list(csv.DictReader(open(pad, encoding='utf8')))
    rijen += bevestigd_redactie(rijen, dorpen_lijst)
    # een weergavenaam per familie: de meest voorkomende spelling (zelfde in zoeker en op de dorpspagina)
    telling = {}
    for r in rijen:
        k = D.fam_sleutel(r['familienaam'])
        if k:
            telling.setdefault(k, {})
            telling[k][r['familienaam']] = telling[k].get(r['familienaam'], 0) + 1
    for r in rijen:  # andere schrijfwijzen van dezelfde naam tellen mee als kandidaat
        k = D.fam_sleutel(r['familienaam'])
        if k and D.fam_sleutel(r['schrijfwijze']) == k:
            telling[k].setdefault(r['schrijfwijze'], 0)
    moza = moza_spelling(set(telling))
    for k, w in moza.items():
        telling[k].setdefault(w, 0)

    def nl(n):  # Nederlands-Molukse schrijfwijze: eind op -y, dubbele s, oe
        return bool(re.search(r'y$|ss|oe', n, re.I))
    weergave = {k: sorted(v, key=lambda n: (n[:1].islower(), not nl(n), n != moza.get(k), -v[n], n))[0] for k, v in telling.items()}
    vp = HIER / 'spelling_vast.txt'
    if vp.exists():
        for regel in vp.read_text(encoding='utf8').splitlines():
            regel = regel.strip()
            if regel and not regel.startswith('#'):
                k = D.fam_sleutel(regel)
                if k in weergave:
                    weergave[k] = regel
    # bevestigd of in de hoofdlijst wint van 'genoemd' in hetzelfde dorp
    hoofd = {(r['slug'] or r['dorp'], D.fam_sleutel(r['familienaam'])) for r in rijen if r.get('niveau') != 'genoemd'}
    for r in rijen:
        dk = r['slug'] or r['dorp']
        k = D.fam_sleutel(r['familienaam'])
        if not k:
            continue
        gn = r.get('niveau') == 'genoemd' and (dk, k) not in hoofd
        if r.get('niveau') == 'genoemd' and not gn:
            continue
        item = namen.setdefault(k, {'n': weergave[k], 'k': k, 'd': [], 'g': set(), 'a': set()})
        plek = [r['dorp'], r['slug'], r['eiland']]
        if plek not in item['d']:
            item['d'].append(plek)
        if gn:
            item['g'].add(tuple(plek))
        else:
            item['g'].discard(tuple(plek))
        for sw in (r['schrijfwijze'], r['familienaam']):
            ak = D.fam_sleutel(sw)
            if ak and ak != k:
                item['a'].add(ak)
        b = bronnen.setdefault(dk, [])
        if [r['bron'], r['bron_url']] not in b:
            b.append([r['bron'], r['bron_url']])
        if r['slug']:
            ps = per_slug.setdefault(r['slug'], {'namen': [], 'genoemd': [], 'bronnen': b, 'b_uit': [], 'b_gen': [],
                                                 'twee': r.get('twee_bronnen') == 'ja'})
            if r.get('twee_bronnen') == 'ja':
                ps['twee'] = True
            lijst = ps['genoemd'] if gn else ps['namen']
            label = next((x.strip() for x in (r['familienaam'], r['schrijfwijze']) if x and x.strip().lower() in apart),
                         weergave[k])
            if label not in lijst:
                lijst.append(label)
            bb = ps['b_gen'] if gn else ps['b_uit']
            if [r['bron'], r['bron_url']] not in bb:
                bb.append([r['bron'], r['bron_url']])
    for v in per_slug.values():
        v['namen'].sort(key=str.lower)
        v['genoemd'].sort(key=str.lower)
    los = {}
    try:
        f = D.cached('familienamen2', 168, D.familienamen)
    except Exception as ex:  # noqa
        print('  losse familienamen mislukt:', ex)
        f = None
    alias = {a for v in namen.values() for a in v['a']}
    # dorpsnamen zijn geen losse familienamen (bv. Kaibobo): alleen tonen als ze echt bij een dorp als familie staan
    dorpk = set()
    for z in dorpen_lijst:
        for nm in (z.get('naam') or '', z.get('officieel') or ''):
            nm = nm.strip().lower()
            if nm:
                dorpk |= {nm, re.sub(r'\s+(besar|kecil|lama|baru)$', '', nm)}
    weg = []
    for n in (f or {}).get('los', []):
        k = D.fam_sleutel(n)
        if n.strip().lower() in dorpk and k not in namen and k not in alias:
            weg.append(n)
            continue
        if k and k not in namen and k not in alias and k not in los:
            los[k] = n
    if weg:
        print(f'  losse namen weg omdat het een dorpsnaam is ({len(weg)}):', ', '.join(sorted(set(weg))))
    print(f'  familienamen: {len(namen)} namen in {len(bronnen)} dorpen ({len(per_slug)} met pagina), {len(los)} zonder dorp')
    # compact (v4): dorpenlijst en bronnenlijst een keer, namen verwijzen met nummers. Sleutels rekent de browser zelf uit.
    dorpen, didx, bl, bidx = [], {}, [], {}
    for v in namen.values():
        for pl in v['d']:
            t = tuple(pl)
            if t not in didx:
                didx[t] = len(dorpen)
                dorpen.append(pl)
    for b in bronnen.values():
        for x in b:
            if tuple(x) not in bidx:
                bidx[tuple(x)] = len(bl)
                bl.append(x)
    db = [[bidx[tuple(x)] for x in bronnen.get(dp[1] or dp[0], [])] for dp in dorpen]
    # dorpnummer i = familie uit dat dorp; -(i+1) = alleen genoemd bij dat dorp (een bron). Eerst 'familie uit'.
    def refs(v):
        a = [didx[tuple(p)] for p in v['d'] if tuple(p) not in v['g']]
        return a + [-(didx[tuple(p)] + 1) for p in v['d'] if tuple(p) in v['g']]
    idx = {'v': 4, 'd': dorpen, 's': bl, 'b': db,
           'n': [[v['n'], refs(v)] + ([sorted(v['a'])] if v['a'] else [])
                 for v in sorted(namen.values(), key=lambda v: v['k'])],
           'z': [n for k, n in sorted(los.items())]}
    return per_slug, idx


def aanvul_post():
    pad = HIER / 'aanvul_endpoint.txt'
    post = pad.read_text().strip() if pad.exists() else ''
    return post if re.match(r'^https://script\.google\.com/macros/s/[\w-]+/exec$', post) else ''


REDACTIE = ['MOZA-redactie', 'https://www.moza.nu/']
LEZER = ['Aanvulling van een lezer, bevestigd door de MOZA-redactie', 'https://www.moza.nu/']


def moza_spelling(sleutels):
    """Schrijfwijze van familienamen zoals MOZA ze zelf gebruikt (kennisbank-zoekindex): sleutel -> woord."""
    uit = {}
    try:
        kb = json.loads(D.get('https://live.moza.nu/kbzoek.json') or b'[]')
    except Exception:  # noqa
        return uit
    for a in kb:
        for w in re.findall(r"[A-Z][a-z'’-]{3,}", ' '.join(str(a.get(x, '')) for x in ('t', 'x', 'w'))):
            k = D.fam_sleutel(w)
            if k in sleutels and len(k) >= 5:
                uit.setdefault(k, w)
    return uit


def bevestigd_redactie(rijen, dorpen_lijst=()):
    """Namen met 'ja' in 'Bevestigd door redactie' (redactiesheet), via de web-app (?a=bevestigd: alleen dorp en
    naam). Ze staan altijd in de hoofdlijst van dat dorp, met bron MOZA-redactie."""
    post = aanvul_post()
    if not post:
        return []
    try:
        ruw = json.loads(D.get(post + '?a=bevestigd') or b'[]')
    except Exception as ex:  # noqa
        print('  bevestigde namen ophalen mislukt:', ex)
        return []
    if not isinstance(ruw, list):
        return []
    import sys
    sys.path.insert(0, str(HIER.parent / 'tools'))
    try:
        from familienamen_publiek import dorpnaam, namen as naam_ok, WP_NAAM
    except Exception:  # noqa
        dorpnaam, naam_ok, WP_NAAM = (lambda s: s.strip()), (lambda s: (s.strip(), [])), {}
    per_dorp = {}
    for r in rijen:
        per_dorp.setdefault(r['dorp'].lower(), r)
    zoek = {}
    for z in dorpen_lijst:
        for nm in (z['naam'], z['officieel']):
            zoek.setdefault(nm.lower(), z)
    uit = []
    for x in ruw[:5000]:
        if not isinstance(x, list) or len(x) < 2:
            continue
        d = dorpnaam(str(x[0])[:80])
        d = WP_NAAM.get(d.lower(), d)
        n = naam_ok(str(x[1])[:60])
        if not d or not n:
            continue
        r = per_dorp.get(d.lower())
        if r:
            slug, eil, d = r['slug'], r['eiland'], r['dorp']
        elif d.lower() in zoek:
            z = zoek[d.lower()]
            slug, eil, d = z['slug'], '', z['naam']
        else:
            slug, eil = '', ''
        uit.append({'dorp': d, 'slug': slug, 'eiland': eil, 'familienaam': n[0], 'schrijfwijze': n[0],
                    'bron': (LEZER if len(x) > 2 and x[2] == 'lezer' else REDACTIE)[0], 'bron_url': (LEZER if len(x) > 2 and x[2] == 'lezer' else REDACTIE)[1], 'twee_bronnen': '', 'niveau': 'uit'})
    print(f'  bevestigd door redactie: {len(uit)} namen')
    return uit


def aanvul_json(uit):
    """aanvul.json: adres van de web-app voor aanvullingen (openbaar, geen sleutel) en per dorp alleen
    [aantal open, laatste verwerkdatum]. Nooit ingestuurde namen of contactgegevens."""
    post = aanvul_post()
    tel = {}
    if post:
        try:
            ruw = json.loads(D.get(post + '?a=tel') or b'{}')
            tel = {str(k)[:80]: [int(v[0]), str(v[1])[:10]] for k, v in ruw.items() if isinstance(v, list) and len(v) == 2}
        except Exception as ex:  # noqa
            print('  aanvullingen tellen mislukt:', ex)
    (uit / 'aanvul.json').write_text(json.dumps({'post': post, 't': tel, 'bouw': datetime.now(timezone.utc).isoformat(timespec='seconds')},
                                                ensure_ascii=False, separators=(',', ':')))


def dorp_html(d, ctx, nu):
    naam = d['naam']
    br, bv, wr, lu, zz, nw = (ctx[k] for k in ('br', 'bv', 'wr', 'lu', 'zz', 'nw'))
    groep = D.GROEPEN.get(d['groep'], '')
    delen = []

    # ---- hero
    verschil = int((nu.utcoffset() - nu.astimezone(NL).utcoffset()).total_seconds() // 3600)
    chips = [f'<div class="chip"><span class="label">In het dorp</span><b id="tijd">{nu:%H:%M}</b>'
             f'<small>{verschil} uur later dan in Nederland</small></div>']
    if wr and wr.get('temp') is not None:
        regent = wr['regenzin'].startswith('Regen tot') or wr['regenzin'].startswith('Regen de')
        klein = wr['regenzin'] if regent else f'{T.weer_woord(wr["code"])}. {wr["regenzin"]}'
        chips.append(f'<div class="chip"><span class="label">Weer nu</span><b>{round(wr["temp"])}°</b>'
                     f'<small>{e(klein)}</small></div>')
    zon = ''
    if wr and wr['dagen'] and wr['dagen'][0].get('op'):
        z0 = wr['dagen'][0]
        nl = lambda t: t.astimezone(NL).strftime('%H:%M')
        zon = (f'<div class="zon"><span><svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" aria-hidden="true"><path d="M3 18h18M7 18a5 5 0 0110 0M12 4v4M5.6 9.6l1.8 1.8M18.4 9.6l-1.8 1.8M9 6l3-3 3 3"/></svg>'
               f'<b>Zon op {z0["op"]:%H:%M}</b><small>in Nederland {nl(z0["op"])}</small></span>'
               f'<span><svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" aria-hidden="true"><path d="M3 18h18M7 18a5 5 0 0110 0M12 3v5M5.6 9.6l1.8 1.8M18.4 9.6l-1.8 1.8M9 5l3 3 3-3"/></svg>'
               f'<b>Zon onder {z0["onder"]:%H:%M}</b><small>in Nederland {nl(z0["onder"])}</small></span></div>')
    samen = samenvatting(d, br, bv, wr, lu, nu)
    delen.append(f'''<section class="hero" aria-labelledby="h1"><div class="w">
<nav class="kruim" aria-label="Kruimelpad"><a class="kr-pc" href="/">{ic("home")}Kabar</a><span class="kr-s kr-pc" aria-hidden="true">›</span><a href="/eiland/{d["groep"]}/"><span class="kr-mob">{ic("terug")}</span>{e(groep)}</a><span class="kr-s" aria-hidden="true">›</span><a href="/eiland/{d["groep"]}/#{kec_id(d["kec"])}">{e(d["kec"])}</a><span class="kr-s kr-pc" aria-hidden="true">›</span><span class="kr-pc kr-nu" aria-current="page">{e(naam)}</span></nav>
<h1 id="h1">{e(naam)}</h1>
<button type="button" class="pin" data-pin data-s="{d["slug"]}" data-n="{e(naam)}" data-c="{e(d["kec"])}" aria-pressed="false"><span class="pin-i" aria-hidden="true">☆</span><span class="pin-t">Bewaar dit dorp</span></button>
<p class="intro">Brand, weer, zee en aardbevingen bij {e(naam)}{" (officieel " + e(d["officieel"]) + ")" if d["officieel"] != naam else ""} in {e(d["kec"])}, {e(d["kabnaam"])}. Elk uur bijgewerkt.</p>
<div class="chips">{''.join(chips)}</div>{zon}
<p class="samen">{samen}</p>
<p class="accent">zo staat het er nu voor</p>
</div></section>
<div class="streep"><span></span><span></span><span></span></div>''')

    m = [kort_blok(d, ctx.get('kust_dorp'), ctx.get('eiland'))]
    # ---- nieuws
    if nw:
        kaartjes = ''.join(f'<a class="nieuws" href="{e(x["url"])}"><span>{x["t"].astimezone(WIT).day} {T.MAANDEN[x["t"].astimezone(WIT).month - 1]} {x["t"].astimezone(WIT).year}</span><b>{e(html.unescape(x["titel"]))}</b></a>' for x in nw)
        m.append(f'<section aria-labelledby="h-nieuws"><h2 id="h-nieuws">Nieuws over {e(naam)}</h2>{kaartjes}</section>')
    if ctx.get('mz'):
        U = '?utm_source=kabar&utm_medium=dorpspagina&utm_campaign=meer-over-dorp'
        kaartjes = ''.join(f'<a class="nieuws" href="{e(x["url"] + U)}"><span>{"Kennisbank" if x["soort"] == "kennisbank" else "Lezen"}</span><b>{e(html.unescape(x["titel"]))}</b></a>' for x in ctx['mz'])
        m.append(f'<section aria-labelledby="h-meer"><h2 id="h-meer">Meer over {e(naam)} op MOZA</h2>{kaartjes}</section>')
    fam = ctx.get('fam') or {}
    vak = (f'<div class="fam-vak" data-mza data-dorp="{e(naam)}" data-slug="{e(d["slug"])}"{"" if fam.get("namen") or fam.get("genoemd") else " data-leeg"}>'
           f'<noscript><p>Ken jij families uit {e(naam)}? Mail ze naar <a href="mailto:info@moza.nu">info@moza.nu</a>.</p></noscript></div>')
    gen = ''
    def bronlinks(lijst):
        return ', '.join(f'<a href="{e(u)}" rel="noopener">{e(b)}</a>' if u else e(b) for b, u in lijst)
    if fam.get('genoemd'):
        bg = fam.get('b_gen') or []
        gen = (f'<h3 class="famgen-kop">Ook genoemd bij {e(naam)}</h3>'
               f'<p class="famgen-uitleg">Deze namen staan in één bron. Klopt het? Laat het weten.</p>'
               f'<ul class="famlijst famgen">{"".join(f"<li>{e(x)}</li>" for x in fam["genoemd"])}</ul>'
               + (f'<p class="fambron">{"Bronnen" if len(bg) > 1 else "Bron"} bij deze namen: {bronlinks(bg)}.</p>' if bg else ''))
    if fam.get('namen') or fam.get('genoemd'):
        namen = ''.join(f'<li>{e(x)}</li>' for x in fam.get('namen', []))
        bu = (fam.get('b_uit') or fam['bronnen']) if fam.get('namen') else fam['bronnen']
        bron = bronlinks(bu)
        m.append(f'<section aria-labelledby="h-fam" class="fam"><h2 id="h-fam">Familienamen uit {e(naam)}</h2>'
                 + (f'<ul class="famlijst">{namen}</ul>' if namen else '') + gen +
                 f'<p class="fambron">{"Bronnen" if len(bu) > 1 else "Bron"}: {bron}. Deze lijsten zijn door anderen gemaakt en kunnen fouten bevatten.'
                 + ((' Bij "Familienamen uit" tonen we alleen namen die in minstens twee bronnen staan' if fam.get('genoemd')
                     else ' We tonen alleen namen die in minstens twee bronnen staan')
                    + (' of die de MOZA-redactie heeft bevestigd.' if any(b in (REDACTIE[0], LEZER[0]) for b, _ in bu) else '.')
                    if fam.get('twee') else '') + f'</p>{vak}</section>')
    else:
        m.append(f'<section aria-labelledby="h-fam" class="fam"><h2 id="h-fam">Familienamen uit {e(naam)}</h2>{vak}</section>')
    m.append(f'<script src="/aanvul.js?v={VERSIE}" defer></script><script>document.addEventListener("DOMContentLoaded",function(){{var v=document.querySelector("[data-mza]");if(v&&window.MZA)MZA.vak(v,{{dorp:v.dataset.dorp,slug:v.dataset.slug,plek:"dorpspagina",leeg:v.hasAttribute("data-leeg")}})}})</script>')
    m.append(foto_blok(naam, ctx.get('fotos')))

    # ---- brand
    lijst = ''
    for i, p in enumerate(br[:9], 1):
        t = p['t'].astimezone(WIT)
        kop = f'{tijd_nl(t, nu)} · {T.afstand(p["km"])} naar {p["richting"]}'
        lijst += (f'<li class="{"eerste" if i == 1 else ""}"><span class="nr" data-kleur-vast style="background:{"#8EE6C4" if i == 1 else "#EE6AA4"}">{i}</span>'
                  f'<span><b>{e(kop)}</b><span class="t">{e(T.brand_plek(p))} {e(T.brand_zekerheid(p))}</span></span></li>')
    if br:
        brandkop = 'Waar brandt het?'
        intro = ''
    else:
        brandkop = 'Is er brand?'
        intro = f'<div class="blok"><p class="groot">De satelliet zag de afgelopen week geen brand in of rond {e(naam)}.</p></div>'
    svg = kaart_svg(d, None, ctx['buren'], ctx['kust'], br, wr.get('wrichting') if wr else None)
    m.append(f'''<section aria-labelledby="h-brand">
<p class="label"><span class="tag" style="background:var(--rood)">Brand</span></p>
<h2 id="h-brand">{brandkop}</h2>{intro}
<figure class="kaart" data-kleur-vast>{svg}<figcaption>Het blauwe vlak is de grond van {e(naam)}. {'Het zwarte blokje is het dorp.' if d['echt'] else 'Het zwarte blokje is het midden van de grond van het dorp. Afstanden zijn vanaf dat punt.'} Je ziet alles tot ongeveer 5 kilometer rondom.</figcaption></figure>
{f'<ol class="lijst">{lijst}</ol>' if lijst else ''}
</section>''')

    # ---- weer
    if wr and wr['dagen']:
        cellen, kopzin = '', None
        for x in wr['dagen'][:3]:
            h = T.hitte(x['tmax'])
            heet = h and h[0] == 'snikheet'
            dn = 'Vandaag' if x['t'].date() == nu.date() else ('Morgen' if x['t'].date() == (nu + timedelta(days=1)).date() else T.DAGEN[x['t'].weekday()].capitalize())
            woord = h[1] if h and h[1] else T.weer_woord(x['code'])
            cellen += f'<span class="{"heet" if heet else ""}">{dn}<b class="g">{round(x["tmax"])}°</b>{e(woord)}</span>'
            if heet and not kopzin:
                kopzin = f'{dn} wordt het snikheet.'
        rijen = ''
        for x in wr['dagen'][3:7]:
            h = T.hitte(x['tmax'])
            woord = T.weer_woord(x['code'])
            laag = f' / {round(x["tmin"])}°' if x.get('tmin') is not None else ''
            kans = f'{int(round(x["kans"], -1))}% kans op regen' if x.get('kans') is not None and x['kans'] >= 20 else 'Droog'
            rijen += (f'<li><span class="dg">{T.DAGEN[x["t"].weekday()].capitalize()} {x["t"].day} {T.MAANDEN[x["t"].month - 1][:3]}</span>'
                      f'<span class="tp"><b>{round(x["tmax"])}°</b>{laag}</span>'
                      f'<span class="ww">{e(woord)}{" · " + e(h[1].lower()) if h and h[1] else ""} · {kans.lower() if kans != "Droog" else "droog"}</span></li>')
        week = f'<p class="wk">De dagen daarna</p><ul class="week">{rijen}</ul>' if rijen else ''
        if kopzin:
            tekst = f'<p class="groot">{kopzin}</p><p>{e(T.HITTE_ADVIES)}</p>'
            cls = 'blok schaduw-rood'
        else:
            tekst = f'<p class="groot">{e(T.weer_woord(wr["dagen"][0]["code"]))} vandaag, {round(wr["dagen"][0]["tmax"])} graden.</p>'
            cls = 'blok'
        m.append(f'''<section aria-labelledby="h-weer">
<p class="label"><span class="tag" style="background:var(--geel)">Weer</span></p>
<h2 id="h-weer">Wat voor weer wordt het?</h2>
<div class="{cls}">{tekst}<div class="drie">{cellen}</div>{week}</div></section>''')

    # ---- lucht
    if lu:
        l = T.lucht(lu['vandaag']['pm']) if lu['vandaag'] else None
        vakjes = ''
        toon = [x for x in lu['dagen'] if x['d'] <= (nu + timedelta(days=1)).date()][-6:]
        for x in toon:
            ll = T.lucht(x['pm'])
            if x['d'] == nu.date():
                lab, cls = 'nu', 'nu'
            elif x['d'] > nu.date():
                lab, cls = 'morgen', 'later'
            else:
                lab, cls = T.DAG_KORT[x['d'].weekday()], ''
            vakjes += f'<span class="{cls}"><i class="c-{ll["code"]}" title="{ll["label"]}"></i>{lab}</span>'
        if l:
            m.append(f'''<section aria-labelledby="h-lucht">
<p class="label"><span class="tag" style="background:var(--roze)">Lucht</span></p>
<h2 id="h-lucht">Is de lucht gezond?</h2>
<div class="blok"><p class="groot">{e(l["zin"])}</p>{f'<p>{e(l["advies"])}</p>' if l['advies'] else ''}
<div class="dagen" role="img" aria-label="Hoe gezond de lucht was, per dag">{vakjes}</div>
<div class="leg"><span><i class="c-gezond"></i>Helder</span><span><i class="c-rook"></i>Lichte waas</span><span><i class="c-ongezond"></i>Rook</span><span><i class="c-zeerongezond"></i>Dikke rook</span></div>
</div></section>''')

    # ---- zee (alleen voor dorpen aan de kust)
    if zz and ctx.get('kust_dorp'):
        z = zz['delen']
        niv = [T.zee_niveau(x['golf'], x['wind']) for x in z]
        cellen = ''
        for x, n in zip(z, niv):
            ww = T.wind(x['wind'])
            cellen += (f'<span class="{"hoog" if n >= 2 else ""}">{x["naam"]}<b>{T.golven(x["golf"])}</b>'
                       f'{T.golf_lichaam(x["golf"])}<br>{ww or ""}</span>')
        slechtst, best = max(niv), min(niv)
        deel = lambda n: [x['naam'].lower() for x, v in zip(z, niv) if v == n]
        if slechtst == best:
            kop = {0: 'Morgen is het de hele dag rustig op zee.', 1: 'Morgen staan er de hele dag wat golven.',
                   2: 'Morgen is het de hele dag onrustig op zee.', 3: 'Morgen is het de hele dag zwaar weer op zee.'}[best]
        else:
            rustig, woelig = deel(best)[0], deel(slechtst)[0]
            kop = f"Morgen is de zee ’s {rustig}s het rustigst. ’s {woelig.capitalize()}s wordt het {'onrustig' if slechtst >= 2 else 'wat woeliger'}."
        vb = T.oversteek_voorbeeld(d)
        if slechtst == best:
            vis, over = e(T.VISSER[best]), e(T.OVERSTEEK[best])
        else:
            r, w = deel(best)[0], deel(slechtst)[0]
            vis = f"<br>’s {r.capitalize()}s: {e(T.VISSER[best])}<br>’s {w.capitalize()}s: {e(T.VISSER[slechtst])}"
            over = f"<br>’s {r.capitalize()}s: {e(T.OVERSTEEK[best])}<br>’s {w.capitalize()}s: {e(T.OVERSTEEK[slechtst])}"
        m.append(f'''<section aria-labelledby="h-zee">
<p class="label"><span class="tag" style="background:var(--blauw);color:#fff">Zee</span></p>
<h2 id="h-zee">Hoe is de zee morgen?</h2>
<div class="blok"><p class="groot">{e(kop)}</p>
<div class="drie">{cellen}</div>
<p><b>Voor vissers met een kleine boot:</b> {vis}</p>
<p><b>Op bezoek en wil je oversteken of eiland-hoppen met de speedboot of ferry{', ' + e(vb) if vb else ''}?</b> {over}</p>
</div></section>''')

    # ---- bevingen
    if bv is not None:
        if bv['gevoeld']:
            q = bv['gevoeld'][0]
            t = q['t'].astimezone(WIT)
            g = T.beving_gevoel(q['mmi'])
            kop = f'De laatste beving die je in het dorp kon voelen, was {tijd_nl(t, nu, hoofd=False)}.'
            n = bv['perjaar']
            normaal = (f'<p class="let"><b>Dat is normaal.</b> Rond {e(naam)} voel je zo\'n beving {T.hoe_vaak(n)}.'
                       if n >= 4 else f'<p class="let">Bevingen die je voelt, zijn hier niet zo vaak: {T.hoe_vaak(n)}.')
            if bv['klein'] >= 20:
                normaal += ' Kleine bevingen die je niet voelt, zijn er veel vaker.'
            normaal += '</p>'
            inhoud = f'<p class="groot">{e(kop)}</p><p>{e(g[1])}</p>{normaal}'
        else:
            inhoud = f'<p class="groot">Het afgelopen jaar was er geen beving die je in {e(naam)} kon voelen.</p>'
        m.append(f'''<section aria-labelledby="h-beving">
<p class="label"><span class="tag" style="background:#1A1E45;color:#fff">Aardbevingen</span></p>
<h2 id="h-beving">Heeft de aarde gebeefd?</h2>
<div class="blok">{inhoud}</div></section>''')

    # ---- bos
    bos = ctx.get('bos')
    if bos and bos.get('bos2000', 0) > 5:
        frac = bos['verlies'] / bos['bos2000'] if bos['bos2000'] else 0
        deel = T.deel_van(frac)
        jaren = bos.get('perjaar') or {}
        mx = max(jaren.values()) if jaren else 0
        staaf = ''
        reeks = list(range(2001, max([int(y) for y in jaren] + [ctx.get('bosjaar', 2001)]) + 1))
        for y in reeks:
            v = jaren.get(str(y), 0)
            hgt = 4 + 96 * v / mx if mx else 4
            staaf += f'<i class="{"max" if mx and v == mx else ""}" style="height:{hgt:.0f}%" title="{y}"></i>'
        topjaar = max(jaren, key=jaren.get) if jaren else None
        if deel and bos['verlies'] >= 1:
            kop = f'Sinds 2001 is ongeveer {deel} stukken bos rond {e(naam)} verdwenen.' if not deel.startswith('de helft') else f'Sinds 2001 is ongeveer de helft van het bos rond {e(naam)} verdwenen.'
            tekst = f'Dat is zo groot als {T.voetbalvelden(bos["verlies"])}.' + (f' Het meeste verdween in {topjaar}.' if topjaar else '')
        else:
            kop, tekst = f'Het bos rond {e(naam)} is sinds 2001 bijna niet kleiner geworden.', ''
        m.append(f'''<section aria-labelledby="h-bos">
<p class="label"><span class="tag" style="background:var(--geel)">Bos</span></p>
<h2 id="h-bos">Hoeveel bos is er nog?</h2>
<div class="blok warm"><p class="groot">{kop}</p>{f'<p>{e(tekst)}</p>' if tekst else ''}
{f'<div class="staaf" role="img" aria-label="Hoeveel bos er per jaar verdween">{staaf}</div><div class="as"><span>{reeks[0]}</span><span>Hoe hoger, hoe meer bos weg</span><span>{reeks[-1]}</span></div>' if jaren and mx else ''}
</div></section>''')

    # ---- buurdorpen
    if ctx['buurlinks']:
        rijen = ''.join(f'<a class="rij" href="/{b["slug"]}/"><b>{e(b["naam"])}<small>{e(b["kec"])} · {km_kort(b["km"])}</small></b>{"<span class=badge>BRAND</span>" if b.get("brand") else "<span aria-hidden=true>→</span>"}</a>' for b in ctx['buurlinks'])
        m.append(f'<section aria-labelledby="h-buren"><h2 id="h-buren">Dorpen in de buurt</h2><div class="verder">{rijen}</div>'
                 f'<a href="/eiland/{d["groep"]}/">Alle dorpen in {e(groep)} →</a></section>')
    al = {b['code'] for b in ctx['buurlinks']}
    rest = [x for x in ctx.get('zelfde_kec') or [] if x['code'] not in al]
    if rest:
        namen = ''.join(f'<li><a href="/{x["slug"]}/">{e(x["naam"])}</a></li>' for x in rest)
        m.append(f'<section aria-labelledby="h-kec"><h2 id="h-kec">Meer dorpen in {e(d["kec"])}</h2>'
                 f'<ul class="namen">{namen}</ul></section>')

    wa_tekst = f'Hoe is het nu in {d["naam"]}? Brand, weer, zee en aardbevingen, ieder uur bijgewerkt.\n{SITE}/{d["slug"]}/?utm_source=whatsapp&utm_medium=deel'
    m.append(f'<section class="deelblok"><h2>Familie in {e(naam)}?</h2><p>Stuur deze pagina door. Dan weet iedereen waar je kunt kijken als er iets gebeurt.</p>'
             f'<div class="dknop"><a class="wa" href="https://wa.me/?text={quote(wa_tekst)}" target="_blank" rel="noopener">{ic("wa")}Deel via WhatsApp</a>'
             f'<button type="button" class="nog" data-deel>{ic("deel")}Andere manier</button></div></section>')
    # ---- zet je dorp vast (op het beginscherm van de telefoon)
    m.append(f'''<section class="vast" aria-labelledby="h-vast"><h2 id="h-vast">Zet {e(naam)} vast op je telefoon</h2>
<p>Dan staat {e(naam)} als icoontje tussen je apps en kijk je met één tik hoe het daar is.</p>
<script>(function(){{var u=navigator.userAgent,h=document.documentElement;h.classList.add(/iPhone|iPad|iPod/.test(u)||(/Macintosh/.test(u)&&'ontouchend' in document)?'is-ios':/Android/.test(u)?'is-and':'is-pc')}})();</script>
<details class="vast-uitleg"><summary>Zo doe je het</summary>
<div class="vast-ios"><p><b>iPhone (Safari)</b></p><ol><li>Tik onderaan op de deelknop (het vierkantje met het pijltje omhoog).</li><li>Kies <b>Zet op beginscherm</b>.</li><li>Tik op <b>Voeg toe</b>.</li></ol></div>
<div class="vast-and"><p><b>Android (Chrome)</b></p><ol><li>Tik rechtsboven op de drie puntjes.</li><li>Kies <b>Toevoegen aan startscherm</b>.</li><li>Tik op <b>Toevoegen</b>.</li></ol></div>
<div class="vast-pc"><p><b>Computer</b></p><p>Maak een bladwijzer: druk op Ctrl+D (Windows) of Cmd+D (Mac).</p></div>
</details></section>''')
    # ---- blijf op de hoogte: WhatsApp-kanaal en nieuwsbrief van MOZA
    m.append('<section class="hoogte" aria-labelledby="h-hoogte"><h2 id="h-hoogte">Blijf op de hoogte</h2><div class="hoogte-rij">'
             '<a class="hoogte-k wa-k" href="https://whatsapp.com/channel/0029VaA4StPIt5rs5FadnH1d" target="_blank" rel="noopener" data-ev="Kabar: WhatsApp-kanaal">'
             f'{ic("wa")}<span><b>Volg MOZA op WhatsApp</b>Het laatste Molukse nieuws op je telefoon. Gebeurt er iets groots op de Molukken, dan lees je het daar.</span></a>'
             '<a class="hoogte-k nb-k" href="https://www.moza.nu/lezen?utm_source=kabar&amp;utm_medium=nieuwsbrief#mzf-nb" data-ev="Kabar: nieuwsbrief">'
             f'{ic("post")}<span><b>Elke donderdag de nieuwsbrief</b>Het belangrijkste over Molukkers in Nederland, inclusief wat er speelde op de Molukken.</span></a>'
             '</div></section>')
    # ---- meer op MOZA
    laatst = [x for x in (ctx.get('laatst') or []) if x['url'] not in {y['url'] for y in (nw or [])}][:3]
    if laatst:
        kaartjes = ''.join(f'<a class="nieuws" href="{e(x["url"])}?utm_source=kabar"><span>{x["t"].astimezone(WIT).day} {T.MAANDEN[x["t"].astimezone(WIT).month - 1]}</span><b>{e(html.unescape(x["titel"]))}</b></a>' for x in laatst)
        m.append(f'<section aria-labelledby="h-moza"><p class="label"><span class="tag" style="background:#1A1E45;color:#fff">MOZA</span></p><h2 id="h-moza">Nieuw op MOZA</h2>{kaartjes}'
                 f'<a href="https://www.moza.nu/lezen?utm_source=kabar">Meer verhalen op moza.nu →</a></section>')

    m.append(f'''<section class="weten" aria-labelledby="h-weten">
<p class="label" id="h-weten">Goed om te weten</p>
<p>De satelliet ziet van bovenaf waar het heet is. Meestal is dat brand, maar niet altijd. Twijfel je? Bel of app je familie.</p>
<p>De grens van het dorp op de kaart is ongeveer. Hij zegt niets over van wie de grond is.</p>
<p>Bijgewerkt op {nu.day} {T.MAANDEN[nu.month - 1]} om {nu:%H:%M} (tijd in het dorp). Bronnen: NASA FIRMS (brand), Open-Meteo (weer, lucht en zee), USGS (aardbevingen){', Global Forest Watch (bos)' if bos else ''}, grenzen: wilayah_boundaries.</p>
</section>''')
    delen.append('<main class="w">' + ''.join(m) + '</main>')

    plek = T.plek_kort(d)
    titel = f'{naam} ({plek}): brand, weer en aardbevingen | Kabar Maluku Live'
    omschrijving = (f'Is er brand bij {naam} op {plek}? Zie elk uur wat er speelt: brand, weer voor 7 dagen, '
                    f'zee, lucht en aardbevingen. {d["kec"]}, {d["kabnaam"]}.')
    url = f'{SITE}/{d["slug"]}/'
    graaf = {'@context': 'https://schema.org', '@graph': [
        {'@type': 'WebPage', '@id': url, 'url': url, 'name': titel, 'description': omschrijving, 'inLanguage': 'nl',
         'dateModified': nu.isoformat(), 'isPartOf': {'@id': SITE + '/#site'}, 'about': {'@id': url + '#plaats'},
         'breadcrumb': {'@id': url + '#kruim'}},
        {'@type': 'Place', '@id': url + '#plaats', 'name': naam,
         **({'alternateName': d['officieel']} if d['officieel'] != naam else {}),
         'geo': {'@type': 'GeoCoordinates', 'latitude': d['la'], 'longitude': d['lo']},
         'address': {'@type': 'PostalAddress', 'addressLocality': d['kec'], 'addressRegion': d['prov'], 'addressCountry': 'ID'},
         'containedInPlace': {'@type': 'AdministrativeArea', 'name': f'{d["kabnaam"]}, {d["prov"]}'}},
        {'@type': 'BreadcrumbList', '@id': url + '#kruim', 'itemListElement': [
            {'@type': 'ListItem', 'position': 1, 'name': 'Kabar Maluku Live', 'item': SITE + '/'},
            {'@type': 'ListItem', 'position': 2, 'name': groep, 'item': f'{SITE}/eiland/{d["groep"]}/'},
            {'@type': 'ListItem', 'position': 3, 'name': d['kec'], 'item': f'{SITE}/eiland/{d["groep"]}/#{kec_id(d["kec"])}'},
            {'@type': 'ListItem', 'position': 4, 'name': naam, 'item': url}]},
    ]}
    ld = json.dumps(graaf, ensure_ascii=False)
    return pagina(titel, omschrijving, f'/{d["slug"]}/', ''.join(delen) + klok_js(verschil),
                  f'<script type="application/ld+json">{ld}</script>\n',
                  deel=(f'Hoe is het nu in {d["naam"]}?', f'Brand, weer, zee en aardbevingen in {d["naam"]} op {plek}. Ieder uur bijgewerkt.'),
                  app_titel=naam, og=f'/og/{d["slug"]}.png',
                  og_alt=f'Kabar Maluku Live: wat speelt er in {d["naam"]}' + (f' op {ctx["eilandnaam"]}' if ctx.get('eilandnaam') else '') + '?')


# ---------------------------------------------------------------- eiland en start

def eiland_html(g, lijst, nu, brandset):
    per = {}
    for d in sorted(lijst, key=lambda x: (x['kec'], x['naam'])):
        per.setdefault(d['kec'], []).append(d)
    nbrand = sum(1 for d in lijst if d['code'] in brandset)
    blokken = ''.join(
        f'<div class="kec" id="{kec_id(k)}"><h3>{e(k)}</h3><ul>' + ''.join(
            f'<li><a href="/{d["slug"]}/">{"<i aria-label=brand></i>" if d["code"] in brandset else ""}{e(d["naam"])}</a></li>' for d in ds) + '</ul></div>'
        for k, ds in per.items())
    body = f'''<section class="hero"><div class="w"><nav class="kruim" aria-label="Kruimelpad"><a href="/">{ic("terug")}Kabar Maluku Live</a><span class="kr-s kr-pc" aria-hidden="true">›</span><span class="kr-pc kr-nu" aria-current="page">{e(D.GROEPEN[g])}</span></nav><h1>{e(D.GROEPEN[g])}</h1>
<p class="sub">{e(D.GROEP_SUB[g])} · {len(lijst)} dorpen</p>
<p class="samen">{f'Deze week zag de satelliet brand bij <b>{nbrand} {"dorp" if nbrand == 1 else "dorpen"}</b>. Die zijn gemarkeerd met een rode stip.' if nbrand else 'Deze week zag de satelliet <b>geen brand</b> bij de dorpen hier.'}</p></div></section>
<div class="streep"><span></span><span></span><span></span></div>
<main class="w"><section><h2>Kies je dorp</h2>{blokken}</section></main>'''
    url = f'{SITE}/eiland/{g}/'
    ld = json.dumps({'@context': 'https://schema.org', '@graph': [
        {'@type': 'CollectionPage', '@id': url, 'url': url, 'name': f'Dorpen in {D.GROEPEN[g]}', 'inLanguage': 'nl', 'isPartOf': {'@id': SITE + '/#site'}},
        {'@type': 'BreadcrumbList', 'itemListElement': [
            {'@type': 'ListItem', 'position': 1, 'name': 'Kabar Maluku Live', 'item': SITE + '/'},
            {'@type': 'ListItem', 'position': 2, 'name': D.GROEPEN[g], 'item': url}]}]}, ensure_ascii=False)
    return pagina(f'Dorpen in {D.GROEPEN[g]}: brand, weer en aardbevingen | Kabar Maluku Live',
                  f'Alle {len(lijst)} dorpen in {D.GROEPEN[g]} ({D.GROEP_SUB[g]}). Zie per dorp of er brand is, wat voor weer het wordt en of de aarde beefde.',
                  f'/eiland/{g}/', body, f'<script type="application/ld+json">{ld}</script>\n',
                  og=f'/og/eiland-{g}.png', og_alt=f'Kabar Maluku Live: wat speelt er in de eilandgroep {D.GROEPEN[g]}?')


def recente_bevingen(rows, lijst, nu, op_land=None, dagen=7, max_n=5):
    """Bevingen van de afgelopen dagen die het vermelden waard zijn: kracht 4 of meer, of ergens goed voelbaar."""
    if lijst is None:
        return None
    grens = nu - timedelta(days=dagen)
    import numpy as np
    dla = np.radians(np.array([d['la'] for d in rows])); dlo = np.radians(np.array([d['lo'] for d in rows]))
    def dichtbij(q, km=100):
        p1, l1 = math.radians(q['la']), math.radians(q['lo'])
        h = np.sin((dla - p1) / 2) ** 2 + np.cos(p1) * np.cos(dla) * np.sin((dlo - l1) / 2) ** 2
        return 2 * 6371 * np.arcsin(np.sqrt(h.min())) <= km
    jaar = sum(1 for q in lijst if q['mag'] >= 4.0 and dichtbij(q))
    uit, stil = [], 0
    for q in lijst:
        if q['t'].astimezone(WIT) < grens:
            continue
        best_i, dicht, dicht_km = -9.0, None, 1e9
        for d in rows:
            km = T.km_tussen(d['la'], d['lo'], q['la'], q['lo'])
            if km < dicht_km:
                dicht, dicht_km = d, km
            if km < 400:
                best_i = max(best_i, min(T.mmi(q['mag'], km, q['diepte']), q.get('mmimax') or 99))
        if dicht_km > 250:
            continue  # buiten de Molukken
        if best_i < T.VOELBAAR:
            stil += 1 if q['mag'] >= 4.0 else 0
            continue
        if True:
            uit.append(dict(q, mmi=best_i, dorp=dicht, km=dicht_km,
                            land=bool(op_land and op_land(q['la'], q['lo']))))
    uit.sort(key=lambda q: q['t'], reverse=True)
    return {'lijst': uit[:max_n], 'jaar': jaar, 'stil': stil}


AMBON = (-3.6954, 128.1814)
# Grote plaatsen in de Molukken (OpenStreetMap; Labuha en Banda Neira aangevuld)
STEDEN = [('Ambon', -3.6959, 128.1788), ('Masohi', -3.3063, 128.953), ('Piru', -3.0618, 128.195), ('Bula', -3.1053, 130.4886),
          ('Namlea', -3.2695, 127.0992), ('Namrole', -3.8442, 126.7274), ('Banda Neira', -4.5246, 129.8965), ('Tual', -5.639, 132.7429),
          ('Dobo', -5.7608, 134.2335), ('Saumlaki', -7.9742, 131.3049), ('Tiakur', -8.1497, 127.8051), ('Ternate', 0.7852, 127.3832),
          ('Sofifi', 0.7348, 127.5761), ('Tidore', 0.6787, 127.4483), ('Jailolo', 1.0766, 127.4748), ('Tobelo', 1.7263, 127.9999),
          ('Daruba', 2.0515, 128.2925), ('Weda', 0.3305, 127.869), ('Maba', 0.6759, 128.2875), ('Labuha', -0.6333, 127.4833),
          ('Laiwui', -1.3367, 127.6364), ('Larat', -7.1508, 131.7139), ('Sanana', -2.0573, 125.9796), ('Bobong', -1.9463, 124.3839)]


HOOFDSTAD = {'Maluku Tengah': 'Masohi', 'Seram Bagian Barat': 'Piru', 'Seram Bagian Timur': 'Bula', 'Buru': 'Namlea',
             'Buru Selatan': 'Namrole', 'Kepulauan Aru': 'Dobo', 'Maluku Tenggara': 'Tual', 'Kepulauan Tanimbar': 'Saumlaki',
             'Maluku Barat Daya': 'Tiakur', 'Halmahera Barat': 'Jailolo', 'Halmahera Tengah': 'Weda', 'Halmahera Utara': 'Tobelo',
             'Halmahera Selatan': 'Labuha', 'Halmahera Timur': 'Maba', 'Kepulauan Sula': 'Sanana', 'Pulau Morotai': 'Daruba',
             'Pulau Taliabu': 'Bobong'}


def stad_voor(d, eiland=None):
    """De stad waar mensen heen gaan: hoofdstad van de kabupaten op hetzelfde eiland,
    anders de dichtstbijzijnde grote plaats op het eiland, anders de dichtstbijzijnde grote plaats."""
    la, lo = d['la'], d['lo']
    if eiland is not None:
        rond_eiland = eiland.buffer(0.03)
        op = [(n, a, b) for n, a, b in STEDEN if rond_eiland.contains(Point(b, a))]
        hs = HOOFDSTAD.get(d.get('kabnaam', ''))
        for n, a, b in op:
            if n == hs:
                return n, T.km_tussen(la, lo, a, b)
        if op:
            return min(((n, T.km_tussen(la, lo, a, b)) for n, a, b in op), key=lambda x: x[1])
    # geen stad op het eiland (zoals Haruku of Saparua): dan de provinciehoofdstad als die dichtbij is
    for n, a, b in STEDEN:
        if n in ('Ambon', 'Sofifi', 'Ternate') and T.km_tussen(la, lo, a, b) <= 120:
            return min(((n2, T.km_tussen(la, lo, a2, b2)) for n2, a2, b2 in STEDEN if n2 in ('Ambon', 'Ternate')), key=lambda x: x[1])
    return dichtste_stad(la, lo)


def dichtste_stad(la, lo):
    return min(((n, T.km_tussen(la, lo, a, b)) for n, a, b in STEDEN), key=lambda x: x[1])


def diepte_tekst(km):
    km = round(km)
    if km < 30:
        return f'De beving lag ondiep, ongeveer {km} km onder de grond. Dan voel je hem dichtbij goed.'
    if km < 70:
        return f'De beving lag ongeveer {km} km onder de grond.'
    if km < 300:
        return f'De beving lag diep: ongeveer {km} km onder de grond. Daardoor komt er boven veel minder kracht aan.'
    return f'De beving lag heel diep: ongeveer {km} km onder de grond. Daardoor merk je er boven weinig van.'


GERUST = {
    None: 'Schade is niet te verwachten.',
    'licht': 'Schade is bij zo\'n lichte beving niet te verwachten.',
    'stevig': 'Er kunnen spullen zijn omgevallen. Grote schade is niet te verwachten.',
    'sterk': 'Bel of app je familie als je je zorgen maakt.',
    'zwaar': 'Volg ook wat de instanties ter plekke zeggen.',
}


def bevingen_blok(bev, nu):
    if not bev:
        return ''
    lijst, jaar, stil = bev['lijst'], bev['jaar'], bev.get('stil', 0)
    per_week = round(jaar / 52)
    normaal = (f'Aardbevingen zijn in de Molukken heel gewoon. Het afgelopen jaar waren er {jaar} met kracht 4 of meer, '
               f'{"ongeveer " + str(per_week) + " per week" if per_week >= 2 else "een paar per maand"}. De meeste merk je nauwelijks.')
    kop = '<section aria-labelledby="h-bev" class="bevblok"><h2 id="h-bev">Aardbevingen deze week</h2>'
    if not lijst:
        return kop + f'<p class="let"><b>Rustig.</b> De afgelopen 7 dagen was er geen beving die mensen merkten. {normaal}</p></section>'
    kaarten = []
    for q in lijst:
        t = q['t'].astimezone(WIT)
        g = T.beving_gevoel(q['mmi'])
        niveau = g[0] if g else None
        voel = g[1] if g else 'Bijna niemand heeft hem gevoeld.'
        woord = g[1].split('.')[0].upper() if g else 'NIET GEVOELD'
        plek = T.plek_kort(q['dorp'])
        waar = (f'op {plek}' if q['land'] else f'in zee bij {plek}')
        stad, ka = dichtste_stad(q['la'], q['lo'])
        extra = (f', vlak bij {stad}' if ka <= 10 else f', ongeveer {round(ka)} km van {stad}' if ka < 300 else '')
        kracht = f'{q["mag"]:.1f}'.replace('.', ',')
        kaarten.append(
            f'<a class="bevkaart bk-{niveau or "geen"}" href="/{q["dorp"]["slug"]}/"><p class="bk-tijd"><b>{e(tijd_nl(t, nu, "in de Molukken"))}</b>'
            f'<span class="badge bv-{niveau or "geen"}">{e(woord)}</span></p>'
            f'<h3>Kracht {kracht}, {e(waar)}{e(extra)}</h3>'
            f'<p>{diepte_tekst(q["diepte"])}</p>'
            f'<p><b>Wat merkten mensen ervan?</b> {e(voel)} {GERUST.get(niveau, GERUST[None])}</p>'
            f'<p class="bk-meer">Bekijk het dichtstbijzijnde dorp, {e(q["dorp"]["naam"])} →</p></a>')
    return (kop + '<p>Afgelopen 7 dagen. Tijden in Nederlandse tijd, met de tijd in de Molukken tussen haakjes.</p>' + ''.join(kaarten)
            + (f'<p>Daarnaast waren er deze week {stil} bevingen van kracht 4 of meer die zo diep of zo ver weg lagen dat niemand ze merkte.</p>' if stil > 1 else '')
            + f'<p class="let">{normaal} Wil je weten hoe het in jouw dorp voelde? Zoek je dorp hierboven.</p></section>')


def start_html(groepen, brandlijst, nu, bevlijst=None):
    knoppen = ''.join(f'<a href="/eiland/{g}/">{e(n)}</a>' for g, n in D.GROEPEN.items())
    brand = ''
    if brandlijst:
        brand = ('<section><h2>Brand gezien bij</h2><p>Afgelopen 48 uur, op de grond van het dorp.</p><div class="verder">'
                 + ''.join(f'<a class="rij" href="/{d["slug"]}/"><b>{e(d["naam"])}<small>{e(d["kec"])} · {e(D.GROEPEN[d["groep"]])}</small></b><span class="badge">BRAND</span></a>' for d in brandlijst[:12])
                 + '</div></section>')
    body = f'''<section class="hero"><div class="w">
<p class="label">Kabar Maluku Live · powered by MOZA</p><h1>Wat speelt er bij jouw dorp?</h1>
<p class="accent">brand, beving, lucht en weer</p>
<label for="q" class="sr">Zoek een dorp, eiland of familienaam</label>
<div class="zoek">{ICON_ZOEK}<input id="q" type="text" inputmode="search" enterkeyhint="search" role="searchbox" autocomplete="off" autocapitalize="words" placeholder="Zoek een dorp of familienaam" aria-controls="res"></div>
<div id="res" class="verder" aria-live="polite"></div>
</div></section>
<div class="streep"><span></span><span></span><span></span></div>
<main class="w">
<section id="mijn" class="mijn" hidden aria-labelledby="h-mijn"><h2 id="h-mijn">Jouw dorpen</h2><div class="verder"></div>
<p class="nb">Je bewaarde dorpen blijven op deze telefoon of computer staan. <b>Tip:</b> zet Kabar Maluku ook op je beginscherm. iPhone: tik op de deelknop en kies <i>Zet op beginscherm</i>. Android: tik op ⋮ en kies <i>Toevoegen aan startscherm</i>.</p></section>
<section class="uitleg" aria-labelledby="h-uitleg"><h2 id="h-uitleg">Zo werkt het</h2>
<ol class="stappen">
<li><b>Zoek je dorp</b><span>Typ de naam hierboven. Een oude naam of andere schrijfwijze werkt vaak ook.</span></li>
<li><b>Lees wat er speelt</b><span>Brand, weer, lucht, zee en aardbevingen, in gewone woorden en elk uur bijgewerkt.</span></li>
<li><b>Deel en zet vast</b><span>Stuur je dorp naar familie via WhatsApp, of zet het als icoontje op je telefoon.</span></li>
</ol>
<script>(function(){{var u=navigator.userAgent,h=document.documentElement;h.classList.add(/iPhone|iPad|iPod/.test(u)||(/Macintosh/.test(u)&&'ontouchend' in document)?'is-ios':/Android/.test(u)?'is-and':'is-pc')}})();</script>
<details class="vast-uitleg vast-start"><summary>Hoe zet je je dorp vast?</summary>
<p>Open eerst de pagina van je dorp (zoek hierboven). Dan:</p>
<div class="vast-ios"><p><b>iPhone (Safari)</b></p><ol><li>Tik onderaan op de deelknop (het vierkantje met het pijltje omhoog).</li><li>Kies <b>Zet op beginscherm</b>.</li><li>Tik op <b>Voeg toe</b>. Je dorp staat nu als icoontje tussen je apps.</li></ol></div>
<div class="vast-and"><p><b>Android (Chrome)</b></p><ol><li>Tik rechtsboven op de drie puntjes.</li><li>Kies <b>Toevoegen aan startscherm</b>.</li><li>Tik op <b>Toevoegen</b>. Je dorp staat nu als icoontje tussen je apps.</li></ol></div>
<div class="vast-pc"><p><b>Computer</b></p><p>Maak een bladwijzer: druk op Ctrl+D (Windows) of Cmd+D (Mac).</p></div>
</details></section>
<section><h2>Of kies een eilandgroep</h2><div class="knoppen">{knoppen}</div></section>
{bevingen_blok(bevlijst, nu)}
{brand}
<section class="hoogte" aria-labelledby="h-hoogte"><h2 id="h-hoogte">Blijf op de hoogte</h2><div class="hoogte-rij">
<a class="hoogte-k wa-k" href="https://whatsapp.com/channel/0029VaA4StPIt5rs5FadnH1d" target="_blank" rel="noopener" data-ev="Kabar: WhatsApp-kanaal">{ic("wa")}<span><b>Volg MOZA op WhatsApp</b>Het laatste Molukse nieuws op je telefoon. Gebeurt er iets groots op de Molukken, dan lees je het daar.</span></a>
<a class="hoogte-k nb-k" href="https://www.moza.nu/lezen?utm_source=kabar&amp;utm_medium=nieuwsbrief#mzf-nb" data-ev="Kabar: nieuwsbrief">{ic("post")}<span><b>Elke donderdag de nieuwsbrief</b>Het belangrijkste over Molukkers in Nederland, inclusief wat er speelde op de Molukken.</span></a>
</div></section>
<section class="meer-moza" aria-labelledby="h-meer"><p class="label"><span class="tag" style="background:#1A1E45;color:#fff">MOZA</span></p><h2 id="h-meer">Meer op MOZA</h2>
<p>Kabar Maluku Live is een dienst van MOZA, het platform voor, door en met Molukkers. Op moza.nu vind je ook:</p>
<div class="meer-rij">
<a href="https://www.moza.nu/lezen?utm_source=kabar&amp;utm_medium=start"><b>Nieuws en verhalen</b><span>Over Molukkers in Nederland en op de Molukken</span></a>
<a href="https://www.moza.nu/kaarten?utm_source=kabar&amp;utm_medium=start"><b>Kaarten</b><span>Bosbranden, weer, talen, Molukse wijken en meer</span></a>
<a href="https://www.moza.nu/weten?utm_source=kabar&amp;utm_medium=start"><b>Kennisbank</b><span>Antwoorden over cultuur, geschiedenis en reizen</span></a>
<a href="https://www.moza.nu/begrippen?utm_source=kabar&amp;utm_medium=start"><b>Begrippenlijst</b><span>Molukse woorden uitgelegd</span></a>
<a href="https://www.moza.nu/jaartallen?utm_source=kabar&amp;utm_medium=start"><b>Jaartallen</b><span>Molukse geschiedenis van de VOC tot nu</span></a>
<a href="https://www.moza.nu/organisaties?utm_source=kabar&amp;utm_medium=start"><b>Organisaties</b><span>Wie doet wat in de gemeenschap</span></a>
<a href="https://www.moza.nu/evenementen?utm_source=kabar&amp;utm_medium=start"><b>Agenda</b><span>Molukse activiteiten in Nederland</span></a>
<a href="https://www.moza.nu/store?utm_source=kabar&amp;utm_medium=start"><b>Toko Buku</b><span>Boeken en prints over de Molukken</span></a>
</div></section>
<section aria-labelledby="h-kaart"><h2 id="h-kaart">Of kies op de kaart</h2><p>Zoom in, tik op een dorp en kies <b>Wat speelt er nu</b>.</p></section>
</main>
<div id="mzn-plek"></div>
<script>window.MZN_STEDEN={json.dumps([[n, round(a, 4), round(b, 4)] for n, a, b in STEDEN], ensure_ascii=False)};</script>
<script>window.MZN_SLUG={{}};fetch('/slugs.json').then(function(r){{return r.json()}}).then(function(j){{Object.assign(window.MZN_SLUG,j)}}).catch(function(){{}});</script>
<script src="/atlas/atlas-maluku.js?v={VERSIE}" defer></script>
<script src="/aanvul.js?v={VERSIE}" defer></script>
<script>(function(){{var q=document.getElementById('q'),res=document.getElementById('res'),L=null,LP=null,F=null,FP=null,meet={{}},mt=null,dt=null;
function n(s){{return s.toLowerCase().normalize('NFD').replace(/[\\u0300-\\u036f]/g,'').replace(/[^a-z0-9 ]/g,' ').trim()}}
function fk(s){{return String(s||'').toLowerCase().normalize('NFD').replace(/[\\u0300-\\u036f]/g,'').replace(/oe/g,'u').replace(/ij/g,'i').replace(/y/g,'i').replace(/j/g,'i').replace(/[^a-z]/g,'').replace(/c/g,'k').replace(/(.)\\1+/g,'$1').replace(/([aeiou])w$/,'$1')}}
function load(){{if(LP)return LP;return LP=fetch('/zoek.json').then(function(r){{return r.json()}}).then(function(j){{L=j.map(function(x){{x.k=n(x.n+' '+(x.o||''));return x}});return L}})}}
function zetF(j){{var by=new Map(),z=new Map();(j.n||[]).forEach(function(x){{var k=fk(x[0]);if(!by.has(k))by.set(k,x);(x[2]||[]).forEach(function(a){{if(!by.has(a))by.set(a,x)}})}});(j.z||[]).forEach(function(x){{var k=fk(x);if(!z.has(k))z.set(k,x)}});F={{by:by,z:z,d:j.d||[],keys:Array.from(by.keys())}}}}
function fam(){{if(FP)return FP;return FP=fetch('/fam.json?v=4').then(function(r){{return r.json()}}).then(zetF).catch(function(){{zetF({{}})}})}}
function een(a,b){{if(Math.abs(a.length-b.length)>1)return false;if(a.length>b.length){{var t=a;a=b;b=t}}var i=0;while(i<a.length&&a[i]===b[i])i++;return a.slice(i+(a.length===b.length?1:0))===b.slice(i+1)}}
function famZoek(w){{var k=fk(w),h=[],seen=new Set();if(!F||k.length<4||/\\s/.test(w.trim()))return {{k:k,h:h}};function add(x){{if(x&&!seen.has(x)&&h.length<4){{seen.add(x);h.push(x)}}}}
add(F.by.get(k));if(!h.length&&k.length>=5)F.keys.forEach(function(x){{if(x.indexOf(k)===0)add(F.by.get(x))}});if(!h.length&&k.length>=6)F.keys.forEach(function(x){{if(een(x,k))add(F.by.get(x))}});return {{k:k,h:h}}}}
function esc(s){{return String(s).replace(/[&<>"]/g,function(c){{return{{'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}}[c]}})}}
var mt2=null,meet2={{}};function ev(n,p){{try{{if(window.plausible)window.plausible(n,{{props:p}})}}catch(e){{}}}}
function pd(v,u){{clearTimeout(mt2);mt2=setTimeout(function(){{if(meet2[v])return;meet2[v]=1;ev('Dorp gezocht',{{uitkomst:u,plek:'live'}})}},1500)}}
res.addEventListener('click',function(e){{var a=e.target.closest&&e.target.closest('a.rij');if(!a||/\\/eiland\\//.test(a.getAttribute('href')||''))return;ev('Dorp gekozen',{{via:a.classList.contains('rij-fam')?'familienaam':'zoeken'}})}});
function pl(k,u){{clearTimeout(mt);mt=setTimeout(function(){{if(meet[k])return;meet[k]=1;try{{if(window.plausible)window.plausible('Familienaam',{{props:{{uitkomst:u,plek:'live'}}}})}}catch(e){{}}}},1500)}}
var gs={json.dumps({g: n for g, n in D.GROEPEN.items()}, ensure_ascii=False)},kw={json.dumps(EILAND_WOORDEN, ensure_ascii=False)};
function teken(){{var ruw=q.value,v=n(ruw);if(v.length<2){{res.innerHTML='';return}}
var gh='';Object.keys(gs).forEach(function(g){{if(kw[g].some(function(w){{return w.indexOf(v)===0||v.indexOf(w)===0}}))gh+='<a class="rij" style="background:#2A339C;color:#fff" href="/eiland/'+g+'/"><b>'+esc(gs[g])+'<small style="color:#fff">Alle dorpen in deze eilandgroep</small></b><span aria-hidden="true">→</span></a>'}});
var r=L?L.filter(function(x){{return x.k.indexOf(v)===0}}).concat(L.filter(function(x){{return x.k.indexOf(v)>0}})).slice(0,12):[];
var dh=gh+r.map(function(x){{return '<a class="rij" href="/'+x.s+'/"><b>'+esc(x.n)+'<small>'+esc(x.c)+' · '+esc(x.g)+'</small></b>'+(x.b?'<span class="badge">BRAND</span>':'<span aria-hidden="true">→</span>')+'</a>'}}).join('');
if(L)pd(v,(r.length||gh)?'gevonden':'niets');
var fz=famZoek(ruw),fh='',los=F&&F.z.get(fz.k);
if(fz.h.length){{pl(fz.k,'dorp');fh=fz.h.map(function(x){{return x[1].map(function(i){{var g=i<0;if(g)i=-i-1;var d=F.d[i]||['','',''],t='<b>'+esc(x[0])+'<small>'+(g?'genoemd bij ':'familie uit ')+esc(d[0])+(d[2]?' · '+esc(d[2]):'')+'</small></b>';return d[1]?'<a class="rij rij-fam'+(g?' rij-gen':'')+'" href="/'+encodeURIComponent(d[1])+'/?utm_source=kabar&amp;utm_medium=zoek-familienaam#h-fam">'+t+'<span aria-hidden="true">→</span></a>':'<div class="rij rij-fam'+(g?' rij-gen':'')+'">'+t+'</div>'}}).join('')}}).join('')+'<p class="fam-mis">Mis je een dorp of klopt er iets niet? <a href="#" data-mza-open>Vul aan</a></p>'}}
else if(los&&fz.k.length>=4){{pl(fz.k,'zonder dorp');fh='<p class="fam-los"><b>'+esc(los)+'</b> is een Molukse familienaam. Uit welk dorp de familie komt, weten we nog niet.</p>'}}
var html='';if(dh)html+=(fh?'<p class="zk-l">Dorpen</p>':'')+dh;if(fh)html+='<p class="zk-l">Familienaam</p>'+fh;
var klaar=L&&F,leeg=!dh&&!fh;
if(leeg&&!klaar){{res.innerHTML='<p>Even zoeken…</p>';return}}
if(leeg){{if(fz.k.length>=4)pl(fz.k,'onbekend');html='<p>Geen dorp of familienaam gevonden. Probeer een andere schrijfwijze.</p>'}}
if(klaar&&fz.k.length>=4&&!fz.h.length&&(leeg||(los&&!dh)))html+='<div id="zk-vak"></div>';
res.innerHTML=html;var vk=document.getElementById('zk-vak');if(vk&&window.MZA)MZA.vak(vk,{{plek:'live',vrijDorp:true,klein:true,naam:(los||ruw.trim())}});
var mo=res.querySelector('[data-mza-open]');if(mo)mo.addEventListener('click',function(e){{e.preventDefault();var d=document.createElement('div');mo.parentNode.after(d);mo.parentNode.remove();if(window.MZA)MZA.vak(d,{{plek:'live',vrijDorp:true,klein:true,naam:fz.h[0][0]}})}})}}
function show(){{clearTimeout(dt);dt=setTimeout(function(){{teken();if(!L)load().then(teken);if(!F)fam().then(teken)}},100)}}
q.placeholder='Zoek een dorp of familienaam';
function vooraf(){{load();fam()}}q.addEventListener('focus',vooraf,{{once:true}});if('requestIdleCallback' in window)requestIdleCallback(vooraf,{{timeout:2500}});else setTimeout(vooraf,1200);
q.addEventListener('input',show);try{{var u=new URLSearchParams(location.search).get('q');if(u)q.value=u}}catch(e){{}}if(q.value)show()}})();</script>'''
    ld = json.dumps({'@context': 'https://schema.org', '@graph': [
        {'@type': 'WebSite', '@id': SITE + '/#site', 'url': SITE + '/', 'name': 'Kabar Maluku Live',
         'alternateName': ['Kabar Maluku', 'live.moza.nu'], 'inLanguage': 'nl',
         'publisher': {'@type': 'NewsMediaOrganization', '@id': 'https://www.moza.nu/#organization', 'name': 'MOZA', 'url': 'https://www.moza.nu/'},
         'potentialAction': {'@type': 'SearchAction', 'target': SITE + '/?q={search_term_string}', 'query-input': 'required name=search_term_string'}}]}, ensure_ascii=False)
    return pagina('Kabar Maluku Live: brand, weer en aardbevingen bij jouw dorp op de Molukken',
                  'Zoek je dorp op de Molukken en zie of er brand is, of de lucht gezond is, wat voor weer het wordt en of de aarde beefde. Voor alle 2.420 dorpen, elk uur bijgewerkt.',
                  '/', body, f'<script type="application/ld+json">{ld}</script>\n')


# ---------------------------------------------------------------- hoofdprogramma

VERSIE = '1'
EILAND_WOORDEN = {
    'ambon': ['ambon', 'leihitu', 'salahutu', 'pulau ambon'],
    'lease': ['lease', 'haruku', 'saparua', 'nusalaut', 'nusa laut'],
    'seram': ['seram', 'ceram', 'manipa', 'geser', 'gorom', 'kelang', 'boano'],
    'buru': ['buru'],
    'banda': ['banda', 'neira'],
    'zuidoost': ['kei', 'aru', 'tanimbar', 'tual', 'yamdena', 'dobo'],
    'zuidwest': ['zuidwest', 'wetar', 'kisar', 'leti', 'babar', 'damer', 'romang', 'moa', 'lakor', 'luang', 'sermata'],
    'noord': ['noord', 'halmahera', 'ternate', 'tidore', 'bacan', 'sula', 'morotai', 'obi', 'makian', 'taliabu'],
}


def main():
    global VERSIE, MZD
    ap = argparse.ArgumentParser()
    ap.add_argument('--uit', default=str(Path.cwd() / '_site'))
    ap.add_argument('--alleen', default='')
    ap.add_argument('--zonder-live', action='store_true')
    ap.add_argument('--routes', action='store_true', help='alleen afstanden over de weg berekenen')
    a = ap.parse_args()
    uit = Path(a.uit)
    if uit.exists():
        shutil.rmtree(uit)
    uit.mkdir(parents=True)
    nu = datetime.now(WIT).replace(second=0, microsecond=0)
    import hashlib
    VERSIE = hashlib.md5((HIER / 'static' / 'kop.js').read_bytes() + (HIER / 'static' / 'dorp.css').read_bytes() + (HIER / 'static' / 'onder.js').read_bytes() + (HIER / 'static' / 'aanvul.js').read_bytes() + (D.ATLAS / 'atlas-maluku.js').read_bytes() + ROZE.encode()).hexdigest()[:10]
    roze_css(uit)

    MZD = mozakop_desktop()
    rows, kust = D.dorpen()
    pf = HIER / 'gegevens' / 'plaatsen.json'
    plaatsen = json.loads(pf.read_text()) if pf.exists() else {}
    hf = HIER / 'gegevens' / 'hoogte.json'
    hoogtes = json.loads(hf.read_text()) if hf.exists() else {}
    inf = HIER / 'gegevens' / 'inwoners.json'
    inwoners = json.loads(inf.read_text()) if inf.exists() else {}
    vf = HIER / 'gegevens' / 'veerhavens.json'
    global VEERHAVENS
    VEERHAVENS = json.loads(vf.read_text()) if vf.exists() else []
    gf = HIER / 'gegevens' / 'vliegvelden.json'
    global VLIEGVELDEN
    VLIEGVELDEN = []
    for n, la, lo, iata in (json.loads(gf.read_text()) if gf.exists() else []):
        buiten = (n.startswith(('Aeroporto', 'Aeródromo')) or (la > -4.2 and lo > 130.6) or (la > 1.3 and lo < 126)
                  or (la < -7 and lo < 125.5))
        if iata and not buiten:
            VLIEGVELDEN.append((VLIEG_NAAM.get(n, n), la, lo))
    # extra plaatsen: de hoofdplaats van eilanden zonder kabupaten-hoofdstad
    for naam, kab in EXTRA_STEDEN:
        m = [d for d in rows if d['naam'].lower() == naam.lower() and d['kabnaam'] == kab]
        if m and not any(n == naam for n, _, _ in STEDEN):
            STEDEN.append((naam, m[0]['la'], m[0]['lo']))
    for d in rows:
        d['inw'] = inwoners.get(d['code'])
        d['hoogte'] = hoogtes.get(d['code'])
        d['echt'] = d['code'] in plaatsen
        if d['echt']:
            d['la'], d['lo'] = plaatsen[d['code']]
    print('dorpen:', len(rows), '· met plek van de huizen:', len(plaatsen))
    # Dorp met grond ver weg (bv. Nua Nea: eilandjes in de Bandazee, dorp op Seram):
    # ligt het punt heel ver van de rest van de kecamatan, neem dan het stuk grond dat erbij ligt.
    import statistics
    perkec = {}
    for d in rows:
        perkec.setdefault((d['kab'], d['kec']), []).append(d)
    for ds in perkec.values():
        if len(ds) < 3:
            continue
        mla, mlo = statistics.median(x['la'] for x in ds), statistics.median(x['lo'] for x in ds)
        for d in ds:
            if d['echt'] or not d['grens'] or T.km_tussen(d['la'], d['lo'], mla, mlo) < 150:
                continue
            delen = [Polygon([(b, a) for a, b in r]).buffer(0).representative_point() for r in d['grens'] if len(r) >= 3]
            if delen:
                c = min(delen, key=lambda c: T.km_tussen(c.y, c.x, mla, mlo))
                print('  punt verplaatst:', d['naam'], d['kec'])
                d['la'], d['lo'] = c.y, c.x

    if a.routes:
        routes_berekenen(rows, kust)
        return
    rf = HIER / 'gegevens' / 'routes.json'
    ROUTES.update(json.loads(rf.read_text()) if rf.exists() else {})
    geos = [poly_deg(d['grens']) or Point(d['lo'], d['la']).buffer(0.008) for d in rows]
    boom = STRtree(geos)

    if a.zonder_live:
        punten = bev = None
        wcel = lcel = zcel = None
        items = kbitems = bbitems = None
        begrip = {}
    else:
        print('brand…'); punten = D.cached('branden-v2', 0.9, D.branden)
        print('  punten:', None if punten is None else len(punten))
        print('bevingen…'); bev = D.cached('bevingen', 0.9, D.bevingen)
        print('  bevingen:', None if bev is None else len(bev))
        cw, _ = D.raster(rows, 0.25)
        cl, _ = D.raster(rows, 0.5)
        print('weer…', len(cw)); wcel = D.cached('weer-v3', 2.9, lambda: D.weer(cw))
        print('lucht…', len(cl)); lcel = D.cached('lucht', 2.9, lambda: D.lucht(cl))
        print('zee…'); zcel = D.cached('zee', 2.9, lambda: D.zee(cw))
        print('nieuws…'); items = D.cached('nieuws', 5.9, D.nieuws)
        print('kennisbank…'); kbitems = D.cached('kennisbank3', 23.9, D.kennisbank)
        print('lijsten…'); lijsten = {c: D.cached('lijst-' + c, 0.9, lambda c=c: D.lijst(c)) for c in ('lezen', 'kennisbank')}
        print('beeldbank…'); bbitems = D.cached('beeldbank', 5.9, D.beeldbank)
        print('  beeldbank:', None if bbitems is None else len(bbitems))
        begrip = D.cached('begrippen', 23.9, D.begrippen) or {}
        print('  kennisbank:', None if kbitems is None else len(kbitems))
    bosdata = {}
    bf = HIER / 'gegevens' / 'bos.json'
    if bf.exists():
        bosdata = json.loads(bf.read_text())

    _, per_w = D.raster(rows, 0.25)
    _, per_l = D.raster(rows, 0.5)

    alleen = set(x for x in a.alleen.split(',') if x)
    zoek, brandset, brandlijst = [], set(), []
    kort_alle = {}
    # eerst brand per dorp (ook nodig voor badges bij buren)
    brand_per = {}
    for d in rows:
        brand_per[d['code']] = branden_bij(d, None, punten, nu) if punten else []
        if any(p['binnen'] for p in brand_per[d['code']]):
            brandset.add(d['code'])
            if any(p['binnen'] and (nu - p['t'].astimezone(WIT)) < timedelta(hours=48) for p in brand_per[d['code']]):
                brandlijst.append(d)

    def op_land(la, lo):
        pt = Point(lo, la)
        return any(geos[j].contains(pt) for j in boom.query(pt))
    bevlijst = recente_bevingen(rows, bev, nu, op_land)

    alle_namen = {x['naam'].lower() for x in rows}
    from collections import Counter
    naam_telling = Counter(x['naam'].lower() for x in rows)
    per_kec = {}
    for x in rows:
        per_kec.setdefault((x['kab'], x['kec']), []).append(x)
    eilandnamen = OG.eilandnamen(rows, lambda x: eiland_van(x, kust), D.GROEPEN)
    fam_per_slug, famidx = familienamen_koppelen(rows)
    for i, d in enumerate(rows):
        ook = d['officieel'] if d['officieel'] != d['naam'] else ''
        for stad, _, _ in STEDEN:  # stad zonder eigen desa (bv. Masohi): vindbaar via de kelurahan
            if stad.lower() in d['kec'].lower() and stad.lower() not in alle_namen:
                ook = (ook + ' ' + stad).strip()
        zoek.append({'n': d['naam'], 'o': ook, 's': d['slug'],
                     'c': d['kec'], 'g': D.GROEPEN.get(d['groep'], ''), 'b': 1 if d['code'] in brandset else 0})
        if alleen and d['slug'] not in alleen:
            continue
        g = geos[i]
        vak = g.buffer(0.06)
        buren_idx = [j for j in boom.query(vak) if j != i]
        buren = [rows[j] for j in buren_idx if rows[j]['grens']]
        # 8 dichtstbijzijnde dorpen (over alle dorpen, ook op een ander eiland als er niets dichterbij is)
        cos0 = math.cos(math.radians(d['la']))
        dichtst = heapq.nsmallest(8, (j for j in range(len(rows)) if j != i),
                                  key=lambda j: (rows[j]['la'] - d['la']) ** 2 + ((rows[j]['lo'] - d['lo']) * cos0) ** 2)
        buurlinks = [dict(rows[j], brand=rows[j]['code'] in brandset,
                          km=T.km_tussen(d['la'], d['lo'], rows[j]['la'], rows[j]['lo'])) for j in dichtst]
        zelfde_kec = sorted((x for x in per_kec[(d['kab'], d['kec'])] if x['code'] != d['code']), key=lambda x: x['naam'].lower())
        wr_raw = wcel.get(per_w[d['code']]) if wcel else None
        nu_d = nu
        wr = weer_bij(wr_raw, nu_d)
        ctx = {
            'br': brand_per[d['code']],
            'bv': bevingen_bij(d, bev, nu),
            'wr': wr,
            'lu': lucht_bij(lcel.get(per_l[d['code']]) if lcel else None, nu),
            'zz': zee_bij(zcel.get(per_w[d['code']]) if zcel else None, wr, nu),
            'nw': nieuws_bij(d, items, naam_telling[d['naam'].lower()] > 1,
                             (d['kec'], eilandnamen.get(d['code']), D.GROEPEN.get(d['groep'], ''))),
            'laatst': sorted(items or [], key=lambda x: x['t'], reverse=True)[:5],
            'mz': [],
            'fam': fam_per_slug.get(d['slug'], {}),
            'fotos': fotos_bij(d, bbitems, naam_telling[d['naam'].lower()] > 1,
                               (d['kec'], eilandnamen.get(d['code']), D.GROEPEN.get(d['groep'], ''))),
            'bos': bosdata.get(d['code']), 'bosjaar': int(str(bosdata.get('_versie', 'GFC-2001')).split('-')[1]),
            'buren': buren, 'kust': kust.get(d['kab'], []), 'buurlinks': buurlinks, 'zelfde_kec': zelfde_kec,
            'kust_dorp': aan_kust(d, kust, g), 'eiland': eiland_van(d, kust), 'eilandnaam': eilandnamen.get(d['code']),
        }
        ctx['mz'] = moza_bij(d, [('kennisbank', kbitems), ('lezen', items)], naam_telling[d['naam'].lower()] > 1,
                             (d['kec'], eilandnamen.get(d['code']), D.GROEPEN.get(d['groep'], '')),
                             al=[x['url'] for x in ctx['nw'] or []])
        f = uit / d['slug'] / 'index.html'
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_text(dorp_html(d, ctx, nu))
        kj = kort_json(d, ctx, nu)
        kort_alle[d['slug']] = kj
        (f.parent / 'kort.json').write_text(json.dumps(kj, ensure_ascii=False, separators=(',', ':')))
        if i % 200 == 0:
            print(' ', i, d['slug'])

    for g in D.GROEPEN:
        f = uit / 'eiland' / g / 'index.html'
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_text(eiland_html(g, [d for d in rows if d['groep'] == g], nu, brandset))
    (uit / 'index.html').write_text(start_html(D.GROEPEN, brandlijst, nu, bevlijst))
    (uit / 'zoek.json').write_text(json.dumps(zoek, ensure_ascii=False, separators=(',', ':')))
    # Lichte lijsten voor moza.nu (zonder body en per-artikel-code): de site leest lijsten hieruit (zie nieuw/lijst.js)
    for c, lj in (locals().get('lijsten') or {}).items():
        if lj and lj.get('items'):
            (uit / f'lijst-{c}.json').write_text(json.dumps(lj, ensure_ascii=False, separators=(',', ':')))
    # De gele balk op moza.nu: nieuwste grote stuk en het laatste uit een dorp (zie balk.py)
    try:
        import balk as BALK
        def dorp_op(la, lo):
            pt = Point(lo, la)
            return next((int(j) for j in boom.query(pt) if geos[j].contains(pt)), None)
        bj = BALK.maak(rows, punten, bevlijst, ((locals().get('lijsten') or {}).get('lezen') or {}).get('items'), nu, dorp_op)
        (uit / 'balk.json').write_text(json.dumps(bj, ensure_ascii=False, separators=(',', ':')))
        print('balk:', bj)
    except Exception as ex:  # noqa
        print('  balk mislukt:', ex)
    if famidx:
        (uit / 'fam.json').write_text(json.dumps(famidx, ensure_ascii=False, separators=(',', ':')))
    # Index van de kennisbank voor 'Verder lezen' op moza.nu (pad, titel, categorie, inhoudelijke tags)
    if kbitems and any('tags' in x for x in kbitems):
        kbidx = [{'u': x['url'].replace('https://www.moza.nu', ''), 't': x['titel'], 'c': x.get('cat') or '',
                  'g': [g for g in x.get('tags') or [] if not g.startswith('gen:')]} for x in kbitems]
        (uit / 'kb.json').write_text(json.dumps(kbidx, ensure_ascii=False, separators=(',', ':')))
        # Zoekindex voor het zoekvak: ook de inleiding en kenmerkende woorden uit de tekst (namen, plaatsen, getallen)
        def kenwoorden(x):
            tw = set(re.findall(r'\w+', x['titel'].lower()))
            uit_, gez = [], set()
            for w in re.findall(r"(?<=[a-z,;:)] )[A-Z][\w'-]{3,}\b|\b\d+\s(?:dagen|jaar)\b|\b\d{4}\b", x.get('tekst') or ''):
                k = w.lower()
                if k in gez or k in tw:
                    continue
                gez.add(k); uit_.append(k)
                if len(uit_) >= 40:
                    break
            return ' '.join(uit_)
        kbzoek = [{'u': x['url'].replace('https://www.moza.nu', ''), 't': x['titel'], 'x': (x.get('x') or '')[:220],
                   'g': ' '.join(g for g in x.get('tags') or [] if ':' not in g), 'd': x.get('d') or 0, 'w': kenwoorden(x)} for x in kbitems]
        (uit / 'kbzoek.json').write_text(json.dumps(kbzoek, ensure_ascii=False, separators=(',', ':')))
    ek = uit / 'eilandkort'
    ek.mkdir(parents=True, exist_ok=True)
    for naam, sleutel, groep, rx, hoofd in EILANDEN:
        x = eiland_kort(naam, sleutel, groep, rx, hoofd, rows, kort_alle, brand_per, nu, begrip)
        if x:
            (ek / f'{sleutel}.json').write_text(json.dumps(x, ensure_ascii=False, separators=(',', ':')))
    (uit / 'slugs.json').write_text(json.dumps({d['code']: d['slug'] for d in rows}, separators=(',', ':')))
    shutil.copytree(D.ATLAS, uit / 'atlas')
    shutil.copy(HIER / 'static' / 'dorp.css', uit / 'dorp.css')
    shutil.copy(HIER / 'static' / 'onder.js', uit / 'onder.js')
    shutil.copy(HIER / 'static' / 'kop.js', uit / 'kop.js')
    shutil.copy(HIER / 'static' / 'aanvul.js', uit / 'aanvul.js')
    aanvul_json(uit)
    OG.maak(uit, D.CACHE, rows, eilandnamen, D.GROEPEN, alleen)
    shutil.copy(HIER / 'static' / 'favicon.svg', uit / 'favicon.svg')
    shutil.copy(HIER / 'static' / 'apple-touch-icon.png', uit / 'apple-touch-icon.png')
    for f in ('manifest.webmanifest', 'icon-192.png', 'icon-512.png'):
        shutil.copy(HIER / 'static' / f, uit / f)
    for f in (HIER / 'static').glob('google*.html'):  # verificatie Google Search Console
        shutil.copy(f, uit / f.name)
    (uit / 'CNAME').write_text('live.moza.nu\n')
    (uit / 'robots.txt').write_text(f'User-agent: *\nAllow: /\nSitemap: {SITE}/sitemap.xml\n')
    (uit / '404.html').write_text(pagina('Niet gevonden | Kabar Maluku Live', 'Deze pagina bestaat niet.', '/404.html',
                                         '<main class="w"><section><h2>Dit dorp vinden we niet</h2><p><a href="/">Zoek je dorp →</a></p></section></main>', robots='noindex'))
    try:  # Molukse kalender: /kalender.ics, /kalender-vieren.ics en /kalender/
        KAL.maak(uit, pagina, nu)
    except Exception as ex:  # noqa
        print('  kalender mislukt:', ex)
    dag = nu.strftime('%Y-%m-%d')
    urls = [f'{SITE}/'] + [f'{SITE}/eiland/{g}/' for g in D.GROEPEN] + [f'{SITE}/{d["slug"]}/' for d in rows]
    (uit / 'sitemap.xml').write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
                                     + ''.join(f'<url><loc>{u}</loc><lastmod>{dag}</lastmod></url>\n' for u in urls) + '</urlset>\n')
    print('klaar:', uit)


if __name__ == '__main__':
    main()
