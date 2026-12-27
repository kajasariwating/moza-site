# Vraag het MOZA

Een zoekbalk voor alles: typ je een woord, dan krijg je artikelen; typ je een vraag, dan staat op de zoekpagina het antwoord bovenaan. In elke zoekbalk staat 'Zoek of stel een vraag'. AI antwoordt alleen uit stukken van MOZA.nu, met bronnen erbij.
**Stand 27-12-2026: gebouwd en getest met een nagemaakte AI. Nog niet live.** Het vak is verborgen tot `AAN=true` in `vraag.js`.

## Onderdelen
- `index.py`: haalt kennisbank, begrippen, jaartallen, nieuws, Podium, MENA-verhalen, organisaties en komende evenementen op en zet alleen wijzigingen in Cloudflare D1. Advertorials gaan niet mee. De longreads van Sejarah Maluku ook niet: die staan niet als gewone tekst op de pagina.
- `worker.js`: de Worker `moza-vraag`. Stap 1: AI maakt zoekwoorden. Stap 2: zoeken in D1. Stap 3: AI schrijft het antwoord. Een alinea zonder geldige bron wordt weggegooid.
- `vraag.js`: herkent een vraag (`isVraag`), zet het antwoord op /search en de hint in elke zoekbalk. Komt via `dorp.yml` op live.moza.nu/vraag.js. Het blokje `mz-vraag-laad` staat los in de header-injectie en laadt hem op elke pagina.
- `test.mjs`: `python3 vraag/index.py --naar /tmp/proef.db` en daarna `node vraag/test.mjs /tmp/proef.db`.

## Kosten
Model: `claude-haiku-5-5`, met kort nadenken voor het antwoord (0,10 dollar per miljoen tokens in, 0,50 uit, gecontroleerd december 2026). Dat is ongeveer 0,1 cent per vraag.
Grens: `MAAND_DOLLAR` is 4, met btw onder de 5 euro. De Worker zet per vraag eerst een bedrag apart en stopt bij de grens. Zet daarnaast in de Claude Console automatisch bijladen uit: dan kan er nooit meer af dan het tegoed.
Per bezoeker 15 vragen per dag, voor de hele site 400. Cloudflare is gratis; over de grens volgt een fout, geen rekening. Een zoekopdracht leest ongeveer 6.400 rijen, gratis is 5 miljoen per dag.

## Privacy
Geen IP-adres opgeslagen, alleen een code die elke dag anders is (2 dagen). Vragen met antwoord: 7 dagen. Vragen zonder goed antwoord: 90 dagen, zonder mailadressen en telefoonnummers. Opruimen gebeurt elke nacht met de Cron Trigger.
Redactielijst: `https://moza-vraag.frosty-darkness-0a9d.workers.dev/redactie` (naam moza, wachtwoord `REDACTIE_KEY`).

## Aanzetten
Gedaan op 27-12-2026: Claude Console (info@moza.nu), D1-database `moza-vraag` (opslag in de EU, id in `wrangler.toml`), Worker `moza-vraag`.
1. Cloudflare > API-token met Workers Scripts: Edit en D1: Edit. In GitHub als geheim `CF_VRAAG_TOKEN`.
2. De workflow "Vraag het MOZA" zet de Worker (`wrangler.toml`) en de index in Cloudflare: bij elke wijziging in `vraag/` en vier keer per dag. `ZOUT` maakt hij zelf.
3. In Cloudflare bij de Worker de geheimen `ANTHROPIC_KEY` en `REDACTIE_KEY` invullen.
4. Header-injectie: het losse blokje `mz-vraag-laad` (geen nieuwe pin nodig).
5. Twintig echte vragen testen, ook gevoelige, en de antwoorden naast de artikelen leggen.

`AAN=false` in `vraag.js` betekent: het vak is alleen te zien met `?vraag=1` achter het adres. Zo staat het nu. Zet hem pas op `true` na stap 5.

Uitzetten: variabele `AAN` op `nee` in de Worker (lezers zien een nette melding) of `AAN=false` in `vraag.js` (alles is weg).

## Eerst regelen
- Redactiestatuut punt 10 zegt dat een redacteur elk feit controleert. Bij deze antwoorden kan dat niet vooraf. Het bestuur stelt het statuut vast.
- Privacyverklaring: een stukje over de vragen en de AI-dienst.
- `PER_DAG_BEZOEKER` in `wrangler.toml` terug van 60 naar 15.
