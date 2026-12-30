"""Omslagen voor kennisbankartikelen in de stijl van 2027 (1200 x 630 op 2x, klein PNG-bestand).
Eén:  python3 kaartcover/kennisbank.py uit/ <slug> "<Thema>" "<Titel>" [geel|blauw|donker]
Veel: python3 kaartcover/kennisbank.py uit/ lijst.json   ([[slug, thema, titel, kleur], ...])"""
import sys, html, json, re, pathlib, io
from PIL import Image
from playwright.sync_api import sync_playwright
hier = pathlib.Path(__file__).resolve().parent; F = (hier.parent / 'dorp/static/fonts').as_uri()
KL = {'geel': ('#FFDD57', '#1A1E45', '#2A339C', '#fff'), 'blauw': ('#2A339C', '#fff', '#FFDD57', '#1A1E45'), 'donker': ('#1A1E45', '#fff', '#FFDD57', '#1A1E45'),
      # rustige stijl (30-12-2026): geen geel, roze spaarzaam
      'rblauw': ('#2A339C', '#fff', '#F9C6DC', '#1A1E45'), 'rcreme': ('#FBF6EE', '#1A1E45', '#2A339C', '#fff'), 'rdonker': ('#1A1E45', '#fff', '#E4E7FA', '#1A1E45')}
def pagina(thema, titel, kleur):
    bg, tekst, acc, rond = KL[kleur]
    t = re.sub(r'(\S+)\?', r'<span style="white-space:nowrap">\1<i>?</i></span>', html.escape(titel, quote=False))
    return f'''<!doctype html><meta charset=utf-8><style>@font-face{{font-family:H;font-weight:800;src:url({F}/HankenGrotesk-ExtraBold.ttf)}}@font-face{{font-family:Fr;font-weight:100 900;font-style:italic;src:url({hier.as_uri()}/Fraunces-italic-var.woff2)}}
*{{box-sizing:border-box;margin:0}}body{{width:1200px;height:630px;background:{bg};color:{tekst};font:800 16px/1 H;padding:84px 84px 76px;display:flex;flex-direction:column}}
.r{{display:flex;align-items:center;gap:14px;letter-spacing:.08em;text-transform:uppercase}}.r b{{width:52px;height:52px;border-radius:50%;background:{acc};color:{rond};display:grid;place-items:center;font-size:13px;letter-spacing:0}}.r u{{margin-left:auto;text-decoration:none;color:{acc}}}
h1{{flex:1;display:flex;align-items:center;font:800 72px/1.12 H;letter-spacing:-.015em}}h1>div{{max-width:940px;text-wrap:balance}}i{{font:italic 900 1.11em/.8 Fr;color:{acc};margin-left:4px}}p{{font-size:15px}}</style>
<div class=r><b>MOZA</b>Kennisbank<u>{html.escape(thema)}</u></div><h1><div>{t}</div></h1><p>moza.nu/kennisbank</p>'''
uit = pathlib.Path(sys.argv[1]); uit.mkdir(parents=True, exist_ok=True)
lijst = json.load(open(sys.argv[2], encoding='utf8')) if sys.argv[2].endswith('.json') else [(sys.argv[2:] + ['geel'])[:4]]
tmp = hier / '_t.html'
with sync_playwright() as p:
    b = p.chromium.launch(); q = b.new_page(viewport={'width': 1200, 'height': 630}, device_scale_factor=2)
    for slug, thema, titel, kleur in lijst:
        tmp.write_text(pagina(thema, titel, kleur), encoding='utf8'); q.goto(tmp.as_uri()); q.evaluate('document.fonts.ready')
        # past de titel niet in drie regels, dan kleiner
        g = q.evaluate("()=>{const h=document.querySelector('h1'),d=h.firstElementChild;let s=72;while(s>44&&(d.offsetHeight>s*1.12*3.2||d.scrollWidth>940)){s-=2;h.style.fontSize=s+'px';if(s<62)d.style.maxWidth='1030px'}return s}")
        im = Image.open(io.BytesIO(q.screenshot())).convert('RGB').quantize(64, dither=Image.Dither.NONE); im.save(uit / f'{slug}.png'); print(g, slug)
    b.close()
tmp.unlink()
