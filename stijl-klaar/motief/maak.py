#!/usr/bin/env python3
"""MOZA-motief: cengkeh (kruidnagel), golf, bulan (maan) en tifa-zigzag, naadloos herhaalbaar.
Maakt motief-<kleur>.svg (tegel 240 x 240) en voorbeeld-png's."""
import os
from playwright.sync_api import sync_playwright
HIER=os.path.dirname(os.path.abspath(__file__))
B,C,N,P,Z,L='#2A339C','#FBF6EE','#1A1E45','#EE6AA4','#F9C6DC','#E4E7FA'
def tegel(bg,a,b,c):
  return f'''<rect width="240" height="240" fill="{bg}"/>
<g transform="translate(60 62) rotate(-18)">
 <line x1="0" y1="8" x2="0" y2="42" stroke="{a}" stroke-width="9" stroke-linecap="round"/>
 <circle cx="0" cy="-10" r="12" fill="{a}"/>
 <path d="M-18 4 L-6 -4 L-10 12Z M18 4 L6 -4 L10 12Z" fill="{a}"/>
</g>
<g transform="translate(180 60)" fill="none" stroke="{b}" stroke-width="9" stroke-linecap="round">
 <path d="M-34 -6 q17 -14 34 0 q17 14 34 0"/><path d="M-34 14 q17 -14 34 0 q17 14 34 0"/>
</g>
<circle cx="180" cy="180" r="24" fill="{c}"/>
<path d="M28 190 L44 166 L60 190 L76 166 L92 190" fill="none" stroke="{b}" stroke-width="9" stroke-linejoin="round" stroke-linecap="round"/>
<circle cx="120" cy="120" r="6" fill="{a}"/><circle cx="0" cy="0" r="6" fill="{a}"/><circle cx="240" cy="0" r="6" fill="{a}"/><circle cx="0" cy="240" r="6" fill="{a}"/><circle cx="240" cy="240" r="6" fill="{a}"/>'''
VARIANTEN={'blauw':(B,P,Z,C),'creme':(C,B,P,P),'roze':(P,N,C,B),'donker':(N,P,L,Z),'lavendel':(L,B,P,N)}
def svg(naam,w=240,h=240):
  bg,a,b,c=VARIANTEN[naam]
  return f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}"><defs><pattern id="m" width="240" height="240" patternUnits="userSpaceOnUse">{tegel(bg,a,b,c)}</pattern></defs><rect width="{w}" height="{h}" fill="url(#m)"/></svg>'
if __name__=='__main__':
  for k in VARIANTEN: open(os.path.join(HIER,f'motief-{k}.svg'),'w').write(svg(k))
  with sync_playwright() as p:
    br=p.chromium.launch();pg=br.new_page(viewport={'width':1500,'height':1000})
    for k in VARIANTEN:
      pg.set_content('<body style="margin:0">'+svg(k,1500,1000)+'</body>');pg.screenshot(path=os.path.join(HIER,f'voorbeeld-{k}.png'))
    br.close()
