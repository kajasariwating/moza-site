#!/usr/bin/env python3
"""Omslag voor een nieuw kennisbankartikel van MOZA.nu, in de vaste stijl (zoals k703 Jakarta).

Gebruik:
  python3 tools/kb-omslag/maak.py "Titel van het artikel?" THEMA slug [tekening.svg]

tekening.svg (niet gebruiken voor kennisbankartikelen: Kaja wil daar de vaste stijl zonder tekening): een eenvoudige platte tekening van een
voorwerp dat bij het onderwerp past (zoals een deur, een draagstok, een boomstronk), in de
MOZA-kleuren. Hij komt rechts op de omslag, 760 x 760.

Maakt:
  beeld/2027/concepten/<slug>.webp       (2400 x 1260)
  beeld/2027/concepten/<slug>-1080.webp  (1080 x 567)
  beeld/2027/concepten/<slug>.png        (2400 x 1260, voor upload als uitgelichte afbeelding in Squarespace)

Stijl: blauw #2A339C, roze rondje met MOZA, KENNISBANK linksboven, thema rechtsboven in roze,
grote witte titel (Hanken Grotesk 800), het vraagteken aan het eind in Fraunces cursief roze,
onderaan moza.nu/kennisbank. Bekijk de png altijd even voor je hem gebruikt.
"""
import base64, html, os, sys
from playwright.sync_api import sync_playwright
from PIL import Image

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HIER))

def font(naam):
    return base64.b64encode(open(os.path.join(HIER, 'fonts', naam), 'rb').read()).decode()

def pagina(titel, thema, tekening=''):
    t = html.escape(titel.strip())
    if t.endswith('?'):
        t = t[:-1] + '<span class="vr">?</span>'
    lengte = len(titel)
    maat = 140 if lengte <= 40 else 128 if lengte <= 60 else 108 if lengte <= 85 else 92
    return f'''<!doctype html><html><head><style>
@font-face{{font-family:H;font-weight:700;src:url(data:font/woff2;base64,{font('hanken-grotesk-latin-700-normal.woff2')})}}
@font-face{{font-family:H;font-weight:800;src:url(data:font/woff2;base64,{font('hanken-grotesk-latin-800-normal.woff2')})}}
@font-face{{font-family:F;font-weight:700;font-style:italic;src:url(data:font/woff2;base64,{font('fraunces-latin-700-italic.woff2')})}}
html,body{{margin:0}}
.c{{width:2400px;height:1260px;background:#2A339C;position:relative;font-family:H;color:#fff;overflow:hidden}}
.kop{{position:absolute;left:168px;top:168px;right:170px;display:flex;align-items:center;justify-content:space-between}}
.merk{{display:flex;align-items:center;gap:30px;font-weight:700;font-size:34px;letter-spacing:.09em}}
.rond{{width:104px;height:104px;border-radius:50%;background:#F9C6DC;color:#1A1E45;display:flex;align-items:center;justify-content:center;font-size:27px;font-weight:800;letter-spacing:.02em}}
.thema{{color:#F9C6DC;font-weight:700;font-size:34px;letter-spacing:.09em;text-transform:uppercase}}
h1{{position:absolute;left:168px;right:560px;top:50%;transform:translateY(-44%);margin:0;font-weight:800;font-size:{maat}px;line-height:1.07;letter-spacing:-.01em}}
.vr{{font-family:F;font-style:italic;font-weight:700;color:#F9C6DC;margin-left:.06em;font-size:1.08em}}
.tek{{position:absolute;right:120px;top:270px;width:760px;height:760px}}
.tek svg,.tek img{{width:100%;height:100%}}
.voet{{position:absolute;left:168px;bottom:152px;font-weight:700;font-size:30px}}
</style></head><body><div class="c">
<div class="kop"><div class="merk"><div class="rond">MOZA</div>KENNISBANK</div><div class="thema">{html.escape(thema)}</div></div>
<h1>{t}</h1><div class="voet">moza.nu/kennisbank</div>{tekening}</div></body></html>'''

def main():
    if len(sys.argv) not in (4, 5):
        print(__doc__); sys.exit(1)
    titel, thema, slug = sys.argv[1:4]
    tekening = ''
    if len(sys.argv) == 5:
        tekening = '<style>h1{right:960px !important}</style><div class="tek">' + open(sys.argv[4]).read() + '</div>'
    uit = os.path.join(REPO, 'beeld', '2027', 'concepten')
    os.makedirs(uit, exist_ok=True)
    png = os.path.join(uit, slug + '.png')
    with sync_playwright() as p:
        b = p.chromium.launch()
        pg = b.new_page(viewport={'width': 2400, 'height': 1260})
        pg.set_content(pagina(titel, thema, tekening))
        pg.evaluate('document.fonts.ready')
        pg.wait_for_timeout(300)
        pg.locator('.c').screenshot(path=png)
        b.close()
    im = Image.open(png).convert('RGB')
    im.save(os.path.join(uit, slug + '.webp'), 'WEBP', quality=88)
    im.resize((1080, 567), Image.LANCZOS).save(os.path.join(uit, slug + '-1080.webp'), 'WEBP', quality=86)
    print(png)

if __name__ == '__main__':
    main()
