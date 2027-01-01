#!/usr/bin/env python3
"""Rubriekcovers in Badiri-stijl met MOZA-kleuren (1500 x 1000).
python3 stijl-klaar/covers/rubrieken/maak.py  -> maakt alle covers uit COVERS als png naast dit script."""
import base64, os
from playwright.sync_api import sync_playwright
HIER=os.path.dirname(os.path.abspath(__file__)); REPO=os.path.dirname(os.path.dirname(os.path.dirname(HIER)))
F=os.path.join(REPO,'tools','kb-omslag','fonts')
b=lambda n:base64.b64encode(open(os.path.join(F,n),'rb').read()).decode()
B,C,N,P,Z,L='#2A339C','#FBF6EE','#1A1E45','#EE6AA4','#F9C6DC','#E4E7FA'

COVERS={
'dit-weekend':dict(bg=P,tekst=N,woordkl=C,kop='Ergens in het land<br>begint het al.',woord='Pesta',uitleg='Moluks Maleis: feest.',svg=f'''
<rect y="740" width="1500" height="260" fill="{N}"/>
<g transform="translate(1060 500) rotate(-10) scale(0.78)">
 <path d="M-62 -330 L62 -330 L54 300 L-54 300Z" fill="{N}"/>
 <path d="M54 -160 C140 -150 140 20 52 30" fill="none" stroke="{N}" stroke-width="26"/>
 <rect x="-70" y="-350" width="140" height="34" rx="10" fill="{B}"/>
 <ellipse cx="0" cy="-350" rx="70" ry="18" fill="{C}"/>
 <g fill="{Z}"><path d="M-62 -312 L-46 -272 L-30 -312Z"/><path d="M-16 -312 L0 -272 L16 -312Z"/><path d="M30 -312 L46 -272 L62 -312Z"/></g>
 <rect x="-60" y="-220" width="118" height="14" fill="{Z}"/>
 <rect x="-57" y="120" width="110" height="14" fill="{Z}"/>
 <g fill="{P}"><path d="M-40 170 L-20 230 L0 170Z"/><path d="M8 170 L28 230 L48 170Z" fill="{C}"/><path d="M-40 250 L-20 290 L0 250Z" fill="{C}"/><path d="M8 250 L28 290 L48 250Z"/></g>
</g>
<g fill="none" stroke="{C}" stroke-width="14" stroke-linecap="round">
 <path d="M960 270 C930 240 930 200 960 170"/><path d="M910 300 C860 250 860 180 910 130"/>
 <path d="M1130 190 C1165 200 1185 230 1185 270"/><path d="M1160 135 C1230 155 1260 220 1250 280"/>
</g>'''),
'leeswijzer':dict(bg=L,tekst=B,woordkl=P,kop='Elk boek is<br>een overtocht.',woord='Baca',uitleg='Moluks Maleis: lezen.',svg=f'''
<rect y="680" width="1500" height="320" fill="{N}"/>
<g fill="none" stroke="{B}" stroke-width="14" stroke-linecap="round"><path d="M560 780 q40 -26 80 0 q40 26 80 0"/><path d="M1260 850 q40 -26 80 0 q40 26 80 0"/></g>
<g transform="translate(1040 690)">
 <path d="M-330 -120 C-200 -60 -60 -60 0 -10 C60 -60 200 -60 330 -120 L300 20 C180 -20 60 -10 0 30 C-60 -10 -180 -20 -300 20Z" fill="{B}"/>
 <path d="M-300 -150 C-190 -100 -60 -95 0 -40 L0 -10 C-60 -60 -200 -60 -330 -120Z" fill="{C}"/>
 <path d="M300 -150 C190 -100 60 -95 0 -40 L0 -10 C60 -60 200 -60 330 -120Z" fill="{C}"/>
 <g stroke="{Z}" stroke-width="8" stroke-linecap="round"><line x1="-250" y1="-120" x2="-80" y2="-80"/><line x1="-240" y1="-95" x2="-90" y2="-60"/><line x1="80" y1="-80" x2="250" y2="-120"/><line x1="90" y1="-60" x2="240" y2="-95"/></g>
 <line x1="0" y1="-40" x2="0" y2="-330" stroke="{N}" stroke-width="12"/>
 <path d="M8 -320 L180 -120 L8 -120Z" fill="{P}"/>
</g>'''),
'kaart-van-de-week':dict(bg=B,tekst=C,woordkl=Z,kop='Ver weg.<br>Toch dichtbij.',woord='Pulau',uitleg='Moluks Maleis: eiland.',svg=f'''
<rect y="660" width="1500" height="340" fill="{N}"/>
<path d="M820 662 C880 560 1120 540 1220 662Z" fill="{C}"/>
<path d="M1010 600 C1000 500 1020 420 1060 360" fill="none" stroke="{N}" stroke-width="22" stroke-linecap="round"/>
<g fill="{P}"><path d="M1060 360 C1000 330 940 350 900 400 C960 380 1010 380 1060 360Z"/><path d="M1060 360 C1120 320 1190 330 1230 380 C1170 365 1110 365 1060 360Z"/><path d="M1060 360 C1050 300 1080 250 1130 230 C1100 280 1080 320 1060 360Z"/></g>
<path d="M1230 640 C1300 520 1330 380 1390 200" fill="none" stroke="{Z}" stroke-width="6" stroke-dasharray="4 18" stroke-linecap="round"/>
<path d="M1390 130 L1450 200 L1390 270 L1330 200Z" fill="{P}"/>
<g fill="none" stroke="{B}" stroke-width="12" stroke-linecap="round"><path d="M620 760 q40 -24 80 0 q40 24 80 0"/><path d="M1100 840 q40 -24 80 0 q40 24 80 0"/></g>'''),
'deze-week-toen':dict(bg=N,tekst=C,woordkl=P,kop='Wat toen gebeurde,<br>draag je nu nog.',woord='Dulu',uitleg='Moluks Maleis: vroeger.',svg=f'''
<rect y="700" width="1500" height="300" fill="{B}"/>
<g transform="translate(1050 700)">
 <rect x="-230" y="-300" width="460" height="300" rx="26" fill="{P}"/>
 <path d="M-80 -300 L-80 -360 Q-80 -390 -50 -390 L50 -390 Q80 -390 80 -360 L80 -300" fill="none" stroke="{C}" stroke-width="22"/>
 <rect x="-150" y="-300" width="34" height="300" fill="{C}"/><rect x="116" y="-300" width="34" height="300" fill="{C}"/>
 <rect x="-60" y="-200" width="120" height="70" rx="8" fill="{L}" transform="rotate(-8)"/>
 <text x="0" y="-152" font-family="H" font-weight="800" font-size="40" fill="{N}" text-anchor="middle" transform="rotate(-8)">1951</text>
</g>'''),
'jullie-zeiden':dict(bg=Z,tekst=N,woordkl=B,kop='Dit zei jij.',woord='Bilang',uitleg='Moluks Maleis: zeggen.',svg=f'''
<rect y="740" width="1500" height="260" fill="{N}"/>
<g>
 <path d="M800 260 h300 a60 60 0 0 1 60 60 v120 a60 60 0 0 1 -60 60 h-180 l-70 70 v-70 h-50 a60 60 0 0 1 -60 -60 v-120 a60 60 0 0 1 60 -60z" fill="{B}"/>
 <path d="M1050 360 h300 a60 60 0 0 1 60 60 v120 a60 60 0 0 1 -60 60 h-50 v70 l-70 -70 h-180 a60 60 0 0 1 -60 -60 v-120 a60 60 0 0 1 60 -60z" fill="{P}"/>
 <path d="M900 480 h260 a50 50 0 0 1 50 50 v90 a50 50 0 0 1 -50 50 h-150 l-60 60 v-60 h-50 a50 50 0 0 1 -50 -50 v-90 a50 50 0 0 1 50 -50z" fill="{C}"/>
 <g fill="{N}"><circle cx="980" cy="575" r="16"/><circle cx="1030" cy="575" r="16"/><circle cx="1080" cy="575" r="16"/></g>
</g>'''),
'nieuwsbrief':dict(bg=B,tekst=C,woordkl=Z,kop='Elke donderdag<br>een beetje thuis.',woord='Kabar',uitleg='Moluks Maleis: nieuws, bericht.',svg=f'''
<rect y="700" width="1500" height="300" fill="{N}"/>
<g transform="translate(1060 420) rotate(-10)">
 <path d="M-40 -20 C-160 -170 -300 -160 -360 -90 C-250 -110 -150 -70 -60 20Z" fill="{P}"/>
 <path d="M40 -20 C160 -170 300 -160 360 -90 C250 -110 150 -70 60 20Z" fill="{Z}"/>
 <rect x="-160" y="-60" width="320" height="210" rx="14" fill="{C}"/>
 <path d="M-160 -50 L0 60 L160 -50" fill="none" stroke="{N}" stroke-width="12" stroke-linejoin="round"/>
 <circle cx="110" cy="100" r="26" fill="{P}"/>
</g>
<g fill="none" stroke="{Z}" stroke-width="8" stroke-linecap="round" stroke-dasharray="2 22"><path d="M640 640 C760 560 820 600 900 520"/></g>'''),
}
def html(c):
  return f'''<html><head><style>
@font-face{{font-family:H;font-weight:800;src:url(data:font/woff2;base64,{b('hanken-grotesk-latin-800-normal.woff2')})}}
@font-face{{font-family:H;font-weight:700;src:url(data:font/woff2;base64,{b('hanken-grotesk-latin-700-normal.woff2')})}}
body{{margin:0}}.c{{width:1500px;height:1000px;position:relative;background:{c["bg"]};overflow:hidden;font-family:H}}
.kop{{position:absolute;left:130px;top:175px;color:{c["tekst"]};font-weight:800;font-size:70px;line-height:1.0;letter-spacing:-.02em}}
.woord{{position:absolute;left:132px;top:360px;color:{c["woordkl"]};font-weight:800;font-size:46px}}
.uitleg{{position:absolute;left:134px;top:416px;color:{c["tekst"]};font-weight:700;font-size:24px}}
</style></head><body><div class="c" id="s"><svg width="1500" height="1000" viewBox="0 0 1500 1000" style="position:absolute;left:0;top:0">{c["svg"]}</svg>
<div class="kop">{c["kop"]}</div><div class="woord">{c["woord"]}</div><div class="uitleg">{c["uitleg"]}</div></div></body></html>'''
if __name__=='__main__':
  with sync_playwright() as p:
    br=p.chromium.launch();pg=br.new_page(viewport={'width':1500,'height':1000})
    for k,c in COVERS.items():
      pg.set_content(html(c));pg.evaluate('document.fonts.ready');pg.wait_for_timeout(200)
      pg.locator('#s').screenshot(path=os.path.join(HIER,f'cover-{k}.png'))
    br.close()
