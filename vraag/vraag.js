/* Vraag het MOZA: vraag en antwoord op de voorpagina (plek: [data-mz-vraag] uit thuis/bouw.py) en op de zoekpagina.
   Het antwoord verschijnt ter plekke. De antwoorden komen van vraag/worker.js. */
(function () {
  var AAN = false;   // false: alleen te zien met ?vraag=1 achter het adres
  if (window.__mzVraag || !(AAN || /[?&]vraag=1/.test(location.search))) return; window.__mzVraag = 1;
  var API = window.MZ_VRAAG_API || 'https://moza-vraag.frosty-darkness-0a9d.workers.dev';
  var VOORBEELD = ['Wat is pela?', 'Waarom kwamen Molukkers in 1951 naar Nederland?', 'Wat is er binnenkort te doen?'];
  var FOUT = {
    rustig: 'Dat gaat even te snel. Wacht een minuut en probeer het opnieuw.',
    dag: 'Je hebt vandaag al veel vragen gesteld. Morgen kun je weer verder.',
    druk: 'Er zijn vandaag heel veel vragen gesteld. Probeer het morgen opnieuw.',
    maand: 'Het budget voor AI-antwoorden is voor deze maand op. Zoeken op MOZA.nu werkt gewoon.',
    lang: 'Je vraag is te lang. Houd het onder de 300 tekens.', leeg: 'Typ eerst een vraag.',
    uit: 'Vraag het MOZA staat nu even uit. Zoeken op MOZA.nu werkt gewoon.',
    storing: 'Het lukt nu niet om een antwoord te maken. Probeer het later opnieuw.'
  };
  var CSS = '.mzv,.mzv-zoek{--i:#1A1E45;--v:#fff;--r:#1A1E45;--s:#FFDD57;--l:#2A339C;--z:#4A4E74;--f:#FBF6EE;font-family:"Hanken Grotesk",system-ui,sans-serif;color:var(--i);box-sizing:border-box}' +
    'html.moza-dark .mzv,html.moza-dark .mzv-zoek{--i:#ECECF1;--v:#23265A;--r:#8F95C9;--s:#8F95C9;--l:#FFDD57;--z:#C5C8E2;--f:#16183A}' +
    '.mzv *{box-sizing:border-box}.mzv{padding:24px;border:2px solid var(--r);background:var(--v);text-align:left}' +
    '.mzv h2.v-h{font:900 clamp(26px,5vw,36px)/1.1 "Hanken Grotesk",system-ui,sans-serif!important;color:var(--i)!important;margin:0 0 8px!important;letter-spacing:-.02em}' +
    '.mzv p{max-width:720px;font-size:18px!important;line-height:1.55!important;color:var(--i)!important;margin:0 0 14px!important}' +
    '.mzv form{display:flex;margin:16px 0 0;border:2px solid var(--r);background:var(--f)}' +
    '.mzv input{flex:1 1 auto;width:100%;min-width:0;height:54px;padding:0 14px;border:0!important;margin:0;background:transparent!important;color:var(--i)!important;font:500 18px/1.3 "Hanken Grotesk",system-ui,sans-serif;outline:0;border-radius:0;-webkit-appearance:none}' +
    '.mzv input::placeholder{color:var(--z);opacity:1}.mzv form:focus-within{outline:3px solid #EE6AA4;outline-offset:2px}' +
    '.mzv .v-go{flex:none;min-height:54px;padding:0 22px;border:0;border-left:2px solid var(--r);background:#FFDD57;color:#1A1E45;font:900 17px/1 "Hanken Grotesk",system-ui,sans-serif;cursor:pointer}.mzv .v-go[disabled]{opacity:.55;cursor:default}' +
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
    '.mzv h2::before,.mzv h2::after,.mzv h3::before,.mzv h3::after{content:none!important}.mzv h2,.mzv h3{border:0!important;padding:0!important}.mzv input,.mzv input:focus{outline:0!important;box-shadow:none!important}.mzv-in-zoek{margin:16px 0 4px}.mzv-in-zoek>.v-in{display:none}@media(max-width:480px){.mzv{padding:18px 16px}.mzv p{font-size:17px!important}.mzv .v-go{padding:0 16px}}';

  function maak(tag, klas, tekst) { var e = document.createElement(tag); if (klas) e.className = klas; if (tekst != null) e.textContent = tekst; return e; }
  function stijl() { if (!document.getElementById('mz-vraag-css')) { var s = maak('style'); s.id = 'mz-vraag-css'; s.textContent = CSS; document.head.appendChild(s); } }
  function meet(uitkomst) { try { if (window.plausible) plausible('Vraag het MOZA', { props: { uitkomst: uitkomst } }); } catch (e) {} }
  function stuur(pad, d) {
    return fetch(API + pad, { method: 'POST', headers: { 'content-type': 'application/json' }, body: JSON.stringify(d) })
      .then(function (r) { return r.json(); }).catch(function () { return { fout: 'storing' }; });
  }
  function datum(d) { var m = /^(\d{4})-(\d\d)-(\d\d)$/.exec(d || ''); return m ? +m[3] + ' ' + ['januari', 'februari', 'maart', 'april', 'mei', 'juni', 'juli', 'augustus', 'september', 'oktober', 'november', 'december'][m[2] - 1] + ' ' + m[1] : ''; }
  function veiligPad(u) { return /^\/(?!\/)/.test(u || '') ? u : '/'; }

  function module(doel, eerste) {
    if (doel.dataset.klaar) return; doel.dataset.klaar = 1; stijl(); doel.classList.add('mzv');
    doel.innerHTML = '<h2 class="v-h">Vraag het MOZA</h2>' +
      '<p class="v-in">Stel een vraag over Molukkers, de Molukken of wat er te doen is. AI schrijft een kort antwoord uit de artikelen van MOZA.nu, met de bronnen erbij.</p>' +
      '<form><input type="text" maxlength="300" autocomplete="off" enterkeyhint="send" aria-label="Je vraag" placeholder="Typ je vraag"><button class="v-go" type="submit">Vraag</button></form>' +
      '<div class="v-vb"></div><div class="v-uit" aria-live="polite"></div>' +
      '<p class="v-kl">Zet geen privégegevens in je vraag. <a href="/privacyverklaring">Zo gaan we met je vraag om</a></p>';
    var f = doel.querySelector('form'), t = f.querySelector('input'), go = f.querySelector('.v-go'), uit = doel.querySelector('.v-uit'), vb = doel.querySelector('.v-vb'), bezig = false;
    function vraag(v) {
      v = String(v || '').replace(/\s+/g, ' ').trim(); if (bezig) return;
      if (v.length < 3) { t.focus(); return; }
      bezig = true; go.disabled = true; t.value = v; vb.style.display = 'none'; uit.textContent = '';
      uit.appendChild(maak('h3', 'v-vr', v)); var l = maak('p', 'v-la'); l.appendChild(maak('i')); l.appendChild(document.createTextNode('MOZA zoekt het op…')); uit.appendChild(l);
      stuur('/vraag', { vraag: v }).then(function (d) { bezig = false; go.disabled = false; l.remove(); toon(d, v); });
    }
    function lijst(kop, B, nummer) {
      if (!B || !B.length) return; uit.appendChild(maak('h3', '', kop)); var o = maak('ol');
      B.forEach(function (b, i) { var li = maak('li'), a = maak('a'), s = maak('span'); a.href = veiligPad(b.u);
        if (nummer) a.appendChild(maak('span', 'v-n', i + 1)); s.appendChild(maak('b', '', b.t)); s.appendChild(maak('small', '', [b.s, datum(b.d)].filter(Boolean).join(' · '))); a.appendChild(s); li.appendChild(a); o.appendChild(li); });
      uit.appendChild(o);
    }
    function toon(d, v) {
      if (d.fout || !d.soort) {
        uit.appendChild(maak('p', '', FOUT[d.fout] || FOUT.storing));
        var z = maak('a', 'v-ln', 'Zoek op MOZA.nu'); z.href = '/search?q=' + encodeURIComponent(v); uit.appendChild(z); meet('fout'); return;
      }
      if (d.soort === 'nood') { uit.appendChild(maak('p', '', d.alineas[0].tekst)); return; }
      if (d.soort === 'geen') {
        uit.appendChild(maak('p', '', 'Hier hebben we op MOZA.nu nog geen goed antwoord op. De redactie ziet je vraag en kan er een artikel over maken.'));
        lijst('Misschien helpt dit', d.bronnen); meet('geen antwoord'); return;
      }
      d.alineas.forEach(function (a) { var p = maak('p', '', a.tekst); a.bronnen.forEach(function (n) { var b = d.bronnen[n - 1]; if (!b) return; var x = maak('a', 'v-n', n); x.href = veiligPad(b.u); x.setAttribute('aria-label', 'Bron ' + n + ': ' + b.t); p.appendChild(document.createTextNode(' ')); p.appendChild(x); }); uit.appendChild(p); });
      lijst('Hier komt het vandaan', d.bronnen, true);
      uit.appendChild(maak('p', 'v-ai', 'Dit antwoord is geschreven door AI, met artikelen van MOZA.nu als bron. Er kan een fout in zitten. Lees het artikel als je zeker wilt zijn.'));
      var o = maak('div', 'v-oo'); o.appendChild(maak('span', '', 'Klopt dit?'));
      [['Ja', true], ['Nee', false]].forEach(function (k) { var b = maak('button', '', k[0]); b.type = 'button'; b.addEventListener('click', function () { stuur('/oordeel', { id: d.id, goed: k[1] }); meet(k[1] ? 'goed' : 'klopt niet'); o.textContent = k[1] ? 'Fijn, dank je wel.' : 'Dank je. De redactie kijkt ernaar.'; }); o.appendChild(b); });
      uit.appendChild(o); meet('antwoord');
    }
    VOORBEELD.forEach(function (x) { var b = maak('button', '', x); b.type = 'button'; b.addEventListener('click', function () { vraag(x); }); vb.appendChild(b); });
    f.addEventListener('submit', function (e) { e.preventDefault(); vraag(t.value); });
    if (eerste) vraag(eerste);
  }

  function opZoeken() {
    var h = document.querySelector('.mzs-hero .mzs-slot'); if (!h) return false; if (document.querySelector('.mzv-zoek,.mzv')) return true; stijl();
    var b = maak('button', 'mzv-zoek'), s = maak('span'), r = maak('span'); b.type = 'button'; s.appendChild(maak('b', '', 'Liever meteen een antwoord?')); s.appendChild(r); b.appendChild(s); b.appendChild(maak('b', '', '→'));
    function term() { var i = document.querySelector('.mzs-hero .mzs-slot input'); return ((i && i.value) || '').trim().slice(0, 300); }
    function tekst() { var q = term(); r.textContent = q ? 'Vraag het MOZA: ' + (q.length > 60 ? q.slice(0, 60) + '…' : q) : 'Vraag het MOZA.'; }
    // Pas na een klik gaat er een vraag naar de AI. Gewoon zoeken kost dus niets.
    b.addEventListener('click', function () { document.removeEventListener('input', tekst); var d = maak('div', 'mzv-in-zoek'), q = term(); b.replaceWith(d); module(d, q.length > 2 ? q : ''); d.querySelector('input').focus({ preventScroll: true }); });
    document.addEventListener('input', tekst); tekst(); setTimeout(tekst, 1500); h.parentNode.insertBefore(b, h.nextSibling); return true;
  }

  function start() {
    var n = 0, zoeken = /^\/search\/?$/.test(location.pathname);
    (function kijk() { var d = document.querySelector('[data-mz-vraag]'); if (d) return module(d); if (zoeken && opZoeken()) return; if (++n < 40) setTimeout(kijk, 250); })();
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', start); else start();
})();
