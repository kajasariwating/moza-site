"""Spreekt de losse woorden van de woordenlijst Moluks Maleis in met een Indonesische stem, voor de knopjes achter de woorden.
Zelfde teller en opslag als maak.py. Klinkt een woord niet goed: zet in woorden-schrijfwijze.json hoe de stem het moet lezen:
een andere spelling ("péla") of de klank per woord in IPA ({"pela": "pe.la"}; Indonesisch kent geen klemtoonteken of lange klinker, schrijf een lange a als aa).
Met "stem": "nl" spreekt de Nederlandse stem het woord uit, voor klanken die het Indonesisch niet heeft (de e van pet).."""
import argparse, hashlib, io, json, re, subprocess, time, unicodedata, wave
import maak
from bs4 import BeautifulSoup

PAGINA = '/kennisbank/woordenlijst-moluks-maleis'


def slug(w):
    """Moet gelijk blijven aan slug() in het blok mz-stem-js in bron/header.html."""
    w = unicodedata.normalize('NFD', w.lower())
    return re.sub(r'[^a-z0-9]+', '-', re.sub('[\u0300-\u036f]', '', w)).strip('-')


def woorden(html):
    uit, s = [], BeautifulSoup(html, 'html.parser')
    for h in s.find_all('h3'):
        ul = h.find_next_sibling()
        if re.search('Goed om te weten|Bronnen', h.get_text()) or not ul or ul.name != 'ul':
            continue
        uit += [' '.join(li.strong.get_text().split()) for li in ul.find_all('li') if li.strong]
    return list(dict.fromkeys(w for w in uit if slug(w)))


def mp3(w):
    """Stilte aan het begin en eind eraf, vaste geluidssterkte."""
    with wave.open(io.BytesIO(w)) as f:
        duur = f.getnframes() / f.getframerate()
    knip = 'silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.05'
    r = subprocess.run(['ffmpeg', '-v', 'error', '-i', '-', '-af', f'{knip},areverse,{knip},areverse,loudnorm=I=-16:TP=-1.5,apad=pad_dur=0.15',
                        '-ar', '24000', '-ac', '1', '-b:a', '48k', '-f', 'mp3', '-'], input=w, capture_output=True, check=True)
    return r.stdout, max(1, round(duur))


def ontleed(v, inst):
    """Geeft (stem, klanken) van een regel uit woorden-schrijfwijze.json."""
    if not isinstance(v, dict):
        return inst['stem_maleis'], []
    return inst['stem' if v.get('stem') == 'nl' else 'stem_maleis'], sorted((k, i) for k, i in v.items() if k != 'stem')


def draai(opslag, spreek, proef=False):
    inst, anders = maak.grenzen(maak.lees_json('instellingen.json')), maak.lees_json('woorden-schrijfwijze.json')
    for v in anders.values():
        stem, ipa = ontleed(v, inst)
        maak.keur(stem[:5], ipa)
    index, teller = opslag.json('index.json') or {}, maak.Teller(opslag, inst['grens_per_maand'])
    lijst = woorden(json.loads(maak.haal(f'{maak.SITE}{PAGINA}?format=json'))['item']['body'])
    if len(lijst) < 40:
        raise SystemExit(f'Maar {len(lijst)} woorden gevonden. Is de opbouw van de pagina veranderd?')
    werk = []
    for w in lijst:
        a = anders.get(w.lower())
        stem, ipa = ontleed(a, inst)
        t = a if isinstance(a, str) else re.sub(r'\s*\.\.\.\s*', ' ', w).strip()
        t = t if t[-1] in '?!.' else t + '.'
        h = hashlib.sha256(json.dumps([t, stem, 2] + ([ipa] if ipa else [])).encode()).hexdigest()[:12]
        if (index.get('/woord/' + slug(w)) or [''])[0] != h:
            werk.append((w, t, h, ipa, stem))
    n = sum(len(t) for _, t, *_ in werk)
    print(f'{len(lijst)} woorden, {len(werk)} nieuw of gewijzigd, {n} tekens')
    for w in anders:
        if w not in [x.lower() for x in lijst]:
            print('Staat niet in de woordenlijst:', w)
    for w, t, _, ipa, _ in werk:
        for deel, _ in ipa:
            assert re.search(r'(?<!\w)' + re.escape(deel) + r'(?!\w)', t), f'{deel} staat niet in {t}'
    if proef or not werk:
        return
    teller.boek(n)
    oud = []
    for w, t, h, ipa, stem in werk:
        geluid, duur = mp3(spreek(t, stem, ipa, 0.9))
        k = '/woord/' + slug(w)
        opslag.zet(f'geluid/kennisbank/woord-{slug(w)}-{h}.mp3', geluid)
        if k in index:
            oud.append(f'geluid/kennisbank/woord-{slug(w)}-{index[k][0]}.mp3')
        index[k] = [h, duur]
        print(f'{w}  ->  {t} {ipa or ""} ({duur} s)')
    opslag.zet_json('index.json', index)
    for k in oud:
        opslag.weg(k)


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--proef', action='store_true')
    draai(maak.KV(), maak.google, ap.parse_args().proef)
