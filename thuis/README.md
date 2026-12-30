# Voorpagina van moza.nu

`bouw.py` maakt elk uur (workflow `dorp.yml`) het bestand `live.moza.nu/thuis.js`. Daarin zit de hele voorpagina "Vandaag op MOZA.nu": tekst, opmaak en links, vooraf ingevuld (Vandaag en sinds gisteren, dagpuzzel, meest gelezen, agenda, beeldbank, boek, peiling). De telefoon haalt dus een klein bestand op. `script.js` maakt de pagina af in de browser (groet, dorp, puzzel, peiling, dubbele regels weg).

Het script doet alleen iets op de paden in `PADEN` (`/` en `/nieuwe-voorpagina`). Opmaak: `stijl.css` (blokken Nu en toen, Levend archief en Blijf op de hoogte op brede schermen) en `proef.css` (de rest).

Lokaal testen: `python3 thuis/bouw.py --uit /tmp/t` en daarna `python3 thuis/test.py /tmp/t` (telefoon) of `python3 thuis/test.py /tmp/t w1360` (desktop).

## Vandaag en sinds gisteren
Volgorde: echt nieuw (artikel van de laatste 36 uur, Op deze dag), dan aanvullers in `aanvullers()`: nieuw bij organisaties, onderzoek of festivaloverzicht (`huis_nieuw`), artikelen met de tag `bijgewerkt` (toont altijd de titel van het artikel), aanvulling bij een Molukse wijk, familienaam bij een dorp, beeldbank, Uit Maluku, jaren geleden, meest gelezen. Het nieuwste kennisbankartikel staat er altijd onderaan bij. De agenda telt niet mee: die heeft een eigen blok.

Minstens 5 regels op desktop en 4 op telefoon (`vul` in `script.js`). Een kennisbankartikel dat vandaag 10 keer of vaker is gelezen staat altijd bovenaan; `veel` in `script.js` haalt dat live op.

## Oude voorpagina terugzetten
De vorige voorpagina heet **Klassiek** en is bewaard op 27-12-2026:
- tak `voorpagina-klassiek`: het gebouwde `thuis.js` zoals het live stond, met een LEESMIJ;
- tak `voorpagina-klassiek-bron`: de broncode (`thuis/`) van die dag.

Terugzetten: `git checkout origin/voorpagina-klassiek-bron -- thuis/`, in `thuis/script.js` `var PB=...` laten staan zoals het daar is, commit en push. Zet ook in `bron/header.html` de Vandaag-strook op de voorpagina terug (zoek `p==='/'||` in mz-toen-js en `P!=='/'` in mz-cls-js).

## Winkel: lijst-winkel.json

`winkel.py` maakt elk uur `live.moza.nu/lijst-winkel.json`: alle producten van de Toko Buku met titel, foto, prijs en voorraad (18 kB ingepakt in plaats van 165 kB). Het blok `moza-v3r-js` in de header-injectie bouwt `/store` daar meteen mee op en haalt na het laden de actuele prijzen en voorraad uit Squarespace. Ontbreekt het lijstje of is het ouder dan 12 uur, dan wacht de winkel gewoon op Squarespace. In `winkel/` staan kleine versies van heel zware omslagen.

De winkelcode zelf (`moza-v3r-js`) staat niet in de algemene injectie, maar in Squarespace bij de pagina Toko Buku: Page settings → Advanced → Page Header Code Injection. `mz-vroeg-js` (footer) en `mz-fetchcache` (header) houden rekening met deze code: wijzig je de een, test dan ook de ander.

## Omslag Tanda Mata

`winkel/tanda-mata.webp` (500 px, overzicht) en `winkel/tanda-mata-groot.webp` (productpagina) zijn verkleinde versies van de omslag in Squarespace. Verander je de omslag daar, maak dan ook deze twee opnieuw.


Op deze dag: heeft de kennisbank een artikel over het moment, dan linkt de regel daarheen in plaats van naar `/jaartallen`. Dat gaat vanzelf als de volledige naam uit de titel (zoals Johan Manusama) in de titel van het artikel staat. Anders kun je de koppeling vastzetten in `LEES_MOMENT` in `bouw.py`.
