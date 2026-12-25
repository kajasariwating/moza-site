# Gele balk onder het menu
Deze twee bestanden staan letterlijk in de footer-injectie van Squarespace: `gele-balk.js` als `<script id="mz-tip-js">` en `gele-balk.css` achteraan in `<style id="mz-tip-css">`. Pas je hier iets aan, zet het dan ook daar (via de editor, zie CLAUDE.md). De inhoud van Nieuws en Live komt uit `dorp/balk.py`.

Vluchten: de balk leest ook `https://moza-vluchten.frosty-darkness-0a9d.workers.dev/dag` (code: `kaarten/vluchtstatus/worker.js`). Bij veel uitval gaat `data/vluchten-melding.json` voor. Dezelfde balkcode laadt `nieuw/vlucht.js` op de voorpagina, /reizen, /kaarten/vluchten en de kennisbankartikelen in `VK`.
