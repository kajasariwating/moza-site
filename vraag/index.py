"""Maakt de zoekindex voor 'Vraag het MOZA' en zet alleen wat veranderd is in Cloudflare D1.
Proef: python3 vraag/index.py --naar /tmp/proef.db   (gewone SQLite, zonder Cloudflare)
Echt:  CF_ACCOUNT_ID, CF_D1_ID en CF_D1_TOKEN in de omgeving. Zie README.md."""
import argparse, hashlib, html, json, os, pathlib, re, sqlite3, sys, time, urllib.error, urllib.request
from datetime import datetime, timezone
from bs4 import BeautifulSoup

HIER = pathlib.Path(__file__).parent
SITE = 'https://www.moza.nu'
STUK = 1100                                   # tekens per stuk
TAAL_NIET = re.compile(r'molukse voetstappen', re.I)    # noemen we nooit (redactieregel)
VAST = {'sariwating', 'rinsampessy', 'irman', 'fofid', 'palapessy'}    # zelfde lijst als moza-v3q-js in bron/header.html
WEG = ('script,style,noscript,figure,figcaption,nav,form,.sqs-block-code,.sqs-block-button,.sqs-block-image,'
       '.sqs-block-summary-v2,.image-caption,.moza-bronnen,.moza-dup,.moza-credit-src,.ml-poll,.mz-proj')


def haal(url, pogingen=6):
    for i in range(pogingen):
        try:
            v = urllib.request.Request(url, headers={'User-Agent': 'MOZA-vraag/1.0'})
            with urllib.request.urlopen(v, timeout=90) as r:
                return r.read().decode('utf-8', 'replace')
        except (urllib.error.URLError, TimeoutError) as e:
            code = getattr(e, 'code', 0)
            if (code and code not in (429, 500, 502, 503)) or i == pogingen - 1:
                raise
            time.sleep(15 * (i + 1))


def collectie(naam):
    """Alle items van een Squarespace-collectie. Klopt een pagina niet, dan stopt de taak: liever oud dan half."""
    uit, url = [], f'{SITE}/{naam}?format=json'
    while url:
        j = json.loads(haal(url))
        uit += (j.get('items') or []) + (j.get('upcoming') or [])
        pg = j.get('pagination') or {}
        url = f"{SITE}{pg['nextPageUrl']}&format=json" if pg.get('nextPage') else None
        time.sleep(1.5)
    return list({i['fullUrl']: i for i in uit if i.get('fullUrl')}.values())


def schoon(t):
    t = re.sub(r'<[^>]+>', ' ', html.unescape(t or ''))
    t = re.sub(r'https?://\S+', '', t.replace('\u00ad', '').replace('\u200b', ''))
    return re.sub(r'\s+([.,;:!?])', r'\1', re.sub(r'\s+', ' ', t)).strip()


def delen(h, wortel=None):
    """Geeft [(kop, tekst)] met stukken van ongeveer STUK tekens. Bronnenlijst en 'Lees ook' gaan eruit."""
    s = BeautifulSoup(h or '', 'html.parser')
    s = (s.select_one(wortel) or s) if wortel else s
    for e in s.select(WEG):
        e.extract()
    for e in s('br'):
        e.replace_with(' ')
    uit, kop, nu, over = [], '', '', False

    def klaar():
        nonlocal nu
        if len(nu) > 40 and not TAAL_NIET.search(nu):
            uit.append((kop, nu))
        nu = ''
    for e in s.find_all(['h1', 'h2', 'h3', 'h4', 'p', 'li', 'blockquote', 'tr']):
        if e.find_parent(['li', 'tr']) or (e.name == 'p' and e.find_parent('blockquote')):
            continue
        t = re.sub(r'^Foto \d+\s*', '', schoon(e.get_text(' | ' if e.name == 'tr' else ' ' if e.name in ('li', 'blockquote') else '')))
        if len(t) < 2 or re.match(r'(meer weten|lees ook|zie ook|lees verder):', t, re.I):
            continue
        if e.name[0] == 'h':
            if re.fullmatch(r'(gebruikte\s+)?bronnen:?', t, re.I):
                break
            klaar()
            over, kop = bool(re.fullmatch(r'(lees|zie|bekijk) ook:?', t, re.I)), t[:160]
            continue
        if over:
            continue
        for d in ([t] if len(t) <= STUK * 1.5 else re.findall(r'.{1,%d}(?:[.!?](?=\s)|$)\s*|.{1,%d}' % (STUK, STUK), t)):
            if nu and len(nu) + len(d) > STUK:
                klaar()
            nu = (nu + ' ' + d).strip()
    klaar()
    return uit


def dag(ms):
    return datetime.fromtimestamp((ms or 0) / 1000, timezone.utc).strftime('%Y-%m-%d') if ms else ''


def is_podium(it, tekst):
    naam = ((it.get('author') or {}).get('displayName') or '').strip()
    if re.search(r'ingezonden stuk voor podium', tekst, re.I):
        return 'een gastredacteur' if not naam or re.fullmatch(r'(redactie\s+)?moza(\.nu)?', naam, re.I) else naam
    if not naam or re.fullmatch(r'(redactie\s+)?moza(\.nu)?', naam, re.I):
        return ''
    achter = [p.split()[-1].lower() for p in re.split(r'\s*(?:&|,|\sen\s)\s*', naam) if p.split()]
    return naam if any(a not in VAST for a in achter) else ''


def documenten():
    """{adres: [rijen]}; een rij is (titel, kop, tekst, trefw, u, soort, datum, auteur)."""
    D, agenda = {}, []

    def zet(u, titel, soort, stukken, trefw='', datum='', auteur=''):
        rijen = [(titel, k, t, trefw, u, soort, datum, auteur) for k, t in stukken]
        if rijen:
            D[u] = rijen
    for naam in ('kennisbank', 'lezen'):
        for it in collectie(naam):
            tags = [t for t in (it.get('categories') or []) + (it.get('tags') or [])
                    if not re.match(r'(thema|gen|doel):|beeld ', t, re.I) and not TAAL_NIET.search(t)]
            if 'advertorial' in [t.lower() for t in tags]:
                continue
            stukken, intro = delen(it.get('body')), schoon(it.get('excerpt'))
            if len(intro) > 40 and not TAAL_NIET.search(intro):
                stukken.insert(0, ('', intro))
            gast = is_podium(it, schoon(it.get('body'))) if naam == 'lezen' else ''
            soort = 'kennisbank' if naam == 'kennisbank' else 'podium' if gast else 'nieuws'
            zet(it['fullUrl'], schoon(it['title']), soort, stukken, ' '.join(tags), dag(it.get('publishOn')), gast)
    for naam in ('mena', 'sejarah-maluku'):
        for it in collectie(naam):
            time.sleep(1.5)
            zet(it['fullUrl'], schoon(it['title']), 'verhaal', delen(haal(SITE + it['fullUrl']), '#sections'), naam.replace('-', ' '))
    begr = haal(SITE + '/begrippen')
    for term, tekst in re.findall(r'<h3[^>]*>(.*?)</h3>\s*<p[^>]*>(.*?)</p>', begr, re.S):
        term, tekst = schoon(term), schoon(tekst)
        if term and tekst and len(term) < 60:
            zet('/begrippen#' + urllib.request.quote(term.lower(), safe="!'()*~"), term, 'begrip', [('', f'{term}: {tekst}')])
    j = haal(SITE + '/jaartallen')
    a = j.index('id="mz-tijdlijn-full"')
    a = j.index('>', a) + 1
    for e in json.loads(j[a:j.index('</script>', a)]):
        zet('/jaartallen#' + e['id'], f"{e['datum']}: {schoon(e['titel'])}", 'jaartal', [('', schoon(e['tekst']))], schoon(e.get('plaats')))
    f = (HIER.parent / 'bron' / 'footer.html').read_text(encoding='utf8')
    for r in json.JSONDecoder().raw_decode(f, f.index('var ORGS=[') + 9)[0]:
        tekst = f"{r[1]} ({r[2]}, {r[3]}{', ' + r[5] if r[5] else ''}). {schoon(r[8])}"
        if not TAAL_NIET.search(tekst):
            zet('/organisaties#org-' + r[0], r[1], 'organisatie', [('', tekst)], ' '.join(['organisatie stichting', *(r[4] or [])]))
    nu = time.time() * 1000
    for it in collectie('evenementen'):
        eind = it.get('endDate') or it.get('startDate') or 0
        if eind > nu:
            loc = it.get('location') or {}
            plaats = ', '.join(x for x in (loc.get('addressTitle'), (loc.get('addressLine2') or '').split(',')[0]) if x)
            tekst = schoon(it.get('excerpt')) or ' '.join(t for _, t in delen(it.get('body')))
            agenda.append((it['fullUrl'], schoon(it['title']), it.get('startDate') or 0, eind, plaats, tekst[:500]))
    return D, agenda


# ---- opslag ----
class Lokaal:
    def __init__(self, pad):
        self.d = sqlite3.connect(pad)
        self.d.executescript((HIER / 'schema.sql').read_text())

    def sql(self, q, p=()):
        self.d.row_factory = sqlite3.Row
        r = [dict(x) for x in self.d.execute(q, p)]
        self.d.commit()
        return r


class D1:
    def __init__(self):
        self.u = f"https://api.cloudflare.com/client/v4/accounts/{os.environ['CF_ACCOUNT_ID']}/d1/database/{os.environ['CF_D1_ID']}/query"
        for q in re.sub(r'--.*', '', (HIER / 'schema.sql').read_text()).split(';'):
            if q.strip():
                self.sql(q)

    def sql(self, q, p=()):
        for i in range(5):
            v = urllib.request.Request(self.u, method='POST', data=json.dumps({'sql': q, 'params': list(p)}).encode(),
                                       headers={'Authorization': 'Bearer ' + os.environ['CF_D1_TOKEN'], 'Content-Type': 'application/json'})
            try:
                with urllib.request.urlopen(v, timeout=90) as r:
                    return json.load(r)['result'][0].get('results') or []
            except urllib.error.HTTPError as e:
                if e.code not in (429, 500, 502, 503) or i == 4:
                    raise SystemExit(f'Cloudflare {e.code}: {e.read().decode(errors="replace")[:300]}') from None
                time.sleep(5 * (i + 1))


def vul(o, tabel, kolommen, rijen):
    per = 100 // (len(kolommen))              # D1 neemt hoogstens 100 waarden per opdracht
    for i in range(0, len(rijen), per):
        deel = rijen[i:i + per]
        o.sql(f"INSERT INTO {tabel}({','.join(kolommen)}) VALUES " + ','.join(['(' + ','.join('?' * len(kolommen)) + ')'] * len(deel)),
              [x for r in deel for x in r])


def bijwerken(o, D, agenda, dwing=False):
    oud = {r['u']: r for r in o.sql('SELECT u,h,van,tot FROM doc')}
    if oud and len(D) < len(oud) * .8 and not dwing:
        raise SystemExit(f'Nu {len(D)} documenten, eerst {len(oud)}. Dat klopt waarschijnlijk niet; er is niets veranderd (--dwing om toch door te gaan).')
    # hoogste nummer uit doc, niet uit stuk: dan hoeft D1 niet te zoeken
    vrij, n = max([r['tot'] for r in oud.values()], default=0) + 1, 0
    for u, rijen in D.items():
        h = hashlib.sha1(json.dumps(rijen, ensure_ascii=False).encode()).hexdigest()[:16]
        if u in oud and oud[u]['h'] == h:
            continue
        if u in oud:
            o.sql('DELETE FROM stuk WHERE rowid BETWEEN ? AND ?', (oud[u]['van'], oud[u]['tot']))
        van, tot = vrij, vrij + len(rijen) - 1
        vrij = tot + 1
        # Eerst de plek vastleggen, dan vullen, dan de controlecode. Valt de taak uit, dan ruimt de volgende keer dit op.
        o.sql("INSERT INTO doc(u,h,van,tot) VALUES(?,'',?,?) ON CONFLICT(u) DO UPDATE SET h='',van=excluded.van,tot=excluded.tot", (u, van, tot))
        vul(o, 'stuk', ('rowid', 'titel', 'kop', 'tekst', 'trefw', 'u', 'soort', 'datum', 'auteur'), [(van + i, *r) for i, r in enumerate(rijen)])
        o.sql('UPDATE doc SET h=? WHERE u=?', (h, u))
        n += 1
    weg = [u for u in oud if u not in D]
    for u in weg:
        o.sql('DELETE FROM stuk WHERE rowid BETWEEN ? AND ?', (oud[u]['van'], oud[u]['tot']))
        o.sql('DELETE FROM doc WHERE u=?', (u,))
    if agenda:
        o.sql('DELETE FROM agenda')
        vul(o, 'agenda', ('u', 'titel', 'begin', 'eind', 'plaats', 'tekst'), agenda)
    print(f'{len(D)} documenten, {n} nieuw of gewijzigd, {len(weg)} weg, {len(agenda)} komende evenementen')


if __name__ == '__main__':
    a = argparse.ArgumentParser()
    a.add_argument('--naar', help='proef: pad van een SQLite-bestand')
    a.add_argument('--bewaar', help='gegevens in dit json-bestand bewaren of eruit lezen (proef)')
    a.add_argument('--dwing', action='store_true')
    a = a.parse_args()
    if a.bewaar and pathlib.Path(a.bewaar).exists():
        D, ag = json.loads(pathlib.Path(a.bewaar).read_text())
    else:
        D, ag = documenten()
        if a.bewaar:
            pathlib.Path(a.bewaar).write_text(json.dumps([D, ag], ensure_ascii=False))
    bijwerken(Lokaal(a.naar) if a.naar else D1(), D, ag, a.dwing)
