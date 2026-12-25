"""balk.json: de twee wisselende regels voor de gele balk op moza.nu (blok mz-tip-js in de footer-injectie).

nieuws  het nieuwste grote stuk op /lezen: geen vaste rubriek, top 10, spel of oproep
live    het laatste dat er in een dorp speelde: een grote brand, een voelbare aardbeving of nieuws over dat dorp,
        met een link naar de dorpspagina. Speelt er niets, dan is live leeg en slaat de balk die regel over.
vlucht  alleen als er veel vluchten van en naar Ambon uitvallen (data/vluchten-melding.json), anders null.
"""
import json
import re
from collections import defaultdict
from datetime import datetime, timedelta
from pathlib import Path

import taal as T

NIET_GROOT = {'rubriek', 'top 10', 'spellen', 'winactie', 'oproep', 'vacature', 'liveblog', 'advertorial'}
BRAND_METINGEN = 6   # zoveel hete plekken op de grond van een dorp binnen 24 uur noemen we een grote brand
BRAND_UREN = 48
BEVING_DAGEN = 7
NIEUWS_DAGEN = 4


def groot_stuk(items, nu):
    for i in sorted(items or [], key=lambda x: -(x.get('publishOn') or 0)):
        tags = {str(t).lower() for t in i.get('tags') or []}
        if not i.get('fullUrl') or (i.get('publishOn') or 0) > nu.timestamp() * 1000 or tags & NIET_GROOT:
            continue
        if re.match(r'nieuw op moza', i.get('title') or '', re.I):
            continue
        yield {'u': i['fullUrl'], 't': re.sub(r'\s+', ' ', i['title']).strip()}


def vaste_hitte(punten):
    """Hokjes van ongeveer 1 km die op 4 of meer dagen heet waren: vulkanen (Dukono, Ibu) en smelterijen, geen brand."""
    dagen = defaultdict(set)
    for p in punten:
        k = (round(p['la'], 2), round(p['lo'], 2))
        for a in (-1, 0, 1):
            for b in (-1, 0, 1):
                dagen[(round(k[0] + a / 100, 2), round(k[1] + b / 100, 2))].add(p['t'].date())
    return {k for k, v in dagen.items() if len(v) >= 4}


def grote_brand(rows, punten, nu, dorp_op):
    """dorp_op(la, lo) geeft het nummer van het dorp waar het punt op ligt, of None."""
    vast = vaste_hitte(punten or [])
    per = defaultdict(list)
    for p in punten or []:
        if p['conf'] == 'l' or (nu - p['t']) > timedelta(hours=BRAND_UREN):
            continue
        if (round(p['la'], 2), round(p['lo'], 2)) in vast:
            continue
        j = dorp_op(p['la'], p['lo'])
        if j is not None:
            per[j].append(p)
    uit = []
    for j, ps in per.items():
        laatst = max(p['t'] for p in ps)
        n = sum(1 for p in ps if laatst - p['t'] <= timedelta(hours=24))
        if n >= BRAND_METINGEN:
            uit.append((laatst, n, j))
    if not uit:
        return None
    laatst, n, j = max(uit)
    d = rows[j]
    return {'k': 'brand', 'kop': 'Grote brand', 'x': f'Satellieten zien brand bij {d["naam"]} ({T.plek_kort(d)})',
            't': laatst.isoformat(), 's': d['slug']}


def beving(bevlijst):
    for q in sorted((bevlijst or {}).get('lijst') or [], key=lambda q: q['t'], reverse=True):
        if q['mmi'] < 3.5:   # heel licht: alleen wie stilzit merkt het
            continue
        voel = {'licht': 'Licht', 'stevig': 'Stevig', 'sterk': 'Sterk', 'zwaar': 'Zwaar'}[T.beving_gevoel(q['mmi'])[0]]
        kracht = f'{q["mag"]:.1f}'.replace('.', ',')
        return {'k': 'beving', 'kop': f'Beving {kracht}', 'x': f'{voel} voelbaar bij {q["dorp"]["naam"]} ({T.plek_kort(q["dorp"])})',
                't': q['t'].isoformat(), 's': q['dorp']['slug']}


def dorpsnieuws(rows, items, nu):
    """Een stuk van de laatste dagen met een dorpsnaam in de titel. Alleen namen die één keer voorkomen en geen stad of eiland zijn."""
    tel = defaultdict(list)
    for d in rows:
        tel[d['naam'].lower()].append(d)
    niet = {'ambon', 'banda', 'saparua', 'haruku', 'nusalaut', 'seram', 'buru', 'kei', 'aru', 'tanimbar', 'ternate', 'tidore', 'masohi',
            'maluku', 'molukken', 'indonesia', 'toko', 'raja', 'pela'}
    uniek = {k: v[0] for k, v in tel.items() if len(v) == 1 and len(k) >= 4 and k not in niet}
    for i in sorted(items or [], key=lambda x: -(x.get('publishOn') or 0)):
        ms = i.get('publishOn') or 0
        if nu.timestamp() * 1000 - ms > NIEUWS_DAGEN * 864e5 or ms > nu.timestamp() * 1000:
            continue
        if 'rubriek' in {str(t).lower() for t in i.get('tags') or []}:
            continue
        for w in re.findall(r"\b[A-Z][\w'-]+(?: [A-Z][\w'-]+)?", i.get('title') or ''):
            for naam in (w, w.split(' ')[0]):
                d = uniek.get(naam.lower())
                if d:
                    from datetime import datetime, timezone
                    return {'k': 'nieuws', 'kop': d['naam'], 'x': i['title'].strip(),
                            't': datetime.fromtimestamp(ms / 1000, timezone.utc).isoformat(), 's': d['slug']}


def vluchtmelding(nu, pad=Path(__file__).resolve().parent.parent / 'data' / 'vluchten-melding.json'):
    """Veel uitval op Ambon: dezelfde melding als boven het vluchtenbord (/kaarten/vluchten). Anders None."""
    try:
        m = json.loads(pad.read_text(encoding='utf-8'))
        tekst = (m.get('balk') or m.get('titel') or '').strip()
        if m.get('actief') and tekst and datetime.fromisoformat(m['tot'].replace('Z', '+00:00')) > nu:
            return {'t': tekst, 'tot': m['tot']}
    except Exception as ex:  # noqa
        print('  balk vluchtmelding overgeslagen:', ex)


def maak(rows, punten, bevlijst, lezen, nu, dorp_op):
    live = []
    for naam, fn in (('brand', lambda: grote_brand(rows, punten, nu, dorp_op)), ('beving', lambda: beving(bevlijst)),
                     ('nieuws', lambda: dorpsnieuws(rows, lezen, nu))):
        try:
            x = fn()
            if x:
                live.append(x)
        except Exception as ex:  # noqa
            print('  balk', naam, 'overgeslagen:', ex)
    from datetime import datetime
    live.sort(key=lambda x: datetime.fromisoformat(x['t']), reverse=True)
    stukken = []
    for s in groot_stuk(lezen, nu):
        stukken.append(s)
        if len(stukken) == 2:   # de tweede is voor wie het eerste stuk al aan het lezen is
            break
    return {'gebouwd': nu.isoformat(timespec='minutes'), 'nieuws': stukken, 'live': live[:1], 'vlucht': vluchtmelding(nu)}
