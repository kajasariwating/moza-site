# Overstap: code die in Squarespace zelf staat

| Bestand | Waarvoor |
|---|---|
| `omzet.js` | Rekent oude kleuren in losse paginacode om. Gemaakt uit `omzet.bron.js` met `python3 stijl-klaar/bouw-omzet.py`. |
| `custom-link.css` | De aangepaste CSS van Squarespace in de nieuwe kleuren, als gewone CSS voor een `<link>`. |
| `custom.css` | Dezelfde regels, zo geschreven dat je ze in de Less-editor van Squarespace kunt plakken. |
| `correcties.css` | Kleine aanvullingen op leesbaarheid, per pagina. |
| `PAGINAS.md` | Welke pagina's nog oude kleuren in eigen code hebben. |

`custom.css` en `custom-link.css` komen uit `python3 stijl-klaar/maak-custom.py <opgehaalde custom.css>`. Is de aangepaste CSS na 23-12-2026 gewijzigd, haal hem dan opnieuw op en draai dit nog eens.

## Volgorde in de header-injectie
1. Helemaal bovenaan: `<link rel="stylesheet" href="…moza-site@<commit>/stijl-klaar/custom-link.css">`
2. Direct daarna: `<script>` met de inhoud van `omzet.js` in de tekst zelf. Niet als los bestand met src: dan zien lezers soms eerst de oude kleuren.
3. De rest van de injectie, met de nieuwe pin voor header.css en header.js.
4. Helemaal onderaan: `<link rel="stylesheet" href="…moza-site@<commit>/stijl-klaar/correcties.css">`

Zo gaat alles in een keer over en zet je het met een keer opslaan ook weer terug. `omzet.js` kan de aangepaste CSS niet zelf omrekenen: de browser mag dat bestand van static1.squarespace.com niet lezen. Daarom stap 1.

## Later: aangepaste CSS echt vervangen
Daarna kan de link uit stap 1 weg. Risico's:
- De editor gebruikt een oude Less-versie (1.3.3). Die rekent zelf met `/`, `calc()`, `min()` en `max()` en maakt van `1fr` het ongeldige `1 fr`. In `custom.css` staan zulke waarden daarom als `~"..."`. Plak dus nooit `custom-link.css` in de editor.
- `custom.css` is gemaakt uit de uitvoer, niet uit de bron. Opmerkingen en variabelen uit de editor zijn weg. Bewaar eerst een kopie van wat er staat.
- Getest met less.js 1.3.3 op de server, niet in de editor zelf. Of de editor een limiet heeft voor 230.000 tekens is niet bekend.
