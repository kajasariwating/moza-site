# Linkpagina: moza.nu/instagram

De rij covers bovenaan `/instagram` (de link in de bio), met daaronder "Vandaag en sinds gisteren" en de dagpuzzel. De knoppen daaronder (peiling, agenda, pasars, nieuws, Kabar Maluku Live, toppers) staan nog in de Page Header Code Injection van die pagina (`mz-ig-js`).

- `posts.json`: de covers, in volgorde. **Nieuwe post: zet hem bovenaan**, met beeld (staand, 720 x 1280) in `beeld/`. `kleur` in plaats van `beeld` geeft een vlak (geel, roze, mint, blauw). Alleen `<i>` en `<br>` mogen in `titel` en `sticker`. `tot` (JJJJ-MM-DD) haalt een cover vanzelf weg. `video` (mp4 in `beeld/`) speelt vanzelf af zonder geluid.
- `bouw.py`: maakt elk uur `live.moza.nu/linkpagina.js`. De updates en de puzzel komen uit `thuis.js`, dus gelijk aan de voorpagina. De agendacover speelt als een reel (titel, per dag de activiteiten, Wie neem jij mee?) met de actuele `/evenementen`: Nederland, komende 14 dagen, exposities alleen op hun laatste dag. Is er niets, dan valt de cover weg.
- MOZA-panel: de kaart komt uit `MZPOLL.panelCard` (header) en de extra blokken (dossier, vorige uitslag) uit `thuis/script.js`, dus gelijk aan de voorpagina. Verandert de panelvraag, pas dan ook de cover `panel` in `posts.json` aan.
- `script.js` en `stijl.css`: werking en opmaak.
- Geladen door een blokje bovenaan `vraag/vraag.js`, alleen op `/instagram`. Uitzetten: dat blokje weghalen, dan staat de oude pagina er weer.
- Klikken: `MZ.gc('linkpagina-...')`, in Plausible te zien bij het doel Klik.
