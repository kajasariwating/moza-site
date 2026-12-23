"""Bekijk een pagina van moza.nu in de nieuwe stijl, zonder iets te publiceren.
python3 tools/stijl/bekijk.py /pad [w390|w1360] [dark] [uit.png] [vol] [js="..."] [root=/pad/naar/worktree]
De echte pagina wordt opgehaald (en bewaard in /tmp/mzcache), de code uit dist/ van deze werkmap ertussen gezet en alle losse stijl in de pagina omgerekend.
Plausible en alles wat iets verstuurt is geblokkeerd. Sloten zorgen dat er maar twee tests tegelijk lopen en paginas een voor een opgehaald worden."""
import fcntl, hashlib, pathlib, re, subprocess, sys, time
HIER = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(HIER)); import omzetten
a = sys.argv[1:]; pad = a[0]; root = pathlib.Path(next((x[5:] for x in a if x.startswith('root=')), HIER.parent.parent))
w = int(next((x[1:] for x in a if re.fullmatch(r'w\d+', x)), 390)); shot = next((x for x in a if x.endswith('.png')), None)
C = pathlib.Path('/tmp/mzcache'); C.mkdir(exist_ok=True)
def slot(naam, n):
    while True:
        for k in range(n):
            f = open(C / f'{naam}{k}.lock', 'w')
            try: fcntl.flock(f, fcntl.LOCK_EX | fcntl.LOCK_NB); return f
            except OSError: f.close()
        time.sleep(1.5)
url = pad if pad.startswith('http') else 'https://www.moza.nu' + pad
def pagina(u):
    f = C / (hashlib.md5(u.encode()).hexdigest() + '.html')
    vers = lambda: f.exists() and time.time() - f.stat().st_mtime < 6 * 3600
    if vers(): return f.read_text()
    s = slot('haal', 1)
    if vers(): return f.read_text()
    for k in range(6):
        r = subprocess.run(['curl', '-sL', '-w', '\n%{http_code}', u], capture_output=True, text=True).stdout; t, code = r.rsplit('\n', 1)
        time.sleep(2)
        if code == '200': f.write_text(t); return t
        if code == '404': return '<h1>404</h1>'
        time.sleep(25)
    return '<h1>429, probeer later</h1>'
pagina(url)
k = root / 'stijl-klaar/correcties.css'; CORR = k.read_text() if k.exists() else ''
from playwright.sync_api import sync_playwright
S = slot('chrome', 2)
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
    cx = b.new_context(viewport={'width': w, 'height': 844 if w < 700 else 900}, is_mobile=w < 700, has_touch=w < 700, timezone_id='Europe/Amsterdam', locale='nl-NL', ignore_https_errors=True)
    def r(x):
        q = x.request; u = q.url
        if re.search(r'plausible|/api/census|/api/1/perf|recaptcha', u) or (q.method != 'GET' and 'moza.nu' in u): return x.abort()
        m = re.search(r'moza-site@[^/]+/(.+?)(\?|$)', u)
        if m and (root / m[1]).is_file(): return x.fulfill(path=str(root / m[1]), headers={'access-control-allow-origin': '*', 'content-type': {'js': 'application/javascript', 'css': 'text/css', 'json': 'application/json', 'svg': 'image/svg+xml'}.get(m[1].rsplit('.', 1)[-1], 'application/octet-stream')})
        if re.match(r'https://www\.moza\.nu/', u):
            h = pagina(u.split('#')[0]); js = 'format=json' in u or h[:1] in '{['
            return x.fulfill(body=h if js else omzetten.tekst(h).replace('</body>', '<style id="mz-correcties">' + CORR + '</style></body>', 1), content_type='application/json' if js else 'text/html; charset=utf-8')
        if q.resource_type == 'stylesheet' and 'fonts' not in u:
            t = x.fetch(); return x.fulfill(response=t, body=omzetten.tekst(t.text()))
        x.continue_()
    cx.route('**/*', r); pg = cx.new_page(); fout = []; pg.on('pageerror', lambda e: fout.append(str(e)[:160]))
    pg.goto(url, wait_until='domcontentloaded', timeout=90000); pg.wait_for_timeout(1500)
    if 'dark' in a: pg.evaluate("document.documentElement.classList.add('moza-dark')")
    pg.wait_for_timeout(5500)
    print('oude kleuren in beeld:', pg.evaluate("""()=>{const O={'rgb(31, 59, 209)':'blauw','rgb(233, 242, 90)':'geel','rgb(255, 122, 182)':'roze','rgb(244, 242, 236)':'ondergrond','rgb(17, 17, 17)':'zwart'},r={};
     document.querySelectorAll('body *').forEach(e=>{if(!e.getClientRects().length)return;const c=getComputedStyle(e);['color','backgroundColor','borderTopColor','fill','stroke'].forEach(k=>{let v=O[c[k]];if(!v||(k==='borderTopColor'&&c.borderTopWidth==='0px')||(k==='color'&&!e.innerText)||((k==='fill'||k==='stroke')&&!(e instanceof SVGElement)))return;const s=k+':'+v+' '+e.tagName.toLowerCase()+(e.id?'#'+e.id:'')+'.'+(e.getAttribute('class')||'').split(' ')[0];r[s]=(r[s]||0)+1})});
     return Object.entries(r).sort((a,b)=>b[1]-a[1]).slice(0,30)}""")); print('fouten:', fout)
    j = next((x[3:] for x in a if x.startswith('js=')), None)
    if j: print('js:', pg.evaluate(j))
    if shot:
        if 'vol' in a: pg.evaluate("async()=>{for(let y=0;y<Math.min(document.documentElement.scrollHeight,14000);y+=700){scrollTo(0,y);await new Promise(r=>setTimeout(r,150))}scrollTo(0,0)}"); pg.wait_for_timeout(800)
        pg.screenshot(path=shot, full_page='vol' in a)
