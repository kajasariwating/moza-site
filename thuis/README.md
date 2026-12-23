# Nieuwe voorpagina (testversie)

`bouw.py` maakt elk uur (workflow `dorp.yml`) het bestand `live.moza.nu/thuis.js`. Daarin zit de hele inhoud van de nieuwe voorpagina: tekst, opmaak en links, vooraf ingevuld met het nieuwste nieuws, de agenda, meest gelezen, boeken, een foto en het woord van de dag. De telefoon haalt dus één klein bestand op.

De testpagina in Squarespace is verborgen (niet gelinkt, noindex). In de header-injectie van díe pagina staat alleen:

    <meta name="robots" content="noindex,nofollow">
    <script id="mz-thuis-js" src="https://live.moza.nu/thuis.js"></script>

Het script doet alleen iets op de paden in `PADEN` (thuis.js in sjabloon.js). De echte voorpagina verandert dus niet.

Lokaal: `python3 thuis/bouw.py --uit _site` en daarna `python3 thuis/test.py`.
