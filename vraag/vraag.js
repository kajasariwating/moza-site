/* Linkpagina: op /instagram de rij covers boven de knoppen (bron: thuis/linkpagina). Uit = dit blok weghalen */
(function () { if (!/^\/instagram\/?$/.test(location.pathname)) return; var s = document.createElement('script'); s.src = 'https://live.moza.nu/linkpagina.js'; s.async = true; document.head.appendChild(s); })();
/* Vraag het MOZA: een zoekbalk voor alles. Typ je een woord, dan krijg je artikelen. Typ je een vraag, dan staat op de
   zoekpagina het antwoord bovenaan en de artikelen eronder. De antwoorden komen van vraag/worker.js.
   Geladen op elke pagina door het blokje mz-vraag-laad in de header-injectie. */
(function () {
  var AAN = true;    // false: alleen te zien met ?vraag=1 achter het adres (blijft aan tot je het tabblad sluit)
  var proef = /[?&]vraag=1/.test(location.search);
  try { if (proef) sessionStorage.setItem('mz-vraag-proef', '1'); else proef = sessionStorage.getItem('mz-vraag-proef') === '1'; } catch (e) {}
  if (window.__mzVraag || !(AAN || proef)) return; window.__mzVraag = 1;
  var API = window.MZ_VRAAG_API || 'https://moza-vraag.frosty-darkness-0a9d.workers.dev';
  var BALK = 'Zoek of stel een vraag';
  var VOORBEELD = ['Wat is pela?', 'Waarom kwamen Molukkers in 1951 naar Nederland?', 'Wat is er binnenkort te doen?'];
  var FOUT = {
    rustig: 'Dat gaat even te snel. Wacht een minuut en stel je vraag opnieuw.',
    dag: 'Je hebt vandaag al veel vragen gesteld. Morgen kun je weer verder.',
    lang: 'Je vraag is te lang. Houd het onder de 300 tekens.',
    storing: 'Het lukt nu niet om een antwoord te maken. Probeer het straks opnieuw of zoek op één woord.'
  };
  var CSS = '.mzv,.mzv-zoek{--i:#1A1E45;--v:#fff;--r:#1A1E45;--s:#FFDD57;--l:#2A339C;--z:#4A4E74;--f:#FBF6EE;font-family:"Hanken Grotesk",system-ui,sans-serif;color:var(--i);box-sizing:border-box}' +
    'html.moza-dark .mzv,html.moza-dark .mzv-zoek{--i:#ECECF1;--v:#23265A;--r:#8F95C9;--s:#8F95C9;--l:#FFDD57;--z:#C5C8E2;--f:#16183A}' +
    '.mzv *{box-sizing:border-box}.mzv{padding:24px;border:2px solid var(--r);background:var(--v);text-align:left}' +
    '.mzv h2.v-h{font:900 clamp(26px,5vw,36px)/1.1 "Hanken Grotesk",system-ui,sans-serif!important;color:var(--i)!important;margin:0 0 8px!important;letter-spacing:-.02em}' +
    '.mzv p{max-width:720px;font-size:18px!important;line-height:1.55!important;color:var(--i)!important;margin:0 0 14px!important}' +
    '.mzv .v-vb{display:flex;flex-wrap:wrap;gap:10px;margin:14px 0 0}.mzv .v-vb button,.mzv .v-oo button{min-height:44px;padding:8px 14px;border:2px solid var(--r);background:var(--v);color:var(--i);font:700 16px/1.25 "Hanken Grotesk",system-ui,sans-serif;text-align:left;cursor:pointer}' +
    '.mzv button:focus-visible,.mzv a:focus-visible,.mzv-zoek:focus-visible{outline:3px solid #EE6AA4;outline-offset:2px}' +
    '.mzv .v-uit{margin-top:24px}.mzv .v-uit:empty{display:none}.mzv .v-vr{font:900 24px/1.2 "Hanken Grotesk",system-ui,sans-serif!important;color:var(--i)!important;margin:0 0 14px!important;overflow-wrap:anywhere}' +
    '.mzv .v-n{display:inline-block;min-width:24px;padding:3px 6px;margin-left:5px;background:#FFDD57;color:#1A1E45!important;font:900 13px/1.2 "Hanken Grotesk",system-ui,sans-serif;text-align:center;text-decoration:none!important}' +
    '.mzv h3{font:900 18px/1.3 "Hanken Grotesk",system-ui,sans-serif!important;color:var(--i)!important;margin:26px 0 10px!important}' +
    '.mzv ol{list-style:none;margin:0!important;padding:0!important;border-top:2px solid var(--r)}.mzv li{margin:0!important;padding:0!important;border-bottom:2px solid var(--r)}.mzv li::before{content:none!important}' +
    '.mzv li a{display:flex;gap:12px;align-items:baseline;padding:13px 2px;color:var(--i)!important;text-decoration:none!important}.mzv li a:hover b{text-decoration:underline}.mzv li .v-n{flex:none;margin:0}.mzv li b{display:block;font:800 17px/1.35 "Hanken Grotesk",system-ui,sans-serif;color:var(--l)}.mzv li small{font-size:15px;color:var(--z)}' +
    '.mzv .v-ai{margin-top:20px!important;font-size:16px!important;color:var(--z)!important}.mzv .v-oo{display:flex;flex-wrap:wrap;align-items:center;gap:10px;margin-top:8px;font-size:16px}' +
    '.mzv .v-kl{margin:18px 0 0!important;font-size:15px!important;color:var(--z)!important}.mzv .v-kl a,.mzv .v-ln{color:var(--l)!important;text-decoration:underline}' +
    '.mzv .v-la{font-weight:800}.mzv .v-la i{display:inline-block;width:10px;height:10px;margin-right:8px;background:#EE6AA4;animation:mzv 1s infinite alternate}@keyframes mzv{to{opacity:.2}}@media(prefers-reduced-motion:reduce){.mzv .v-la i{animation:none}}' +
    '.mzv-zoek{display:flex;align-items:center;justify-content:space-between;gap:14px;width:100%;margin:16px 0 4px;padding:13px 16px;border:2px solid #1A1E45;background:#FFDD57;color:#1A1E45;cursor:pointer;text-align:left;font:500 16px/1.35 "Hanken Grotesk",system-ui,sans-serif}.mzv-zoek b{display:block;font-weight:900;font-size:18px}.mzv-zoek span{overflow-wrap:anywhere}' +
    '.mzv h2::before,.mzv h2::after,.mzv h3::before,.mzv h3::after{content:none!important}.mzv h2,.mzv h3{border:0!important;padding:0!important}.mzv input,.mzv input:focus{outline:0!important;box-shadow:none!important}.mzv{margin:0 0 28px}.mz-search .mzv-zoek{margin:12px 0 4px}@media(max-width:480px){.mzv{padding:18px 16px}.mzv p{font-size:17px!important}.mzv .v-go{padding:0 16px}}' +
    '.mz-search a.mzv-zoek{box-sizing:border-box;text-decoration:none!important;color:#1A1E45!important}.mzv-kop{display:block;margin:14px 0 8px;font:900 16px/1.3 "Hanken Grotesk",system-ui,sans-serif}' +
    '.mz-search a.mzv-vb{display:inline-block;margin:0 8px 8px 0;padding:10px 14px;border:2px solid #1A1E45;background:#FFDD57;color:#1A1E45!important;text-decoration:none!important;font:700 16px/1.25 "Hanken Grotesk",system-ui,sans-serif}.mzv-chips{margin-top:10px!important}' +
    /* de gewone zoekfunctie vindt bij een hele vraag vaak niets; die melding hoort niet onder een antwoord */
    '.mzs-body:has(>.mzv)>.mzs-empty,.mzs-body:has(>.mzv)>.mzs-explore,.mzs-body:has(>.mzv):has(>.mzs-empty:not([hidden]))>.mzs-head{display:none!important}';

  function maak(tag, klas, tekst) { var e = document.createElement(tag); if (klas) e.className = klas; if (tekst != null) e.textContent = tekst; return e; }
  function stijl() { if (!document.getElementById('mz-vraag-css')) { var s = maak('style'); s.id = 'mz-vraag-css'; s.textContent = CSS; document.head.appendChild(s); } }
  function meet(uitkomst) { try { if (window.plausible) plausible('Vraag het MOZA', { props: { uitkomst: uitkomst } }); } catch (e) {} }
  function stuur(pad, d) {
    return fetch(API + pad, { method: 'POST', headers: { 'content-type': 'application/json' }, body: JSON.stringify(d) })
      .then(function (r) { return r.json(); }).catch(function () { return { fout: 'storing' }; });
  }
  function datum(d) { var m = /^(\d{4})-(\d\d)-(\d\d)$/.exec(d || ''); return m ? +m[3] + ' ' + ['januari', 'februari', 'maart', 'april', 'mei', 'juni', 'juli', 'augustus', 'september', 'oktober', 'november', 'december'][m[2] - 1] + ' ' + m[1] : ''; }
  function veiligPad(u) { return /^\/(?!\/)/.test(u || '') ? u : '/'; }

  /* Is dit een vraag? Een vraagteken, of een vraagwoord met nog minstens twee woorden erachter. */
  function isVraag(q) {
    q = String(q || '').trim().toLowerCase(); var w = q.split(/\s+/);
    if (q.length < 8 || w.length < 2) return false;
    if (/\?\s*$/.test(q)) return true;
    return w.length > 2 && /^(wat|wie|waar|waarom|waarvoor|waarvan|waardoor|waarmee|wanneer|hoe|hoeveel|hoelang|welke?|kun|kan|mag|moet|is|zijn|was|waren|heeft|hebben|had|bestaat|klopt|komt|kwamen|leg|vertel|apa|siapa|kenapa|bagaimana)$/.test(w[0]);
  }

  var laatst = '';
  function antwoord(v) {
    v = String(v || '').replace(/\s+/g, ' ').trim().slice(0, 300);
    var body = document.querySelector('.mzs-body'), hero = document.querySelector('.mzs-hero'); if (!hero || v === laatst) return; laatst = v; stijl();
    var oud = document.querySelector('.mzv'); if (oud) oud.remove();
    var uit = maak('section', 'mzv'); uit.setAttribute('aria-label', 'Antwoord van Vraag het MOZA'); uit.setAttribute('aria-live', 'polite');
    if (body) body.insertBefore(uit, body.firstChild); else hero.parentNode.insertBefore(uit, hero.nextSibling);
    uit.appendChild(maak('h2', 'v-h', 'Vraag het MOZA'));
    var l = maak('p', 'v-la'); l.appendChild(maak('i')); l.appendChild(document.createTextNode('MOZA zoekt het antwoord op. Dat duurt ongeveer tien seconden.')); uit.appendChild(l);
    stuur('/vraag', { vraag: v }).then(function (d) { if (v !== laatst) return; l.remove(); toon(d); });

    function lijst(kop, B, nummer) {
      if (!B || !B.length) return; uit.appendChild(maak('h3', '', kop)); var o = maak('ol');
      B.forEach(function (b, i) { var li = maak('li'), a = maak('a'), s = maak('span'); a.href = veiligPad(b.u);
        if (nummer) a.appendChild(maak('span', 'v-n', i + 1)); s.appendChild(maak('b', '', b.t)); s.appendChild(maak('small', '', [b.s, datum(b.d)].filter(Boolean).join(' · '))); a.appendChild(s); li.appendChild(a); o.appendChild(li); });
      uit.appendChild(o);
    }
    function toon(d) {
      if (d.fout || !d.soort) {
        meet('fout');
        // Budget op, uit of te druk: dan is het gewoon de zoekpagina
        if (/^(maand|druk|uit|leeg)$/.test(d.fout)) { uit.remove(); return; }
        uit.appendChild(maak('p', '', FOUT[d.fout] || FOUT.storing)); laatst = ''; return;
      }
      if (d.soort === 'nood') { uit.appendChild(maak('p', '', d.alineas[0].tekst)); return; }
      if (d.soort === 'geen') {
        uit.appendChild(maak('p', '', 'Hier hebben we op MOZA.nu nog geen goed antwoord op. De redactie ziet je vraag en kan er een artikel over maken.'));
        lijst('Misschien helpt dit', d.bronnen); meet('geen antwoord'); return;
      }
      d.alineas.forEach(function (a) { var p = maak('p', '', a.tekst); a.bronnen.forEach(function (n) { var b = d.bronnen[n - 1]; if (!b) return; var x = maak('a', 'v-n', n); x.href = veiligPad(b.u); x.setAttribute('aria-label', 'Bron ' + n + ': ' + b.t); p.appendChild(document.createTextNode(' ')); p.appendChild(x); }); uit.appendChild(p); });
      lijst('Hier komt het vandaan', d.bronnen, true);
      lijst('Meer hierover', d.meer);
      uit.appendChild(maak('p', 'v-ai', 'Dit antwoord is geschreven door AI, met artikelen van MOZA.nu als bron. Er kan een fout in zitten. Lees het artikel als je zeker wilt zijn.'));
      var o = maak('div', 'v-oo'); o.appendChild(maak('span', '', 'Klopt dit?'));
      [['Ja', true], ['Nee', false]].forEach(function (k) { var b = maak('button', '', k[0]); b.type = 'button'; b.addEventListener('click', function () { stuur('/oordeel', { id: d.id, goed: k[1] }); meet(k[1] ? 'goed' : 'klopt niet'); o.textContent = k[1] ? 'Fijn, dank je wel.' : 'Dank je. De redactie kijkt ernaar.'; }); o.appendChild(b); });
      uit.appendChild(o);
      var kl = maak('p', 'v-kl', 'Zet geen privégegevens in je vraag. '), pl = maak('a', '', 'Zo gaan we met je vraag om'); pl.href = '/privacyverklaring'; kl.appendChild(pl); uit.appendChild(kl); meet('antwoord');
    }
  }

  /* De tekst in elke zoekbalk: "Zoek of stel een vraag". De kop wisselt zelf steeds tussen zoekwoorden (footer.html, "Zoek bijvoorbeeld"),
     dus zetten we de tekst terug zodra die verandert. Op telefoon is de balk een knop met een span (.zv-m). */
  function houd(el, zet) {
    zet(); if (el.__mzv) return; el.__mzv = 1;
    new MutationObserver(zet).observe(el, { attributes: true, attributeFilter: ['placeholder'], childList: true, characterData: true, subtree: true });
  }
  function balk() {
    [].forEach.call(document.querySelectorAll('.moza-toko input[name="q"],.mz-search input[name="q"],.mzs-hero .mzs-slot input'), function (i) {
      houd(i, function () { var k = /\s{2}(⌘K|Ctrl K)$/.exec(i.placeholder), n = BALK + (k ? k[0] : ''); if (i.placeholder !== n) i.placeholder = n; }); });
    [].forEach.call(document.querySelectorAll('.zv-m span'), function (s) { houd(s, function () { if (s.textContent !== BALK) s.textContent = BALK; }); });
  }
  function link(x) { return '/search?q=' + encodeURIComponent(x); }

  /* Zoekvak dat over de pagina opent: typ je een vraag, dan staat bovenaan een knop naar het antwoord. Zonder tekst: voorbeeldvragen. */
  function vak(i) {
    var out = document.querySelector('.mz-search .ms-out'); if (!out) return; stijl();
    var q = i.value.trim(), r = document.querySelector('.mz-search .mzv-vak'); if (!r) { r = maak('div', 'mzv-vak'); out.parentNode.insertBefore(r, out); }
    r.textContent = '';
    if (isVraag(q)) { var a = maak('a', 'mzv-zoek'), s = maak('span'); a.href = link(q); s.appendChild(maak('b', '', 'Geef me een antwoord')); s.appendChild(maak('span', '', q.length > 80 ? q.slice(0, 80) + '…' : q)); a.appendChild(s); a.appendChild(maak('b', '', '→')); r.appendChild(a); }
    else if (!q) { r.appendChild(maak('b', 'mzv-kop', 'Stel een vraag')); VOORBEELD.forEach(function (x) { var a = maak('a', 'mzv-vb', x); a.href = link(x); r.appendChild(a); }); }
  }

  function zoekpagina() {
    var n = 0;
    (function kijk() {
      var i = document.querySelector('.mzs-hero .mzs-slot input'); if (!i) { if (++n < 60) setTimeout(kijk, 200); return; }
      stijl();
      var q = ''; try { q = new URLSearchParams(location.search).get('q') || ''; } catch (e) {}
      q = i.value.trim() || q.trim();
      var c = document.querySelector('.mzs-hero .mzs-chips');
      if (c && !isVraag(q)) { var d = maak('div', 'mzs-chips mzv-chips'); d.appendChild(maak('span', '', 'Of stel een vraag')); VOORBEELD.forEach(function (x) { var a = maak('a', '', x); a.href = link(x); d.appendChild(a); }); c.parentNode.insertBefore(d, c.nextSibling); }
      if (isVraag(q)) antwoord(q);
      // Verder typen op de zoekpagina: pas bij Enter gaat er een nieuwe vraag naar de AI
      i.addEventListener('keydown', function (e) { if (e.key === 'Enter' && !e.isComposing && isVraag(i.value)) antwoord(i.value); });
      i.addEventListener('input', function (e) { if (!e.isTrusted || i.value.replace(/\s+/g, ' ').trim() === laatst) return; var o = document.querySelector('.mzv'); if (o) { o.remove(); laatst = ''; } });
    })();
  }

  function start() {
    balk(); [500, 1700, 4000, 8000].forEach(function (ms) { setTimeout(balk, ms); });
    document.addEventListener('focusin', function (e) { balk(); if (e.target.matches && e.target.matches('.mz-search input[name="q"]')) vak(e.target); });
    document.addEventListener('input', function (e) { if (e.target.matches && e.target.matches('.mz-search input[name="q"]')) vak(e.target); });
    if (/^\/search\/?$/.test(location.pathname)) zoekpagina();
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', start); else start();
})();
