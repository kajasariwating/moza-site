"""Test de nieuwe voorpagina lokaal in de echte omlijsting van moza.nu, zonder iets te publiceren.
python3 thuis/test.py <map met thuis.js> [traag] [w1360] [dark] [proef] [shot.png]"""
import re, subprocess, sys, collections
from playwright.sync_api import sync_playwright
m, opt = sys.argv[1], sys.argv[2:]
basis = subprocess.run(['curl', '-s', 'https://www.moza.nu/verantwoording'], capture_output=True, text=True).stdout
nep = basis.replace('</head>', '<script id="mz-thuis-js" src="https://live.moza.nu/thuis.js"></script></head>', 1)
w = int(next((o[1:] for o in opt if re.fullmatch(r'w\d+', o)), 390)); shot = next((o for o in opt if o.endswith('.png')), None)
live = 'live' in opt
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
    cx = b.new_context(viewport={'width': w, 'height': 844 if w < 700 else 900}, is_mobile=w < 700, has_touch=w < 700, device_scale_factor=2 if w < 700 else 1, timezone_id='Europe/Amsterdam', locale='nl-NL', ignore_https_errors=True)
    cx.route(re.compile('plausible|/api/census|/api/1/perf'), lambda r: r.abort())
    if not live:
        cx.route(re.compile(r'https://www\.moza\.nu/nieuwe-voorpagina(\?.*)?$'), lambda r: r.fulfill(body=nep, content_type='text/html; charset=utf-8'))
        cx.route('https://live.moza.nu/thuis.js', lambda r: r.fulfill(path=m + '/thuis.js', content_type='application/javascript', headers={'access-control-allow-origin': '*'}))
    pg = cx.new_page(); err = []; pg.on('pageerror', lambda e: err.append(str(e)[:160]))
    if 'traag' in opt:
        c = cx.new_cdp_session(pg); c.send('Network.enable'); c.send('Network.emulateNetworkConditions', {'offline': False, 'latency': 150, 'downloadThroughput': 1.6e6/8, 'uploadThroughput': 750e3/8}); c.send('Emulation.setCPUThrottlingRate', {'rate': 4})
        sz = []; c.on('Network.loadingFinished', lambda e: sz.append(e['encodedDataLength']))
    pg.add_init_script("%swindow.__l=[];new PerformanceObserver(l=>l.getEntries().forEach(e=>__l.push([Math.round(e.startTime),(e.element&&(e.element.tagName+'.'+e.element.className+'|'+(e.element.textContent||'').slice(0,40)+'|'+(e.element.parentNode&&e.element.parentNode.className))||'').slice(0,120)]))).observe({type:'largest-contentful-paint',buffered:true});window.__s=0;new PerformanceObserver(l=>l.getEntries().forEach(e=>{if(!e.hadRecentInput)__s+=e.value})).observe({type:'layout-shift',buffered:true})" % (''))
    pg.goto('https://www.moza.nu/' + ('' if 'oud' in opt else 'nieuwe-voorpagina' + ('?proef=1' if 'proef' in opt else '')), wait_until='load', timeout=120000); pg.wait_for_timeout(8000)
    if 'kies' in opt:
        pg.click('[data-pb-kies]'); pg.fill('#pb-dz', 'hila'); pg.wait_for_timeout(3000); pg.click('[data-pb-dl] button'); pg.wait_for_timeout(3000)
        print('dorp', pg.evaluate("[document.querySelector('.pb-dorp').innerText, document.querySelector('.pb-kies').innerText, localStorage.getItem('mz-dorp')]"))
        if 'kies2' in opt:
            for d in ('tual', 'saparua'):
                pg.click('[data-pb-kies]'); pg.fill('#pb-dz', d); pg.wait_for_timeout(2500); pg.click('[data-pb-dl] button'); pg.wait_for_timeout(2500)
            print('dorpen', pg.evaluate("[[...document.querySelectorAll('.pb-dsl .pb-dorp')].map(a=>a.innerText.replace(/\\n/g,' ')), document.querySelector('.pb-kies').innerText, document.querySelector('[data-pb-dstip]').outerHTML, localStorage.getItem('mz-dorpen')]"))
            pg.click('[data-pb-dstip] button:nth-child(2)'); pg.wait_for_timeout(1500)
            print('stip2', pg.evaluate("[...document.querySelectorAll('[data-pb-dstip] button')].map(b=>b.className)"))
            pg.click('[data-pb-kies]'); pg.wait_for_timeout(500)
            print('vol', pg.evaluate("[document.querySelector('.pb-zoekd label').innerText, document.querySelector('#pb-dz').hidden, document.querySelector('[data-pb-dmijn]').innerText]"))
            pg.click('[data-weg="1"]'); pg.wait_for_timeout(1500)
            print('na weg', pg.evaluate("localStorage.getItem('mz-dorpen')"))
            pg.click('[data-pb-kies]'); pg.wait_for_timeout(300)
    if 'dark' in opt: pg.evaluate("document.documentElement.classList.add('moza-dark')")
    print(pg.evaluate("({fcp:Math.round(performance.getEntriesByName('first-contentful-paint')[0]?.startTime),lcp:__l,cls:+__s.toFixed(3),load:Math.round(performance.timing.loadEventEnd-performance.timing.navigationStart),wacht:window.__mzWacht,breed:document.documentElement.scrollWidth,hoog:document.documentElement.scrollHeight,er:!!document.getElementById('mzth')})"))
    if 'traag' in opt: print('verzoeken', len(sz), 'kB', round(sum(sz)/1024))
    print('fouten', err); print(pg.url, pg.evaluate('document.title'), pg.evaluate('document.body.innerText.slice(0,200)'))
    if shot:
        pg.add_style_tag(content='#mzth .lui{content-visibility:visible!important}')
        pg.evaluate("async()=>{for(let y=0;y<document.documentElement.scrollHeight;y+=500){scrollTo(0,y);await new Promise(r=>setTimeout(r,300))}scrollTo(0,0)}"); pg.wait_for_timeout(1500); pg.screenshot(path=shot, full_page=True)
