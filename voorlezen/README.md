# Voorlezen met een AI-stem

Staat AAN sinds 25-12-2026. Uitzetten: variabele `VOORLEZEN_AAN` op `nee` (inspreken stopt) en `AAN=false` in blok `mz-stem-js` (lezers horen weer de stem van hun apparaat).

## Onderdelen
- `maak.py` spreekt artikelen van /lezen en /kennisbank in met Google (Chirp 3 HD) en zet mp3's in Cloudflare Workers KV (gratis abonnement: over de grens volgt een fout, geen rekening). Geen R2: dat kan wel geld kosten.
- `instellingen.json`: stem, maandgrens en artikelen waarvoor eerst toestemming nodig is.
- `uitspraak.json`: woorden met hun klank in IPA, bijvoorbeeld `{"woord": "klank"}`. Een ander teken betekent dat alleen artikelen met dat woord opnieuw worden ingesproken.
- `worker.js`: Cloudflare Worker die het geluid doorgeeft. Nodig omdat moza.nu niet via Cloudflare loopt.
- `.github/workflows/voorlezen.yml`: draait elke nacht als de variabele `VOORLEZEN_AAN` op `ja` staat.
- De speler staat in `bron/header.html`, blok `mz-stem-js`. `AAN=false`: alleen te horen met `?stem=1` achter het adres (luisterproef). `AAN=true`: voor iedereen.
- `woorden.py`: losse woorden van de woordenlijst Moluks Maleis met een Indonesische stem, voor de knopjes achter de woorden. Schrijfwijze bijsturen in `woorden-schrijfwijze.json`. Starten met het vinkje 'woorden'.

## Teller
Google: 1.000.000 tekens per maand gratis (gecontroleerd in december 2026). De taak stopt bij 950.000. Oude artikelen mogen tot 750.000, zodat er ruimte blijft voor nieuwe. Er wordt geteld voordat er iets verstuurd wordt.
De teller ziet alleen deze taak. Gebruik het Google-project dus nergens anders voor en stel ook in Google zelf een budgetmelding in.

Tot en met 10-1-2027 gelden hogere grenzen (`tijdelijk` in `instellingen.json`): 3 miljoen tekens, betaald uit het proeftegoed, met akkoord van Kaja. Daarna gaan ze vanzelf terug. Hoogstens 200 artikelen per dag vanwege Cloudflare.

## Opslag
Workers KV gratis: 1 GB, 1.000 keer schrijven per dag, 100.000 keer lezen per dag. De taak stopt bij 900 MB en ruimt de oude versie van een gewijzigd artikel op.
KV-opslagplek en Worker heten allebei `moza-voorlezen` (account info@moza.nu). Adres: https://moza-voorlezen.frosty-darkness-0a9d.workers.dev

## Google
Proefaccount, project My First Project. Niet op Upgrade klikken: zolang dat niet gebeurt, schrijft Google niets af. Het proefaccount stopt eind maart 2027.

## Aanzetten
1. Gedaan: Text-to-Speech aan, kostenmelding van 1 euro, geheim `GOOGLE_TTS_KEY`, KV-opslagplek, Worker met koppeling `GELUID`.
2. Cloudflare-sleutel met alleen het recht Workers KV Storage: Edit, in GitHub als geheim `CF_KV_TOKEN`.
3. Branch `voorlezen` samenvoegen met `main` (handmatig starten kan pas dan).
4. Actions > Artikelen inspreken: drie paden invullen, `proef` uit. Luisteren en `uitspraak.json` aanvullen.
5. `AAN=true` zetten in blok `mz-stem-js`, `python3 bouw.py`, pushen en de pin in de injectie bijwerken.
6. Variabele `VOORLEZEN_AAN` op `ja`.

Test: `python3 voorlezen/test_maak.py` (geen internet nodig).
