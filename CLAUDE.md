# MOZA.nu: regels voor elke sessie

## Code-injectie in Squarespace: zo maak je niets kapot

De code-injectie heeft vijf velden: Header, Footer, Lock Page, **Order Confirmation Page** en **Order Status Page**. In de twee bestelvelden staan de Sendcloud-pakketpuntkaart, de volgcode en de Plausible-meting van bestellingen. Gaan die verloren, dan werkt het bestellen niet goed meer.

1. **Sla nooit op met `POST /api/config/SaveInjectionSettings`.** Die API kent de bestelvelden niet en maakt ze leeg. Dit is al vaker misgegaan.
2. **Sla alleen op via de editor** op `/config/pages/code-injection`:
   - Haal eerst `GET /api/config/GetInjectionSettings` op (met `cache:'no-store'`).
   - Controleer dat de vijf CodeMirror-editors (`document.querySelectorAll('.CodeMirror')`, volgorde: header, footer, lock, orderConfirmation, orderStatus) precies gelijk zijn aan wat de API teruggeeft. Zijn ze dat niet, dan is de pagina nog niet klaar met laden: wacht en controleer opnieuw. Klopt het daarna nog steeds niet, sla dan niet op.
   - Verander alleen de editor die je nodig hebt met `cm.setValue(...)`, wacht 1 seconde en klik op de knop **Save**.
   - Haal daarna `GetInjectionSettings` opnieuw op en controleer dat `orderStatusPage` (~28.000 tekens) en `orderConfirmationPage` (~1.000 tekens) er nog staan.
3. **Leeg of niet?** Beoordeel dat alleen met `GetInjectionSettings`, nooit aan de hand van de editors op het scherm. De bestel-editors laden soms later en lijken dan leeg terwijl de velden op de server vol zijn.
4. Zijn de bestelvelden echt leeg, zet ze dan terug vanuit `bestelpaginas/` (zie de README daar) of vanuit localStorage `mz-gouden-bestelpaginas` in de ingebouwde browser. Ook dat alleen via de editor.

## Grote wijzigingen

De meeste code staat in `bron/header.html` en `bron/footer.html`. Bouw met `python3 bouw.py`, commit en push. Zet daarna in de header-injectie de pin `moza-site@<commit>/dist/header.js` (of footer) op de nieuwe commit, volgens de regels hierboven.

Sinds 21-12-2026 maakt `bouw.py` ook `dist/header.css` (alle opmaak uit de header) en `dist/bundel-*.js` (code die maar op één pagina nodig is). In de header-injectie staat vlak boven het header.js-script een `<link rel="stylesheet" href="…moza-site@<commit>/dist/header.css">`. Zet bij een nieuwe pin **header.css en header.js samen** op dezelfde commit. Voor het inkorten is esbuild nodig: `npm install --prefix tools` (zonder esbuild bouwt bouw.py zonder inkorten).

Kleine losse blokken in de code-injectie (zoals `mz-verborgen-*`, `mz-gc-shim` en `mz-rustig-css`) mogen blijven staan. Laat blokken van anderen ongemoeid.

### Pin altijd een commit van de tak `dist-live` (sinds 25-12-2026)

jsDelivr weigert repositories boven 50 MB (foutmelding 403) en deze is 162 MB. Pin daarom in de injectie geen commit van `main`, maar een commit van de tak `dist-live`. Daar staat alleen de map `dist` in. Na het bouwen, committen en pushen van `main`:

```
T=$(printf '040000 tree %s\tdist\n' $(git rev-parse HEAD:dist) | git mktree)
git fetch origin dist-live
C=$(git commit-tree $T -p FETCH_HEAD -m "dist van $(git rev-parse --short HEAD)")
git push origin $C:refs/heads/dist-live && echo $C
```

Zet `$C` als pin bij header.css en header.js. Controleer eerst dat `https://cdn.jsdelivr.net/gh/kajasariwating/moza-site@$C/dist/header.js` status 200 geeft.

## Feest- en herdenkingsdagen

Blok `mz-feest-js` in `bron/header.html` regelt het logo en de groet per dag. Uitproberen: `?feest=kerst` achter het adres (ook nieuwjaar, moedertaal, idulfitri, pasen, pattimura, iduladha, schepen). Vul elk jaar `MAAN` aan met Idul Fitri en Idul Adha en controleer die data kort van tevoren. "Op deze dag" toont alleen wat precies op vandaag valt; is er niets, dan is er geen regel.

## Nieuwe stijl (sinds 23-12-2026)

Kleuren: blauw #2A339C, geel #FFDD57, roze #EE6AA4, mint #8EE6C4 (alleen voor live en dorpen), ondergrond #FBF6EE, zwart #1A1E45. Uitleg en losse onderdelen staan in `stijl-klaar/README.md`.

- De voorpagina is de pagina "Nieuwe voorpagina" en laadt `https://live.moza.nu/thuis.js` (bron: `thuis/`). De oude pagina "Homepage" bestaat nog.
- Oude infographics en kennisbankcovers worden in de browser gewisseld voor `beeld/2027/<zelfde bestandsnaam>.webp` (blok `mz-beeld2027-js` in `bron/header.html`). In Squarespace staan nog de oude bestanden. Vervang je er daar een, haal de naam dan uit dat blok.

## Productpagina's (sinds 26-12-2026)

De opmaak van `/store/p/…` staat in de Page Header Code Injection van de pagina Toko Buku. `window.mzVroegPD(functie)` draait de blokken zodra de footer in de pagina staat, dus niet pas na alle scripts van Squarespace. Wacht in zo'n blok niet op gegevens voor je iets plaatst: houd de ruimte meteen vrij, anders verspringt de pagina. `mz-vroeg-js` (footer) haalt het wachtscherm weg zodra het kruimelpad er staat.

## Vaste kop op telefoon (sinds 26-12-2026)

`#mz-kop` (logo en gele balk) is `position:fixed`. Het zoekveld en de strook "Vandaag" staan in `#mz-kopz`, met `position:absolute`: ze horen bij de pagina en scrollen vanzelf mee onder de vaste kop door. Laat ze niet met een scrollscript bewegen of inklappen, want op een iPhone loopt dat achter en dan zie je witruimte.

## Begrippen en jaartallen (sinds 26-12-2026)

- `/begrippen` heeft dezelfde opmaak en werking als `/jaartallen`. De code staat in de Page Header Code Injection van die pagina (kopie: `paginas/begrippen.html`). De begrippen staan als gewone tekst op de pagina: Kop 3 met een alinea eronder. Een nieuw begrip verschijnt vanzelf; voor de filterknop zet je het in `ONDERWERP`. De pagina kiest zelf artikelen (`kbzoek.json`), jaartallen en verwante begrippen (`relMaak`); klopt een keuze niet, zet het juiste artikel dan in `BIJ`.
- Een nieuw jaartal hoort op vier plekken: `mz-tijdlijn-full`, `mz-jt-ld` en `mz-tl-static` (Page Header Code Injection van /jaartallen) en `mz-tijdlijn-data` (footer-injectie). De weergave (`mz-jaartallen-compact` en `mz-jaartallen-rust`) staat ook in de footer-injectie.
- De zoeker haalt beide lijsten op via `window.MZNS` (`bron/header.html`). De bewaarde lijst wordt na 5 minuten op de achtergrond ververst.
- Nieuwe gebeurtenis: geef hem ook `lees` mee (een of twee kennisbankartikelen). Zonder `lees` zoekt de pagina zelf, maar alleen als een artikel er zeker bij past.
- Onder elk kennisbankartikel staat het blok `mz-kbns` (`bron/footer.html`) met de onderstreepte begrippen en jaartallen uit dat artikel. `mz-vast` in de footer-injectie zet gewone links naar beide pagina's in de broncode.

## Rustige stijl (sinds 30-12-2026)

Blauw #2A339C als hoofdkleur, crème #FBF6EE als ondergrond, donkerblauw #1A1E45 voor tekst, roze #EE6AA4 alleen voor Doneer en één oproep per pagina. Zachte vlakken: #E4E7FA en #F9C6DC. Geen geel, mint, harde schaduwen of zwarte kaders meer.

- `stijl-klaar/roze/roze.bron.js` rekent alle opmaak om (oude kleuren in de bron mogen dus blijven staan). `extra.css` bepaalt welk blok welke kleur krijgt. `bouw.py` maakt daaruit `dist/roze/`.
- In de header-injectie: bovenaan `<script id="mz-roze-js" src="…@C/dist/roze/roze.js">` en de drie css-links wijzen naar `dist/roze/custom-link.css`, `dist/roze/header.css` en `dist/roze/correcties.css`. Zet die vier en `dist/header.js` samen op dezelfde commit van `dist-live`.
- Terug naar de oude stijl: haal de scriptregel weg en zet de drie links terug naar `stijl-klaar/custom-link.css`, `dist/header.css` en `stijl-klaar/correcties.css`.
- Kleuren met betekenis (kaarten, legenda's, spellen) blijven: gebruik `data-kleur-vast`.

## Plausible-cijfers (sinds 01-01-2027)

Noem cijfers altijd zonder Kaja's eigen bezoek: zet het filter `["is_not","visit:city",["2749290"]]` (Opijnen) in elke query, zoals het segment "Zonder eigen bezoek". Zeg erbij dat het zonder eigen bezoek is.

## Omslag nieuw kennisbankartikel (sinds 01-01-2027)

Elk nieuw kennisbankartikel krijgt standaard een omslag in de vaste stijl (zoals k703 Jakarta): `python3 tools/kb-omslag/maak.py "Titel?" THEMA slug`. Dat maakt `beeld/2027/concepten/<slug>.webp` en `-1080.webp` (commit en push) en een `.png` (niet in git) om als uitgelichte afbeelding in Squarespace te uploaden. Bekijk de png voor je hem gebruikt. THEMA is het thema van het artikel (bijv. Reizen, Geschiedenis, Eten, Taal).

## Beeldstijl voor alles wat je maakt (sinds 01-01-2027)

Kaja wil speelse, platte vormen, zoals het donatieblok "Vriend van MOZA.nu" en haar Badiri-posts: één eenvoudig voorwerp dat het onderwerp verbeeldt (een kalender, een deur, een draagstok, een vliegtuig, een boomstronk), grote ronde vormen, vaak een grondvlak, geen verlopen, geen schaduwen, geen foto-achtige details. Kleuren: blauw #2A339C, crème #FBF6EE, donkerblauw #1A1E45, roze #EE6AA4, zacht roze #F9C6DC, lavendel #E4E7FA. Dit geldt voor covers van rubrieken, infographics, socials en nieuwe onderdelen op de site. Een rubriekcover mag bovenaan een korte zin en een woord hebben; houd de linkeronderhoek rustig, want daar zet de site de kop. Kennisbankartikelen zijn de uitzondering: die houden de oude vaste stijl (blauw vlak met titel, zonder tekening, zie hierboven). Goedgekeurd voorbeeld (1-1-2027): `stijl-klaar/covers/cover-moza-deze-maand-bulan.html/.png`, in de stijl van Kaja's Badiri-posts: vol gekleurd vlak, één krachtig beeld met betekenis dat de horizon raakt, bovenaan een korte zin in Hanken Grotesk 800 en een Moluks Maleis woord met uitleg (controleer het woord in de woordenlijst). Te wit, te simpel of een cliché (kalender) vindt ze lelijk: wees origineel. Laat een nieuwe tekening eerst aan Kaja zien.

## Teksten voor lezers (sinds 02-01-2027)

Noem naar lezers nooit hoeveel kennisbankartikelen er in korte tijd bijkwamen (zoals "242 nieuwe artikelen"): daar schrikken mensen van. Schrijf "veel nieuwe vragen met een helder antwoord" of noem één of twee artikelen.

## Vaste huisstijl: hard, fel, uitgesproken (sinds 02-01-2027)

Kaja wil dit overal zonder het steeds te zeggen. Voorbeeld: het blok "Begrippen uit dit artikel" (`mz-kbns`): een vol blauw vlak (#2A339C), witte tekst, een kop in dikke letters, witte knoppen met blauwe tekst en roze (#EE6AA4) voor de actieve of belangrijkste knop. Geen bleke vlakken meer (#E4E7FA, #F9C6DC of wit als blokkleur), geen kleine grijze labels: maak er een echt kopje van. Dit gaat vóór de "Rustige stijl" hierboven. Geldt voor de site, de voorpagina, het dashboard, covers, flyers en socials. Check altijd dag- en nachtmodus en telefoon.

## Dossierpagina's bewerken (Fluid Engine-codeblok)

De dossierpagina's (zoals /erkenning, kopie in `tools/erkenning-dossier.html`) zijn één codeblok op een gewone pagina. Lezen kan met `GET /api/pages/by-collection-ids?collectionIds=<collectionId>` (pad: `sections[0].fluidEngineContext.gridContents[0].content.value.value.html`). Opslaan gaat via de editor: open de pagina in /config/pages, klik Edit, dubbelklik het blok, zoek de CodeMirror 6-view (eigenschap met `.state` en `.dispatch` op `.cm-content`), controleer dat de inhoud gelijk is aan wat de API gaf, vervang met `view.dispatch({changes:{from:0,to:view.state.doc.length,insert:nieuw}})`, druk Escape en klik Save. Controleer daarna opnieuw met de API en werk de kopie in de repo bij.
