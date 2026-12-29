"""Bouwt linkpagina.js voor moza.nu/instagram. Draait na thuis/bouw.py. Zie README.md."""
import argparse, datetime, html, json, pathlib, re, shutil, sys
HIER = pathlib.Path(__file__).parent
sys.path.insert(0, str(HIER.parent.parent))
from importlib import util
_s = util.spec_from_file_location('thuisbouw', HIER.parent / 'bouw.py'); T = util.module_from_spec(_s); _s.loader.exec_module(T)
NU, W = T.NU, T.W

def splits(t):
    """'Op deze dag in 1995: Johan ...' -> (label, tekst, kleur)"""
    for p, l, k, r in [
        (r'Op deze dag in (\d+): (.*)', 'Op deze dag', 'blauw', r'\1: \2'), (r'Bijgewerkt: (.*)', 'Bijgewerkt', 'roze', r'\1'),
        (r'Lezer vulde een familienaam aan bij (.*)', 'Van een lezer', 'wit', r'Nieuwe familienaam bij \1'), (r'Lezer vulde info aan over (.*)', 'Van een lezer', 'wit', r'Nieuwe info over \1'),
        (r'Uit Maluku: (.*)', 'Uit Maluku', 'mint', r'\1'), (r'Vandaag (\d+) jaar geleden op MOZA\.nu: (.*)', 'Jaren geleden', 'blauw', r'\1 jaar geleden: \2'),
        (r'Nieuw bij de organisaties: (.*)', 'Nieuwe organisatie', 'geel', r'\1'), (r'Nieuw onderzoek: (.*)', 'Onderzoek', 'geel', r'\1'), (r'Nieuw in de beeldbank: (.*)', 'Beeldbank', 'geel', r'\1'),
        (r'Toegevoegd aan het festivaloverzicht: (.*)', 'Festival', 'geel', r'\1'), (r'(?:Vandaag veel|Meest) gelezen in de kennisbank(?: deze week)?: (.*)', 'Veel gelezen', 'wit', r'\1'), (r'Nieuw: (.*)', 'Nieuw', 'geel', r'\1')]:
        if re.fullmatch(p, t, re.S): return l, re.sub(p, r, t, flags=re.S), k
    return 'Nieuws', t, 'geel'

def uit_thuis(uit):
    s = (uit / 'thuis.js').read_text(); D, _ = json.JSONDecoder().raw_decode(s[s.index('var D=') + 6:])
    u = re.search(r'<ul data-pb-vd[^>]*>(.*?)</ul>', D['html'], re.S)[1]
    L = [(html.unescape(a), html.unescape(t), bool(v)) for v, a, t in re.findall(r'<li( data-vast)?><a href="([^"]*)">(.*?)</a>', u, re.S)]
    L = [x for x in L if not x[2]][:3] + [x for x in L if x[2]][:1]
    vd = [dict(zip('ltk', splits(t)), u=a.replace('utm_medium=voorpagina', 'utm_medium=linkpagina')) for a, t, _ in L]
    pz = re.search(r"data-puz='([^']*)'", D['html'])
    return vd, json.loads(html.unescape(pz[1])) if pz else None

def agenda():
    """Actuele agenda voor de bewegende cover: Nederland, vandaag en de 14 dagen erna, per dag. Lopende exposities alleen op hun laatste dag."""
    dagen = {}; nu = NU.date()
    for x in sorted(T.js(W + '/evenementen?format=json').get('upcoming') or [], key=lambda x: x.get('startDate', 0)):
        l = x.get('location') or {}
        if l.get('addressCountry') not in ('Netherlands', 'Nederland'): continue
        a = T.dt(x['startDate']); b = T.dt(x.get('endDate') or x['startDate']); lang = (b - a).total_seconds() > 2 * 86400
        d = b if lang else a
        if not nu <= d.date() <= nu + datetime.timedelta(days=14) or b < NU: continue
        stad = (l.get('addressLine2') or '').split(',')[0].strip(); zaal = (l.get('addressTitle') or '').strip()
        naam = T.kaal(x['title']).split(': ')[0]
        for staart in (f' in {zaal} {stad}', f' in {zaal}', f' in {stad}', f', {stad}'):
            if len(staart) > 5 and naam.lower().endswith(staart.lower()): naam = naam[:-len(staart)]
        tijd = 'laatste dag' if lang else f'{d:%H.%M} uur' if d.hour or d.minute else ''
        dagen.setdefault(d.date(), []).append({'t': tijd, 'n': naam, 'p': ', '.join(z for z in (stad, zaal) if z), 'u': x['fullUrl']})
    K = sorted(dagen)[:4]
    if not K: return None
    kort = lambda d: f'{d.day} {T.MND[d.month-1]}'
    namen = []
    for d in K:
        for x in dagen[d]:
            n = re.split(r' (?:&|–|-) |[,(]', x['n'])[0].strip()
            if len(n) <= 24 and n not in namen: namen.append(n)
    while len(' · '.join(namen[:3])) > 44 and len(namen) > 1: namen.pop()
    return {'van': kort(K[0]) + (f' t/m {kort(K[-1])}' if len(K) > 1 else ''), 'week': (K[0] - nu).days < 7, 'namen': ' · '.join(namen[:3]),
            'd': [{'c': T.DAG[d.weekday()], 'n': 'Vandaag' if d == nu else T.DAGL[d.weekday()].capitalize(), 'm': f'{d.day} {T.MAAND[d.month-1]}', 'i': dagen[d][:3]} for d in K]}

def panel():
    """MOZA-panel: 'Meer weten' en de vorige uitslag komen letterlijk uit thuis/script.js, met de opmaak uit thuis/proef.css."""
    x = re.search(r"'(<span class=\"pb-pex\">.*?</span>)'\);pl\.parentNode", (HIER.parent / 'script.js').read_text(), re.S)
    c = re.findall(r'#mzth \.pb-pex[^{}]*\{[^}]*\}', (HIER.parent / 'proef.css').read_text())
    return (x[1], ''.join(c).replace('#mzth', '#mzlp')) if x else ('', '')

def bouw(uit):
    vd, pz = uit_thuis(uit); ag = T.of('agenda', agenda, None); vdg = NU.date().isoformat()
    P = [p for p in json.loads((HIER / 'posts.json').read_text()) if p.get('tot', '9') >= vdg and not (p.get('soort') == 'agenda' and not ag) and not (p.get('soort') == 'puzzel' and not pz)]
    for p in P:
        for f in [p.get('beeld'), p.get('video'), *p.get('stapel', [])]:
            if f and not (HIER / 'beeld' / f).exists(): raise Exception('beeld ontbreekt: ' + f)
    px, pc = T.of('panel', panel, ('', ''))
    D = {'px': px, 'dv': T.of('dorp', T.dorp_vd, None) or {'s': 'haria', 'n': 'Haria', 'k': {}}, 'dag': f'{NU.day} {T.MAAND[NU.month-1]}', 'vd': vd, 'pz': pz, 'ag': ag, 'p': P, 'css': re.sub(r'\s*\n\s*', '', pc + (HIER / 'stijl.css').read_text())}
    return (HIER / 'script.js').read_text().replace('__DATA__', json.dumps(D, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/').replace('\u2028', '').replace('\u2029', ''))

if __name__ == '__main__':
    a = argparse.ArgumentParser(); a.add_argument('--uit', default='_site'); uit = pathlib.Path(a.parse_args().uit)
    s = bouw(uit); (uit / 'linkpagina.js').write_text(s)
    shutil.copytree(HIER / 'beeld', uit / 'linkpagina', dirs_exist_ok=True); print('linkpagina.js', len(s))
