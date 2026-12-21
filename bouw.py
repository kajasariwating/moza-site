"""Bouwt dist/header.js en dist/footer.js uit bron/header.html en bron/footer.html.
Elk bestand zet de oorspronkelijke code-injectie terug op precies dezelfde plek,
in dezelfde volgorde, met elk script als los script (zoals in de injectie)."""
import json, re, pathlib

LOADER = """/* MOZA %(naam)s — gebouwd uit bron/%(naam)s.html. Niet hier bewerken. */
(function(){var cs=document.currentScript,p=cs.parentNode,t=document.createElement('template');
t.innerHTML=%(html)s;
[].slice.call(t.content.childNodes).forEach(function(n){
 if(n.nodeName==='SCRIPT'){var s=document.createElement('script');
  for(var i=0;i<n.attributes.length;i++){s.setAttribute(n.attributes[i].name,n.attributes[i].value);}
  s.text=n.textContent;p.insertBefore(s,cs);}
 else{p.insertBefore(n,cs);}});%(extra)s})();
"""

# Testschakelaar (haalt altijd de nieuwste testversie van main, max. 5 minuten oud in de browser): ?nieuw=1 zet de nieuwe vormgeving aan (onthouden in deze browser), ?nieuw=0 zet hem uit.
SCHAKELAAR = r"""
/* Live voor iedereen: menubalk onderin, rubriekkop en voorpagina (vaste versie). De css staat er direct in, zodat niets eerst in de oude vorm verschijnt. */
try{(function(){var B='https://cdn.jsdelivr.net/gh/kajasariwating/moza-site@__SHA__/nieuw/',d=document,H=d.documentElement,P=location.pathname.replace(/\/+$/,'')||'/';
 H.classList.add('mz-balk');
 if(P==='/'){H.classList.add('mz-home');if(!/[?&]nieuw=1/.test(location.search)&&localStorage.getItem('mzNieuw')!=='1')H.classList.add('mz-lw')}
 var st=d.createElement('style');st.id='mz-live-css';st.textContent=__CSS__;d.head.appendChild(st);
 var j=d.createElement('script');j.src=B+'balk.js';j.async=true;d.head.appendChild(j);
 var j2=d.createElement('script');j2.src=B+'live.js';j2.async=true;d.head.appendChild(j2);})()}catch(e){}
try{var q=location.search,ls=window.localStorage;
 if(/[?&]nieuw=1(&|$)/.test(q))ls.setItem('mzNieuw','1');
 if(/[?&]nieuw=0(&|$)/.test(q))ls.removeItem('mzNieuw');
 if(ls.getItem('mzNieuw')==='1'){
  document.documentElement.classList.add('mz-nieuw','mz-laden');setTimeout(function(){document.documentElement.classList.remove('mz-laden')},3000);
  /* Laad de nieuwste commit (niet @main: dat houdt jsDelivr uren vast). Commit 5 minuten onthouden. */
  var laad=function(sha){var B='https://cdn.jsdelivr.net/gh/kajasariwating/moza-site@'+sha+'/nieuw/';
   var l=document.createElement('link');l.rel='stylesheet';l.href=B+'nieuw.css';l.onload=l.onerror=function(){document.documentElement.classList.remove('mz-laden')};document.head.appendChild(l);
   var j=document.createElement('script');j.src=B+'nieuw.js';j.async=true;document.head.appendChild(j);};
  var c=(ls.getItem('mzNieuwSha')||'').split('|');
  if(c[0]&&Date.now()-(+c[1]||0)<300000)laad(c[0]);
  else fetch('https://api.github.com/repos/kajasariwating/moza-site/commits/main',{headers:{Accept:'application/vnd.github.sha'}})
   .then(function(r){if(!r.ok)throw 0;return r.text()})
   .then(function(t){t=t.trim();if(!/^[0-9a-f]{40}$/.test(t))throw 0;ls.setItem('mzNieuwSha',t+'|'+Date.now());laad(t)})
   .catch(function(){laad(c[0]||'main')});}}catch(e){}
"""

# Deze stukken blijven als echte HTML in de injectie staan (zoekmachines en lettertypes).
HOUD = [r'<meta name="google-site-verification"[^>]*>', r'<script type="application/ld\+json"[^>]*>.*?</script>',
        r'<link rel="preconnect" href="https://fonts\.googleapis\.com">', r'<link[^>]*fonts\.googleapis\.com/css2[^>]*>']

def js_string(s):
    return json.dumps(s, ensure_ascii=False).replace('</', '<\\/').replace('\u2028', '\\u2028').replace('\u2029', '\\u2029')


import subprocess, os, sys

BLOK = re.compile(r'<(script|style)(\b[^>]*)>(.*?)</\1>', re.S)
JS_TYPES = ('', 'text/javascript', 'application/javascript', 'module')

def inkorten(html, label):
    """Kort script- en style-blokken in met esbuild (tools/minify.cjs). Zonder node/esbuild: ongewijzigd."""
    if os.environ.get('MZ_NIET_INKORTEN'):
        return html
    if not pathlib.Path('tools/node_modules/esbuild').exists():
        print('  LET OP: esbuild ontbreekt (npm install --prefix tools); dist wordt niet ingekort', file=sys.stderr)
        return html
    delen, werk = [], []
    for m in BLOK.finditer(html):
        tag, attr, body = m.group(1), m.group(2), m.group(3)
        tm = re.search(r'type\s*=\s*["\']([^"\']*)', attr)
        typ = (tm.group(1).strip().lower() if tm else '')
        if (tag == 'script' and (typ not in JS_TYPES or re.search(r'\bsrc\s*=', attr))) or not body.strip():
            continue
        werk.append((m.start(3), m.end(3), 'css' if tag == 'style' else 'js', body))
    r = subprocess.run(['node', 'tools/minify.cjs'], input=json.dumps([{'t': t, 'c': c} for _, _, t, c in werk]),
                       capture_output=True, text=True, check=True)
    res = json.loads(r.stdout)
    uit, pos, fout = [], 0, 0
    for (a, b, t, c), x in zip(werk, res):
        nieuw = x['c']
        if not x['ok']:
            fout += 1
            print(f'  {label}: blok niet ingekort ({x.get("fout", "")[:120]})', file=sys.stderr)
        if re.search(r'</(script|style)', nieuw, re.I):
            nieuw = c  # nooit een sluit-tag in een blok zetten
        uit.append(html[pos:a]); uit.append(nieuw); pos = b
    uit.append(html[pos:])
    html = ''.join(uit)
    # html-commentaar buiten blokken weg (niet in scripts/styles: die zijn hierboven al ingekort)
    stukken = re.split(r'(<(?:script|style)\b.*?</(?:script|style)>)', html, flags=re.S)
    html = ''.join(st if i % 2 else re.sub(r'<!--(?!\[if).*?-->', '', st, flags=re.S) for i, st in enumerate(stukken))
    print(f'  {label}: {len(werk)} blokken ingekort, {fout} ongewijzigd')
    return html

blijft = []
LIVE_SHA = 'fe26dc2b2dbc581f6e1bcfb684156376612971e3'  # commit met nieuw/balk.js en nieuw/live.js
LIVE_CSS = pathlib.Path('nieuw/balk.css').read_text() + '\n' + pathlib.Path('nieuw/live.css').read_text() + '''
@keyframes mzzien{to{visibility:visible}}
/* voorpagina: de kale Squarespace-pagina niet eerst tonen (de echte voorpagina wordt met script opgebouwd) */
html.mz-home body #page,html.mz-home body #footer-sections{visibility:hidden;animation:mzzien 0s 3s forwards}
/* testversie: wachten tot de nieuwe opmaak er is */
html.mz-laden body{visibility:hidden}
'''
SCHAKELAAR = SCHAKELAAR.replace('__SHA__', LIVE_SHA).replace('__CSS__', js_string(LIVE_CSS))
for naam in ('header', 'footer'):
    html = pathlib.Path(f'bron/{naam}.html').read_text()
    if naam == 'header':
        for pat in HOUD:
            for m in re.finditer(pat, html, re.S):
                if m.group(0) not in blijft: blijft.append(m.group(0))
            html = re.sub(pat, '', html, flags=re.S)
    html = inkorten(html, naam)
    pathlib.Path(f'dist/{naam}.js').write_text(LOADER % {'naam': naam, 'html': js_string(html), 'extra': SCHAKELAAR if naam == 'header' else ''})
pathlib.Path('dist/blijft-in-header.html').write_text('\n'.join(blijft) + '\n')
print('klaar', [ (p.name, p.stat().st_size) for p in pathlib.Path('dist').iterdir()])
