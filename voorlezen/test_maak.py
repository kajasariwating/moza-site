"""Test zonder internet, Google of Cloudflare: python3 voorlezen/test_maak.py"""
import argparse, datetime as dt, io, json, math, pathlib, struct, sys, tempfile, wave
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import maak, woorden as woorden_py

VANDAAG = dt.date.today().isoformat()
site = {f'/lezen/stuk-{i}': dict(title=f'Stuk {i}', body='<p>' + f'Dit is zin {i} over pela. ' * 40 + '</p><h3>Lees ook</h3><ul><li><p>GEHEIM</p></li></ul><h3>Slot</h3><p>Einde</p><h3>Bronnen</h3><p>GEHEIM</p>', categories=['nieuws']) for i in range(305)}
site['/lezen/stuk-3']['categories'] = ['Opinie']
datum = {p: '2026-01-01' for p in site}; datum['/lezen/stuk-9'] = VANDAAG

def haal(u, pogingen=5):
    if u.endswith('sitemap.xml'):
        return ('<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">' + ''.join(f'<url><loc>{maak.SITE}{p}</loc><lastmod>{datum[p]}</lastmod></url>' for p in site) + '</urlset>').encode()
    if 'moza-stats' in u: return json.dumps([{'u': '/lezen/stuk-5', 'n': 9}, {'u': '/lezen/stuk-3', 'n': 8}]).encode()
    return json.dumps({'item': site[u.replace(maak.SITE, '').split('?')[0]]}).encode()
maak.haal = haal
gestuurd = []
def stem(t, s, w):
    gestuurd.append(t); b = io.BytesIO()
    with wave.open(b, 'wb') as f:
        f.setnchannels(1); f.setsampwidth(2); f.setframerate(24000)
        f.writeframes(b''.join(struct.pack('<h', int(3000 * math.sin(i / 9))) for i in range(24000)))
    return b.getvalue()
inst = maak.lees_json('instellingen.json'); basis = dict(inst); inst.pop('tijdelijk'); woorden = {}
maak.lees_json = lambda n: inst if n == 'instellingen.json' else woorden
def ga(m, **k):
    gestuurd.clear(); maak.draai(argparse.Namespace(**{**dict(alleen='', max=4, proef=False, rust=0, uren=1, map=m), **k}), maak.Map(m), stem)
    return json.loads((pathlib.Path(m) / 'index.json').read_text()) if (pathlib.Path(m) / 'index.json').exists() else {}

with tempfile.TemporaryDirectory() as m:
    assert ga(m, proef=True) == {} and not gestuurd                                     # proef verstuurt niets
    ix = ga(m)
    assert list(ix)[:2] == ['/lezen/stuk-9', '/lezen/stuk-5'] and len(ix) == 4          # nieuw eerst, dan meest gelezen
    assert '/lezen/stuk-3' not in ix and not any('GEHEIM' in t for t in gestuurd) and any('Slot' in t for t in gestuurd)
    stand = json.loads((pathlib.Path(m) / 'stand.json').read_text())
    assert sum(stand.values()) == sum(map(len, gestuurd))                               # teller klopt precies
    oud = ix['/lezen/stuk-9'][0]
    ga(m, alleen='/lezen/stuk-9'); assert not gestuurd                                  # niets dubbel
    site['/lezen/stuk-9']['body'] += '<p>x</p>'; site['/lezen/stuk-9']['title'] = 'Nieuwe titel'
    assert ga(m, max=1)['/lezen/stuk-9'][0] != oud and len(gestuurd) == 1               # gewijzigd: opnieuw
    mp3 = next(pathlib.Path(m).glob('geluid/lezen/*.mp3')); assert mp3.stat().st_size > 1000
    assert len(list(pathlib.Path(m).glob('geluid/lezen/stuk-9-*'))) == 1                 # oude versie opgeruimd
    woorden['pela'] = 'pəlɑː'; ga(m, alleen='/lezen/stuk-5'); assert len(gestuurd) == 1  # andere uitspraak: opnieuw
with tempfile.TemporaryDirectory() as m:
    inst.update(grens_per_maand=3000, grens_oude_artikelen=2500); ga(m, max=300)
    t = sum(json.loads((pathlib.Path(m) / 'stand.json').read_text()).values())
    assert t == sum(map(len, gestuurd)) and 0 < t <= 2500, t                            # stopt voor de grens
    inst.update(basis); inst.pop('tijdelijk')
with tempfile.TemporaryDirectory() as m:                                                # Google valt uit: toch geteld
    try: maak.draai(argparse.Namespace(alleen='', max=1, proef=False, rust=0, uren=1, map=m), maak.Map(m), lambda *a: 1 / 0)
    except ZeroDivisionError: pass
    assert sum(json.loads((pathlib.Path(m) / 'stand.json').read_text()).values()) > 0
maak.keur('nl-NL', json.loads((maak.HIER / 'uitspraak.json').read_text(encoding='utf8')).items())
for v in json.loads((maak.HIER / 'woorden-schrijfwijze.json').read_text(encoding='utf8')).values():
    naam, ipa = woorden_py.ontleed(v, basis); maak.keur(naam[:5], ipa)
try: maak.keur('id-ID', [('x', 'ˈpeːla')]); assert 0
except SystemExit: pass
with tempfile.TemporaryDirectory() as m:                                                # een storing: de rest gaat door
    keer = [0]
    def hik(t, st, w):
        keer[0] += 1
        if keer[0] == 1: raise RuntimeError('Google 503')
        return stem(t, st, w)
    try: maak.draai(argparse.Namespace(alleen='', max=2, proef=False, rust=0, uren=1, map=m), maak.Map(m), hik); assert 0
    except SystemExit: pass
    assert len(json.loads((pathlib.Path(m) / 'index.json').read_text())) == 2
assert maak.grenzen(basis, '2027-01-10')['grens_per_maand'] == 3000000 and maak.grenzen(basis, '2027-01-11')['grens_per_maand'] == 950000
with tempfile.TemporaryDirectory() as m:                                                # hoogstens zoveel per dag, ook over meer rondes
    inst['artikelen_per_dag'] = 5
    assert len(ga(m, max=3)) == 3 and len(ga(m, max=9)) == 5 and len(ga(m, max=9)) == 5
    inst.update(basis); inst.pop('tijdelijk')
lang = maak.stukken(['é' * 10 + ' woord' * 3000, 'Zin een. ' * 900]); assert all(len(x.encode()) <= maak.MAX_BYTES for x in lang)
print('ALLES GOED')
