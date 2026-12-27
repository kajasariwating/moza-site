"""Bouwt thuis.js: de nieuwe voorpagina als één klein bestand, vooraf ingevuld. Zie README.md."""
import argparse, datetime, html, json, pathlib, re, urllib.request
from zoneinfo import ZoneInfo
HIER = pathlib.Path(__file__).parent
W = 'https://www.moza.nu'
TZ = ZoneInfo('Europe/Amsterdam')
NU = datetime.datetime.now(TZ)
MND = 'jan feb mrt apr mei jun jul aug sep okt nov dec'.split()
DAG = 'ma di wo do vr za zo'.split()

def haal(u, tries=3):
    for k in range(tries):
        try:
            r = urllib.request.Request(u, headers={'User-Agent': 'Mozilla/5.0 (moza-thuis)', 'Accept': '*/*'})
            return urllib.request.urlopen(r, timeout=60).read().decode('utf-8')
        except Exception:
            if k == tries - 1: raise
            import time; time.sleep(8 * (k + 1))
def js(u): return json.loads(haal(u))
def e(s): return html.escape(html.unescape(str(s or '')), quote=True).replace('&#x27;', '&#39;')
def kaal(s): return re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', s or ''))).strip()
def dt(ms): return datetime.datetime.fromtimestamp(ms / 1000, TZ)
def dag(ms): d = dt(ms); return f'{d.day} {MND[d.month-1]}'
def beeld(u, w): return f'{u.split("?")[0]}?format={w}w'
def heeft_beeld(i): return bool(i.get('assetUrl')) and not i['assetUrl'].split('?')[0].endswith('/')
def of(naam, fn, anders):
    """Valt een bron uit, dan valt alleen dat deel weg."""
    try: return fn()
    except Exception as x: print('  LET OP:', naam, x); return anders

RUB = ['Dit weekend', 'Kaart van de week', 'Kabar Maluku Live', 'Achter de foto', 'Leeswijzer', 'Woord van de week', 'Deze week toen', 'Jullie zeiden', 'MOZA deze maand']
def rub(i):
    t = [x.lower() for x in i.get('tags') or []]
    return next((r for r in RUB if r.lower() in t), None) if 'rubriek' in t else None

def nieuws(voor):
    """Zelfde keuze als de huidige voorpagina: vastgezet stuk of meest gelezen van de laatste dagen, dan de lijst."""
    nu = NU.timestamp() * 1000
    A = sorted((i for i in js(W + '/lezen?format=json')['items'] if i.get('fullUrl') and i.get('publishOn', 0) <= nu), key=lambda i: -i['publishOn'])
    pin = re.search(r"var PIN='([^']+)', TOT='([\d-]+)'", voor)
    h = next((i for i in A if pin and i['fullUrl'] == pin[1] and NU.date().isoformat() <= pin[2]), None)
    if not h:
        top = of('meest gelezen 1 dag', lambda: {x['u']: x['n'] for x in js('https://moza-stats.frosty-darkness-0a9d.workers.dev/top?d=1')}, {})
        c = [i for i in A if not rub(i) and nu - i['publishOn'] < 14 * 864e5 and 'geen hero' not in [t.lower() for t in i.get('tags') or []] and heeft_beeld(i)]
        h = max(c, key=lambda i: (top.get(i['fullUrl'], 0), i['publishOn'])) if c else A[0]
    B = [i for i in A if i is not h]
    nb = [i for i in B if rub(i) in (None, 'Kaart van de week', 'Kabar Maluku Live', 'MOZA deze maand')][:3]
    return h, [i for i in B if i not in nb][:5], nb, max(i['publishOn'] for i in A)

def agenda():
    j = js(W + '/evenementen?format=json'); nu = NU.timestamp() * 1000
    k = sorted((x for x in j.get('upcoming') or [] if x.get('startDate', 0) > nu), key=lambda x: x['startDate'])
    r = []
    for x in k[:3]:
        d = dt(x['startDate']); l = x.get('location') or {}
        plek = (l.get('addressLine2') or '').split(',')[0].strip() or l.get('addressTitle') or ''
        tijd = f'{d:%H:%M} · ' if (d.hour or d.minute) and l.get('addressCountry') in ('Netherlands', 'Nederland') else ''
        r.append((DAG[d.weekday()], d.day, MND[d.month-1], x['title'], tijd + plek, x['fullUrl'], l.get('addressCountry') in ('Netherlands', 'Nederland')))
    return r, len(j.get('upcoming') or [])

BOEKEN = ['Molukse Lente', 'Het verhaal van opa Ambe', 'Seratus lagu-lagu', 'De weg terug', 'Tanda Mata', 'In Nederland gebleven', 'Maluku', 'Pattimura', 'Sama Sama', 'Musik Maluku', 'Banda', 'Lain Sayang Lain']
def boeken():
    j = js(W + '/store?format=json'); V = {}
    for i in j.get('items') or []:
        v = (i.get('variants') or [{}])[0]
        img = i['assetUrl'] if heeft_beeld(i) else ((i.get('items') or [{}])[0].get('assetUrl') or '')
        if (v.get('unlimited') or (v.get('qtyInStock') or 0) > 0) and img:
            p = float(((v.get('salePriceMoney') if v.get('onSale') else v.get('priceMoney')) or {}).get('value') or 0)
            V[html.unescape(i['title']).strip().lower()] = (i['title'], f'€ {p:.2f}'.replace('.', ','), i['fullUrl'], img)
    L = [V[b.lower()] for b in BOEKEN if b.lower() in V]
    s = NU.toordinal() * 3 % len(L)
    return (L + L)[s:s+3]

def aantal_fotos():
    """Aantal foto's in de beeldbank (12 uur bewaard)."""
    c = HIER.parent / 'dorp/.cache/thuis-aantal.json'
    try:
        x = json.loads(c.read_text())
        if NU.timestamp() - x['t'] < 12 * 3600: return x['n']
    except Exception: pass
    u, n = W + '/beeldbank?format=json', 0
    for _ in range(30):
        j = js(u); n += len(j.get('items') or []); pg = j.get('pagination') or {}
        if not pg.get('nextPage'): break
        u = W + pg['nextPageUrl'] + '&format=json'
    if c.parent.exists(): c.write_text(json.dumps({'t': NU.timestamp(), 'n': n}))
    return n

SQ = 'https://images.squarespace-cdn.com/content/v1/628d431ddfd99d21e74e153d/'
FOTOS = [  # met de hand gekozen: recente momenten. Nooit van eigen projecten van MOZA (Tahuri Festival, Tanda Mata, MENA en zo). Elke dag uit elke rij een andere.
 [('Kora-kora-race op Banda', '2026', '/beeldbank/p/de-kora-kora-raja-met-een-drakenkop-als-voorsteven-en-fort-belgica-op-de-achterg', 'https://images.squarespace-cdn.com/content/v1/628d431ddfd99d21e74e153d/1797860125796-PAR1OGK7K0QQN3CED169/_JLS9815.jpg'),
  ('Jonge Molukkers op Ambon', '2026', '/beeldbank/p/een-kring-van-roze-stoelen-onder-een-enorme-waringin-met-hangende-luchtwortels-e', 'https://images.squarespace-cdn.com/content/v1/628d431ddfd99d21e74e153d/1797860147450-Y4FX07KH09NMM1V4G4BK/WhatsApp%2BImage%2B2026-11-09%2Bat%2B19.09.03.jpeg'),
  ('Rook boven Ambon', '2026', '/beeldbank/p/verkeer-op-de-brug-de-heuvels-verdwijnen-in-de-rook', 'https://images.squarespace-cdn.com/content/v1/628d431ddfd99d21e74e153d/1797860176975-WH4DAG5WPGE1R6BRL956/foto2-brug-vrachtwagen.jpg'),
  ('Na het noodweer op Ambon', '2025', '/beeldbank/p/noodweer-en-modderstromen-op-ambon-2025-14', 'https://images.squarespace-cdn.com/content/v1/628d431ddfd99d21e74e153d/1797860226252-L0R62CF05VLWZIMRQMGE/_MG_0755.jpg')],
 [('Totobuang in Latuhalat', '2024', '/beeldbank/p/man-speelt-totobuang-latuhalat-2024', SQ + '1797860321342-GQ4TLRXOXHDQXHIKG999/totobuang.jpg'),
  ('Totaal Moluks in Den Haag', '2024', '/beeldbank/p/lancering-van-totaal-moluks-den-haag-2024-92', SQ + '1797864276322-27GQZQEY2JXHTNO3FWFJ/_JLS8054.jpg'),
  ('Straatkunst op Ambon', '2023', '/beeldbank/p/straatkunst-in-kota-ambon-2023-22', SQ + '1797868916859-R27QH5RQI2YRSKWIAZEL/IMG_20230502_154353.jpg')],
 [('Molukse wandelaars in Nijmegen', '2024', '/beeldbank/p/molukse-wandelaars-bij-de-vierdaagse-nijmegen-2024-102', SQ + '1797862118070-YX1AG2QXTWQVU3P9YU40/PC003440-104.jpg'),
  ('Eerbetoon in Breda', '2024', '/beeldbank/p/eerbetoon-aan-de-eerste-generatie-molukkers-breda-2024-121', SQ + '1797860693256-KXIWFYDMPFUSU49J8NU2/Manoah%2BSalampessy_RapportageGrafrechtenKNILBreda_14sep24-121.jpg'),
  ('Lloydkade in Rotterdam', '2025', '/beeldbank/p/molukkers-op-de-lloydkade-2025', SQ + '1797860297251-HWH6UJI8WEV00V32TWEC/DJI_20250321153432_0215_D.JPG'),
  ('LIMO-dag in Huizen', '2023', '/beeldbank/p/eerste-limo-informatiedag-huizen-2023-32', SQ + '1797860161612-WV5BI42V7V1L2DXXE7FH/limo-22.jpg')]]
def fotos(): return [g[NU.toordinal() % len(g)] for g in FOTOS]

# "Toen": elke dag een ander moment uit de tijdlijn, op een andere plek. id, breedte, lengte, zin in gewone taal komt uit de tijdlijn zelf.
TOEN = [('1512-banda-portugezen', -4.53, 129.90), ('1570-khairun-baabullah', .80, 127.36), ('1817-pattimura', -3.57, 128.66), ('1780-nuku', .67, 127.44), ('1518-hitu-portugezen', -3.58, 128.18), ('1674-aardbeving', -3.70, 128.18), ('1546-xaverius', -3.70, 128.18)]
def toen(voor):
    T = {x['id']: x for x in json.loads(re.search(r'id="mz-tijdlijn-data">(.*?)</script>', voor, re.S)[1])}
    i, la, lo = TOEN[NU.toordinal() % len(TOEN)]; x = T[i]
    z = re.split(r'(?<=[.!?])\s', x['tekst']); t = z[0]
    if len(t) < 90 and len(z) > 1: t += ' ' + z[1]
    return i, str(x['jaar']), x['titel'], t, (lo - 123.6) * 20, (3.2 - la) * 20

def woord():
    s = (HIER.parent / 'woord/woord.js').read_text()
    if NU.weekday() == 6: w = re.search(r"var ZONDAG=\['([^']*)','([^']*)','([^']*)'\]", s).groups()
    else:
        L = re.findall(r"""\[\s*(?:'([^']*)')\s*,\s*(?:'([^']*)'|"([^"]*)")\s*,\s*'([^']*)'\s*\]""", s[s.index('var W='):s.index('var START')])
        n, d = 0, datetime.date(2026, 11, 7)
        while d < NU.date():
            n += d.weekday() != 6; d += datetime.timedelta(1)
        a = L[n % len(L)]; w = (a[0], a[1] or a[2], a[3])
    return w

DORPEN = [('Rutong', 'Ambon', 93.4, 138.1), ('Tamilouw', 'Seram', 113.8, 128.8), ('Ohoiwait', 'Kei Besar', 187.2, 179.1), ('Gamsungi', 'Halmahera', 88.1, 29.4), ('Aboru', 'Haruku', 98.2, 136.1), ('Welora', 'Dawelor', 127.9, 218.3), ('Namlea', 'Buru', 70.0, 129.4), ('Lonthoir', 'Banda', 125.6, 155.0)]
ING = [('https://live.moza.nu/', 'Mijn familie en dorp', 'Zoek een dorp, eiland of familienaam', '<path fill="#FF7AB6" d="M20 36S7 24 7 15a13 13 0 0 1 26 0c0 9-13 21-13 21Z"/><circle cx="20" cy="15" r="5" fill="#fff"/>'),
 ('/reizen', 'Op reis', 'Visum, beste reistijd en vervoer', '<path fill="#E9F25A" d="M4 22 36 6 26 35l-8-9-5 6v-9z"/><path fill="none" d="M13 23 36 6 18 26"/>'),
 ('/begrippen', 'Taal en begrippen', 'Molukse woorden, met uitleg', '<path fill="#B9C3F5" d="M4 6h32v22H19l-8 8v-8H4z"/><path fill="none" d="M11 13h18M11 20h11"/>'),
 ('/jaartallen', 'Geschiedenis en jaartallen', 'Van 1512 tot nu', '<path fill="none" d="M2 20h36"/><path fill="#E9F25A" d="M5 13h8v14H5z"/><path fill="#FF7AB6" d="M17 8h7v24h-7z"/><path fill="#B9C3F5" d="M28 13h7v14h-7z"/>'),
 ('/kennisbank/waar-staan-alle-molukse-wijken-in-nederland', 'Molukse wijken', 'Waar ze liggen en hoe ze ontstonden', '<path fill="#FF7AB6" d="M3 35V20l8-7 8 7v15z"/><path fill="#E9F25A" d="M19 35V15l9-9 9 9v20z"/><path fill="#fff" d="M8 35v-8h6v8M25 35v-9h6v9"/>'),
 ('/beeldbank', "Foto's en kaarten", None, '<path fill="#fff" d="M10 4h26v24H10z"/><path fill="#B9C3F5" d="M4 11h26v24H4z"/><path fill="#1F3BD1" d="m4 35 9-12 6 7 4-4 7 9z"/>')]
PER = [('1512', 'Koloniale tijd'), ('1942', 'Oorlog en dekolonisatie'), ('1951', 'Aankomst en eerste jaren'), ('1970', 'De jaren zeventig'), ('1980', 'Werk en herinnering'), ('2010', 'Overleg en excuses')]
KB = '/kennisbank/'
# Foto in het steunblok: reportages van onze eigen mensen op Ambon, geen gastredacteuren. Elke dag een andere.
REPORTAGES = [('/lezen/jazirah-2026-ambon-in-eigen-woorden', SQ + '1794603025921-CU1UIOQ37CO41ARUGK7R/jazirah-2026-pesta-puisi-ambon.jpg', 'Publiek zit in de schemer onder de bomen bij een open poëzieavond op Ambon', 'Reportage van Elnino Fofid op Ambon'),
 ('/lezen/de-weg-omhoog', SQ + '1685373715321-Y5807G3FJ5RJOWWDPKB2/IMG_20230501_172604.jpg', 'Muurschildering langs een weg op Ambon met twee mannen die hun handen vouwen', 'Fotoreportage van Ian Irman op Ambon')]
def reportage():
    u, i, alt, t = REPORTAGES[NU.toordinal() % len(REPORTAGES)]
    return f'<a class="gf" href="{u}"><img src="{i}?format=750w" alt="{alt}" loading="lazy" decoding="async"><span>{t} →</span></a>'
REIS = [(KB + 'waar-ligt-de-eilandengroep-molukken-precies', 'Waar liggen de Molukken?', 'Kaart en ligging van de eilanden'), (KB + 'hoelang-is-het-vliegen-naar-de-molukken', 'Hoelang is het vliegen naar Ambon?', '20 tot 26 uur met overstap'), (KB + 'wat-is-de-beste-reistijd-voor-ambon-en-de-molukken', 'Wat is de beste reistijd?', 'Voor Ambon en de Molukken'), (KB + 'hoe-kom-je-van-ambon-naar-saparua-seram-of-banda', 'Hoe kom je van eiland naar eiland?', 'Van Ambon naar Saparua, Seram of Banda')]
HUIS = [('Kennisbank', 'Antwoorden in gewone taal', '/weten', '#1F3BD1'), ('Sejarah Maluku', 'Gratis lespakket over geschiedenis en cultuur', '/sejarah-maluku', '#E9F25A'), ('Oral history', 'Scholenproject', '/oral-history-scholenproject', '#FF7AB6'), ('Onderzoek', 'Scripties en proefschriften', '/onderzoek', '#B9C3F5'), ('Tanda Mata', 'Expositie en boek over lichaamsversiering', '/tanda-mata', '#1F3BD1'), ('MENA', 'Loop online door de expositie', '/mena', '#E9F25A'), ('Podium', 'Jouw mening, goed onderbouwd', '/podium', '#FF7AB6'), ('Boekenplank', 'Elke maand boeken over Molukkers', '/boekenplank', '#B9C3F5'), ('Organisaties', 'Kumpulans, stichtingen en kerken', '/organisaties', '#1F3BD1'), ('Peilingen', 'Doe mee en zie de uitslag', '/peilingen', '#E9F25A')]
PALET = {'1F3BD1': '2A339C', 'E9F25A': 'FFDD57', 'FF7AB6': 'EE6AA4', 'F4F2EC': 'FBF6EE', '111': '1A1E45'}
def kleur(s):
    """Kleurpaletten projectkennis, palet 2 (Sticker met geel). Mint blijft, voor live en dorpen."""
    for a, b in PALET.items(): s = re.sub('#' + a + r'(?![0-9a-fA-F])', '#' + b, s)
    return s
SIZ = '(min-width:900px) 766px, 88vw'

# ---- Proefversie van de nieuwe opzet (Combinatie B), alleen te zien met ?proef=1 ----
DAGL = 'maandag dinsdag woensdag donderdag vrijdag zaterdag zondag'.split()
def agenda_week():
    """Activiteiten van vandaag tot en met zes dagen later, per dag."""
    j = js(W + '/evenementen?format=json'); r = [[] for _ in range(7)]; d0 = NU.date()
    for x in sorted(j.get('upcoming') or [], key=lambda x: x.get('startDate', 0)):
        d = dt(x['startDate']); k = (d.date() - d0).days
        if not 0 <= k < 7: continue
        l = x.get('location') or {}; nl = l.get('addressCountry') in ('Netherlands', 'Nederland')
        plek = (l.get('addressLine2') or '').split(',')[0].strip() or l.get('addressTitle') or ''
        r[k].append((f'{d:%H:%M}' if (d.hour or d.minute) and nl else '', x['title'] + (f', {plek}' if plek else ''), x['fullUrl']))
    return r
def op_deze_dag():
    s = (HIER.parent / 'bron' / 'header.html').read_text(); a = s.index('<script id="mz-toen-js">')
    for i, m, d, j, t, _ in re.findall(r"\['([\w-]+)',(\d+),(\d+),(\d+),'((?:[^'\\]|\\.)*)',(\d)\]", s[a:a + 30000]):
        if int(m) == NU.month and int(d) == NU.day: return (f'Op deze dag in {j}: {t}', f'/jaartallen#{i}')
    return None
GEZIEN = {}
def huis_nieuw():
    """Nieuwe organisaties (lijst in bron/footer.html) en nieuw onderzoek (/onderzoek) hebben geen datum.
    Daarom houden we bij wanneer we ze voor het eerst zagen, in live.moza.nu/huis-gezien.json."""
    oud = of('huis-gezien', lambda: js('https://live.moza.nu/huis-gezien.json'), None)
    if not oud: oud = json.loads((HIER / 'huis-basis.json').read_text())  # stand van 27-12-2026
    eerste = not oud; oud = oud or {'org': {}, 'oz': {}}; vd = NU.strftime('%Y-%m-%d'); r = []
    f = (HIER.parent / 'bron' / 'footer.html').read_text(); a = f.index('var ORGS=[')
    org = {m[0]: (m[1], m[2]) for m in re.findall(r'\["([a-z0-9-]+)","((?:[^"\\]|\\.)*)","[a-z]+","[^"]*",\[[^\]]*\],"((?:[^"\\]|\\.)*)"', f[a:a + 400000])}
    t = haal(W + '/onderzoek'); b = t.find('var D=[', t.find('id="mzo-js"')); c = re.search(r'\]\s*;\s*var TH\s*=', t[b:]).start()
    oz = {(x.get('u') or x['ti'])[:200]: x for x in json.loads(t[b + 6:b + c + 1])}
    # het festivaloverzicht (/lezen/jaaroverzicht-...) toont agenda-items met tag 'jaaroverzicht' of categorie Festival & pasar / Pasar malam
    fest = {}
    for x in js(W + '/evenementen?format=json').get('upcoming') or []:
        t = x.get('tags') or []; sl = x['fullUrl'].split('/')[-1]
        if 'niet in jaaroverzicht' in t or 'Molukken' in t or (x.get('location') or {}).get('addressCountry') == 'Indonesia': continue
        if 'jaaroverzicht' in t or sl in ('sama-sama-maluku-concert-tilburg-2027',) or set(x.get('categories') or []) & {'Festival & pasar', 'Pasar malam'}:
            fest[sl] = (kaal(x['title']).split(':')[0], ((x.get('location') or {}).get('addressLine2') or '').split(',')[0].strip())
    for soort, alles in (('org', org), ('oz', oz), ('fest', fest)):
        nieuw_soort = soort not in oud; oud.setdefault(soort, {})
        for k in alles:
            if k not in oud[soort]: oud[soort][k] = '2000-01-01' if eerste or nieuw_soort else vd
    GEZIEN.update(oud)
    gis = (NU - datetime.timedelta(days=1)).strftime('%Y-%m-%d')
    no = [k for k in org if oud['org'][k] >= gis]
    if no:
        n, plaats = org[no[-1]]
        r.append((f'Nieuw bij de organisaties: {n}' + (f' in {plaats}' if plaats and plaats not in n else ''), f'/organisaties#org-{no[-1]}'))
    nf = [k for k in fest if oud['fest'][k] >= gis]
    if nf:
        n, plaats = fest[nf[-1]]
        r.append((f'Toegevoegd aan het festivaloverzicht: {n}' + (f' in {plaats}' if plaats and plaats.lower() not in n.lower() else ''), '/lezen/jaaroverzicht-molukse-festivals-en-pasar-malams'))
    nz = [k for k in oz if oud['oz'][k] >= gis]
    if nz:
        x = oz[nz[-1]]; r.append((f'Nieuw onderzoek: {x["ti"]}' + (f' ({x["au"]})' if x.get('au') else ''), '/onderzoek'))
    return r

def aanvullers(titels):
    """Echte regels voor 'Vandaag en sinds gisteren' als er weinig gebeurt. Volgorde = voorrang."""
    nu = NU.timestamp() * 1000; r = []
    def p(fn):
        try:
            x = fn()
            if x: r.append(x)
        except Exception as x: print('aanvuller', x)
    def ag():
        a = [x for x in js(W + '/evenementen?format=json').get('upcoming') or [] if nu - x.get('addedOn', 0) < 48 * 36e5]
        if a:
            x = max(a, key=lambda x: x['addedOn']); l = x.get('location') or {}
            plek = (l.get('addressLine2') or '').split(',')[0].strip()
            return (f'Nieuw in de agenda: {x["title"]}' + (f' in {plek}' if plek and plek.lower() not in x['title'].lower() else ''), x['fullUrl'])
    def bb():
        a = [x for x in js(W + '/beeldbank?format=json').get('items') or [] if nu - x.get('addedOn', 0) < 48 * 36e5]
        if a: x = max(a, key=lambda x: x['addedOn']); return (f'Nieuw in de beeldbank: {x["title"]}', x['fullUrl'])
    def ml():
        for x in js('https://live.moza.nu/balk.json').get('live') or []:
            t = datetime.datetime.fromisoformat(x['t'].replace('Z', '+00:00'))
            if (NU - t).total_seconds() < 36 * 3600:
                return (f'Uit Maluku: {x["kop"]}, {x["x"][0].lower() + x["x"][1:]}', 'https://live.moza.nu/' + (x.get('s') or '') + '?utm_source=moza&utm_medium=voorpagina')
    def jb():
        a = [i for i in js('https://live.moza.nu/lijst-lezen.json')['items'] if i.get('publishOn') and (d := dt(i['publishOn'])).month == NU.month and d.day == NU.day and d.year < NU.year]
        if a:
            i = min(a, key=lambda i: i['publishOn']); n = NU.year - dt(i['publishOn']).year
            return (f'Vandaag {n} jaar geleden op MOZA.nu: {i["title"]}', i['fullUrl'])
    def mg():
        for x in js('https://moza-stats.frosty-darkness-0a9d.workers.dev/top?d=1'):
            if titels.get(x['u']): return (f'Gisteren het meest gelezen: {titels[x["u"]]}', x['u'])
    def wk():
        t = js('https://live.moza.nu/aanvul.json').get('t') or {}
        gis = (NU - datetime.timedelta(days=1)).strftime('%Y-%m-%d')
        for k, v in t.items():
            if v[1] in (NU.strftime('%Y-%m-%d'), gis) and re.search(r'wijk|loosdrecht|zuidoost-molukse', k):
                m = re.match(r'molukse-wijk-(.+)-geschiedenis$', k) or re.match(r'molukse-wijken-in-(.+)$', k)
                waar = ('de Molukse wijk in ' if k.startswith('molukse-wijk-') else 'de Molukse wijken in ') + m[1].replace('-', ' ').title() if m else 'de Molukse wijken'
                return (f'Lezer vulde info aan over {waar}', f'/kennisbank/{k}')
    def fam():
        t = js('https://live.moza.nu/aanvul.json').get('t') or {}
        gis = (NU - datetime.timedelta(days=1)).strftime('%Y-%m-%d')
        a = sorted([(v[1], k) for k, v in t.items() if v[1] in (NU.strftime('%Y-%m-%d'), gis) and not re.search(r'wijk|loosdrecht|zuidoost-molukse', k)], reverse=True)
        if not a: return
        nm = {d.get('s'): d.get('n') for d in js('https://live.moza.nu/zoek.json')}
        ns = [nm.get(k) or k.replace('-', ' ').title() for _, k in a[:1]]
        return (f'Lezer vulde een familienaam aan bij {" en ".join(ns)}', f'https://live.moza.nu/{a[0][1]}/?utm_source=moza&utm_medium=voorpagina#h-fam')
    def bw():
        # Belangrijke wijziging in een bestaand artikel: tag "bijgewerkt", eventueel met een tag "bijgewerkt: wat er nieuw is".
        a = []
        for c in ('kennisbank', 'lezen'):
            a += [x for x in js(W + f'/{c}?tag=bijgewerkt&format=json').get('items') or [] if nu - x.get('updatedOn', 0) < 48 * 36e5]
        if a:
            x = max(a, key=lambda x: x['updatedOn'])
            z = next((t.split(':', 1)[1].strip() for t in x.get('tags') or [] if t.lower().startswith('bijgewerkt:') and t.split(':', 1)[1].strip()), '')
            return (f'Bijgewerkt: {z[0].upper() + z[1:] if z else x["title"]}', x['fullUrl'])
    for f in (bw, wk, fam, bb, ml, jb, mg): p(f)  # gewone agenda telt niet mee: die heeft een eigen blok
    try: r[1 if r and 'wijk' in r[0][0] else 0:1 if r and 'wijk' in r[0][0] else 0] = huis_nieuw()
    except Exception as x: print('huis nieuw', x)
    return r

KEC_BEKEND = ('Leihitu', 'Leihitu Barat', 'Salahutu', 'Pulau Haruku', 'Saparua', 'Saparua Timur', 'Nusalaut', 'Teluk Ambon', 'Leitimur Selatan', 'Kairatu', 'Kairatu Barat', 'Amahai', 'Teon Nila Serua')
def dorp_vd():
    """Dorp van vandaag voor de dorpsbalk als je zelf nog geen dorp hebt gekozen, met het weer van nu."""
    z = sorted((x for x in js('https://live.moza.nu/zoek.json') if x['c'] in KEC_BEKEND), key=lambda x: x['s'])
    x = z[NU.toordinal() % len(z)]; k = of('kort', lambda: js(f'https://live.moza.nu/{x["s"]}/kort.json'), {})
    return {'s': x['s'], 'n': x['n'], 'k': k}
def dorpbalk(dv):
    k = dv['k'] or {}; t = f'{k["t"]}°' if k.get('t') is not None else ''
    b = ((k.get('b') or {}).get('s') != 'nieuws' and (k.get('b') or {}).get('x')) or (k.get('wt') or '').capitalize() or 'Brand, weer, zee en bevingen'
    return (f'<div class="pb-dorpw" data-pb-dorp="{e(json.dumps({"s": dv["s"], "n": dv["n"]}))}"><a class="pb-dorp" data-b="dorp" href="https://live.moza.nu/{e(dv["s"])}/?utm_source=moza&amp;utm_medium=voorpagina">'
            f'<i data-pb-temp>{e(t)}</i><span><small>In <span data-pb-dn>{e(dv["n"])}</span> is het <span data-tijd>&nbsp;</span></small><b data-pb-db>{e(b)}</b></span></a>'
            '<span class="pb-kies"><span data-pb-dvd>Dorp van vandaag</span><button type="button" data-pb-kies>Kies jouw dorp</button></span>'
            '<div class="pb-zoekd" hidden><label for="pb-dz">Zoek je dorp</label><input id="pb-dz" type="search" autocomplete="off" placeholder="Bijvoorbeeld Hila of Porto"><ul data-pb-dl></ul></div></div>')

def vrienden():
    """Stand Vrienden van MOZA.nu, zelfde som als de teller op /doneer (mz-donstand-js): verkochte Vriend-producten + vriend_extra."""
    d = js('https://raw.githubusercontent.com/kajasariwating/moza-site/main/data/donaties.json')
    st = d.get('start', 100000); b = n = 0
    for v in js(W + '/store/p/vriend-van-mozanu?format=json')['item'].get('variants') or []:
        if v.get('unlimited') or not isinstance(v.get('qtyInStock'), int): continue
        k = st - v['qtyInStock']
        if k > 0: b += k * (v.get('price') or 0) / 100; n += k
    vx = d.get('vriend_extra') or {}; b += vx.get('bedrag') or 0; n += vx.get('aantal') or 0
    l = d.get('laatste_vriend') or {}; t = ''
    if l.get('datum'):
        dd = datetime.datetime.fromisoformat(l['datum'].replace('Z', '+00:00')).astimezone(TZ).date(); dv = (NU.date() - dd).days
        t = 'Nieuwste vriend ' + ('vandaag' if dv == 0 else 'gisteren' if dv == 1 else f'op {dd.day} {"januari februari maart april mei juni juli augustus september oktober november december".split()[dd.month - 1]}') + (f' van iemand uit {l["regio"]}' if l.get('regio') else '')
    return {'b': round(b), 'n': n, 'l': t}

FEEST_TAG = {(12, 24): 'kerst', (12, 25): 'kerst', (12, 26): 'kerst', (12, 31): 'nieuwjaar', (1, 1): 'nieuwjaar', (4, 25): 'rms', (5, 15): 'pattimura'}  # Pasen en de islamitische feesten wisselen van datum: zie MAAN in bron/header.html
def beeldbank_dag(ag_plekken):
    """Foto's die vandaag passen: nieuw in de beeldbank, de feestdag, of de plaats van een activiteit van vandaag. Daarna de vaste keuze."""
    c = HIER.parent / 'dorp/.cache/thuis-beeldbank.json'; items = None
    try:
        x = json.loads(c.read_text())
        if NU.timestamp() - x['t'] < 12 * 3600: items = x['i']
    except Exception: pass
    if items is None:
        u, items = W + '/beeldbank?format=json', []
        for _ in range(20):
            j = js(u); pg = j.get('pagination') or {}
            for i in j.get('items') or []:
                a_ = i['assetUrl'] if heeft_beeld(i) else ((i.get('items') or [{}])[0].get('assetUrl') or '')
                if a_: items.append({'title': i.get('title', ''), 'tags': i.get('tags') or [], 'fullUrl': i['fullUrl'], 'assetUrl': a_, 'addedOn': i.get('addedOn', 0)})
            if not pg.get('nextPage'): break
            u = W + pg['nextPageUrl'] + '&format=json'
        if c.parent.exists(): c.write_text(json.dumps({'t': NU.timestamp(), 'i': items}))
    nu = NU.timestamp() * 1000; weg = re.compile(r'tahuri|tanda mata|mena', re.I)
    items = [i for i in items if not weg.search(' '.join(i.get('tags') or []) + ' ' + i.get('title', ''))]
    tg = lambda i: {t.lower() for t in i.get('tags') or []}
    kies, gez = [], set()
    def voeg(l, n):
        for i in l[:n]:
            if i['fullUrl'] not in gez: gez.add(i['fullUrl']); kies.append(i)
    voeg(sorted([i for i in items if nu - i.get('addedOn', 0) < 48 * 36e5], key=lambda i: -i['addedOn']), 2)
    f = FEEST_TAG.get((NU.month, NU.day))
    if f: voeg([i for i in items if any(f in t for t in tg(i))][NU.toordinal() % 3:], 2)
    for pl in ag_plekken: voeg([i for i in items if pl.lower() in tg(i)][NU.toordinal() % 3:] or [i for i in items if pl.lower() in tg(i)], 1)
    kort = lambda t: (t if len(t) <= 48 else t[:46].rsplit(' ', 1)[0] + '…')
    return [(kort(i['title']), (i.get('tags') or [''])[0], i['fullUrl'], i['assetUrl']) for i in kies[:3]]

def dagpuzzel():
    """Dagpuzzel: Dorp = Raad het dorp (eigen spel), Woord = wat betekent dit begrip, Jaar = in welk jaar gebeurde dit. Iedereen dezelfde vragen."""
    import random
    rnd = random.Random(NU.strftime('%Y%m%d'))
    t = haal(W + '/begrippen'); B = []
    for m in re.finditer(r'<h3[^>]*>(.*?)</h3>\s*<p[^>]*>(.*?)</p>', t, re.S):
        w, d = kaal(m[1]), kaal(m[2])
        if 2 < len(w) < 40 and len(d) > 25 and w.lower() not in d.lower()[:60]:
            d = re.split(r'(?<=[.!?])\s', d)[0]
            B.append((w, d if len(d) <= 110 else d[:107].rsplit(' ', 1)[0] + '…'))
    w = rnd.choice(B); fout = rnd.sample([x for x in B if x[0] != w[0]], 2)
    opt = [w[1]] + [x[1] for x in fout]; rnd.shuffle(opt)
    h = (HIER.parent / 'bron' / 'header.html').read_text(); a = h.index('<script id="mz-toen-js">')
    E = [x for x in re.findall(r"\['([\w-]+)',(\d+),(\d+),(\d+),'((?:[^'\\]|\\.)*)',(\d)\]", h[a:a + 30000]) if x[5] == '0']
    j = rnd.choice(E); jr = int(j[3])
    jaren = sorted({int(x[3]) for x in E if int(x[3]) != jr}, key=lambda y: abs(y - jr))[:6]
    jopt = [jr] + rnd.sample(jaren, 2); rnd.shuffle(jopt)
    return {'d': NU.strftime('%Y-%m-%d'),
            'w': {'q': w[0], 'a': opt, 'k': opt.index(w[1]), 'u': '/begrippen#' + re.sub(r'[^a-z0-9]+', '-', w[0].lower()).strip('-')},
            'j': {'q': j[4].replace("\\'", "'"), 'a': jopt, 'k': jopt.index(jr), 'u': '/jaartallen#' + j[0]}}

def proef_gel(gel):
    ky = lambda t: f'<span class="pb-ky">{t}</span>'; o = []
    if gel:
        o.append(f'<section class="pb-m pb-gel" data-b="gelezen" aria-label="Meest gelezen"><div class="pb-mk">{ky("Meest gelezen")}<span class="st">deze week</span></div><ol>'
                 + ''.join(f'<li><a href="{e(u)}"><i>{k + 1}</i><span>{e(t)}</span></a></li>' for k, (u, t) in enumerate(gel[:4])) + '</ol></section>')
    return ''.join(o)

def proef_meer(gel, tn):
    """Compacte versies van de vaste blokken van de huidige voorpagina, onder de dagelijkse blokken."""
    ky = lambda t: f'<span class="pb-ky">{t}</span>'; o = ['<div class="pb-meer">']
    o.append(f'<section class="pb-m pb-reis" data-b="reizen" aria-label="Reizen"><div class="pb-mk">{ky("Reizen")}<a class="pb-a" href="/reizen">Alles voor je reis →</a></div><h2>Ga je naar de <em>Molukken?</em></h2><ul>'
             + ''.join(f'<li><a href="{u}">{t}<i aria-hidden="true">→</i></a></li>' for u, t, _ in REIS) + '</ul></section>')
    v = of('vrienden', vrienden, None)
    if v:
        lv = v.get('l') or ''
        o.append(f'<section class="pb-m pb-vriend" data-b="vriend" aria-label="Vrienden van MOZA.nu"><span class="pb-ky" style="color:inherit">Vrienden van MOZA.nu</span><b class="bd" data-mz-stand="vriend">€ {v["b"]:,}</b>'.replace(',', '.')
                 + f'<span class="n" data-mz-stand-n>{v["n"]} vrienden</span><a class="go" href="/store/p/vriend-van-mozanu">Word ook vriend →</a>'
                 + f'<span class="ld" data-mz-stand-l="vriend">{e(lv)}</span><span class="pb-a2"><a href="/doneer">Of geef één keer</a></span></section>')
    o.append(f'<section class="pb-m pb-blijf" data-b="volgen" aria-label="Blijf op de hoogte">{ky("Blijf op de hoogte")}<ul>'
             '<li><span><b>Nieuwsbrief</b>Elke donderdag in je mailbox</span><a href="/lezen#mzf-nb">Schrijf je in</a></li>'
             '<li><span><b>WhatsApp-kanaal</b>Het laatste nieuws op je telefoon</span><a href="https://whatsapp.com/channel/0029VaA4StPIt5rs5FadnH1d">Volg</a></li>'
             '<li><span><b>Mijn MOZA</b>Bewaar verhalen voor later</span><a href="/mijn-moza">Log in</a></li></ul></section>')
    return ''.join(o) + '</div>'

VRAAG = '<section class="{} mz-vraagvak" data-b="vraag" aria-label="Vraag het MOZA"><div data-mz-vraag></div></section>'

def proef(h, lijst, nb, ft, wd, bk, wk, odd, av=(), dv=None, meer='', desk=None):
    ky = lambda t: f'<span class="pb-ky">{t}</span>'
    nu = NU.timestamp() * 1000
    vers = sorted((i for i in [h] + lijst + nb if nu - i['publishOn'] < 36 * 36e5), key=lambda i: -i['publishOn'])[:1]
    vd = [(f'Nieuw: {i["title"]}', i['fullUrl']) for i in vers] + ([odd] if odd else [])
    week = sorted((i for i in [h] + lijst + nb if 36 * 36e5 <= nu - i['publishOn'] < 5 * 24 * 36e5), key=lambda i: -i['publishOn'])[:1]
    av = [(i['title'], i['fullUrl']) for i in week] + list(av)
    # altijd het nieuwste kennisbankartikel erbij, met 'Nieuw'
    kb = of('kennisbank nieuw', lambda: max(js(W + '/kennisbank?format=json')['items'], key=lambda i: i['publishOn']), None)
    if kb: vd = [x for x in vd if x[1] != kb['fullUrl']]; av = [x for x in av if x[1] != kb['fullUrl']]
    gez = {u for _, u in vd}; vd = (vd + [x for x in av if x[1] not in gez])[:5 if kb else 6]
    if kb: vd.append((f'Nieuw: {kb["title"]}', kb['fullUrl'], 1))
    o = ['<div class="pb" data-proef>']
    o.append(f'<div class="pb-groet" data-b="groet">{ky("<span data-pb-datum>&nbsp;</span>")}<h1 data-pb-groet><em>Selamat datang</em></h1><p>Hier is je dag.</p></div>')
    o.append(dorpbalk(dv) if dv else '')
    o.append(f'<section class="pb-vandaag" data-b="vandaag" aria-label="Vandaag en sinds gisteren">{ky("Vandaag en sinds gisteren")}<ul data-pb-vd data-n="{len(vd)}">' + ''.join(f'<li{" data-vast" if len(x) > 2 else ""}><a href="{e(x[1])}">{e(x[0])}</a></li>' for x in vd) + '</ul></section>')
    o.append(VRAAG.format('pb-vraag'))
    o.append((desk or {}).get('gel', ''))
    pz = (desk or {}).get('puz')
    o.append('<section class="pb-puz" id="dagpuzzel" data-b="dagpuzzel" aria-label="De dagpuzzel"' + (f" data-puz='{e(json.dumps(pz, ensure_ascii=False))}'" if pz else '') + '><div class="bo">' + ky('De dagpuzzel') + '<span class="pb-reeks" data-pz-reeks hidden></span><h2>Drie vragen, één minuut</h2><span class="pb-pbar" aria-hidden="true"><i></i><i></i><i></i></span><span class="st" data-pz-st>Eerst een woord, dan een jaartal, en als laatste raad je het dorp.</span></div>'
      '<div class="pb-pzv" data-pz-vraag hidden></div>'
      '<div class="pb-cel"><a class="c2" href="#" data-pz="w"><small>1 · Woord</small><span>Wat betekent het?</span></a><a class="c3" href="#" data-pz="j"><small>2 · Jaar</small><span>Welk jaar?</span></a><a class="c1" href="/spellen/raad-het-dorp" data-pz="dorp"><small>3 · Dorp</small><span>Raad het dorp</span></a></div><a class="pb-go" href="#" data-pz-go>Speel mee</a></section>')
    if wd:
        o.append(f'<section class="pb-weet" id="pb-weet" data-b="weet jij het" aria-label="Weet jij het?"><span class="pb-ky" style="color:inherit">Weet jij het?</span><h2>Wat betekent <em lang="ms">{e(wd[0])}</em>?</h2><button type="button" class="ant" aria-expanded="false" data-ant="{e(wd[1])}">Tik om het antwoord te zien</button>'
          f'<span class="rij"><button type="button" data-wd="https://cdn.jsdelivr.net/gh/kajasariwating/moza-site@main/woord/audio/{e(wd[2])}.mp3" aria-label="Luister hoe je {e(wd[0])} zegt"><svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linejoin="round" stroke-linecap="round" aria-hidden="true"><path d="M4 9v6h4l5 4V5L8 9zM17 9a4 4 0 0 1 0 6"/></svg></button><a class="pb-a" href="/begrippen">Alle begrippen</a></span></section>')
    o.append('<section class="pb-peil" data-b="peiling" aria-label="Peiling"><span class="pb-ky" style="color:inherit">Peiling</span><h2>Wat vind jij?</h2><p>Doe mee aan de peiling van nu en zie meteen de uitslag.</p><a class="pb-knop" href="/peilingen">Doe mee</a></section>')
    fot = ''.join(f'<a href="{e(u)}"><span class="im"><img src="{e(beeld(i, 500))}" alt="{e(t)}" loading="lazy" decoding="async" width="500" height="500"></span><span class="tx"><b>{e(t)}</b><small>{y}</small></span></a>' for t, y, u, i in ft)
    o.append(f'<section class="pb-foto" data-b="beeldbank" aria-label="Levend archief"><div class="pb-kop"><span class="pb-kt">{ky("Levend archief")}<span class="pb-sub">We bewaren nu voor later</span></span><span class="st">Veeg</span><span class="pb-pijl"><button type="button" data-pb-pijl="-1" aria-label="Vorige foto">←</button><button type="button" data-pb-pijl="1" aria-label="Volgende foto">→</button></span></div>'
      f'<div class="pb-strook" data-pb-strook><a class="leeg" href="/foto-insturen"><i aria-hidden="true">+</i><b>Jouw<br>foto<br>{NU.year}</b><u>Stuur in</u></a>{fot}</div><div class="pb-stip" aria-hidden="true">' + '<span></span>' * min(7, len(ft) + 1) + '</div></section>')
    dg = ''.join(f'<button type="button" data-pb-dag="{k}" aria-pressed="{"true" if k == 0 else "false"}"{" class=\"nu\"" if k == 0 else ""}>{DAG[(NU.weekday() + k) % 7]}<i>{"•" * min(3, len(wk[k]))}</i></button>' for k in range(7))
    lst = ''.join(f'<div data-pb-lijst="{k}"{"" if k == 0 else " hidden"}><span class="pb-dh">{"Vandaag" if k == 0 else "Morgen" if k == 1 else DAGL[(NU.weekday() + k) % 7].capitalize()}</span>'
      + (''.join(f'<a href="{e(u)}">{f"<small>{t}</small>" if t else ""}<span>{e(w)}</span></a>' for t, w, u in wk[k]) or '<span class="niets">Niets in de agenda op deze dag.</span>') + '</div>' for k in range(7))
    o.append(f'<section class="pb-week" data-b="week" aria-label="Deze week te doen">{ky("Deze week te doen")}<div class="pb-dagen">{dg}</div><div class="pb-lijst">{lst}</div><a class="pb-a" href="/evenementen">Hele agenda</a></section>')
    lw = {i['fullUrl'] for i in [h] + lijst + nb if rub(i) == 'Leeswijzer'}
    if any(x[1] in lw or 'leeswijzer' in x[1] for x in vd):
        # staat de Leeswijzer al bovenaan, dan geen tweede boekentip maar iets uit eigen huis
        hs = [x for x in HUIS if x[0] not in ('Kennisbank', 'Peilingen', 'Boekenplank')]; a_, b_, u_, _ = hs[NU.toordinal() % len(hs)]
        o.append(f'<a class="pb-boek pb-huis" data-b="uit eigen huis" href="{u_}"><span class="tx"><span class="pb-ky" style="color:inherit">Uit eigen huis</span><h2>{e(a_)}</h2><span class="ds">{e(b_)}</span><span class="pb-knop">Bekijk {e(a_)}</span></span></a>')
    elif bk:
        t, pr, u, i = bk[0]
        o.append(f'<a class="pb-boek" data-b="boek" href="{e(u)}"><span class="im"><img src="{e(beeld(i, 300))}" alt="Omslag van {e(t)}" loading="lazy" decoding="async"></span><span class="tx"><span class="pb-ky" style="color:inherit">Boek van de dag</span><h2>{e(t)}</h2><span class="pr">{pr}</span><span class="pb-knop">Bekijk in de Toko Buku</span></span></a>')
    ch = [('Kennisbank', '/weten'), ('Begrippen', '/begrippen'), ('Jaartallen', '/jaartallen'), ('Kaarten', '/kaarten'), ('Dorpen', 'https://live.moza.nu/'), ('Beeldbank', '/beeldbank')]
    desk = desk or {}
    if desk.get('nt'): o.append(f'<div class="pb-desk pb-dnt">{desk["nt"]}</div>')
    if desk.get('ar'): o.append(f'<div class="pb-desk pb-dar">{desk["ar"]}</div>')
    o.append(meer)
    if desk.get('bl'): o.append(f'<div class="pb-desk pb-dbl">{desk["bl"]}</div>')
    o.append(f'<nav class="pb-verder" data-b="verder" aria-label="Verder op MOZA.nu">{ky("Verder op MOZA.nu")}<div class="pb-chips">' + ''.join(f'<a href="{u}">{t}</a>' for t, u in ch) + '<a class="al" href="/lezen">Alle verhalen →</a></div></nav></div>')
    return ''.join(o)

def bouw():
    voor = haal(W + '/')
    h, lijst, nb, tot = nieuws(voor)
    ag, agn = of('agenda', agenda, ([], 0)); bk = of('boeken', boeken, []); fn_ = of('aantal fotos', aantal_fotos, 0); ft = fotos()
    tn = of('toen', lambda: toen(voor), None); wd = of('woord', woord, None)
    kbn = of('kennisbank', lambda: len(js('https://live.moza.nu/kb.json')), None)
    kbj = of('titels', lambda: {x['u']: x['t'] for x in js('https://live.moza.nu/kb.json')}, {})
    gel = of('gelezen', lambda: js('https://moza-stats.frosty-darkness-0a9d.workers.dev/top?d=7'), [])
    lz = {i['fullUrl']: i['title'] for i in of('lijst', lambda: js('https://live.moza.nu/lijst-lezen.json')['items'], [])}
    gel = [(x['u'], kbj.get(x['u']) or lz.get(x['u'])) for x in gel]; gel = [x for x in gel if x[1]][:5]
    n = lambda x: f'{x:,}'.replace(',', '.')
    fmt = [500, 750, 1000, 1500]; img = h['assetUrl'] if heeft_beeld(h) else ''
    sset = ', '.join(f'{beeld(img, w)} {w}w' for w in fmt) if img else ''
    def lab(i):
        r = rub(i)
        if r: return f'<span class="lab {"ro" if r == "Dit weekend" else "lb" if r == "Leeswijzer" else "ge"}">{e(r)}</span>'
        return f'<span class="lab bl">{e((i.get("categories") or ["nieuws"])[0])}</span>'
    o = []
    o.append(f'''<div class="main"><section class="open" data-b="nieuws" aria-label="Nieuws"><a class="hero" href="{e(h['fullUrl'])}"><span class="im">{f'<img src="{e(beeld(img,750))}" srcset="{e(sset)}" sizes="{SIZ}" alt="" width="1500" height="1000" fetchpriority="high" decoding="async">' if img else ''}</span><span class="tx">{lab(h)}<h1>{e(h['title'])}</h1></span></a><ul class="lijst">'''
      + ''.join(f'<li><a href="{e(i["fullUrl"])}">{lab(i)}<span class="st">{dag(i["publishOn"])}</span><h3>{e(i["title"])}</h3></a></li>' for i in lijst)
      + '</ul><div class="onder"><a class="btn wi" href="/lezen">Alle verhalen →</a><a class="btn wi" href="/nieuws/maluku">Uit Maluku →</a></div></section>')
    rond = n(fn_ // 100 * 100) if fn_ > 200 else None
    fsub = f"Ruim {rond} foto's en live kaarten" if rond else "Beeldbank en live kaarten"
    o.append(VRAAG.format('vak'))   # gevuld door vraag/vraag.js
    o.append('<section class="vak" data-b="koers"><div class="koers"><p><b>MOZA.nu is een levend archief en een digitaal huis voor Molukkers.</b> We leggen vast wat er nu gebeurt, voor later.</p><a class="lnk" href="#archief">Zo doe je mee →</a></div></section>')
    o.append('<section class="ingang" data-b="ingangen" id="ingangen" aria-labelledby="th-in"><div class="vak"><h2 id="th-in">Waar ben je naar op zoek?</h2><p class="in">Kies een ingang. Alles is gratis te lezen.</p><div class="zes">'
      + ''.join(f'<a class="ing" href="{u}"><svg viewBox="0 0 40 40" aria-hidden="true">{s}</svg><h3>{t}</h3><span class="st">{x or fsub}</span></a>' for u, t, x, s in ING)
      + '</div><p class="veel"><span>Veel gezocht:</span><a href="/kennisbank/waar-staan-alle-molukse-wijken-in-nederland">Molukse wijken</a><a href="/kennisbank/woordenlijst-moluks-maleis">Woordenlijst</a><a href="/reizen">Reizen naar Ambon</a></p></div></section>')
    if tn:
        i, jr, tt, tx, x, y = tn
        o.append('<section class="vak" data-b="nu en toen" aria-labelledby="th-nt"><h2 id="th-nt">Maluku, nu en toen</h2><p class="in" style="margin:8px 0 16px;font-size:17px;max-width:620px">Elke dag een ander moment uit de geschiedenis. En wat er nu speelt op de eilanden.</p><div class="nt"><div class="tw">'
          f'<div class="hf nu"><div class="kt"><svg viewBox="0 0 236 236" role="img" aria-label="Kaart van alle Molukse eilanden"><defs><path id="th-k" d="{(HIER/"kust.txt").read_text()}"/></defs><use href="#th-k" fill="#8EE6C4" stroke="#111" stroke-width=".8" stroke-linejoin="round"/>'
          + ''.join(f'<g class="dp{' aan' if k == 0 else ''}"><circle cx="{a}" cy="{b}" r="9" fill="none" stroke="#fff" stroke-width="2"/><circle cx="{a}" cy="{b}" r="4.5" fill="#E9F25A" stroke="#111" stroke-width="1.5"/></g>' for k, (_, _, a, b) in enumerate(DORPEN))
          + '</svg><span class="lab mi">Nu</span></div><div class="hi"><p class="jr" data-tijd>&nbsp;</p><h3>Wat speelt er in jouw dorp?</h3><p class="pc">Brand, weer, zee en bevingen, voor elk dorp op de Molukken. Elk uur bijgewerkt op Kabar Maluku Live.</p><a class="dz" href="https://live.moza.nu/?utm_source=moza&amp;utm_medium=voorpagina" aria-label="Zoek jouw dorp"><span class="dr" aria-hidden="true">'
          + ''.join(f'<span{' class="aan"' if k == 0 else ''}><b>{a}</b><small>{b}</small></span>' for k, (a, b, _, _) in enumerate(DORPEN))
          + '</span><span class="dk">Zoek jouw dorp <span aria-hidden="true">→</span></span></a><p class="lt">Live kaarten</p><p class="lk"><a class="lnk" href="/kaarten/bosbranden">Bosbranden</a><a class="lnk" href="/kaarten/luchtkwaliteit">Lucht</a><a class="lnk" href="/kaarten/aardbevingen">Aardbevingen</a><a class="lnk" href="/kaarten/weer-en-zee">Weer en zee</a></p></div></div>'
          f'<div class="hf to"><div class="kt"><svg viewBox="0 0 236 236" role="img" aria-label="Dezelfde kaart als oude lijnkaart, met een kruis op de plek van dit moment"><g fill="none" stroke-linejoin="round"><use href="#th-k" stroke="#cfcabd" stroke-width="7"/><use href="#th-k" stroke="#F4F2EC" stroke-width="6"/><use href="#th-k" stroke="#cfcabd" stroke-width="3.2"/><use href="#th-k" fill="#F4F2EC" stroke="#111"/></g><g stroke="#1F3BD1" stroke-width="2.2" fill="none"><circle cx="{x:.1f}" cy="{y:.1f}" r="7"/><path d="M{x:.1f} {y-4:.1f}v8M{x-4:.1f} {y:.1f}h8"/></g></svg><span class="lab ro">Toen</span></div><div class="hi"><p class="jr">{jr}</p><h3>{e(tt)}</h3><p class="pc">{e(tx)}</p><a class="btn ro" href="/jaartallen#{e(i)}">Lees over {jr} →</a><p class="lt">Kaarten over vroeger</p><p class="lk"><a class="lnk" href="/kaarten/overtochten-1951">Overtochten 1951</a><a class="lnk" href="/kaarten/forten">Forten</a><a class="lnk" href="/kaarten/talen-molukken">Talen</a><a class="lnk" href="/kaarten">Alle kaarten</a></p></div></div></div>'
          '<nav class="per" aria-label="Tijdlijn per periode">' + ''.join(f'<a href="/jaartallen"><b>{a}</b>{b}</a>' for a, b in PER) + '</nav></div></section>')
    tel = [f'<a href="/beeldbank">ruim {rond} foto\'s</a>'] if rond else []
    if lz: tel.append(f'<a href="/lezen">{n(len(lz))} verhalen</a>')
    if kbn: tel.append(f'<a href="/weten">{n(kbn)} antwoorden</a>')
    evt = next((x for x in ag if x[6]), None) or (ag[0] if ag else None)
    o.append('<section class="vak" data-b="archief" id="archief" aria-labelledby="th-ar"><span class="lab">Levend archief</span><h2 id="th-ar" style="margin:10px 0 10px">Wat nu gebeurt, is later onze geschiedenis</h2>'
      '<p class="tel">Het feest van vorige week, het boek dat net uit is, wat jij ervan vindt: MOZA.nu legt het nu vast. Zodat je kinderen en kleinkinderen later kunnen zien hoe wij leefden.</p>'
      '<div class="rijf">' + ''.join(f'<a class="fr" href="{e(u)}"><span class="im"><img src="{e(beeld(i,500))}" alt="{e(t)}" loading="lazy" decoding="async"></span><span class="tx"><b>{e(t)}</b><span class="st">{y}</span></span></a>' for t, y, u, i in ft)
      + f'<a class="fr leegf" href="/foto-insturen"><span class="im"><em>Deze plek is nog leeg</em><i aria-hidden="true">+</i></span><span class="tx"><b>Jouw foto</b><span class="st">{NU.year}</span></span></a></div>'
      '<div class="arch"><div class="mee"><h3>Waarom jouw foto of verhaal telt</h3><p><b>Wat niemand vastlegt, is later weg.</b> Wij zijn er niet altijd bij. Jij wel: bij een kumpulan, een concert of een feest in de wijk. In de beeldbank kan iedereen jouw foto zien, met jouw naam erbij.</p><p>Het hoeft geen perfecte foto te zijn. Een bijzonder moment telt meer. Vraag wel even of de mensen op de foto het goed vinden.</p>'
      + (f'<p class="nust"><span class="lab ro">Binnenkort</span> <span><b>{e(evt[3])}</b>, {evt[1]} {evt[2]}. Ben je erbij? Leg het vast.</span></p>' if evt else '')
      + '<div class="voeg"><a class="btn bl" href="/foto-insturen">Stuur een foto voor de beeldbank →</a><a class="btn ge" href="/uploaden">Vertel je verhaal →</a><a class="btn wi" href="/uploaden">Stel een vraag →</a></div></div>'
      '<div class="krt nb"><h3>Net vastgelegd</h3><ul class="rij">' + ''.join(f'<li><a href="{e(i["fullUrl"])}"><span class="st">{dag(i["publishOn"])}</span><b>{e(i["title"])}</b></a></li>' for i in nb) + '</ul>' + (f'<p class="tel2">Nu in huis: {", ".join(tel[:-1])} en {tel[-1]}.</p>' if len(tel) > 1 else '') + '</div></div></section>')
    o.append('<section class="vak lui" data-b="reizen" aria-labelledby="th-re"><div class="reis"><div class="rl"><span class="lab wi">Reizen</span><h2 id="th-re">Ga je naar de <em>Molukken?</em></h2><p>Checklist, koers van de roepia, tijd en weer. En al onze artikelen over reizen op één plek.</p><a class="btn bl" href="/reizen">Alles voor je reis →</a></div><ul class="rr">'
      + ''.join(f'<li><a href="{u}"><span><b>{t}</b><span class="st">{x}</span></span><i aria-hidden="true">→</i></a></li>' for u, t, x in REIS) + '</ul></div></section>')
    o.append('<section class="vak zij lui" data-b="gelezen en agenda">'
      + ('<div class="kop zk"><h2>Meest gelezen</h2><span class="st">deze week</span></div><ol class="gel">' + ''.join(f'<li><a href="{e(u)}"><i>{k+1}</i><b>{e(t)}</b></a></li>' for k, (u, t) in enumerate(gel)) + '</ol>' if gel else '')
      + (f'<div class="kop" style="margin:34px 0 12px"><h2>Binnenkort</h2><a class="lnk" href="/evenementen">Alle {agn} →</a></div><ul class="ag">' + ''.join(f'<li><a class="krt" href="{e(u)}" style="display:grid"><span class="d">{a}<b>{b}</b>{c}</span><span class="t"><b>{e(t)}</b><span class="st">{e(p)}</span></span></a></li>' for a, b, c, t, p, u, _ in ag) + '</ul>' if ag else '')
      + '<div class="tip zw"><h2>Weet jij iets wat wij niet weten?</h2><p>Tip de redactie. We lezen alles.</p><a class="btn ge" href="/tip-de-redactie">Stuur een tip →</a></div></section>')
    o.append('<section class="vak lui" data-b="elke dag" aria-labelledby="th-ed"><h2 id="th-ed" style="margin-bottom:14px">Elke dag iets nieuws</h2><div class="dag">'
      + (f'<div class="wi dg wd"><span class="lab wi">Woord van de dag</span><p><em lang="ms">{e(wd[0])}</em><button type="button" data-wd="https://cdn.jsdelivr.net/gh/kajasariwating/moza-site@main/woord/audio/{e(wd[2])}.mp3" aria-label="Luister hoe je {e(wd[0])} zegt"><svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linejoin="round" stroke-linecap="round" aria-hidden="true"><path d="M4 9v6h4l5 4V5L8 9zM17 9a4 4 0 0 1 0 6M19.5 6.500a8 8 0 0 1 0 11"/></svg></button></p><span style="font-size:18px">{e(wd[1])}</span><a class="lnk" href="/begrippen" style="margin-top:auto">Alle begrippen →</a></div>' if wd else '')
      + '<div class="ro dg"><span class="lab wi">Spel</span><h3>Raad het dorp op de foto</h3><p class="pc">Je ziet een foto uit een dorp op de Molukken. Weet jij in drie pogingen welk dorp het is?</p><a class="btn zw" href="/spellen/raad-het-dorp">Speel mee →</a></div><div class="lb dg"><span class="lab wi">Peiling</span><h3>Wat vind jij?</h3><p class="pc">Doe mee aan de peiling van nu en bekijk de uitslag van eerdere peilingen.</p><a class="btn zw" href="/peilingen">Doe mee →</a></div></div></section>')
    o.append('<section class="vak lui" data-b="ook in huis" aria-labelledby="th-hu"><h2 id="th-hu" style="margin-bottom:14px">Ook in huis</h2><div class="huis">' + ''.join(f'<a class="krt" href="{u}" style="--c:{c}"><span class="tx"><b>{a}</b><span class="st">{b}</span></span></a>' for a, b, u, c in HUIS) + '</div></section>')
    o.append('<section class="vak lui" data-b="toko en steun"><div class="steun">'
      + ('<div class="toko ge"><div class="kop"><h2>Toko Buku</h2><a class="lnk" href="/store">Alle boeken →</a></div><div class="bk">' + ''.join(f'<a href="{e(u)}"><span class="im"><img src="{e(beeld(i,300))}" alt="" loading="lazy" decoding="async"></span><b>{e(t)}</b><span>{p}</span></a>' for t, p, u, i in bk) + '</div></div>' if bk else '')
      + '<div class="geef zw">' + reportage() + '<h2>Maak dit mede mogelijk</h2><p>Een reportage uit Maluku kost ons ongeveer <mark>€ 25</mark>. Verhalen maken we ook als er geen geld voor is. Met jouw steun kunnen we vaker op pad, hier en op de Molukken.</p><div class="gk"><a class="btn ge" href="/maandelijks-doneren">Word vaste donateur →</a><a class="lnk" href="/doneer">Of geef één keer →</a></div></div></div></section>')
    o.append('<section class="vak lui" data-b="volgen" aria-labelledby="th-bl"><h2 id="th-bl" style="margin-bottom:14px">Blijf op de hoogte</h2><div class="blijf"><div class="krt blk"><h3>Nieuwsbrief</h3><p>Elke donderdag het belangrijkste over Molukkers in je mailbox.</p><a class="btn bl" href="/lezen#mzf-nb">Schrijf je in →</a></div><div class="krt blk"><h3>WhatsApp-kanaal</h3><p>Het laatste Molukse nieuws op je telefoon.</p><a class="btn ge" href="https://whatsapp.com/channel/0029VaA4StPIt5rs5FadnH1d">Volg MOZA →</a></div><div class="krt blk"><h3>Mijn MOZA</h3><p>Bewaar verhalen en lees ze later terug.</p><a class="btn wi" href="/mijn-moza">Log in →</a></div></div></section></div>')
    css = re.sub(r'\s*\n\s*', '', kleur((HIER / 'stijl.css').read_text()))
    def oud(k):
        x = next((x for x in o if f'data-b="{k}"' in x), '')
        return kleur(x[:-6] if x.endswith('</section></div>') else x)
    ar = oud('archief')
    desk = {'nt': oud('nu en toen'), 'ar': ar, 'bl': oud('volgen'), 'gel': proef_gel(gel), 'puz': of('dagpuzzel', dagpuzzel, None)}
    pb = of('proef', lambda: {'css': re.sub(r'\s*\n\s*', '', (HIER / 'proef.css').read_text()), 'html': proef(h, lijst, nb, of('beeldbank dag', lambda: beeldbank_dag([w.split(', ')[-1] for _, w, _ in (agenda_week() or [[]])[0] if ', ' in w]), []) + ft + [x for g in FOTOS for x in g if x not in ft], wd, bk, of('week', agenda_week, [[]] * 7), of('op deze dag', op_deze_dag, None), of('aanvullers', lambda: aanvullers({**lz, **kbj}), []), of('dorp', dorp_vd, None), proef_meer(gel, tn), desk)}, None)
    data = {'css': css, 'proef': pb, 'html': kleur(''.join(o)), 'tot': tot, 'img': beeld(img, 750) if img else '', 'set': sset, 'siz': SIZ, 'gebouwd': NU.isoformat(timespec='minutes')}
    foot = (HIER.parent / 'bron' / 'footer.html').read_text()
    reis = re.search(r"var rl=document\.createElement\('aside'\).*?\n \}\)\(\);", foot, re.S)
    reis = "var U='?utm_source=moza&utm_medium=homepage&utm_campaign=reisblok';" + reis[0] + "var fo=d.querySelector('footer,#footer-sections');if(fo&&window.IntersectionObserver)new IntersectionObserver(function(es){rl.style.visibility=es[es.length-1].isIntersecting?'hidden':''}).observe(fo)" if reis else ''
    return (HIER / 'script.js').read_text().replace('__REIS__', reis).replace('__DATA__', json.dumps(data, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/').replace('\u2028', '').replace('\u2029', ''))

if __name__ == '__main__':
    a = argparse.ArgumentParser(); a.add_argument('--uit', default='_site'); a.add_argument('--cache', default='dorp/.cache'); a = a.parse_args()
    uit = pathlib.Path(a.uit); uit.mkdir(parents=True, exist_ok=True); c = pathlib.Path(a.cache) / 'thuis.js'
    try:
        s = bouw()
        if c.parent.exists(): c.write_text(s)
    except Exception as x:   # Squarespace of statistiek even weg: vorige versie laten staan
        print('LET OP: thuis niet gebouwd:', x)
        if not c.exists(): raise
        s = c.read_text()
    (uit / 'thuis.js').write_text(s); print('thuis.js', len(s))
    if GEZIEN: (uit / 'huis-gezien.json').write_text(json.dumps(GEZIEN, ensure_ascii=False, separators=(',', ':')))
