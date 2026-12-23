# Vaste pagina's met oude kleuren in eigen paginacode

Geteld op 23-12-2026 in de HTML van de live site (sitemap: alle vaste pagina's, zonder losse artikelen, producten en evenementen; `/uploaden` staat niet in de sitemap maar is meegenomen). Een telling is elke keer dat een oude kleur in de code staat.

**Je hoeft deze pagina's niet met de hand om te zetten:** `omzet.js` rekent ze in de browser om. Deze lijst is voor als we de paginacode later opruimen. De volgorde is mijn inschatting van het belang, niet gemeten bezoek.

## Eerst: de losse blokken die op alle pagina's staan

In de code-injectie van de site staan 55 losse blokken met samen 565 oude kleuren. Wie die ene keer omzet, haalt op elke pagina het meeste werk weg bij `omzet.js`. De grootste:

| Blok | Aantal |
|---|---|
| `mz-podium-status-css` (opmaak) | 40 |
| `mz-koers-css` (opmaak) | 38 |
| `mz-vac-form-css` (opmaak) | 28 |
| `mz-ig-css` (opmaak) | 25 |
| `mz-reacties-css` (opmaak) | 25 |
| `mz-kaart-teaser-css` (opmaak) | 21 |
| `mz-peil-tussenstand-css` (opmaak) | 18 |
| `mz-sw-css` (opmaak) | 18 |
| `mz-kabar-zoek-css` (opmaak) | 17 |
| `mz-knext-css` (opmaak) | 17 |
| `mz-kaja-socials-css` (opmaak) | 16 |
| `mz-jaartallen-compact` (script) | 16 |
| `mzf-festival-css` (opmaak) | 14 |
| `mz-knext-js` (script) | 14 |
| `mz-mega-kicon-js` (script) | 13 |

## Per pagina

| Pagina | Aantal | Waar | Opmerking |
|---|---|---|---|
| / | 212 | opmaak `mzmob-css` 44, opmaak `mzv2-css` 32, script zonder naam 27, opmaak `mzx-css` 20, opmaak `mzhome-desk-css` 18, script `mzx-js` 16, opmaak `mzmob-volg-c` 14, script `mzmob-js` 12, opmaak `mzv3-css` 8, opmaak `mzmob-volg-a` 7, opmaak zonder naam 7, opmaak `mz-agtop-css` 3, opmaak `mzx-rb-css` 2, opmaak `mzv4-css` 2 | Vervalt grotendeels als de nieuwe voorpagina live gaat. |
| /lezen | 15 | opmaak `mz-tag-css` 11, opmaak zonder naam 4 |  |
| /evenementen | 16 | opmaak `mzev-css` 16 |  |
| /kennisbank | 75 | opmaak `mz-kbdeel-css` 31, opmaak `moza-v3k-css` 16, opmaak `mz-vraag-css` 15, opmaak `mz-wl-css` 11, opmaak `mz-terug-css` 2 |  |
| /kaarten | 87 | script `mzk-js` 67, opmaak `mzk-css` 20 |  |
| /store | 63 | opmaak `moza-v3h-css` 23, opmaak `moza-v3r-css` 22, opmaak zonder naam 18 |  |
| /beeldbank | 69 | opmaak `moza-v3v-css` 38, opmaak `moza-v3t-css` 25, opmaak `mz-bb2-css` 6 |  |
| /mena | 30 | opmaak `mz-mtour-css` 30 |  |
| /maandelijks-doneren | 14 | opmaak `mzm-css` 14 |  |
| /over-moza | 13 | opmaak zonder naam 13 |  |
| /contact | 19 | opmaak `mz-contact-css` 19 |  |
| /team | 13 | opmaak zonder naam 13 |  |
| /tip-de-redactie | 55 | opmaak `moza-v3u-css` 55 |  |
| /uploaden | 30 | opmaak `mzu-css` 30 |  |
| /podium | 4 | opmaak zonder naam 4 |  |
| /weten | 23 | opmaak zonder naam 18, opmaak `mz-kb-doelkleur` 5 |  |
| /begrippen | 4 | opmaak zonder naam 4 |  |
| /jaartallen | 16 | opmaak `mz-tijdlijn-css` 16 |  |
| /boekenplank | 13 | script zonder naam 9, opmaak zonder naam 4 | Rood als sieraad op boekruggen, in het script. |
| /nieuws/maluku | 16 | opmaak `mzmal-css` 16 |  |
| /kaarten/aardbevingen | 5 | script `mzm-cfg` 5 | Rood betekent laatste 24 uur, blijft. |
| /kaarten/weer-en-zee | 5 | script `mzm-cfg` 5 | Schaal voor regen, blijft oplopen van licht naar donker. |
| /kaarten/vulkanen | 6 | script `mzm-cfg` 6 | Rood betekent uitbarsting sinds 2000, blijft. |
| /kaarten/bosbranden | 24 | opmaak `mzb-css` 19, script `mzb-js` 5 | Rood betekent laatste 24 uur, blijft. |
| /kaarten/vluchten | 33 | script `mzm-cfg` 33 | Rood is hier een categorie op de kaart, blijft. |
| /kaarten/molukse-wijken | 11 | script `mzm-cfg` 11 |  |
| /kaarten/overtochten-1951 | 30 | script `mzm-cfg-1951` 30 |  |
| /kaarten/grafstatus | 8 | script `mzm-cfg` 8 |  |
| /kaarten/luchtkwaliteit | 3 | script `mzm-cfg` 3 | Schaal met betekenis: het nieuwe geel (redelijk) lijkt te veel op het oranje #FFC94D (matig). Opgelost in correcties.css. |
| /kaarten/regen | 5 | script `mzm-cfg` 5 |  |
| /kaarten/getij | 5 | script `mzm-cfg` 5 |  |
| /kaarten/zeewater | 7 | script `mzm-cfg` 7 |  |
| /kaarten/forten | 7 | script `mzm-cfg` 7 |  |
| /kaarten/rampen | 1 | script `mzm-cfg` 1 |  |
| /onderzoek | 24 | opmaak `mzo-css` 22, opmaak `mzo-m-css` 2 |  |
| /oral-history-scholenproject | 17 | opmaak `mzoh-css` 17 |  |
| /les-molukkers-naar-nederland | 24 | opmaak `mzsm-css` 24 |  |
| /les-mena-ben-manusama | 19 | opmaak `mzles-css` 18, script `mzles-js` 1 |  |
| /spreekbeurt | 19 | opmaak `mz-sb-css` 19 |  |
| /verantwoording | 37 | opmaak `mz-pg-2026` 20, opmaak zonder naam 17 |  |
| /redactiestatuut | 20 | opmaak `mz-rds-css` 20 |  |
| /schrijfwijzer | 20 | opmaak `mz-swp-css` 20 |  |
| /vacatures | 25 | opmaak `mz-werk-css` 25 |  |
| /tiktok | 21 | opmaak `mz-tt-css` 21 |  |
| /nieuw-homepage | 212 | opmaak `mzmob-css` 44, opmaak `mzv2-css` 32, script zonder naam 27, opmaak `mzx-css` 20, opmaak `mzhome-desk-css` 18, script `mzx-js` 16, opmaak `mzmob-volg-c` 14, script `mzmob-js` 12, opmaak `mzv3-css` 8, opmaak `mzmob-volg-a` 7, opmaak zonder naam 7, opmaak `mz-agtop-css` 3, opmaak `mzx-rb-css` 2, opmaak `mzv4-css` 2 | Oude proefpagina, zelfde code als /. |
| /mena/… (15 pagina's) | 30 per pagina | opmaak `mz-mtour-css` 30 | Overal hetzelfde blok. |
| /vacatures-… (5 pagina's) | 25 per pagina | opmaak `mz-werk-css` 25 | Zelfde blok als /vacatures. |

## Geen oude kleuren in eigen code

/advertorial, /bestellen-en-betalen, /bestelling-annuleren, /bezorgen, /de-molukse-wijkcultuur, /disclaimer, /doneer, /euro-en-roepia-omrekenen, /garantie-en-reparatie, /het-gevoel-van-de-molukse-wijk, /instagram, /kaarten/bos-en-ontbossing, /kaarten/koraal, /kaarten/satelliet, /kaarten/talen-molukken, /kaja-sariwating, /klacht-melden, /nijmeegse-4daagse-2023, /organisatie-aanmelden, /organisaties, /peilingen, /podium-insturen, /podium-status, /praat-mee, /privacyverklaring, /reizen, /retourneren-en-herroepingsrecht, /spellen, /spellen/raad-het-dorp, /tahuri-festival, /tanda-mata, /tarieven, /videos, /werken-bij-moza, /wet-op-vaste-boekenprijs.
