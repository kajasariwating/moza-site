"""Molukse kalender: gedenkdagen als agenda-abonnement (iCalendar) en een aanmeldpagina.

Bron: de lijst E in bron/header.html (blok mz-toen-js, dezelfde lijst als 'Op deze dag' op moza.nu)
met de eerste zin van de uitleg op www.moza.nu/jaartallen. Wordt elk uur opnieuw gebouwd met live.moza.nu.

Uitvoer:
  /kalender.ics          alle gedenkdagen
  /kalender-vieren.ics   'herdenken en vieren': zonder geweld en zonder politiek gevoelige data
  /kalender/index.html   aanmeldpagina (niet in het menu, niet in de sitemap)
  /kalender.json         de lijst zelf (voor andere toepassingen, zoals een drukbare kalender)
"""
import html, json, re
from datetime import date
from pathlib import Path
from urllib.parse import quote

import data as D

ROOT = Path(__file__).resolve().parent.parent
SITE = 'https://live.moza.nu'
e = html.escape

MAANDEN = ['januari', 'februari', 'maart', 'april', 'mei', 'juni', 'juli', 'augustus',
           'september', 'oktober', 'november', 'december']

# Niet in de rustige versie, naast alles met geweld=1: politiek gevoelige of beladen data.
NIET_VIEREN = {
    '1945-proclamatie', '1946-oost-indonesie', '1949-soevereiniteit', '1950-rms', '1950-latuharhary',
    '1966-soumokil', '1966-ambassade', '1970-wassenaar', '1974-ontvoeringsplannen', '1975-wijster',
    '1977-de-punt-bovensmilde', '1978-assen', '1999-maluku-utara', '2007-cakalele', '2009-orpheus',
    '2010-staatsbezoek-afgezegd', '2016-plaquette-soumokil', '2018-de-punt-rechtszaak',
    '2020-excuses-koning', '2020-arrestaties-25-april', '2025-rms-75', '2026-tugu-soumokil',
    '2026-museum-geen-structureel-geld', '2026-stand-van-zaken',
}


def gedenkdagen():
    """Lijst E uit bron/header.html: [id, maand, dag, jaar, titel, geweld]."""
    s = (ROOT / 'bron' / 'header.html').read_text(encoding='utf-8')
    i = s.find('<script id="mz-toen-js">')
    if i < 0:
        return []
    blok = s[i:i + 80000]
    m = re.search(r'var E=\[(.*?)\n\];', blok, re.S)
    if not m:
        return []
    uit = []
    for r in re.finditer(r"\['([^']+)',(\d+),(\d+),(\d+),'((?:[^'\\]|\\.)*)',([01])\]", m.group(1)):
        uit.append({'id': r.group(1), 'maand': int(r.group(2)), 'dag': int(r.group(3)), 'jaar': int(r.group(4)),
                    'titel': r.group(5).replace("\\'", "'"), 'geweld': r.group(6) == '1'})
    return uit


def _uitleg_ophalen():
    ruw = D.get('https://www.moza.nu/jaartallen', timeout=90)
    if not ruw:
        return None
    s = ruw.decode('utf-8', 'replace')
    dec = json.JSONDecoder()
    uit = {}
    for m in re.finditer(r'"id":"(\d{4}-[a-z0-9-]+)"', s):
        i = m.group(1)
        if i in uit:
            continue
        j = s.find('"tekst":"', m.end(), m.end() + 3000)
        if j < 0:
            continue
        try:
            tekst, _ = dec.raw_decode(s, j + 8)
        except Exception:
            continue
        uit[i] = tekst
    return uit or None


def eerste_zin(t, maxl=240):
    t = re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', t or ''))).strip()
    z = t
    for m in re.finditer(r'[.!?](?=\s+[A-Z0-9"\'‘“(]|$)', t):
        voor = t[:m.start()].rsplit(' ', 1)[-1]
        if re.fullmatch(r'(?:[A-Z]\.)*[A-Z]|(?i:ca|nr|bijv|o\.a|o\.m|zgn|st|ds|dr|drs|mr|prof|ir|mevr|dhr|jhr|ca|resp|incl|vgl)', voor or ''):
            continue
        z = t[:m.end()]
        if len(z) >= 60:
            break
    if len(z) > maxl:
        z = z[:maxl].rsplit(' ', 1)[0] + '…'
    return z


def lijst():
    items = gedenkdagen()
    uitleg = D.cached('jaartallen-uitleg', 24, _uitleg_ophalen) or {}
    for it in items:
        it['uitleg'] = eerste_zin(uitleg.get(it['id'], ''))
        it['vieren'] = not it['geweld'] and it['id'] not in NIET_VIEREN
    items.sort(key=lambda x: (x['maand'], x['dag'], x['jaar']))
    return items


# ---------------- iCalendar ----------------

def _esc(t):
    return t.replace('\\', '\\\\').replace(';', '\\;').replace(',', '\\,').replace('\r', '').replace('\n', '\\n')


def _vouw(regel):
    b = regel.encode('utf-8')
    if len(b) <= 75:
        return regel
    delen, cur = [], b''
    for ch in regel:
        c = ch.encode('utf-8')
        if len(cur) + len(c) > (75 if not delen else 74):
            delen.append(cur)
            cur = b''
        cur += c
    delen.append(cur)
    return '\r\n '.join(d.decode('utf-8') for d in delen)


def ics(items, naam, omschrijving, begin=2026):
    r = ['BEGIN:VCALENDAR', 'VERSION:2.0', 'PRODID:-//MOZA.nu//Molukse kalender//NL', 'CALSCALE:GREGORIAN',
         'METHOD:PUBLISH', f'X-WR-CALNAME:{_esc(naam)}', f'X-WR-CALDESC:{_esc(omschrijving)}',
         'X-WR-TIMEZONE:Europe/Amsterdam', 'REFRESH-INTERVAL;VALUE=DURATION:P1D', 'X-PUBLISHED-TTL:P1D',
         'COLOR:hotpink']
    for it in items:
        d0 = date(begin, it['maand'], it['dag'])
        d1 = date.fromordinal(d0.toordinal() + 1)
        link = f'https://www.moza.nu/jaartallen#{it["id"]}'
        oms = (it['uitleg'] + '\n\n' if it['uitleg'] else '') + f'Lees meer op MOZA: {link}'
        r += ['BEGIN:VEVENT', f'UID:{it["id"]}@live.moza.nu', 'DTSTAMP:20261224T000000Z',
              f'DTSTART;VALUE=DATE:{d0:%Y%m%d}', f'DTEND;VALUE=DATE:{d1:%Y%m%d}', 'RRULE:FREQ=YEARLY',
              f'SUMMARY:{_esc(str(it["jaar"]) + " · " + it["titel"])}', f'DESCRIPTION:{_esc(oms)}',
              f'URL:{link}', 'TRANSP:TRANSPARENT', 'CATEGORIES:Molukse geschiedenis',
              'BEGIN:VALARM', 'ACTION:DISPLAY', f'DESCRIPTION:{_esc("Vandaag in " + str(it["jaar"]) + ": " + it["titel"])}',
              'TRIGGER;RELATED=START:PT9H', 'END:VALARM', 'END:VEVENT']
    r.append('END:VCALENDAR')
    return '\r\n'.join(_vouw(x) for x in r) + '\r\n'


# ---------------- aanmeldpagina ----------------

def _knoppen(bestand, versie):
    https = f'{SITE}/{bestand}'
    webcal = 'webcal://' + https.split('://', 1)[1]
    google = 'https://calendar.google.com/calendar/r?cid=' + quote(webcal, safe='')
    outlook = ('https://outlook.live.com/calendar/0/addfromweb?url=' + quote(https, safe='')
               + '&name=' + quote('Molukse kalender · MOZA'))
    return (f'<div class="kl-kn">'
            f'<a class="kl-b kl-geel" href="{e(webcal)}" data-v="{versie}" data-app="iphone">iPhone of Mac</a>'
            f'<a class="kl-b" href="{e(google)}" target="_blank" rel="noopener" data-v="{versie}" data-app="google">Google Agenda</a>'
            f'<a class="kl-b" href="{e(outlook)}" target="_blank" rel="noopener" data-v="{versie}" data-app="outlook">Outlook</a>'
            f'<button class="kl-b kl-kopie" type="button" data-url="{e(https)}" data-v="{versie}" data-app="kopie">Link kopiëren</button>'
            f'</div>')


CSS = '''<style>
.kl{max-width:760px;margin:0 auto;padding:28px 18px 48px;color:#1A1E45}
.kl h1{font:900 clamp(32px,8vw,54px)/1.02 'Hanken Grotesk',sans-serif;margin:6px 0 14px;color:#2A339C}
.kl h1 em{font:italic 600 1em/1 'Fraunces',serif;color:#EE6AA4}
.kl .kl-k{font:800 13px/1 'Hanken Grotesk',sans-serif;letter-spacing:2px;text-transform:uppercase;color:#1A1E45}
.kl p{font-size:18px;line-height:1.55;margin:0 0 14px}
.kl-v{background:#fff;border:3px solid #1A1E45;box-shadow:6px 6px 0 #2A339C;padding:18px;margin:22px 0}
.kl-v.r{box-shadow:6px 6px 0 #EE6AA4}
.kl-v h2{font:900 24px/1.15 'Hanken Grotesk',sans-serif;margin:0 0 6px}
.kl-v p{font-size:16px;margin:0 0 12px}
.kl-kn{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:10px}
.kl-b{display:flex;align-items:center;justify-content:center;min-height:48px;padding:10px 14px;border:3px solid #1A1E45;background:#FBF6EE;color:#1A1E45;font:800 16px/1.1 'Hanken Grotesk',sans-serif;text-decoration:none;text-align:center;cursor:pointer;box-shadow:3px 3px 0 #1A1E45}
.kl-b:hover,.kl-b:focus-visible{background:#FFDD57;color:#1A1E45}
.kl-geel{background:#FFDD57}
.kl-ok{font-size:14px;min-height:20px;margin:8px 0 0;font-weight:700}
.kl details{border-top:3px solid #1A1E45;padding:12px 0}
.kl summary{font:800 18px/1.3 'Hanken Grotesk',sans-serif;cursor:pointer}
.kl details p,.kl details li{font-size:16px;line-height:1.5}
.kl-m{margin:28px 0 0}
.kl-m h3{font:900 22px/1 'Hanken Grotesk',sans-serif;margin:0 0 8px;color:#2A339C;text-transform:capitalize}
.kl-m ul{list-style:none;margin:0;padding:0}
.kl-m li{display:flex;gap:12px;padding:9px 0;border-bottom:1px solid rgba(26,30,69,.18);font-size:16px;line-height:1.4}
.kl-m .d{flex:0 0 58px;font-weight:800}
.kl-m a{color:#1A1E45}
.kl-m .x{display:inline-block;font-size:12px;font-weight:700;border:1.5px solid #1A1E45;padding:1px 6px;margin-left:6px;white-space:nowrap}
html.moza-dark .kl{color:#F3F1EA}
html.moza-dark .kl h1,html.moza-dark .kl-m h3{color:#FFDD57}
html.moza-dark .kl .kl-k,html.moza-dark .kl-m a{color:#F3F1EA}
html.moza-dark .kl-v{background:#1E2148;border-color:#F3F1EA;box-shadow:6px 6px 0 #000}
html.moza-dark .kl details{border-color:#F3F1EA}
html.moza-dark .kl-m li{border-color:rgba(243,241,234,.2)}
html.moza-dark .kl-m .x{border-color:#F3F1EA}
</style>'''

JS = '''<script>(function(){function ev(p){try{if(window.plausible)window.plausible('Kalender',{props:p})}catch(e){}}
ev({stap:'bekeken'});
document.querySelectorAll('.kl-b').forEach(function(b){b.addEventListener('click',function(){
ev({stap:'toegevoegd',versie:b.getAttribute('data-v'),app:b.getAttribute('data-app')});
if(b.classList.contains('kl-kopie')){var u=b.getAttribute('data-url'),ok=b.closest('.kl-v').querySelector('.kl-ok');
function klaar(t){if(ok)ok.textContent=t}
if(navigator.clipboard&&navigator.clipboard.writeText){navigator.clipboard.writeText(u).then(function(){klaar('Gekopieerd: '+u)},function(){klaar(u)})}else{klaar(u)}}})});
})();</script>'''


def pagina_html(items, pagina, nu):
    vol = len(items)
    rustig = sum(1 for x in items if x['vieren'])
    # lijst per maand, te beginnen bij de huidige maand (vanaf vandaag)
    vandaag = (nu.month, nu.day)
    volgorde = sorted(items, key=lambda x: ((x['maand'], x['dag']) < vandaag, x['maand'], x['dag'], x['jaar']))
    blokken, huidig = [], None
    for it in volgorde:
        if it['maand'] != huidig:
            if huidig is not None:
                blokken.append('</ul></section>')
            huidig = it['maand']
            blokken.append(f'<section class="kl-m"><h3>{MAANDEN[huidig - 1]}</h3><ul>')
        x = '' if it['vieren'] else '<span class="x">alleen volledige versie</span>'
        blokken.append(f'<li><span class="d">{it["dag"]} {MAANDEN[it["maand"] - 1][:3]}</span>'
                       f'<span><a href="https://www.moza.nu/jaartallen#{e(it["id"])}">{it["jaar"]}: {e(it["titel"])}</a>{x}</span></li>')
    if huidig is not None:
        blokken.append('</ul></section>')
    body = f'''<main class="kl">
<p class="kl-k">MOZA.nu · voor onze donateurs</p>
<h1>De Molukse kalender <em>in je agenda</em></h1>
<p>Gedenkdagen uit de Molukse geschiedenis staan dan elk jaar vanzelf in de agenda op je telefoon. Tik op een dag voor een korte uitleg en een link naar het verhaal op MOZA.</p>
<p>Komt er een gedenkdag bij, dan verschijnt die ook vanzelf in je agenda.</p>
<div class="kl-v r">
<h2>Herdenken en vieren</h2>
<p>{rustig} dagen over aankomst, gemeenschap, cultuur en erkenning. Zonder geweld en zonder politiek beladen data.</p>
{_knoppen('kalender-vieren.ics', 'vieren')}
<p class="kl-ok" aria-live="polite"></p>
</div>
<div class="kl-v">
<h2>Volledige kalender</h2>
<p>Alle {vol} gedenkdagen, ook de moeilijke momenten uit de geschiedenis.</p>
{_knoppen('kalender.ics', 'alles')}
<p class="kl-ok" aria-live="polite"></p>
</div>
<details><summary>Hoe werkt het?</summary>
<p><b>iPhone of Mac:</b> tik op de knop en kies Abonneer. De kalender staat daarna bij je andere agenda's.</p>
<p><b>Android of Google Agenda:</b> tik op de knop en kies Toevoegen. Lukt dat niet op je telefoon, open de link dan op een computer. Je telefoon neemt hem daarna vanzelf over.</p>
<p><b>Outlook of een andere agenda:</b> kopieer de link en kies in je agenda "Agenda toevoegen" en dan "Via internet" of "Abonneren".</p>
</details>
<details><summary>Hoe haal je hem weer weg?</summary>
<p><b>iPhone:</b> Instellingen › Agenda › Accounts › Geabonneerde agenda's › Molukse kalender › Verwijder account.</p>
<p><b>Google Agenda:</b> ga op een computer naar Google Agenda › Instellingen › Molukse kalender › Afmelden.</p>
<p><b>Outlook:</b> klik met rechts op Molukse kalender en kies Verwijderen.</p>
</details>
<h2 style="font:900 28px/1.1 'Hanken Grotesk',sans-serif;margin:34px 0 0">Alle gedenkdagen</h2>
{''.join(blokken)}
<p style="margin-top:24px;font-size:15px">Mis je een dag of klopt er iets niet? <a href="https://www.moza.nu/contact">Laat het ons weten</a>.</p>
</main>'''
    return pagina('De Molukse kalender in je agenda | MOZA', 'Gedenkdagen uit de Molukse geschiedenis, elk jaar vanzelf in je agenda.',
                  '/kalender/', CSS + body + JS, robots='noindex,follow')


def maak(uit, pagina, nu):
    items = lijst()
    if not items:
        print('  kalender: geen gedenkdagen gevonden, overgeslagen')
        return
    naam = 'Molukse kalender · MOZA'
    (uit / 'kalender.ics').write_bytes(ics(items, naam, 'Gedenkdagen uit de Molukse geschiedenis, van MOZA.nu.').encode('utf-8'))
    (uit / 'kalender-vieren.ics').write_bytes(ics([x for x in items if x['vieren']], naam + ' (herdenken en vieren)',
                                                  'Gedenkdagen over aankomst, gemeenschap, cultuur en erkenning, van MOZA.nu.').encode('utf-8'))
    (uit / 'kalender.json').write_text(json.dumps(
        [{k: x[k] for k in ('maand', 'dag', 'jaar', 'titel', 'id', 'uitleg', 'vieren')} for x in items],
        ensure_ascii=False, separators=(',', ':')))
    (uit / 'kalender').mkdir(exist_ok=True)
    (uit / 'kalender' / 'index.html').write_text(pagina_html(items, pagina, nu))
    print(f'  kalender: {len(items)} data, {sum(1 for x in items if x["vieren"])} in de rustige versie')
