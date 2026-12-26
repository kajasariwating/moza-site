# Nieuwe voorpagina (testversie)

`bouw.py` maakt elk uur (workflow `dorp.yml`) het bestand `live.moza.nu/thuis.js`. Daarin zit de hele inhoud van de nieuwe voorpagina: tekst, opmaak en links, vooraf ingevuld met het nieuwste nieuws, de agenda, meest gelezen, boeken, een foto en het woord van de dag. De telefoon haalt dus één klein bestand op.

De testpagina in Squarespace is verborgen (niet gelinkt, noindex). In de header-injectie van díe pagina staat alleen:

    <meta name="robots" content="noindex,nofollow">
    <script id="mz-thuis-js" src="https://live.moza.nu/thuis.js"></script>

Het script doet alleen iets op de paden in `PADEN` (thuis.js in sjabloon.js). De echte voorpagina verandert dus niet.

Lokaal: `python3 thuis/bouw.py --uit _site` en daarna `python3 thuis/test.py`.

## Kleurproef
De testpagina gebruikt het palet "Sticker met geel" (`PALET` in bouw.py). `script.js` kleurt kop, menu en footer van de site alleen op deze pagina mee om. Kiest MOZA het palet voor de hele site, zet het dan in de bron en in Ontwerp → Aangepaste CSS (daar staan ook .moza-toko en .moza-theme) en haal het omkleuren uit `script.js`.

## Winkel: lijst-winkel.json

`winkel.py` maakt elk uur `live.moza.nu/lijst-winkel.json`: alle producten van de Toko Buku met titel, foto, prijs en voorraad (18 kB ingepakt in plaats van 165 kB). Het blok `moza-v3r-js` in de header-injectie bouwt `/store` daar meteen mee op en haalt na het laden de actuele prijzen en voorraad uit Squarespace. Ontbreekt het lijstje of is het ouder dan 12 uur, dan wacht de winkel gewoon op Squarespace. In `winkel/` staan kleine versies van heel zware omslagen.

De winkelcode zelf (`moza-v3r-js`) staat niet in de algemene injectie, maar in Squarespace bij de pagina Toko Buku: Page settings → Advanced → Page Header Code Injection. `mz-vroeg-js` (footer) en `mz-fetchcache` (header) houden rekening met deze code: wijzig je de een, test dan ook de ander.

## Omslag Tanda Mata

`winkel/tanda-mata.webp` (500 px, overzicht) en `winkel/tanda-mata-groot.webp` (productpagina) zijn verkleinde versies van de omslag in Squarespace. Verander je de omslag daar, maak dan ook deze twee opnieuw.
