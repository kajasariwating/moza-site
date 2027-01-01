#!/usr/bin/env python3
"""Voorstellen voor een MOZA-beeldmerk. Elk merk is een svg van 400 x 400."""
import os, base64
from playwright.sync_api import sync_playwright
HIER=os.path.dirname(os.path.abspath(__file__)); REPO=os.path.dirname(os.path.dirname(HIER))
F=os.path.join(REPO,'tools','kb-omslag','fonts'); b64=lambda n:base64.b64encode(open(os.path.join(F,n),'rb').read()).decode()
B,C,N,P,Z,L='#2A339C','#FBF6EE','#1A1E45','#EE6AA4','#F9C6DC','#E4E7FA'
def merken(fg,ac,bg):
  return {
'baileo':('Baileo','Het huis van het dorp, open voor iedereen. Drie palen: vastleggen, vertellen, gidsen.',f'''
<path d="M24 214 C90 196 150 110 200 56 C250 110 310 196 376 214 C330 190 270 184 200 184 C130 184 70 190 24 214Z" fill="{ac}"/>
<rect x="74" y="236" width="252" height="24" rx="12" fill="{fg}"/>
<g fill="{fg}"><rect x="92" y="260" width="24" height="96" rx="8"/><rect x="188" y="260" width="24" height="96" rx="8"/><rect x="284" y="260" width="24" height="96" rx="8"/></g>'''),
'baileo-bulan':('Baileo en bulan','Het huis dat altijd openstaat, met de maan die steeds terugkomt: elke dag iets nieuws.',f'''
<circle cx="200" cy="150" r="96" fill="{bg}" stroke="{fg}" stroke-width="0"/>
<circle cx="200" cy="140" r="92" fill="{fg}"/>
<path d="M24 214 C90 196 150 110 200 56 C250 110 310 196 376 214 C330 190 270 184 200 184 C130 184 70 190 24 214Z" fill="{ac}"/>
<rect x="74" y="236" width="252" height="24" rx="12" fill="{fg}"/>
<g fill="{fg}"><rect x="92" y="260" width="24" height="96" rx="8"/><rect x="188" y="260" width="24" height="96" rx="8"/><rect x="284" y="260" width="24" height="96" rx="8"/></g>'''),
'rumah':('Rumah','Een huis voor Molukkers, met een raam dat steeds voller wordt: het levend archief.',f'''
<path d="M70 190 L200 80 L330 190 L330 340 L70 340Z" fill="{fg}"/>
<circle cx="200" cy="250" r="62" fill="{ac}"/>
<path d="M138 250 A62 62 0 0 1 262 250Z" fill="{bg}"/>
<rect x="60" y="334" width="280" height="14" rx="7" fill="{ac}"/>'''),
'lagen':('Laag op laag','Wat nu gebeurt, komt bovenop wat er al was. Zo groeit het archief.',f'''
<g>
<rect x="70" y="270" width="260" height="56" rx="28" fill="{fg}"/>
<rect x="100" y="200" width="200" height="56" rx="28" fill="{fg}" opacity="1"/>
<rect x="130" y="130" width="140" height="56" rx="28" fill="{ac}"/>
<circle cx="200" cy="82" r="30" fill="{ac}"/>
</g>'''),
'bulan':('Bulan','Maan en maand. Komt steeds terug, net als wij.',f'''
<clipPath id="k1{bg[1:]}"><rect width="400" height="232"/></clipPath>
<circle cx="200" cy="232" r="140" fill="{ac}" clip-path="url(#k1{bg[1:]})"/>
<g fill="none" stroke="{fg}" stroke-width="22" stroke-linecap="round"><path d="M70 270 q32 -22 65 0 q32 22 65 0 q32 -22 65 0 q32 22 65 0"/><path d="M120 322 q20 -14 40 0 q20 14 40 0 q20 -14 40 0 q20 14 40 0"/></g>'''),
'pela':('Pela','Twee dorpen, één band. Hier en daar, samen.',f'''
<circle cx="155" cy="200" r="110" fill="{fg}"/><circle cx="245" cy="200" r="110" fill="{ac}"/>
<path d="M200 100 A110 110 0 0 1 200 300 A110 110 0 0 1 200 100Z" fill="{bg}"/>'''),
'cengkeh':('Cengkeh','De kruidnagel: waarom de wereld naar de Molukken kwam.',f'''
<path d="M186 190 L214 190 L206 350 Q200 362 194 350Z" fill="{fg}"/>
<g fill="{ac}"><path d="M200 196 L150 120 L186 150Z"/><path d="M200 196 L250 120 L214 150Z"/><path d="M200 196 L128 170 L170 160Z"/><path d="M200 196 L272 170 L230 160Z"/></g>
<circle cx="200" cy="118" r="44" fill="{ac}"/>
<circle cx="200" cy="118" r="16" fill="{bg}"/>'''),
'kora':('Kora-kora','De hoge boeg: vooruit, met z’n allen in de maat.',f'''
<path d="M60 250 C140 300 260 300 340 250 C320 310 270 340 200 340 C130 340 80 310 60 250Z" fill="{fg}"/>
<path d="M60 250 C40 190 50 120 90 80 C95 140 100 200 120 265Z" fill="{ac}"/>
<path d="M340 250 C360 190 350 120 310 80 C305 140 300 200 280 265Z" fill="{ac}"/>
<g stroke="{fg}" stroke-width="14" stroke-linecap="round"><line x1="150" y1="290" x2="120" y2="360"/><line x1="200" y1="295" x2="170" y2="365"/><line x1="250" y1="290" x2="220" y2="360"/></g>'''),
}
def blok(k,bg,fg,ac,tk):
  naam,uitleg,svg=merken(fg,ac,bg)[k]
  return f'<div style="background:{bg};width:360px;height:420px;display:flex;flex-direction:column;align-items:center;justify-content:center"><svg width="260" height="260" viewBox="0 0 400 400">{svg}</svg><div style="font-family:H;font-weight:800;font-size:30px;color:{tk};margin-top:6px">{naam}</div><div style="font-family:H;font-weight:700;font-size:15px;color:{tk};width:280px;text-align:center;margin-top:6px">{uitleg}</div></div>'
if __name__=='__main__':
  ks=['baileo','baileo-bulan','bulan','pela']
  rijen=''.join('<div style="display:flex">'+''.join(blok(k,*v) for k in ks)+'</div>' for v in [(B,C,P,C),(C,B,P,N)])
  html=f'<html><head><style>@font-face{{font-family:H;font-weight:800;src:url(data:font/woff2;base64,{b64("hanken-grotesk-latin-800-normal.woff2")})}}@font-face{{font-family:H;font-weight:700;src:url(data:font/woff2;base64,{b64("hanken-grotesk-latin-700-normal.woff2")})}}body{{margin:0}}</style></head><body><div id="s" style="display:inline-block">{rijen}</div></body></html>'
  for k in ks:
    for naam,v in [('blauw',(B,C,P)),('creme',(C,B,P))]:
      open(os.path.join(HIER,f'beeldmerk-{k}-{naam}.svg'),'w').write(f'<svg xmlns="http://www.w3.org/2000/svg" width="400" height="400" viewBox="0 0 400 400"><rect width="400" height="400" fill="{v[0]}"/>{merken(v[1],v[2],v[0])[k][2]}</svg>')
  with sync_playwright() as p:
    br=p.chromium.launch();pg=br.new_page(viewport={'width':1440,'height':840});pg.set_content(html);pg.evaluate('document.fonts.ready');pg.wait_for_timeout(200);pg.locator('#s').screenshot(path=os.path.join(HIER,'voorstellen.png'));br.close()
