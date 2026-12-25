# Voorlezen met een AI-stem

Staat UIT. Elke stap hieronder is nodig voordat lezers iets merken.

## Onderdelen
- `maak.py` spreekt artikelen van /lezen en /kennisbank in met Google (Chirp 3 HD) en zet mp3's in Cloudflare R2.
- `instellingen.json`: stem, maandgrens en artikelen waarvoor eerst toestemming nodig is.
- `uitspraak.json`: woorden met hun klank in IPA, bijvoorbeeld `{"woord": "klank"}`. Een ander teken betekent dat alleen artikelen met dat woord opnieuw worden ingesproken.
- `worker.js`: Cloudflare Worker die het geluid doorgeeft. Nodig omdat moza.nu niet via Cloudflare loopt.
- `.github/workflows/voorlezen.yml`: draait elke nacht als de variabele `VOORLEZEN_AAN` op `ja` staat.
- De speler staat in `bron/header.html`, blok `mz-stem-js`. `BASIS` leeg = uit.

## Teller
Google: 1.000.000 tekens per maand gratis (gecontroleerd in december 2026). De taak stopt bij 950.000. Oude artikelen mogen tot 750.000, zodat er ruimte blijft voor nieuwe. Er wordt geteld voordat er iets verstuurd wordt.
De teller ziet alleen deze taak. Gebruik het Google-project dus nergens anders voor en stel ook in Google zelf een budgetmelding in.

## Aanzetten
1. Google Cloud: project, betaalmethode, Text-to-Speech API aan, API-sleutel die alleen voor die API werkt.
2. Cloudflare: R2-bucket `moza-voorlezen` en een R2-sleutel die alleen in die bucket mag lezen en schrijven.
3. Cloudflare: Worker met de code uit `worker.js` en een R2-koppeling `GELUID` naar de bucket.
4. GitHub, Settings > Secrets and variables > Actions: `GOOGLE_TTS_KEY`, `R2_ACCOUNT_ID`, `R2_ACCESS_KEY_ID`, `R2_SECRET_ACCESS_KEY`. Nooit in de code of in een chat.
5. Branch `voorlezen` samenvoegen met `main` (handmatig starten kan pas dan).
6. Actions > Artikelen inspreken: drie paden invullen, `proef` uit. Luisteren en `uitspraak.json` aanvullen.
7. Adres van de Worker (zonder / aan het eind) in `BASIS` zetten, `python3 bouw.py`, pushen en de pin in de injectie bijwerken.
8. Variabele `VOORLEZEN_AAN` op `ja`.

Test: `python3 voorlezen/test_maak.py` (geen internet nodig).
