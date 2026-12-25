"""Spreekt de artikelen van moza.nu in met een AI-stem van Google en zet het geluid in Cloudflare Workers KV.
Zie README.md. Nooit sleutels in dit bestand: alles komt uit geheimen (omgevingsvariabelen)."""
import argparse, base64, concurrent.futures, datetime as dt, hashlib, io, json, os, pathlib, re, subprocess, sys, time, urllib.error, urllib.parse, urllib.request, wave
import xml.etree.ElementTree as ET
from zoneinfo import ZoneInfo
from bs4 import BeautifulSoup

HIER = pathlib.Path(__file__).parent
SITE = 'https://www.moza.nu'
TOP = 'https://moza-stats.frosty-darkness-0a9d.workers.dev/top?d=30'
PAD = re.compile(r'^/(lezen|kennisbank)/[^/]+$')
MAX_BYTES = 4500            # Google neemt maximaal 5000 bytes per verzoek


class Op(Exception):
    """De teller staat op de grens: niets meer versturen."""


def lees_json(naam):
    return json.loads((HIER / naam).read_text(encoding='utf8'))


def haal(url, pogingen=5):
    for i in range(pogingen):
        try:
            v = urllib.request.Request(url, headers={'User-Agent': 'MOZA-voorlezen/1.0'})
            with urllib.request.urlopen(v, timeout=60) as r:
                return r.read()
        except urllib.error.HTTPError as e:
            if e.code not in (429, 500, 502, 503) or i == pogingen - 1:
                raise
            time.sleep(15 * (i + 1))


# ---- tekst ----
def alineas(titel, html):
    """Dezelfde keuze als de speler op de site: geen bronnen, bijschriften, knoppen of losse code."""
    s = BeautifulSoup(html or '', 'html.parser')
    for e in s.select('script,style,noscript,figure,figcaption,nav,.sqs-block-code,.sqs-block-button,.sqs-block-image,'
                      '.sqs-block-summary-v2,.image-caption,.moza-bronnen,.moza-dup,.moza-credit-src,.ml-poll,.mz-proj'):
        e.extract()
    uit, sla_over = [schoon(titel)], False
    for e in s.find_all(['h1', 'h2', 'h3', 'h4', 'p', 'li', 'blockquote']):
        if e.find_parent('li') or (e.name == 'p' and e.find_parent('blockquote')):
            continue
        t = schoon(e.get_text(' ' if e.name in ('li', 'blockquote') else ''))
        if len(t) < 2 or re.match(r'(meer weten|lees ook|zie ook|lees verder):', t, re.I):
            continue
        if e.name[0] == 'h' and re.fullmatch(r'(gebruikte\s+)?bronnen:?', t, re.I):
            break
        if e.name[0] == 'h':            # de linklijst onder 'Lees ook' niet voorlezen
            sla_over = bool(re.fullmatch(r'(lees|zie|bekijk) ook:?', t, re.I))
        if not sla_over:
            uit.append(t)
    return [t if t[-1] in '.!?…:;"”’)' else t + '.' for t in uit if t]


def schoon(t):
    t = re.sub(r'https?://\S+', '', t or '')
    t = re.sub(r'\s+', ' ', t.replace('\u00ad', '').replace('\u200b', '')).strip()
    t = re.sub(r'\s+([.,;:!?])', r'\1', t)
    return re.sub(r'([?!])\.(?!\.)', r'\1', t)


def stukken(delen, grens=MAX_BYTES):
    """Verdeelt de tekst over verzoeken: eerst per alinea, te lange alinea's per zin, dan per woord."""
    def knip(t):
        if len(t.encode()) <= grens:
            return [t]
        for patroon in (r'(?<=[.!?…])\s+', r'\s+'):
            uit, nu = [], ''
            for d in re.split(patroon, t):
                if nu and len((nu + ' ' + d).encode()) > grens:
                    uit.append(nu); nu = d
                else:
                    nu = (nu + ' ' + d).strip()
            uit.append(nu)
            if all(len(x.encode()) <= grens for x in uit):
                return uit
        raise ValueError('woord langer dan een verzoek')
    uit, nu = [], ''
    for d in (k for a in delen for k in knip(a)):
        if nu and len((nu + '\n' + d).encode()) > grens:
            uit.append(nu); nu = d
        else:
            nu = nu + '\n' + d if nu else d
    return uit + ([nu] if nu else [])


# Klanken die Google per taal toestaat (docs.cloud.google.com/text-to-speech/docs/phonemes). Een ander teken geeft een fout.
KLANK = {'nl-NL': 'ɛɪ ʌu œʏ ɑː eː øː ɛː ɔː oː b d k p t g ɦ f v ʋ s z ʃ ʒ x h m n ŋ l ɾ j ə ɑ ɛ ɪ ɔ ʏ u y ˈ .'.split(),
         'id-ID': 'tʃ dʒ aɪ aʊ ɔɪ p t k b d g ʔ f s ʃ x h m n ɲ ŋ l r j w a ə e i o u .'.split()}


def keur(taal, paren):
    """Stopt met een duidelijke melding als een klank niet bestaat in die taal."""
    paren = list(paren)
    if len({w.lower() for w, _ in paren}) < len(paren):
        raise SystemExit('Een woord staat dubbel in de uitspraaklijst (Google let niet op hoofdletters).')
    for w, ipa in paren:
        rest = re.sub('|'.join(map(re.escape, KLANK[taal])), '', ipa)
        if rest:
            raise SystemExit(f'Klank {rest!r} in {w}: {ipa} bestaat niet voor {taal}. Zie KLANK in maak.py.')


def uitspraak_voor(tekst, lijst):
    return [(w, ipa) for w, ipa in sorted(lijst.items()) if re.search(r'(?<!\w)' + re.escape(w) + r'(?!\w)', tekst, re.I)]


# ---- teller ----
def maand():
    """Google rekent per maand in Californische tijd."""
    return dt.datetime.now(ZoneInfo('America/Los_Angeles')).strftime('%Y-%m')


class Teller:
    """Telt af VOOR het versturen en bewaart dat meteen. Valt de taak uit, dan telt hij dus eerder te veel dan te weinig."""
    def __init__(self, opslag, grens):
        self.o, self.grens = opslag, grens
        self.stand = opslag.json('stand.json') or {}

    def op(self):
        return self.stand.get(maand(), 0)

    def past(self, n, grens=None):
        return self.op() + n <= min(self.grens, grens or self.grens)

    def boek(self, n):
        if not self.past(n):
            raise Op()
        self.stand[maand()] = self.op() + n
        self.o.zet_json('stand.json', self.stand)


# ---- opslag ----
class KV:
    """Cloudflare Workers KV, gratis abonnement: over de grens geeft een fout, geen rekening."""
    def __init__(self):
        self.u = f"https://api.cloudflare.com/client/v4/accounts/{os.environ['CF_ACCOUNT_ID']}/storage/kv/namespaces/{os.environ['CF_KV_ID']}/values/"
        self.laatst = {}

    def vraag(self, soort, k, data=None):
        for i in range(5):
            v = urllib.request.Request(self.u + urllib.parse.quote(k, safe=''), method=soort, data=data,
                headers={'Authorization': 'Bearer ' + os.environ['CF_KV_TOKEN'], 'Content-Type': 'application/octet-stream'})
            try:
                with urllib.request.urlopen(v, timeout=180) as r:
                    return r.read()
            except urllib.error.HTTPError as e:
                if e.code == 404 and soort != 'PUT':
                    return None    # elke andere fout stopt de taak: zonder teller sturen we niets
                if e.code not in (429, 500, 502, 503) or i == 4:
                    raise RuntimeError(f'Cloudflare {e.code} bij {k}: {e.read().decode(errors="replace")[:200]}') from None
                time.sleep(3 * (i + 1))

    def json(self, k):
        d = self.vraag('GET', k)
        return json.loads(d) if d else None

    def zet(self, k, data):
        wacht = 1.2 - (time.time() - self.laatst.get(k, 0))    # dezelfde sleutel mag 1x per seconde
        if wacht > 0:
            time.sleep(wacht)
        self.vraag('PUT', k, data); self.laatst[k] = time.time()

    def weg(self, k):
        self.vraag('DELETE', k)

    def zet_json(self, k, d):
        self.zet(k, json.dumps(d, ensure_ascii=False, separators=(',', ':')).encode())


class Map(KV):
    """Opslag in een gewone map, voor testen."""
    def __init__(self, pad):
        self.p = pathlib.Path(pad)

    def json(self, k):
        f = self.p / k
        return json.loads(f.read_text(encoding='utf8')) if f.exists() else None

    def zet(self, k, data):
        f = self.p / k
        f.parent.mkdir(parents=True, exist_ok=True); f.write_bytes(data)

    def weg(self, k):
        (self.p / k).unlink(missing_ok=True)


# ---- stem ----
def google(tekst, stem, woorden, tempo=1.0):
    invoer = {'text': tekst}
    if woorden:
        invoer['customPronunciations'] = {'pronunciations': [
            {'phrase': w, 'phoneticEncoding': 'PHONETIC_ENCODING_IPA', 'pronunciation': i} for w, i in woorden]}
    v = urllib.request.Request('https://texttospeech.googleapis.com/v1/text:synthesize', method='POST',
        data=json.dumps({'input': invoer, 'voice': {'languageCode': stem[:5], 'name': stem},
                         'audioConfig': {'audioEncoding': 'LINEAR16', 'sampleRateHertz': 24000, 'speakingRate': tempo}}).encode(),
        headers={'Content-Type': 'application/json', 'X-Goog-Api-Key': os.environ['GOOGLE_TTS_KEY']})
    try:
        with urllib.request.urlopen(v, timeout=180) as r:
            return base64.b64decode(json.load(r)['audioContent'])
    except urllib.error.HTTPError as e:
        raise RuntimeError(f'Google {e.code}: {e.read().decode(errors="replace")[:300]}') from None


def naar_mp3(wavs):
    """Plakt de stukken aan elkaar met een korte stilte ertussen. Geeft (mp3, seconden)."""
    pcm, stilte = b'', b'\0\0' * 9600
    for i, w in enumerate(wavs):
        with wave.open(io.BytesIO(w)) as f:
            assert (f.getframerate(), f.getsampwidth(), f.getnchannels()) == (24000, 2, 1), 'onverwacht geluid'
            pcm += (stilte if i else b'') + f.readframes(f.getnframes())
    r = subprocess.run(['ffmpeg', '-v', 'error', '-f', 's16le', '-ar', '24000', '-ac', '1', '-i', '-', '-b:a', '32k', '-f', 'mp3', '-'],
                       input=pcm, capture_output=True, check=True)
    return r.stdout, round(len(pcm) / 48000)


# ---- de taak ----
def artikelen():
    ns = '{http://www.sitemaps.org/schemas/sitemap/0.9}'
    uit = {}
    for u in ET.fromstring(haal(SITE + '/sitemap.xml')).iter(ns + 'url'):
        p = u.findtext(ns + 'loc', '').strip().replace(SITE, '')
        if PAD.match(p):
            uit[p] = (u.findtext(ns + 'lastmod') or '')[:10]
    if len(uit) < 300:
        raise SystemExit(f'Sitemap lijkt niet compleet ({len(uit)} artikelen). Gestopt.')
    return uit


def volgorde(lijst, index, vandaag):
    """Eerst wat net nieuw of gewijzigd is, dan de meest gelezen artikelen, dan de rest (nieuwste eerst)."""
    try:
        top = {x['u']: i for i, x in enumerate(json.loads(haal(TOP)))}
    except Exception as e:
        print('Meest gelezen niet beschikbaar:', e); top = {}
    vers = (dt.date.fromisoformat(vandaag) - dt.timedelta(days=7)).isoformat()
    return sorted(sorted(lijst, key=lijst.get, reverse=True), key=lambda p: (0 if lijst[p] >= vers else 1, top.get(p, 9999)))


def grenzen(inst, vandaag=None):
    """Zolang 'tijdelijk' loopt gelden die hogere grenzen (proeftegoed van Google). Daarna vanzelf weer de gewone."""
    t = inst.get('tijdelijk')
    return {**inst, **{k: v for k, v in t.items() if k != 'tot'}} if t and (vandaag or dt.date.today().isoformat()) <= t['tot'] else inst


def draai(a, opslag, spreek):
    inst, lijst = grenzen(lees_json('instellingen.json')), lees_json('uitspraak.json')
    keur(inst['stem'][:5], lijst.items())
    index = opslag.json('index.json') or {}
    teller, vandaag = Teller(opslag, inst['grens_per_maand']), dt.date.today().isoformat()
    gecheckt = opslag.json('gecheckt.json') or {}
    utc = dt.datetime.now(dt.timezone.utc).date().isoformat()        # Cloudflare telt per dag in UTC
    dag = gecheckt.get('_dag') or ['', 0]
    ruimte = inst.get('artikelen_per_dag', 200) - (dag[1] if dag[0] == utc else 0)
    begin, vuil = time.time(), 0

    def bewaar(alles=False):
        nonlocal vuil                                                # samen opslaan spaart schrijfacties
        vuil += 1
        if not a.proef and (alles or vuil >= 15):
            opslag.zet_json('gecheckt.json', gecheckt); vuil = 0
    alles = artikelen()
    if a.alleen:
        rij = [p.strip().replace(SITE, '') for p in a.alleen.split(',') if p.strip()]
        fout = [p for p in rij if p not in alles]
        if fout:
            raise SystemExit(f'Niet gevonden op de site: {fout}')
    else:
        rij = volgorde(alles, index, vandaag)
        for p in [p for p in index if PAD.match(p) and p not in alles]:
            print('Weg van de site:', p); del index[p]
    vers = (dt.date.today() - dt.timedelta(days=7)).isoformat()
    klaar = tekens = mis = 0
    for p in rij:
        if klaar >= a.max or time.time() - begin > a.uren * 3600:
            break
        if klaar >= ruimte and not a.alleen:
            print('Genoeg voor vandaag (Cloudflare staat 1.000 keer opslaan per dag toe).'); break
        # Alleen opnieuw ophalen als het artikel sinds de vorige controle gewijzigd kan zijn
        g = gecheckt.get(p)
        if not a.alleen and g and g[1] == versie(inst, lijst) and alles[p] < g[0]:
            continue
        # Oude voorraad laat ruimte over voor nieuwe artikelen
        grens = inst['grens_per_maand'] if alles[p] >= vers or a.alleen else inst['grens_oude_artikelen']
        if not teller.past(1, grens):
            continue
        try:
            item = json.loads(haal(f'{SITE}{p}?format=json')).get('item') or {}
        except Exception as e:
            print('Overgeslagen (niet op te halen):', p, e); continue
        time.sleep(a.rust)
        def af():
            if not a.proef:
                gecheckt[p] = [vandaag, versie(inst, lijst)]; bewaar()
        soort = {c.lower() for c in item.get('categories') or []} | ({'podium'} & {t.lower() for t in item.get('tags') or []})
        if p in inst['niet_inspreken'] or (soort & {c.lower() for c in inst['eerst_vragen']} and p not in inst['toestemming']):
            print('Eerst toestemming vragen:', p); index.pop(p, None); af(); continue
        delen = alineas(item.get('title'), item.get('body'))
        tekst = '\n'.join(delen)
        if len(tekst) < 300:
            print('Te kort:', p); index.pop(p, None); af(); continue
        woorden = uitspraak_voor(tekst, lijst)
        h = hashlib.sha256(json.dumps([tekst, inst['stem'], woorden], ensure_ascii=False).encode()).hexdigest()[:12]
        if (index.get(p) or [''])[0] != h:
            st = stukken(delen); n = sum(map(len, st))
            if not teller.past(n, grens):
                print(f'Grens bereikt, volgende maand verder: {p} ({n} tekens)'); continue
            if sum(x[1] for x in index.values()) * 4000 > inst['grens_opslag_mb'] * 1e6:
                print('De gratis opslag is bijna vol. Gestopt.'); break
            if a.proef:
                print(f'Zou inspreken: {p} ({n} tekens, {len(st)} stukken, {len(woorden)} uitspraakwoorden)')
                tekens += n; klaar += 1; continue
            try:
                teller.boek(n)
                with concurrent.futures.ThreadPoolExecutor(4) as pool:
                    wavs = list(pool.map(lambda s: spreek(s, inst['stem'], uitspraak_voor(s, lijst)), st))
                mp3, duur = naar_mp3(wavs)
            except Op:
                print('Grens bereikt.'); break
            except (RuntimeError, OSError) as e:       # een storing bij een artikel houdt de rest niet tegen
                print('MISLUKT:', p, e); mis += 1
                if mis >= 3:
                    break
                continue
            opslag.zet(f'geluid{p}-{h}.mp3', mp3)
            oud = index.get(p)
            index[p] = [h, duur]
            opslag.zet_json('index.json', index)
            if oud:                              # vorige versie opruimen, de gratis opslag is 1 GB
                opslag.weg(f'geluid{p}-{oud[0]}.mp3')
            klaar += 1; tekens += n
            gecheckt['_dag'] = [utc, inst.get('artikelen_per_dag', 200) - ruimte + klaar]
            print(f'Klaar: {p} ({n} tekens, {duur} s)')
        af()
    if not a.proef:
        opslag.zet_json('index.json', index)
        bewaar(True)
    print(f'{klaar} artikelen, {tekens} tekens in {round((time.time() - begin) / 60)} min. Deze maand: {teller.op()} van {inst["grens_per_maand"]}. Met geluid: {sum(1 for p in index if PAD.match(p))} van {len(alles)}.')
    if mis:
        raise SystemExit(f'{mis} artikelen mislukt, zie hierboven. De volgende keer probeert de taak het opnieuw.')


def versie(inst, lijst):
    return hashlib.sha256(json.dumps([inst['stem'], inst['eerst_vragen'], inst['toestemming'], inst['niet_inspreken'], lijst], sort_keys=True).encode()).hexdigest()[:8]


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--alleen', default='', help='paden, met komma ertussen')
    ap.add_argument('--max', type=int, default=60, help='hoogstens zoveel artikelen per keer')
    ap.add_argument('--uren', type=float, default=5, help='stop netjes na zoveel uur')
    ap.add_argument('--proef', action='store_true', help='alleen tonen, niets versturen')
    ap.add_argument('--rust', type=float, default=1.0, help='seconden tussen artikelen')
    ap.add_argument('--map', help='opslag in een map in plaats van Cloudflare')
    a = ap.parse_args()
    draai(a, Map(a.map) if a.map else KV(), google)
