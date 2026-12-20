#!/usr/bin/env python3
"""Maak dorp/familienamen_publiek.csv uit de redactiesheet (niet openbaar).

Invoer (blijft buiten de repo): de twee tabbladen van de redactiesheet als csv, plus de
tekst van Bartels' 'Last names by village' (nunusaku.com) als txt.
Uitvoer: alleen dorp, slug, eiland, familienaam, bron en bron-URL. Nooit soa, status,
functies, teung/upu/mara of uitgestorven families.

Regel: heeft een dorp twee of meer onafhankelijke bronnen, dan staan alleen namen die
minstens twee bronnen noemen erin. Heeft een dorp een bron, dan staan al die namen erin.
Wikipedia (lijst en dorpspagina's) telt samen als een bron. Atlas Maluku gebruiken we niet.

Gebruik: python3 tools/familienamen_publiek.py redactie.csv extra.csv bartels.txt
Daarna:  python3 tools/familienamen_publiek.py --genoemd redactie.csv extra.csv
Zonder pdf-tekst: python3 tools/familienamen_publiek.py --herzie [nunu.csv]  (70%-regel op de bestaande csv)
Opgeschoonde Bartels: python3 tools/familienamen_publiek.py --bartels bartels_schoon.csv

Bevestigd door redactie: rijen met 'ja' in die kolom van de redactiesheet haalt de live-bouw elk uur op
via de web-app (?a=bevestigd, alleen dorp en naam) en zet ze altijd in de hoofdlijst, met bron MOZA-redactie.

Tweede niveau (--genoemd): in dorpen waar de twee-bronnenregel geldt, komen namen die maar
een bron noemt erbij met niveau 'genoemd' ("Ook genoemd bij [dorp]"). Bartels' veldwerk
wordt hier niet als enige bron gebruikt (de pdf-tekst is niet altijd eenduidig over lenyap).
"""
import csv
import json
import re
import sys
import unicodedata
import urllib.request
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'dorp'))
from data import fam_sleutel  # noqa: E402

MIN_LIJST = 5
VOL = 0.7  # een bron is een volledige dorpslijst bij minstens 70% van de grootste lijst
# Bron-URL's die in hun adres een indeling (asli, pendatang) noemen: op de site de hoofdpagina.
URL_PUBLIEK = {'tihulale': 'https://www.tihulale.com/'}
NUNU_URL = 'https://www.nunusaku.com/pdfs/LastNamesbyVillage05_28_07.pdf'

# Bron in de sheet -> (groep, naam op de site). Een groep telt als een bron.
BRONNEN = [
    ('Wikipedia – Daftar fam Ambon', 'wikipedia', 'Wikipedia, Daftar fam Ambon'),
    ('Wikipedia – Kaibobo', 'wikipedia', 'Wikipedia, Kaibobo'),
    ('Wikipedia – Orang Tanimbar Kei', 'wikipedia-kei', 'Wikipedia, Orang Tanimbar Kei'),
    ('Gemeenschap Ema', 'ihuresy', 'ihuresy.com'),
    ('PAALS', 'paals', 'PAALS (Latuhalat-Seilale)'),
    ('PalmB', 'palmb', 'PalmB (Amahai)'),
    ('tihulale.com', 'tihulale', 'tihulale.com'),
    ('Tual News', 'tualnews', 'Tual News'),
    ('Loupatty', 'loupatty', 'Loupatty e.a., Jurnal Tunas Agraria (2019)'),
    ('Scriptie Claudia Masela', 'masela', 'Masela, IAKN Ambon (2023)'),
    ('APSSI', 'apssi', 'APSSI (2023)'),
    ('Adhuri', 'adhuri', 'Adhuri, Selling the Sea (2013)'),
    ('Payara', 'payara', 'Payara e.a., Lani (2022)'),
    ('Shantiko', 'shantiko', 'Shantiko, ISS (2006)'),
    ('PAALL – leparissa.info', 'leparissa', 'leparissa.info (Oma)'),
    ('Samasuru Amalatu Ameth', 'ameth', 'ameth.nl'),
    ('Blog Mamala Amalatu', 'mamala', 'Blog Mamala Amalatu'),
]

# Andere schrijfwijze van een dorp -> naam zoals in Wikipedia (Daftar fam Ambon) of op live.moza.nu.
DORP_ALIAS = {
    'ulath': 'Ullath', 'liliboi': 'Lilibooi', 'lillibooi': 'Lilibooi', 'noloth': 'Nolloth', 'kariuw': 'Kariu',
    'alang': 'Allang', 'kabau': 'Kabauw', 'hatiwe besar': 'Hative Besar', 'morela': 'Morella',
    'batumerah': 'Batu Merah', 'hualoi': 'Hualoy', 'rumahkai': 'Rumahkay', 'tamilou': 'Tamilouw',
    'galala': 'Galala–Hative Kecil', 'rumahtiga': 'Rumahtiga', 'lumapelu': 'Lumapelu',
    'munyang (kei)': 'Munyang',
}
# Dorpen die niet eenduidig zijn: niet koppelen (geen link) en niet samenvoegen.
OVERSLAAN = {'oma?', 'sahulau?', 'tengah-tengah leurima'}
# Extra koppelingen naar live.moza.nu voor dorpen buiten de Wikipedia-lijst (alleen als zeker).
SLUG_EXTRA = {'Ameth': 'ameth-nusa-laut', 'Tihulale': 'tihulale', 'Tanimbar Kei': 'tanimbar-kei',
              'Langgur': 'langgur', 'Ngabub': 'ngabub', 'Sathean': 'sathean', 'Warbal': 'warbal',
              'Ohoiwait': 'ohoiwait', 'Dullah Laut': 'dullah-laut', 'Arui Das': 'arui-das',
              'Kaibobo': 'kaibobo', 'Lateri': 'lateri', 'Poka': 'poka', 'Piru': 'piru',
              'Wasia': 'wasia', 'Tulehu': 'tulehu'}
GEEN_SLUG = {'Sirisori Islam', 'Sirisori Amalatu', 'Sirisori Serani', 'Nusaniwe', 'Urimessing', 'Sahulau',
             'Hitu', 'Hitulama Dan Hitumessing', 'Matarumah Nuaulu'}


def dorpnaam(s):
    s = re.sub(r"''", '', s).strip()
    s = re.sub(r'\s*\(.*?\)\s*$', '', s) if s.lower() not in DORP_ALIAS else s
    return DORP_ALIAS.get(s.lower(), s)


def namen(ruw):
    """Geef (naam, [andere schrijfwijzen]) of None als het geen familienaam is."""
    s = re.sub(r'<ref.*', '', ruw).replace('(sp?)', '').replace('?', '').strip()
    s = re.sub(r'\s+(teung|teun|upu|mara|soa)\b.*$', '', s, flags=re.I)  # adat-informatie: alleen voor de redactie
    alt = []
    m = re.match(r'^(.*?)\s*\((.*?)\)\s*$', s)
    if m:
        s, a = m.group(1).strip(), m.group(2).strip()
        alt = [x.strip() for x in re.split(r'[,/]', a) if x.strip()]
    s = re.sub(r'\s+', ' ', s)
    ok = lambda x: re.match(r"^[A-Za-zÀ-ÿ][A-Za-zÀ-ÿ '’-]{1,38}$", x) and not re.search(r'\b(lenyap|soa|raja|tanah|clans|cite)\b', x, re.I)
    if not ok(s):
        return None
    return s, [a for a in alt if ok(a)]


def bartels(pad):
    uit = []
    for regel in open(pad, encoding='utf8'):
        if not regel.strip() or 'NEGERI' in regel:
            continue
        t = re.split(r'\s{2,}', regel.strip())
        if len(t) < 2 or regel[:1].isspace():
            continue  # vervolgregel uit de pdf: niet zeker, overslaan
        dorp, naam, soa = t[0], t[1], (t[2] if len(t) > 2 else '')
        if dorp.lower() in OVERSLAAN or re.search(r'len', soa, re.I):
            continue  # twijfel over dorp, of uitgestorven (lenyap): nooit openbaar
        uit.append({'Dorp': dorp, 'Familienaam': naam, 'groep': 'nunusaku',
                    'bron': 'Nunusaku, Bartels (veldwerk 1974-75)', 'url': NUNU_URL})
    return uit


def een_verschil(a, b):
    if abs(len(a) - len(b)) > 1 or a == b:
        return a == b
    if len(a) > len(b):
        a, b = b, a
    i = 0
    while i < len(a) and a[i] == b[i]:
        i += 1
    return a[i + (len(a) == len(b)):] == b[i + 1:]


VELDEN = ['dorp', 'slug', 'eiland', 'familienaam', 'schrijfwijze', 'bron', 'bron_url', 'twee_bronnen', 'niveau']
WP_NAAM = {'galala–hative kecil': 'Galala', 'rumahtiga': 'Rumah Tiga', 'lumapelu': 'Lumahpelu',
           "matarumah nuaulu": 'Matarumah Nuaulu', 'tengah-tengah': 'Tengah Tengah', 'hila': 'Hila',
           'seith': 'Seith', 'kulur': 'Kulur', 'laha': 'Laha', 'liang': 'Liang', 'iha': 'Iha'}


def sheet_rijen(redactie, extra):
    rijen = []
    for pad in (redactie, extra):
        for x in csv.DictReader(open(pad, encoding='utf8')):
            if x['Bron'].startswith('Nunusaku'):
                continue
            if x['Openbaar tonen'].strip().lower() != 'ja':
                continue
            if re.search(r'lenyap|uitgestorv|geen nakomelingen|vertrokken', x['Status (alleen redactie)'] + x['Opmerking'], re.I):
                continue
            g = next((b for b in BRONNEN if x['Bron'].startswith(b[0])), None)
            if not g:
                continue
            rijen.append({'Dorp': x['Dorp'], 'Familienaam': x['Familienaam'], 'groep': g[1], 'bron': g[2],
                          'url': URL_PUBLIEK.get(g[1], x['Bron-URL'])})
    return rijen


def genoemd(redactie, extra):
    """Voeg niveau 'genoemd' toe aan dorp/familienamen_publiek.csv (oude 'genoemd'-regels eerst weg)."""
    doel = ROOT / 'dorp' / 'familienamen_publiek.csv'
    oud = [dict(r, niveau=r.get('niveau') or 'uit') for r in csv.DictReader(open(doel, encoding='utf8'))]
    oud = [r for r in oud if r['niveau'] != 'genoemd']
    info, bekend = {}, defaultdict(set)
    for r in oud:
        info.setdefault(r['dorp'], r)
        for n in (r['familienaam'], r['schrijfwijze']):
            bekend[r['dorp']].add(fam_sleutel(n))
    per_dorp = defaultdict(lambda: defaultdict(list))
    for x in sheet_rijen(redactie, extra):
        d = dorpnaam(x['Dorp'])
        if d.lower() in OVERSLAAN:
            continue
        wn = WP_NAAM.get(d.lower(), d)
        dd = wn if wn in info else d
        if dd not in info or info[dd]['twee_bronnen'] != 'ja':
            continue
        r = namen(x['Familienaam'])
        if not r:
            continue
        n, alt = r
        k = fam_sleutel(n)
        if len(k) < 3:
            continue
        for m in [n] + alt:
            per_dorp[dd][k].append((m, x['groep'], x['bron'], x['url']))
    nieuw = []
    for d in sorted(per_dorp):
        sl = sorted(per_dorp[d])
        ouder = {k: k for k in sl}
        def wortel(k):
            while ouder[k] != k:
                k = ouder[k]
            return k
        for i, a in enumerate(sl):
            for b in sl[i + 1:]:
                if min(len(a), len(b)) >= 5 and een_verschil(a, b):
                    ouder[wortel(b)] = wortel(a)
        fams = defaultdict(list)
        for k in sl:
            fams[wortel(k)].append(k)
        for ks in fams.values():
            # al in de hoofdlijst (ook als schrijfwijze die een letter verschilt)? dan niet nog eens
            if any(k in bekend[d] or any(min(len(k), len(b)) >= 5 and een_verschil(k, b) for b in bekend[d]) for k in ks):
                continue
            v = [t for k in ks for t in per_dorp[d][k]]
            tel = defaultdict(int)
            for n, g, _, _ in v:
                tel[n] += 1
            hoofd = sorted(tel, key=lambda n: (-tel[n], n))[0]
            gezien = set()
            for n, g, b, u in v:
                if (n, b) in gezien:
                    continue
                gezien.add((n, b))
                i = info[d]
                nieuw.append({'dorp': d, 'slug': i['slug'], 'eiland': i['eiland'], 'familienaam': hoofd,
                              'schrijfwijze': n, 'bron': b, 'bron_url': u, 'twee_bronnen': 'ja', 'niveau': 'genoemd'})
    with open(doel, 'w', newline='', encoding='utf8') as f:
        w = csv.DictWriter(f, fieldnames=VELDEN)
        w.writeheader()
        w.writerows(oud + nieuw)
    print(f'{len(oud)} regels hoofdlijst, {len(nieuw)} regels genoemd '
          f'({len({(r["dorp"], r["familienaam"]) for r in nieuw})} namen in {len({r["dorp"] for r in nieuw})} dorpen)')


def herzie(nunu=None):
    """Pas de 70%-regel toe op de bestaande dorp/familienamen_publiek.csv (zonder de pdf-tekst van Bartels).
    Omvang van Bartels' lijst per dorp: het grootste van (namen van Bartels in de csv, namen in nunu.csv).
    Valt een dorp terug naar een volledige lijst, dan gaan alle 'genoemd'-namen naar de hoofdlijst."""
    doel = ROOT / 'dorp' / 'familienamen_publiek.csv'
    rijen = [dict(r, niveau=r.get('niveau') or 'uit') for r in csv.DictReader(open(doel, encoding='utf8'))]
    omvang = defaultdict(lambda: defaultdict(set))
    for r in rijen:
        omvang[r['dorp']][r['bron']].add(fam_sleutel(r['familienaam']))
    if nunu:
        b = defaultdict(set)
        for t in csv.reader(open(nunu, encoding='utf8')):
            if len(t) < 2 or re.search(r'len', ' '.join(t), re.I):
                continue
            d = dorpnaam(t[0])
            d = WP_NAAM.get(d.lower(), d)
            x = namen(t[1])
            if x:
                b[d].add(fam_sleutel(x[0]))
        for d, ks in b.items():
            nb = next((k for k in omvang[d] if k.startswith('Nunusaku')), None)
            if nb and len(ks) > len(omvang[d][nb]):
                omvang[d][nb] = ks
    terug, omhoog = [], 0
    for d in sorted({r['dorp'] for r in rijen if r['twee_bronnen'] == 'ja'}):
        om = {g: len(v) for g, v in omvang[d].items()}
        groot = max(om.values())
        if sum(1 for v in om.values() if v >= MIN_LIJST and v >= VOL * groot) >= 2:
            continue
        terug.append(d)
        for r in rijen:
            if r['dorp'] == d:
                omhoog += r['niveau'] == 'genoemd'
                r['niveau'], r['twee_bronnen'] = 'uit', ''
    with open(doel, 'w', newline='', encoding='utf8') as f:
        w = csv.DictWriter(f, fieldnames=VELDEN)
        w.writeheader()
        w.writerows(rijen)
    print(f'{len(terug)} dorpen zonder twee-bronnenregel: {", ".join(terug)}; {omhoog} regels van genoemd naar uit')


# Combinaties die de redactie heeft afgewezen (verschoven kolommen in de pdf van Bartels).
NIET = {('hulaliu', 'kiriwenno'), ('hulaliu', 'lessiputty')}


def bartels_schoon(pad):
    """Namen van Bartels (nieuwe, opgeschoonde parse) als bevestiging en als 'Ook genoemd bij'.
    Alleen rijen met zeker=ja waarvan de ruwe pdf-regel precies die ene familienaam was. Alleen in dorpen
    waar de twee-bronnenregel geldt. Bartels blijft een bron per dorp (geen dubbele regels)."""
    doel = ROOT / 'dorp' / 'familienamen_publiek.csv'
    rijen = list(csv.DictReader(open(doel, encoding='utf8')))
    per_slug = defaultdict(list)
    for r in rijen:
        per_slug[r['slug'] or r['dorp']].append(r)
    alle = list(csv.DictReader(open(pad, encoding='utf8')))
    zeker = [x for x in alle if x['zeker'] == 'ja']
    goed = [x for x in zeker if len(x['ruw'].split()) == 1 and x['ruw'].strip().lower() == x['familienaam'].strip().lower()]
    tel = defaultdict(int)
    tel['afgevallen (twijfel)'] = len(alle) - len(zeker)
    tel['afgevallen (geen losse naam in pdf)'] = len(zeker) - len(goed)
    for x in goed:
        sl = x['slug'] or x['dorp']
        if (sl.lower(), fam_sleutel(x['familienaam'])) in NIET or (x['dorp'].lower(), fam_sleutel(x['familienaam'])) in NIET:
            tel['afgewezen door redactie'] += 1
            continue
        lijst = per_slug.get(sl)
        if not lijst:
            tel['geen dorp in de lijst'] += 1
            continue
        if lijst[0]['twee_bronnen'] != 'ja':
            tel['dorp zonder twee-bronnenregel'] += 1
            continue
        k = fam_sleutel(x['familienaam'])
        zelfde = [r for r in lijst if fam_sleutel(r['familienaam']) == k or fam_sleutel(r['schrijfwijze']) == k
                  or (min(len(k), len(fam_sleutel(r['familienaam']))) >= 4 and een_verschil(k, fam_sleutel(r['familienaam'])))]
        if any(r['bron'].startswith('Nunusaku') for r in zelfde):
            tel['al van Bartels'] += 1
            continue
        i = lijst[0]
        nieuw = {'dorp': i['dorp'], 'slug': i['slug'], 'eiland': i['eiland'], 'familienaam': zelfde[0]['familienaam'] if zelfde else x['familienaam'],
                 'schrijfwijze': x['familienaam'], 'bron': 'Nunusaku, Bartels (veldwerk 1974-75)', 'bron_url': NUNU_URL,
                 'twee_bronnen': 'ja', 'niveau': 'genoemd'}
        if zelfde and all(r['niveau'] == 'genoemd' for r in zelfde):
            for r in zelfde:
                r['niveau'] = 'uit'
            nieuw['niveau'] = 'uit'
            tel['genoemd -> uit (bevestigd door Bartels)'] += 1
        elif zelfde:
            nieuw['niveau'] = 'uit'
            tel['extra bevestiging'] += 1
        else:
            tel['nieuw onder genoemd'] += 1
        rijen.append(nieuw)
        lijst.append(nieuw)
    with open(doel, 'w', newline='', encoding='utf8') as f:
        w = csv.DictWriter(f, fieldnames=VELDEN)
        w.writeheader()
        w.writerows(rijen)
    for k, v in tel.items():
        print(f'  {k}: {v}')


def VOLGORDE(g):
    # bij gelijke stand: de schrijfwijze van de dorpsbron, dan Wikipedia, dan Bartels' veldwerk
    return {'wikipedia': 1, 'nunusaku': 2}.get(g, 0)


def main(redactie, extra, bart):
    rijen = []
    for pad in (redactie, extra):
        for x in csv.DictReader(open(pad, encoding='utf8')):
            if x['Bron'].startswith('Nunusaku'):
                continue  # Bartels lezen we opnieuw uit de pdf-tekst (kolommen klopten niet)
            if x['Openbaar tonen'].strip().lower() != 'ja':
                continue
            if re.search(r'lenyap|uitgestorv|geen nakomelingen|vertrokken', x['Status (alleen redactie)'] + x['Opmerking'], re.I):
                continue
            g = next((b for b in BRONNEN if x['Bron'].startswith(b[0])), None)
            if not g:
                print('onbekende bron, overgeslagen:', x['Bron'])
                continue
            url = URL_PUBLIEK.get(g[1], x['Bron-URL'])
            rijen.append({'Dorp': x['Dorp'], 'Familienaam': x['Familienaam'], 'groep': g[1], 'bron': g[2],
                          'url': url, 'eiland': x['Eiland of regio']})
    rijen += bartels(bart)

    # koppeling naar live.moza.nu uit de huidige fam.json en zoek.json
    live = json.load(urllib.request.urlopen('https://live.moza.nu/fam.json'))
    zoek = json.load(urllib.request.urlopen('https://live.moza.nu/zoek.json'))
    slug_van, eiland_van = {}, {}
    for _, _, ds in live['n']:
        for dn, sl, eil in ds:
            slug_van.setdefault(dn, sl)
            eiland_van.setdefault(dn, eil)
    gebied = {z['s']: z['g'] for z in zoek}
    wp_naam = {'galala–hative kecil': 'Galala', 'rumahtiga': 'Rumah Tiga', 'lumapelu': 'Lumahpelu',
               "matarumah nuaulu": 'Matarumah Nuaulu', 'tengah-tengah': 'Tengah Tengah', 'hila': 'Hila',
               'seith': 'Seith', 'kulur': 'Kulur', 'laha': 'Laha', 'liang': 'Liang', 'iha': 'Iha'}

    per_dorp = defaultdict(lambda: defaultdict(list))  # dorp -> sleutel -> [(naam, groep, bron, url)]
    eilanden = {}
    for x in rijen:
        d = dorpnaam(x['Dorp'])
        if d.lower() in OVERSLAAN:
            continue
        r = namen(x['Familienaam'])
        if not r:
            continue
        n, alt = r
        k = fam_sleutel(n)
        if len(k) < 3:
            continue
        per_dorp[d][k].append((n, x['groep'], x['bron'], x['url']))
        for a in alt:
            per_dorp[d][k].append((a, x['groep'], x['bron'], x['url']))
        if x.get('eiland') and not x['eiland'].startswith('('):
            eilanden.setdefault(d, x['eiland'])

    uit, stat = [], []
    for d in sorted(per_dorp):
        groepen = {g for v in per_dorp[d].values() for _, g, _, _ in v}
        # Een bron telt pas mee voor de twee-bronnenregel als hij een volledige lijst voor dit dorp heeft: 5+ namen
        # en minstens 70% van de grootste lijst. Kortere lijsten bevestigen alleen (een naam erin + in een andere
        # bron telt als twee), maar laten nooit namen van een andere bron zakken naar 'genoemd'.
        omvang = {g: sum(1 for v in per_dorp[d].values() if any(x[1] == g for x in v)) for g in groepen}
        groot = max(omvang.values())
        drempel = 2 if sum(1 for g in groepen if omvang[g] >= MIN_LIJST and omvang[g] >= VOL * groot) >= 2 else 1
        wn = wp_naam.get(d.lower(), d)
        slug = '' if d in GEEN_SLUG else (SLUG_EXTRA.get(d) or slug_van.get(wn) or slug_van.get(d) or '')
        eil = eiland_van.get(wn) or eiland_van.get(d) or (gebied.get(slug) if slug else '') or eilanden.get(d, '')
        # schrijfwijzen die een letter verschillen (Kolibonso, Kolibongso) zijn in hetzelfde dorp een familie
        sl = sorted(per_dorp[d])
        ouder = {k: k for k in sl}
        def wortel(k):
            while ouder[k] != k:
                k = ouder[k]
            return k
        for i, a in enumerate(sl):
            for b in sl[i + 1:]:
                if min(len(a), len(b)) >= 5 and een_verschil(a, b):
                    ouder[wortel(b)] = wortel(a)
        fams = defaultdict(list)
        for k in sl:
            fams[wortel(k)] += per_dorp[d][k]
        getoond = 0
        for v in fams.values():
            if len({g for _, g, _, _ in v}) < drempel:
                continue
            getoond += 1
            tel = defaultdict(int)
            for n, g, _, _ in v:
                tel[n] += 1
            voorkeur = lambda n: (-tel[n], min(VOLGORDE(g) for m, g, _, _ in v if m == n), n)
            hoofd = sorted(tel, key=voorkeur)[0]
            gezien = set()
            for n, g, b, u in v:
                if (n, b) in gezien:
                    continue
                gezien.add((n, b))
                uit.append({'dorp': wn if wn in slug_van else d, 'slug': slug, 'eiland': eil,
                            'familienaam': hoofd, 'schrijfwijze': n, 'bron': b, 'bron_url': u,
                            'twee_bronnen': 'ja' if drempel == 2 else ''})
        stat.append((d, drempel, len(groepen), len(per_dorp[d]), getoond))
    doel = ROOT / 'dorp' / 'familienamen_publiek.csv'
    with open(doel, 'w', newline='', encoding='utf8') as f:
        w = csv.DictWriter(f, fieldnames=VELDEN)
        w.writeheader()
        w.writerows([dict(r, niveau='uit') for r in uit])
    print(f'{len(uit)} regels, {len(stat)} dorpen -> {doel}')
    for s in stat:
        if s[1] >= 2:
            print('  meer bronnen:', s)


if __name__ == '__main__':
    if sys.argv[1] == '--bartels':
        bartels_schoon(sys.argv[2])
    elif sys.argv[1] == '--herzie':
        herzie(*sys.argv[2:3])
    elif sys.argv[1] == '--genoemd':
        genoemd(*sys.argv[2:4])
    else:
        main(*sys.argv[1:4])
