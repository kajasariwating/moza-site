# Nieuwe stijl moza.nu: afspraken voor iedereen die meewerkt (23-12-2026)

MOZA.nu gaat in een keer over op het palet "Sticker met geel". Alles wordt **achter de schermen** klaargezet op branch `nieuwe-stijl`. Lezers mogen nu nog niets merken.

## Palet
| Rol | Oud | Nieuw |
|---|---|---|
| Blauw | #1F3BD1 | #2A339C |
| Geel | #E9F25A | #FFDD57 |
| Roze | #FF7AB6 | #EE6AA4 |
| Mint | #8EE6C4 | #8EE6C4, alleen voor wat live is en voor dorpen, altijd met donkere tekst |
| Ondergrond | #F4F2EC | #FBF6EE |
| Zwart (tekst, randen) | #111 | #1A1E45 |
| Lichtblauw | #C9D3FF e.a. | #B9C3F5 / #D9DCF5 |
Donker: achtergrond #16183A, vlakken #23265A, links en blauwe tekst #F9C6DC, randen #8F95C9.
Geen rood (#FF4D2E) als sieraad: vervang door roze #EE6AA4. Betekeniskleuren in kaarten (hitte, bos, kracht van een beving, waarschuwing) mogen blijven als ze iets betekenen.
Letters, kaders en harde schaduwen blijven gelijk. Alleen kleur verandert, geen nieuwe vormgeving en geen tekstwijzigingen.

## Leesbaarheid (belangrijkste controle)
- Gele tekst nooit op wit of creme. Wit nooit op geel, roze of mint. Blauwe tekst nooit op donker.
- Gewone tekst minstens 4,5:1 contrast, grote tekst 3:1. Controleer licht en donker, en hover.
- Knoppen mogen bij hover niet wegvallen tegen hun achtergrond.

## Gereedschap
- `python3 tools/stijl/omzetten.py <bestanden>` zet oude kleuren om (is al gedraaid op bron, dorp, nieuw, spellen, woord, deel, bestelpaginas, kaarten, kaartcover, social).
- `python3 bouw.py` bouwt dist/ uit bron/.
- `python3 tools/stijl/bekijk.py /pad [w390|w1360] [dark] [uit.png] [vol] [js="..."]` toont een echte pagina met de nieuwe code en somt oude kleuren op die nog in beeld zijn. Bekijk de PNG altijd zelf met Read.

## Regels
- Werk in je eigen worktree: `git -C /home/claude/stijl worktree add /home/claude/w-<naam> -b stijl-<naam> nieuwe-stijl`, daarna `ln -s /home/claude/moza-site/tools/node_modules /home/claude/w-<naam>/tools/node_modules`. Commit daar (auteur: `git -c user.name="$(git log -1 --format=%an)" -c user.email="$(git log -1 --format=%ae)" commit`). **Niet pushen, niets naar main, dist/ niet committen** (die bouwt de hoofdsessie).
- Raak alleen je eigen bestanden aan. Zie je iets in het deel van een ander, zet het in je verslag.
- **Gebruik de browser van de gebruiker niet** en log nergens in. Wijzig niets in Squarespace. Verstuur geen formulieren of mails.
- De server heeft twee kernen en moza.nu blokkeert bij veel verzoeken (429). Test via bekijk.py (die wacht vanzelf op zijn beurt), nooit rechtstreeks met een lus van curl. Timeout per opdracht ruim nemen (bijvoorbeeld 180 s).
- Zelf geen hulpagenten starten.
- Eindverslag in het Nederlands, kort: wat is aangepast (bestand, wat), wat getest is (pagina's, licht/donker, telefoon/computer), wat nog niet goed is.
