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
        r.append((DAG[d.weekday()], d.day, MND[d.month-1], x['title'], tijd + plek, x['fullUrl']))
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
    """dorp/bouw.py bewaart de hele beeldbank; anders laten we het getal weg."""
    try:
        x = json.loads((HIER.parent / 'dorp/.cache/beeldbank.json').read_text())
        x = x.get('v', x) if isinstance(x, dict) else x
        return len(x) if len(x) > 500 else None
    except Exception: return None

def foto():
    j = js(W + '/beeldbank?format=json')
    for i in j.get('items') or []:
        x = kaal(i.get('excerpt'))
        if heeft_beeld(i) and not {'kinderen', 'kind'} & {t.lower() for t in i.get('tags') or []}:
            m = re.search(r'datum:\s*([\d-]+)', x); p = re.search(r'plek:\s*(.+?)\s+(?:MOZA|deze foto|licentie|Over )', x)
            return i['title'], ' · '.join(y for y in ((p[1] if p else ''), (m[1][-4:] if m else '')) if y), i['fullUrl'], i['assetUrl'], aantal_fotos()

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
 ('/begrippen', 'Taal en begrippen', 'Molukse woorden, met uitspraak', '<path fill="#8EE6C4" d="M4 6h32v22H19l-8 8v-8H4z"/><path fill="none" d="M11 13h18M11 20h11"/>'),
 ('/jaartallen', 'Geschiedenis en jaartallen', 'Van 1512 tot nu', '<path fill="none" d="M2 20h36"/><path fill="#E9F25A" d="M5 13h8v14H5z"/><path fill="#FF7AB6" d="M17 8h7v24h-7z"/><path fill="#8EE6C4" d="M28 13h7v14h-7z"/>'),
 ('/kennisbank/waar-staan-alle-molukse-wijken-in-nederland', 'Molukse wijken', 'Waar ze liggen en hoe ze ontstonden', '<path fill="#FF7AB6" d="M3 35V20l8-7 8 7v15z"/><path fill="#E9F25A" d="M19 35V15l9-9 9 9v20z"/><path fill="#fff" d="M8 35v-8h6v8M25 35v-9h6v9"/>'),
 ('/beeldbank', "Foto's en kaarten", None, '<path fill="#fff" d="M10 4h26v24H10z"/><path fill="#8EE6C4" d="M4 11h26v24H4z"/><path fill="#1F3BD1" d="m4 35 9-12 6 7 4-4 7 9z"/>')]
PER = [('1512', 'Koloniale tijd'), ('1942', 'Oorlog en dekolonisatie'), ('1951', 'Aankomst en eerste jaren'), ('1970', 'De jaren zeventig'), ('1980', 'Werk en herinnering'), ('2010', 'Overleg en excuses')]
KB = '/kennisbank/'
REIS = [(KB + 'waar-ligt-de-eilandengroep-molukken-precies', 'Waar liggen de Molukken?', 'Kaart en ligging van de eilanden'), (KB + 'hoelang-is-het-vliegen-naar-de-molukken', 'Hoelang is het vliegen naar Ambon?', '20 tot 26 uur met overstap'), (KB + 'wat-is-de-beste-reistijd-voor-ambon-en-de-molukken', 'Wat is de beste reistijd?', 'Voor Ambon en de Molukken'), (KB + 'hoe-kom-je-van-ambon-naar-saparua-seram-of-banda', 'Hoe kom je van eiland naar eiland?', 'Van Ambon naar Saparua, Seram of Banda')]
HUIS = [('Kennisbank', 'Antwoorden in gewone taal', '/weten', '#1F3BD1'), ('Sejarah Maluku', 'Gratis lespakket over geschiedenis en cultuur', '/sejarah-maluku', '#E9F25A'), ('Oral history', 'Scholenproject', '/oral-history-scholenproject', '#FF7AB6'), ('Onderzoek', 'Scripties en proefschriften', '/onderzoek', '#8EE6C4'), ('Tanda Mata', 'Expositie en boek over lichaamsversiering', '/tanda-mata', '#1F3BD1'), ('MENA', 'Loop online door de expositie', '/mena', '#E9F25A'), ('Podium', 'Jouw mening, goed onderbouwd', '/podium', '#FF7AB6'), ('Boekenplank', 'Elke maand boeken over Molukkers', '/boekenplank', '#8EE6C4'), ('Organisaties', 'Kumpulans, stichtingen en kerken', '/organisaties', '#1F3BD1'), ('Peilingen', 'Doe mee en zie de uitslag', '/peilingen', '#E9F25A')]
SIZ = '(min-width:900px) 766px, 88vw'

def bouw():
    voor = haal(W + '/')
    h, lijst, nb, tot = nieuws(voor)
    ag, agn = of('agenda', agenda, ([], 0)); bk = of('boeken', boeken, []); ft = of('foto', foto, None)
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
        if r: return f'<span class="lab {"ro" if r == "Dit weekend" else "mi" if r == "Leeswijzer" else "ge"}">{e(r)}</span>'
        return f'<span class="lab bl">{e((i.get("categories") or ["nieuws"])[0])}</span>'
    o = []
    o.append(f'''<div class="main"><section class="open" data-b="nieuws" aria-label="Nieuws"><a class="hero" href="{e(h['fullUrl'])}"><span class="im">{f'<img src="{e(beeld(img,750))}" srcset="{e(sset)}" sizes="{SIZ}" alt="" width="1500" height="1000" fetchpriority="high" decoding="async">' if img else ''}</span><span class="tx">{lab(h)}<h1>{e(h['title'])}</h1></span></a><ul class="lijst">'''
      + ''.join(f'<li><a href="{e(i["fullUrl"])}">{lab(i)}<span class="st">{dag(i["publishOn"])}</span><h3>{e(i["title"])}</h3></a></li>' for i in lijst)
      + '</ul><div class="onder"><a class="btn wi" href="/lezen">Alle verhalen →</a><a class="btn wi" href="/nieuws/maluku">Uit Maluku →</a></div></section>')
    fsub = f"{n(ft[4])} foto's en live kaarten" if ft and ft[4] else "Beeldbank en live kaarten"
    o.append('<section class="ingang" data-b="ingangen" id="ingangen" aria-labelledby="th-in"><div class="vak"><h2 id="th-in">Waar ben je naar op zoek?</h2><p class="in">Kies een ingang. Alles is gratis te lezen.</p><div class="zes">'
      + ''.join(f'<a class="ing" href="{u}"><svg viewBox="0 0 40 40" aria-hidden="true">{s}</svg><h3>{t}</h3><span class="st">{x or fsub}</span></a>' for u, t, x, s in ING)
      + '</div><p class="veel"><span>Veel gezocht:</span><a href="/kennisbank/waar-staan-alle-molukse-wijken-in-nederland">Molukse wijken</a><a href="/kennisbank/woordenlijst-moluks-maleis">Woordenlijst</a><a href="/reizen">Reizen naar Ambon</a></p></div></section>')
    if tn:
        i, jr, tt, tx, x, y = tn; T = 2.4
        o.append('<section class="vak" data-b="nu en toen" aria-labelledby="th-nt"><h2 id="th-nt">Maluku, nu en toen</h2><p class="in" style="margin:8px 0 16px;font-size:17px;max-width:620px">Elke dag een ander moment uit de geschiedenis. En wat er nu speelt op de eilanden.</p><div class="nt"><div class="tw">'
          f'<div class="hf nu"><div class="kt"><svg viewBox="0 0 236 236" role="img" aria-label="Kaart van alle Molukse eilanden"><defs><path id="th-k" d="{(HIER/"kust.txt").read_text()}"/></defs><use href="#th-k" fill="#8EE6C4" stroke="#111" stroke-width=".8" stroke-linejoin="round"/>'
          + ''.join(f'<g class="dp" style="animation-delay:{k*T:.1f}s"><circle cx="{a}" cy="{b}" r="9" fill="none" stroke="#fff" stroke-width="2"/><circle cx="{a}" cy="{b}" r="4.5" fill="#E9F25A" stroke="#111" stroke-width="1.5"/></g>' for k, (_, _, a, b) in enumerate(DORPEN))
          + '</svg><span class="lab">Nu</span></div><div class="hi"><p class="jr" data-tijd>&nbsp;</p><h3>Wat speelt er in jouw dorp?</h3><p class="pc">Brand, weer, zee en bevingen, voor elk dorp op de Molukken. Elk uur bijgewerkt op Kabar Maluku Live.</p><a class="dz" href="https://live.moza.nu/?utm_source=moza&amp;utm_medium=voorpagina" aria-label="Zoek jouw dorp"><span class="dr" aria-hidden="true">'
          + ''.join(f'<span style="animation-delay:{k*T:.1f}s"><b>{a}</b><small>{b}</small></span>' for k, (a, b, _, _) in enumerate(DORPEN))
          + '</span><span class="dk">Zoek jouw dorp <span aria-hidden="true">→</span></span></a><p class="lt">Live kaarten</p><p class="lk"><a class="lnk" href="/kaarten/bosbranden">Bosbranden</a><a class="lnk" href="/kaarten/luchtkwaliteit">Lucht</a><a class="lnk" href="/kaarten/aardbevingen">Aardbevingen</a><a class="lnk" href="/kaarten/weer-en-zee">Weer en zee</a></p></div></div>'
          f'<div class="hf to"><div class="kt"><svg viewBox="0 0 236 236" role="img" aria-label="Dezelfde kaart als oude lijnkaart, met een kruis op de plek van dit moment"><g fill="none" stroke-linejoin="round"><use href="#th-k" stroke="#cfcabd" stroke-width="7"/><use href="#th-k" stroke="#F4F2EC" stroke-width="6"/><use href="#th-k" stroke="#cfcabd" stroke-width="3.2"/><use href="#th-k" fill="#F4F2EC" stroke="#111"/></g><g stroke="#1F3BD1" stroke-width="2.2" fill="none"><circle cx="{x:.1f}" cy="{y:.1f}" r="7"/><path d="M{x:.1f} {y-4:.1f}v8M{x-4:.1f} {y:.1f}h8"/></g></svg><span class="lab ro">Toen</span></div><div class="hi"><p class="jr">{jr}</p><h3>{e(tt)}</h3><p class="pc">{e(tx)}</p><a class="btn ro" href="/jaartallen#{e(i)}">Lees over {jr} →</a><p class="lt">Kaarten over vroeger</p><p class="lk"><a class="lnk" href="/kaarten/overtochten-1951">Overtochten 1951</a><a class="lnk" href="/kaarten/forten">Forten</a><a class="lnk" href="/kaarten/talen-molukken">Talen</a><a class="lnk" href="/kaarten">Alle kaarten</a></p></div></div></div>'
          '<nav class="per" aria-label="Tijdlijn per periode">' + ''.join(f'<a href="/jaartallen"><b>{a}</b>{b}</a>' for a, b in PER) + '</nav></div></section>')
    o.append('<section class="vak lui" data-b="reizen" aria-labelledby="th-re"><div class="reis"><div class="rl"><span class="lab wi">Reizen</span><h2 id="th-re">Ga je naar de <em>Molukken?</em></h2><p>Checklist, koers van de roepia, tijd en weer. En al onze artikelen over reizen op één plek.</p><a class="btn bl" href="/reizen">Alles voor je reis →</a></div><ul class="rr">'
      + ''.join(f'<li><a href="{u}"><span><b>{t}</b><span class="st">{x}</span></span><i aria-hidden="true">→</i></a></li>' for u, t, x in REIS) + '</ul></div></section>')
    tel = [f'<a href="/weten">{n(kbn)} antwoorden</a>'] if kbn else []
    if lz: tel.append(f'<a href="/lezen">{n(len(lz))} verhalen</a>')
    if ft and ft[4]: tel.append(f'<a href="/beeldbank">{n(ft[4])} foto\'s</a>')
    o.append('<section class="vak lui" data-b="archief" aria-labelledby="th-ar"><h2 id="th-ar" style="margin-bottom:8px">Het archief groeit</h2>'
      + (f'<p class="tel">Nu in huis: {", ".join(tel[:-1])} en {tel[-1]}.</p>' if len(tel) > 1 else '')
      + '<div class="arch"><div class="krt nb"><h3>Net binnen</h3><ul class="rij">' + ''.join(f'<li><a href="{e(i["fullUrl"])}"><span class="st">{dag(i["publishOn"])}</span><b>{e(i["title"])}</b></a></li>' for i in nb) + '</ul></div>'
      + (f'<a class="krt foto" href="{e(ft[2])}"><span class="im"><img src="{e(beeld(ft[3],500))}" alt="" loading="lazy" decoding="async"></span><span class="tx"><span class="lab mi">Beeldbank</span><b>{e(ft[0])}</b><span class="st">{e(ft[1])}</span></span></a>' if ft else '')
      + '<div class="leeg"><em>Deze plek is nog leeg</em><p>Ligt er thuis een foto, een brief of een verhaal dat bewaard moet blijven? Of heb je een vraag die nog niemand beantwoordde?</p><p><b>Voeg iets toe:</b></p><div class="voeg"><a class="btn bl" href="/uploaden">Een foto</a><a class="btn ge" href="/uploaden">Een verhaal</a><a class="btn wi" href="/uploaden">Een vraag</a></div></div></div></section>')
    o.append('<section class="vak zij lui" data-b="gelezen en agenda">'
      + ('<div class="kop zk"><h2>Meest gelezen</h2><span class="st">deze week</span></div><ol class="gel">' + ''.join(f'<li><a href="{e(u)}"><i>{k+1}</i><b>{e(t)}</b></a></li>' for k, (u, t) in enumerate(gel)) + '</ol>' if gel else '')
      + (f'<div class="kop" style="margin:34px 0 12px"><h2>Binnenkort</h2><a class="lnk" href="/evenementen">Alle {agn} →</a></div><ul class="ag">' + ''.join(f'<li><a class="krt" href="{e(u)}" style="display:grid"><span class="d">{a}<b>{b}</b>{c}</span><span class="t"><b>{e(t)}</b><span class="st">{e(p)}</span></span></a></li>' for a, b, c, t, p, u in ag) + '</ul>' if ag else '')
      + '<div class="tip zw"><h2>Weet jij iets wat wij niet weten?</h2><p>Tip de redactie. We lezen alles.</p><a class="btn ge" href="/tip-de-redactie">Stuur een tip →</a></div></section>')
    o.append('<section class="vak lui" data-b="elke dag" aria-labelledby="th-ed"><h2 id="th-ed" style="margin-bottom:14px">Elke dag iets nieuws</h2><div class="dag">'
      + (f'<div class="wi dg wd"><span class="lab wi">Woord van de dag</span><p><em lang="ms">{e(wd[0])}</em><button type="button" data-wd="https://cdn.jsdelivr.net/gh/kajasariwating/moza-site@main/woord/audio/{e(wd[2])}.mp3" aria-label="Luister hoe je {e(wd[0])} zegt"><svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linejoin="round" stroke-linecap="round" aria-hidden="true"><path d="M4 9v6h4l5 4V5L8 9zM17 9a4 4 0 0 1 0 6M19.5 6.500a8 8 0 0 1 0 11"/></svg></button></p><span style="font-size:18px">{e(wd[1])}</span><a class="lnk" href="/begrippen" style="margin-top:auto">Alle begrippen →</a></div>' if wd else '')
      + '<div class="ro dg"><span class="lab wi">Spel</span><h3>Raad het dorp op de foto</h3><p class="pc">Je ziet een foto uit een dorp op de Molukken. Weet jij in drie pogingen welk dorp het is?</p><a class="btn zw" href="/spellen">Speel mee →</a></div><div class="mi dg"><span class="lab wi">Peiling</span><h3>Wat vind jij?</h3><p class="pc">Doe mee aan de peiling van nu en bekijk de uitslag van eerdere peilingen.</p><a class="btn zw" href="/peilingen">Doe mee →</a></div></div></section>')
    o.append('<section class="vak lui" data-b="ook in huis" aria-labelledby="th-hu"><h2 id="th-hu" style="margin-bottom:14px">Ook in huis</h2><div class="huis">' + ''.join(f'<a class="krt" href="{u}" style="--c:{c}"><span class="tx"><b>{a}</b><span class="st">{b}</span></span></a>' for a, b, u, c in HUIS) + '</div></section>')
    o.append('<section class="vak lui" data-b="toko en steun"><div class="steun">'
      + ('<div class="toko ge"><div class="kop"><h2>Toko Buku</h2><a class="lnk" href="/store">Alle boeken →</a></div><div class="bk">' + ''.join(f'<a href="{e(u)}"><span class="im"><img src="{e(beeld(i,300))}" alt="" loading="lazy" decoding="async"></span><b>{e(t)}</b><span>{p}</span></a>' for t, p, u, i in bk) + '</div></div>' if bk else '')
      + '<div class="geef zw"><h2>Een reportage uit Maluku kost ons ongeveer € 25</h2><p>MOZA is gratis te lezen. Met € 5 per maand maak je iedere vijf maanden een nieuwe reportage mogelijk.</p><a class="btn ge" href="/maandelijks-doneren">Word vaste donateur →</a><a class="lnk" href="/doneer">Of geef één keer →</a></div></div></section>')
    o.append('<section class="vak lui" data-b="volgen" aria-labelledby="th-bl"><h2 id="th-bl" style="margin-bottom:14px">Blijf op de hoogte</h2><div class="blijf"><div class="krt blk"><h3>Nieuwsbrief</h3><p>Elke donderdag het belangrijkste over Molukkers in je mailbox.</p><a class="btn bl" href="/lezen#mzf-nb">Schrijf je in →</a></div><div class="krt blk"><h3>WhatsApp-kanaal</h3><p>Het laatste Molukse nieuws op je telefoon.</p><a class="btn mi" href="https://whatsapp.com/channel/0029VaA4StPIt5rs5FadnH1d">Volg MOZA →</a></div><div class="krt blk"><h3>Mijn MOZA</h3><p>Bewaar verhalen en lees ze later terug.</p><a class="btn wi" href="/mijn-moza">Log in →</a></div></div></section></div>')
    css = re.sub(r'\s*\n\s*', '', (HIER / 'stijl.css').read_text())
    data = {'css': css, 'html': ''.join(o), 'tot': tot, 'img': beeld(img, 750) if img else '', 'set': sset, 'siz': SIZ, 'gebouwd': NU.isoformat(timespec='minutes')}
    return (HIER / 'script.js').read_text().replace('__DATA__', json.dumps(data, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/').replace('\u2028', '').replace('\u2029', ''))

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
