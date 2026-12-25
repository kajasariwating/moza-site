"""Omslag voor een kennisbankartikel in de stijl van 2027 (1200 x 630 op 2x).
python3 kaartcover/kennisbank.py <slug> "<Thema>" "<Titel met vraagteken>" [geel|blauw]"""
import sys, html, pathlib
from playwright.sync_api import sync_playwright
hier = pathlib.Path(__file__).resolve().parent; F = (hier.parent / 'dorp/static/fonts').as_uri()
slug, thema, titel, kleur = (sys.argv[1:] + ['geel'])[:4]
bg, tekst, acc, rond = {'geel': ('#FFDD57', '#1A1E45', '#2A339C', '#fff'), 'blauw': ('#2A339C', '#fff', '#FFDD57', '#1A1E45')}[kleur]
t = html.escape(titel)
if t.endswith('?'):
    kop, _, laatste = t[:-1].rpartition(' '); t = f'{kop} <span style="white-space:nowrap">{laatste}<i>?</i></span>'
H = f'''<style>@font-face{{font-family:H;font-weight:800;src:url({F}/HankenGrotesk-ExtraBold.ttf)}}@font-face{{font-family:Fr;font-weight:100 900;font-style:italic;src:url({hier.as_uri()}/Fraunces-italic-var.woff2)}}
*{{box-sizing:border-box;margin:0}}body{{width:1200px;height:630px;background:{bg};color:{tekst};font:800 16px/1 H;padding:84px 84px 76px;display:flex;flex-direction:column}}
.r{{display:flex;align-items:center;gap:14px;letter-spacing:.08em;text-transform:uppercase}}.r b{{width:52px;height:52px;border-radius:50%;background:{acc};color:{rond};display:grid;place-items:center;font-size:13px;letter-spacing:0}}.r u{{margin-left:auto;text-decoration:none;color:{acc}}}
h1{{flex:1;display:flex;align-items:center;font:800 72px/1.12 H;letter-spacing:-.015em}}h1>div{{max-width:940px;text-wrap:balance}}i{{font:italic 900 80px/.8 Fr;color:{acc};margin-left:4px}}p{{font-size:15px}}</style>
<div class=r><b>MOZA</b>Kennisbank<u>{html.escape(thema)}</u></div><h1><div>{t}</div></h1><p>moza.nu/kennisbank</p>'''
tmp = hier / '_t.html'; tmp.write_text('<!doctype html><meta charset=utf-8>' + H, encoding='utf8')
with sync_playwright() as p:
    b = p.chromium.launch(); q = b.new_page(viewport={'width': 1200, 'height': 630}, device_scale_factor=2)
    q.goto(tmp.as_uri()); q.evaluate('document.fonts.ready'); q.wait_for_timeout(300); q.screenshot(path=str(hier / 'kennisbank' / f'{slug}.png')); b.close()
tmp.unlink()
