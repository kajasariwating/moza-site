# live.moza.nu

Een pagina per dorp op de Molukken (2.420 dorpen): brand, weer, lucht, zee, aardbevingen, bos en nieuws, in gewone taal.

## Hoe het werkt
- `bouw.py` maakt de hele site in `_site/`: een pagina per dorp, per eilandgroep, een zoekpagina, `zoek.json` en `sitemap.xml`.
- `data.py` haalt de gegevens op. Faalt een bron, dan valt dat blok weg en blijft de rest staan.
- `taal.py` bevat alle vertaalregels van data naar gewone taal. Grenzen aanpassen? Alleen hier.
- `static/dorp.css` is de vormgeving (MOZA-huisstijl, licht en nacht).
- `og.py` maakt de deelbeelden (og:image) per pagina, zoals "Ema of Ambon" in het zoekveld. Ze staan in de cache en worden alleen opnieuw gemaakt als `og.py` of de lettertypen in `static/fonts/` veranderen.
- De workflow `.github/workflows/dorp.yml` bouwt elk uur en zet de site op GitHub Pages.
  Brand en bevingen worden elk uur opgehaald, weer, lucht en zee elke 3 uur, nieuws elke 6 uur.

## Vaste gegevens (`gegevens/`)
- `plaatsen.json`: waar de huizen van elk dorp staan (OpenStreetMap). Zonder dit meten we vanaf het midden van de dorpsgrond.
- `bos.json`: bos in 2000 en verlies per jaar per dorp (Global Forest Change, Universiteit van Maryland).
- Beide maak je met de workflow "live.moza.nu vaste gegevens" (handmatig starten in GitHub → Actions).

## Bronnen
- Grenzen en namen: `kaarten/atlas-maluku` (wilayah_boundaries, MIT).
- Brand: NASA FIRMS (VIIRS) via NASA GIBS.
- Weer, lucht (fijnstof) en zee: Open-Meteo.
- Aardbevingen: USGS. De gevoelde kracht is een schatting (zie `taal.py`).
- Bos: Hansen et al., Global Forest Change.
- Nieuws: moza.nu/lezen.
- Foto's: de beeldbank van moza.nu. Afspraak: de **eerste tag** van een foto is het dorp waar hij gemaakt is (bijvoorbeeld Porto, Saparua, Lease-eilanden, Kerk). Heeft een dorpsnaam meer dorpen, dan moet de streek (eiland of kecamatan) ook in de tags of de titel staan. Verborgen foto's komen niet op de dorpspagina. Foto's die 'niet beschikbaar' zijn (geen licentie te koop) wel.

## Gele balk op moza.nu
`balk.py` maakt elk uur `balk.json`: het nieuwste grote stuk op /lezen en het laatste uit een dorp (grote brand, voelbare aardbeving of nieuws). Het blok `mz-tip-js` in de footer-injectie van Squarespace leest dit. Hitte die op 4 of meer dagen op dezelfde plek zit (vulkaan, smelterij) telt niet als brand.

## Lokaal testen
```
pip install shapely mapbox-vector-tile pillow
python3 dorp/bouw.py --uit _site --alleen ullath,aboru
```
