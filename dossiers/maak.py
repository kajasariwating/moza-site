"""Maakt de dossierpagina's (dist/dossiers/*.html) en de verdeling artikel -> dossier (dossiers/verdeling.json).
Regel: elk artikel staat in hooguit een dossier. Dit script stopt als er iets dubbel staat.
Inhoud plak je in het codeblok van de pagina in Squarespace. Draaien: python3 dossiers/maak.py"""
import json, pathlib, html
D = {}
def L(u, t, s=''): return (u, t, s)
def le(slug, t, s=''): return ('/lezen/' + slug, t, s)
def kb(slug, t): return ('/kennisbank/' + slug, t, 'Kennisbank')

CSS = """
section:has(.mzdo) .fluid-engine{grid-template-rows:none!important;grid-auto-rows:auto!important;row-gap:0!important}
section:has(.mzdo) .fluid-engine>.fe-block:has(.mzdo){grid-column:2/-2!important}
.mzdo{--i:#1A1E45;--v:#fff;--b:#2A339C;font-family:'Hanken Grotesk',system-ui,sans-serif;line-height:1.5;color:var(--i);max-width:1100px;margin:0 auto}
html.moza-dark .mzdo{--i:#ececf1;--v:#23265A;--b:#8F98F0}
.mzdo *{box-sizing:border-box}
.mzdo a{color:inherit}
.mzdo p{margin:0 0 .8rem;font-size:1.05rem;max-width:44rem}
.mzdo .hero{border:3px solid #1A1E45;padding:2rem 1.8rem 1.6rem;margin:0 8px 2rem 0;box-shadow:8px 8px 0 #1A1E45}
html.moza-dark .mzdo .hero{border-color:#ececf1;box-shadow:8px 8px 0 #ececf1}
.mzdo .hero .lab{display:inline-block;background:#1A1E45;color:#FFDD57;font-weight:900;font-size:.75rem;letter-spacing:.08em;text-transform:uppercase;padding:.25rem .55rem}
.mzdo .hero h1{font-weight:900;font-size:clamp(2.1rem,6vw,3.9rem);line-height:1;margin:.9rem 0 .7rem;letter-spacing:-.01em;color:inherit}
.mzdo em{font-family:'Fraunces',serif;font-style:italic;font-weight:600}
.mzdo .hero p{margin:0;font-size:1.12rem}
.mzdo .h-geel{background:#FFDD57;color:#1A1E45}.mzdo .h-roze{background:#EE6AA4;color:#1A1E45}.mzdo .h-blauw{background:#2A339C;color:#fff}.mzdo .h-zwart{background:#1A1E45;color:#fff}.mzdo .h-licht{background:#FBF6EE;color:#1A1E45}
.mzdo .h-blauw .lab,.mzdo .h-zwart .lab{background:#FFDD57;color:#1A1E45}
.mzdo .h-blauw h1,.mzdo .h-zwart h1{color:#FFDD57}.mzdo .h-blauw h1 em,.mzdo .h-zwart h1 em{color:#fff}
.mzdo h2{font-weight:900;font-size:1.7rem;line-height:1.1;margin:2.6rem 0 .9rem;color:inherit}
.mzdo h3{font-weight:900;font-size:1.15rem;line-height:1.2;margin:0 0 .5rem;color:inherit}
.mzdo .g2,.mzdo .g3,.mzdo .g4{display:grid;gap:.9rem}
.mzdo .g2{grid-template-columns:repeat(2,minmax(0,1fr))}.mzdo .g3{grid-template-columns:repeat(3,minmax(0,1fr))}.mzdo .g4{grid-template-columns:repeat(4,minmax(0,1fr))}
.mzdo .k{border:2px solid var(--i);background:var(--v);padding:1rem 1.1rem;min-width:0}
.mzdo .k p{font-size:1rem}.mzdo .k p:last-child{margin-bottom:0}
.mzdo a.t{display:block;border:2px solid var(--i);background:var(--v);padding:.75rem .9rem;text-decoration:none!important;font-weight:700}
.mzdo a.t:hover{box-shadow:4px 4px 0 var(--b)}
.mzdo small{display:block;font-weight:400;font-size:.82rem;opacity:.8;margin-top:.2rem}
.mzdo ul.r{list-style:none;margin:0;padding:0}
.mzdo ul.r li{margin:0;padding:0;border-top:1px solid var(--i)}
.mzdo ul.r li:first-child{border-top:0}
.mzdo ul.r a{display:block;padding:.6rem 0;font-weight:700;text-decoration:none!important}
.mzdo ul.r a:hover{text-decoration:underline!important}
.mzdo .n b{display:block;font-weight:900;font-size:2.2rem;line-height:1}
.mzdo .n span{display:block;margin-top:.35rem;font-size:.97rem}
.mzdo .bron{font-size:.88rem;opacity:.85;margin-top:.8rem}
.mzdo .live{display:inline-block;background:#8EE6C4;color:#1A1E45;border:2px solid #1A1E45;font-weight:900;font-size:.7rem;letter-spacing:.06em;text-transform:uppercase;padding:.1rem .4rem;margin-bottom:.4rem}
.mzdo details{border:2px solid var(--i);background:var(--v);margin:0 0 .7rem}
.mzdo summary{cursor:pointer;font-weight:900;font-size:1.12rem;padding:.9rem 1rem;list-style:none;display:flex;justify-content:space-between;gap:1rem}
.mzdo summary::-webkit-details-marker{display:none}
.mzdo summary:after{content:"+";font-size:1.4rem;line-height:1}
.mzdo details[open] summary:after{content:"\\2212"}
.mzdo details>div{padding:0 1rem 1rem}
.mzdo .tl{border-left:4px solid var(--i);margin-left:.4rem;padding-left:1.4rem}
.mzdo .tl>div{position:relative;padding:0 0 1.3rem}
.mzdo .tl>div:before{content:"";position:absolute;left:-1.95rem;top:.25rem;width:.85rem;height:.85rem;background:#EE6AA4;border:2px solid var(--i)}
.mzdo .tl b{display:block;font-weight:900;font-size:1.2rem}
.mzdo .tl p{margin:.1rem 0 .2rem}
.mzdo .tl a,.mzdo .slot a{font-weight:800;text-decoration:underline!important;text-underline-offset:3px}
.mzdo table{width:100%;border-collapse:collapse;border:2px solid var(--i);background:var(--v)}
.mzdo td{font-family:'Hanken Grotesk',system-ui,sans-serif!important;border-top:1px solid var(--i);padding:.65rem .9rem;font-size:1.02rem;vertical-align:top;width:50%}
.mzdo tr:first-child td{border-top:0}.mzdo td:first-child{font-weight:900}
.mzdo .tel{display:flex;flex-wrap:wrap;gap:.5rem}
.mzdo .tel span{border:2px solid var(--i);background:var(--v);padding:.35rem .7rem;font-weight:700}
.mzdo .tel b{font-weight:900;margin-right:.35rem}
.mzdo .slot{border-top:3px solid var(--i);margin-top:2.6rem;padding-top:1.1rem}
@media(max-width:900px){.mzdo .g4{grid-template-columns:repeat(2,minmax(0,1fr))}}
@media(max-width:700px){.mzdo .g2,.mzdo .g3{grid-template-columns:minmax(0,1fr)}.mzdo .hero{padding:1.6rem 1.1rem 1.3rem}}
@media(max-width:430px){.mzdo .g4{gap:.6rem}.mzdo .g4 a.t{padding:.6rem .65rem;font-size:.95rem;overflow-wrap:anywhere;hyphens:auto}}
"""
e = lambda s: html.escape(s, quote=False)
class P:
    def __init__(s, slug): s.slug, s.uit, s.links = slug, [], []
    def h(s, x): s.uit.append(x)
    def _a(s, l, kl=''):
        s.links.append(l[0]); sm = f'<small>{e(l[2])}</small>' if l[2] else ''
        return f'<a{kl} href="{l[0]}">{e(l[1])}{sm}</a>'
    def tegels(s, ls, g='g2', attr=''): s.h(f'<div class="{g}"{attr}>\n' + '\n'.join(s._a(l, ' class="t"') for l in ls) + '\n</div>')
    def rij(s, ls): return '<ul class="r">' + ''.join('<li>' + s._a(l) + '</li>' for l in ls) + '</ul>'
    def klaar(s, slot):
        body = '\n'.join(s.uit)
        return f'<div class="mzdo" id="mzdo-{s.slug}">\n<style>{CSS}</style>\n{body}\n<div class="slot"><p>{slot}</p><p>Mis je iets of klopt er iets niet? <a href="/tip-de-redactie">Tip de redactie</a>.</p></div>\n</div>\n'
def hero(kl, h1, p): return f'<div class="hero {kl}"><span class="lab">Dossier</span><h1>{h1}</h1><p>{p}</p></div>'
NIEUWS = ' data-dossier-nieuws="%s"'

# 1 NATUUR -------------------------------------------------------------
p = P('natuur-en-rampen')
p.h(hero('h-geel', 'Natuur en rampen op de <em>Molukken</em>', 'Brandt het nog op Buru? Beefde de aarde bij Kei? Hier vind je de live kaarten, het laatste nieuws en uitleg.'))
p.h('<h2>Kijk wat er <em>nu</em> gebeurt</h2>')
kaarten = [('/kaarten/bosbranden','Bosbranden','Waar satellieten hitte zien'),('/kaarten/aardbevingen','Aardbevingen','Kracht, diepte en plek'),('/kaarten/luchtkwaliteit','Luchtkwaliteit','Fijnstof en rook'),('/kaarten/weer-en-zee','Weer en zee','Wind, regen en golven'),('/kaarten/vulkanen','Vulkanen','Waarschuwingsniveaus'),('/kaarten/bos-en-ontbossing','Bos en ontbossing','Waar bos verdween'),('/kaarten/koraal','Koraal','Warmte in zee'),('/kaarten/rampen','Rampen','Meldingen op de kaart')]
p.h('<div class="g4">' + ''.join(f'<a class="t" href="{u}"><span class="live">Kaart</span><br>{t}<small>{s}</small></a>' for u,t,s in kaarten) + '</div>')
p.h('<h2>Het laatste <em>nieuws</em></h2>')
p.tegels([
 le('kaart-van-de-week-branden-nemen-af-7-december-2026','Branden op Buru en Tanimbar nemen flink af','7 december 2026'),
 le('kamer-bosfonds-tfff-west-papoea-molukken','Kamer: bosfonds moet ook gemeenschappen op de Molukken helpen','3 december 2026'),
 le('kaart-van-de-week-buru-30-november-2026','Satelliet ziet vuur bij 25 dorpen op Buru','30 november 2026'),
 le('twee-stevige-bevingen-kei-romang','Twee stevige bevingen in vijf dagen, bij Kei en Romang','23 november 2026'),
 le('regen-dooft-vuur-ambon','Regen dooft het vuur op Ambon','16 november 2026'),
 le('staan-de-molukken-in-brand','Staan de Molukken in brand? Wat de stippen wel en niet zeggen','9 november 2026')], attr=NIEUWS % 'natuur')
p.h('<h2>De natuur in <em>drie</em> delen</h2><div class="g3">')
def deel(t, tx, ls): p.h(f'<div class="k"><h3>{t}</h3><p>{tx}</p>{p.rij(ls)}</div>')
deel('Vuur en rook','De meeste branden beginnen door mensen, vaak bij het vrijbranden van grond voor een tuin of akker.',[
 kb('bosbranden-in-de-molukken','Hoe ontstaan bosbranden?'), kb('bosbranden-in-de-molukken-wat-betekent-een-warmtepunt-van-nasa-op-de-moza-kaart','Wat betekent een warmtepunt op de kaart?'),
 kb('rook-en-fijnstof-boven-ambon-wat-betekent-het-voor-je-gezondheid','Rook boven Ambon: wat doet dat met je gezondheid?'), kb('vluchten-ambon-uitgevallen-door-rook','Waarom vallen vluchten uit door rook?'),
 kb('land-vrijmaken-met-vuur-wet-indonesie','Wat zegt de wet over vuur?')])
deel('Aarde en water','Rond de Bandazee komen aardplaten samen. Daarom beeft de aarde er vaak en zijn er vulkanen.',[
 kb('de-molukken-en-de-ring-van-vuur-waarom-beeft-de-aarde-er-zo-vaak','Waarom beeft de aarde er zo vaak?'), kb('tsunamis-in-de-molukken-hoe-vaak-komen-ze-voor-en-waar-is-het-risico-het-grootst',"Tsunami's: waar is het risico het grootst?"),
 kb('welke-vulkanen-zijn-er-in-de-molukken','Welke vulkanen zijn er?'), kb('aardbeving-ambon-2019','De aardbeving van Ambon in 2019'),
 kb('overstromingen-en-aardverschuivingen-op-ambon-waar-en-wanneer','Overstromingen op Ambon')])
deel('Bos, zee en dieren','In het noorden verdween tussen 2001 en 2024 ongeveer 180.000 hectare oud bos, het meeste op Halmahera.',[
 kb('ontbossing-in-de-molukken','Hoeveel bos verdwijnt er?'), kb('nikkelmijnen-halmahera','Nikkelmijnen op Halmahera'), kb('klimaatverandering-in-de-molukken','Wat merkt je familie van klimaatverandering?'),
 kb('welke-dieren-leven-alleen-in-de-molukken-van-molukse-kakatoe-tot-babirusa','Welke dieren leven alleen hier?'), kb('sasi-op-haruku-kei-en-aru-hoe-beschermt-het-molukse-adatverbod-nu-zee-en-bos','Hoe beschermt sasi zee en bos?')])
p.h('</div>')
p.h('<h2>Je familie woont er. Wat kun je <em>doen</em>?</h2>')
p.tegels([kb('familie-helpen-na-aardbeving-molukken','Zo help je familie na een aardbeving'), kb('hulp-bij-rampen-in-de-molukken','Zo geef je veilig geld na een ramp'), kb('nieuws-over-rampen-in-de-molukken','Waar vind je betrouwbaar nieuws?'), kb('tsunamialarm-in-de-molukken-hoe-werken-de-waarschuwingen-van-de-bmkg','Zo werkt het tsunamialarm')])
p.h('<h2>Mensen die in <em>actie</em> komen</h2>')
p.tegels([le('de-helden-die-zorgen-voor-de-schone-stranden-op-ambon','De helden van de schone stranden op Ambon','14 januari 2025'), le('ambon-green-festival-voor-beter-afvalbeheer','Ambon Green Festival','4 maart 2024'),
 le('the-mulung-verzamelt-61-vuilniszakken-en-660-kilo-afval-voor-de-kust-van-latuhalat','The Mulung haalt 660 kilo afval op','12 februari 2024'), le('jongerenbeweging-uit-bati-wederom-de-straten-van-ambon-op','Jongeren uit Bati gaan opnieuw de straat op','10 februari 2023')])
p.h('<h2>Eerder <em>gebeurd</em></h2><div class="k">' + p.rij([
 le('kaart-van-de-week-branden-2-november-2026','Veel branden op Tanimbar','2 november 2026'), le('lucht-boven-ambon-klaart-op-vliegveld-weer-open','Lucht boven Ambon klaart op, vliegveld weer open','23 oktober 2026'),
 le('rook-van-bosbranden-hangt-over-ambon-scholen-dicht-vluchten-geschrapt','Rook over Ambon: scholen dicht, vluchten geschrapt','15 oktober 2026'), le('al-weken-bos-en-landbranden-op-seram-buru-en-taliabu','Al weken branden op Seram, Buru en Taliabu','9 oktober 2026'),
 le('ambon-geteisterd-door-noodweer-modderstromen-en-aardverschuiving-eisen-hun-tol','Noodweer op Ambon','24 juni 2025'), le('zware-aardbeving-van-79-treft-eiland-babar-tsunami-waarschuwing-afgegeven-verspreid-over-molukken','Zware aardbeving bij Tanimbar en Babar','9 januari 2023')]) + '</div>')
D[p.slug] = (p, 'De verdere uitleg over natuur vind je in de <a href="/kennisbank">kennisbank</a>.')

# 2 ZORG ---------------------------------------------------------------
p = P('zorg-en-gezondheid')
p.h(hero('h-roze', 'Zorg en gezondheid in de Molukse <em>familie</em>', 'Zorg je voor je ouder? Maak je je zorgen over je eigen gezondheid? Kies wat bij jou past.'))
p.h('<h2>Waar loop je <em>tegenaan</em>?</h2>')
def sit(t, tx, ls, o=''): p.h(f'<details{o}><summary>{t}</summary><div><p>{tx}</p>{p.rij(ls)}</div></details>')
sit('Mijn vader of moeder wordt vergeetachtig','Ga samen naar de huisarts en vraag naar een casemanager dementie. Dat kan ook als er nog geen diagnose is. Schrijf vooraf op wat je merkt en wanneer.',[kb('dementie-bij-je-molukse-ouder-hoe-ga-je-ermee-om','Dementie bij je Molukse ouder'), le('buah-hati-start-huiskamer-risico-op-dementie-is-alarmerend-ook-binnen-molukse-gemeenschap','De huiskamer van Buah Hati in Tiel','22 april 2023')],' open')
sit('Ik zorg voor familie en het wordt zwaar','Dan ben je mantelzorger en daar hoort steun bij. De gemeente moet je helpen, bijvoorbeeld met vervangende zorg. Werk je? Dan kun je zorgverlof opnemen.',[kb('mantelzorg-voor-je-molukse-grootouders-hoe-hou-je-het-vol','Mantelzorg: hoe hou je het vol?'), kb('betaald-zorgen-voor-je-ouder-pgb','Betaald zorgen voor je ouder met een pgb'), le('leeswijzer-drie-boeken-voor-mantelzorgers','Drie boeken voor mantelzorgers','4 november 2026')])
sit('Oma of opa kan niet meer alleen wonen','Er zijn verpleeghuizen, woonzorgcentra en woongroepen voor Indische en Molukse ouderen. Meestal heb je een Wlz-indicatie van het CIZ nodig.',[kb('mijn-molukse-oma-kan-niet-meer-alleen-wonen-welke-zorg-is-er','Welke zorg is er?'), kb('verpleeghuis-voor-molukse-en-indische-ouderen-waar-vind-je-er-een','Verpleeghuizen op de kaart'), kb('ouders-bij-je-in-huis-mantelzorgwoning-of-kangoeroewoning','Je ouders bij je in huis'), le('achter-de-foto-rumah-kita','Een rondje door Rumah Kita in Wageningen','10 november 2026')])
sit('Heb ik meer kans op diabetes of hoge bloeddruk?','Uit onderzoek blijkt dat Molukkers in Nederland vaker diabetes en een hoge bloeddruk hebben. Dat zegt nog niets over jou. Wil je het weten, laat je dan testen bij de huisarts.',[kb('krijgen-molukkers-vaker-diabetes','Krijgen Molukkers vaker diabetes?'), kb('hebben-molukkers-meer-kans-op-hart-en-vaatziekten','Hart- en vaatziekten'), le('promotieonderzoek-over-de-gezondheid-van-molukkers-in-nederland','Het onderzoek van Adee Bodewes','23 juni 2022')])
sit('Het verleden van mijn familie zit me dwars','Je hoeft er niet alleen mee te blijven lopen. Begin bij je huisarts en vertel over je achtergrond. Er zijn ook hulpverleners die de Molukse geschiedenis kennen.',[kb('last-van-wat-mijn-molukse-ouders-of-grootouders-meemaakten-waar-kan-ik-terecht','Waar kan ik terecht?'), kb('hoe-vind-je-een-hulpverlener-die-je-molukse-achtergrond-begrijpt','Een hulpverlener die je begrijpt'), kb('wat-zijn-molukse-traumas-en-hoe-ga-je-ermee-om',"Wat zijn Molukse trauma's?")])
sit('Ik mis iemand of voel me alleen','Praat erover met iemand die je vertrouwt. Ook je kerk, moskee, wijkvereniging of huisarts kan met je meedenken.',[kb('hoe-ga-je-om-met-rouw-en-verlies','Rouw en verlies in een Molukse familie'), kb('eenzaamheid-bij-molukse-ouderen-wat-kun-je-doen','Eenzaamheid bij ouderen')])
p.h('<h2>Wat onderzoek <em>laat zien</em></h2><div class="g3">'
 '<div class="k n"><b>23,9%</b><span>van de Molukkers van 65 tot 75 jaar gebruikte in 2017 medicijnen tegen diabetes. Bij mensen met een Nederlandse achtergrond was dat 12,2%.</span></div>'
 '<div class="k n"><b>26%</b><span>van de ondervraagden in negentien Molukse wijken zei in 2012 en 2013 een hoge bloeddruk te hebben. Bij alle Nederlanders was dat 17 tot 18%.</span></div>'
 '<div class="k n"><b>3 op de 10</b><span>mantelzorgers van iemand met dementie denken de zorg nog hooguit een jaar vol te houden. Dit cijfer gaat over heel Nederland.</span></div></div>'
 '<p class="bron">Bronnen: CBS, Molukkers in Nederland (2020), onderzoek in negentien Molukse wijken (2012 en 2013) en de Dementiemonitor (2026) van Alzheimer Nederland en Nivel. De uitleg staat in de artikelen op deze pagina.</p>')
p.h('<h2>Nieuws over <em>zorg</em></h2>')
p.tegels([le('onderzoek-intergenerationeel-trauma-open-universiteit','Hoe werkt de geschiedenis van je ouders en grootouders door?','24 december 2026'), le('diabetes-molukkers-huisarts','400.000 Nederlanders hebben diabetes zonder het te weten','18 november 2026'),
 le('mantelzorg-dementie-molukse-families','Mantelzorgers bij dementie lopen op hun tandvlees','12 november 2026'), le('badminton-clinics-voor-de-molukse-gemeenschap-het-is-belangrijk-dat-we-gezond-blijven-op-alle-vlakken','Badminton voor de Molukse gemeenschap','4 mei 2024')], attr=NIEUWS % 'zorg')
p.h('<h2>Handig om te <em>weten</em></h2>')
p.tegels([kb('hulp-bij-digid-bankieren-en-post-voor-molukse-ouderen','Hulp bij DigiD, bankieren en post'), kb('wat-is-de-landelijke-stichting-molukse-ouderen-lsmo','Wat doet de LSMO?'), kb('wat-is-stichting-pelita-hulp-voor-indische-en-molukse-nederlanders','Wat doet Stichting Pelita?'), kb('ziek-worden-in-de-molukken-hoe-werkt-de-zorg','Ziek worden in de Molukken')])
D[p.slug] = (p, 'Deze pagina geeft algemene informatie en vervangt geen arts. Heb je klachten? Bel je huisarts. Bij spoed en levensgevaar bel je 112. Denk je aan zelfdoding? Bel 113 of gratis 0800-0113, dag en nacht.')

# 3 SLAVERNIJ ----------------------------------------------------------
p = P('slavernijverleden')
p.h(hero('h-zwart', 'Slavernij en koloniaal <em>verleden</em>', 'Het begon met kruidnagel en nootmuskaat. Volg wat er op de Molukken gebeurde, van de eerste Nederlandse schepen tot het onderzoek van nu.'))
p.h('<h2>Van 1599 tot <em>nu</em></h2><div class="tl">')
def st(j, tx, l=None): p.h(f'<div><b>{j}</b><p>{tx}</p>' + (p._a(l) if l else '') + '</div>')
K = lambda s,t: ('/kennisbank/'+s, t, '')
st('1599 en 1605','De eerste Nederlandse schepen komen bij Ambon aan. In 1605 neemt de VOC het Portugese fort op Ambon over.',K('wanneer-begon-het-gedeelde-verleden-van-nederland-en-de-molukken','Hoe begon het gedeelde verleden?'))
st('1621','De VOC verovert de Banda-eilanden onder leiding van Jan Pieterszoon Coen. Het grootste deel van de bevolking wordt gedood, verdreven of tot slaaf gemaakt.',K('banda-1621-wat-deed-jp-coen-op-de-molukse-banda-eilanden','Lees over Banda in 1621'))
st('Na 1621','Het land op Banda wordt verdeeld in perken. Tot slaaf gemaakten moeten er nootmuskaat oogsten voor de VOC.',K('wat-was-het-perkeniersstelsel-op-banda','Hoe werkte het perkeniersstelsel?'))
st('17e eeuw','Met gewapende vloten laat de VOC kruidnagelbomen kappen die buiten haar controle groeien.',K('wat-waren-de-hongitochten-van-de-voc-in-de-molukken','Wat waren de hongitochten?'))
st('1651 tot 1655','Oorlog op Hoamoal in West-Seram. De VOC laat de overlevenden weghalen en over andere eilanden verspreiden.',K('wat-gebeurde-er-op-hoamoal-in-west-seram','Wat gebeurde er op Hoamoal?'))
st('1860','Op 1 januari wordt slavernij verboden in Nederlands-Indië. Dat geldt niet overal: in de sultanaten Ternate en Tidore komen de laatste 4449 mensen pas in 1879 vrij.',K('wanneer-werd-slavernij-in-de-molukken-afgeschaft','Wanneer werd slavernij afgeschaft?'))
st('2022','Premier Rutte biedt op 19 december excuses aan voor de trans-Atlantische slavernij. Over slavernij in Nederlands-Indië gaan die excuses niet.',le('rutte-biedt-excuses-slavernij-aan-het-verleden-werkt-door-in-het-heden','Lees het nieuws van toen'))
st('2024','Voorouderschedels uit Tanimbar komen thuis, via een Moluks-Nederlandse stichting.',K('molukse-voorwerpen-musea-teruggave','Molukse voorwerpen in musea'))
st('2026','De Protestantse Kerk laat onderzoeken welke rol de kerk speelde in de slavernij.',le('protestantse-kerk-slavernijverleden-molukse-kerken','Lees over het onderzoek'))
p.h('</div>')
p.h('<h2>Moeilijke <em>vragen</em></h2>')
p.tegels([kb('waren-molukkers-zelf-ook-betrokken-bij-slavernij','Waren Molukkers zelf ook betrokken?'), kb('bestond-er-al-slavernij-in-de-molukken-voor-de-voc','Bestond er al slavernij vóór de VOC?'), kb('waar-kwamen-de-tot-slaaf-gemaakten-op-banda-vandaan','Waar kwamen de tot slaaf gemaakten vandaan?'),
 kb('waarom-gaat-de-herdenking-van-het-slavernijverleden-vooral-over-suriname-en-de-caraiben','Waarom gaat het vooral over Suriname?'), kb('hoe-gebruikte-nederland-de-afschaffing-van-slavernij-in-de-molukken','Hoe gebruikte Nederland de afschaffing?'), kb('hoe-wordt-slavernij-in-de-molukken-herdacht','Hoe wordt het herdacht?')], 'g3')
p.h('<h2>Het verhaal van <em>Banda</em> zelf</h2><div class="g2"><div class="k"><h3>De Wandan op Kei</h3><p>Een deel van de Bandanezen ontsnapte in 1621. Hun nakomelingen wonen nog op Kei.</p>' + p.rij([kb('wie-zijn-de-wandan-op-kei','Wie zijn de Wandan?')]) + '</div><div class="k"><h3>Een eigen geschiedenisboek</h3><p>De Hikayat Neirabatij is een handschrift over de geschiedenis van Banda.</p>' + p.rij([kb('hikayat-neirabatij-handschrift-geschiedenis-banda','Wat is de Hikayat Neirabatij?')]) + '</div></div>')
p.h('<h2>Nieuws en <em>debat</em></h2>')
p.tegels([le('voc-mentaliteit-wat-is-jouw-aandeel','VOC-mentaliteit: wat is jouw aandeel?','12 maart 2024'), le('in-zuid-holland-komen-bordjes-bij-panden-met-link-slavernijverleden','Bordjes bij panden met een link naar slavernij','9 juni 2023'),
 le('talkshow-luisteren-naar-de-stilte-slavernij-in-voormalig-nederlands-indi','Talkshow over slavernij in Nederlands-Indië','26 januari 2023'), le('opinie-molukse-gemeenschap-verdient-plekje-aan-tafel-in-zoektocht-naar-passend-excuses','Opinie: een plek aan tafel bij de excuses','8 december 2022'),
 le('motie-aangenomen-onderzoek-plek-voor-antikoloniale-verzetsstrijders-in-ons-onderwijs','Kamer wil verzetsstrijders in het onderwijs','1 december 2022'), le('adviesorgaan-adviseert-over-teruggave-koloniale-roofkunst-wat-gebeurt-er-met-molukse-objecten','Wat gebeurt er met Molukse objecten?','4 augustus 2022')], attr=NIEUWS % 'slavernij')
p.h('<h2>Lezen en <em>zien</em></h2>')
p.tegels([le('leeswijzer-specerijen-molukken','Drie boeken over de specerijen','9 december 2026'), le('eerste-nederlandstalige-versie-molo-uku-verschijnt-14-mei-2024','Graphic novel Molo Uku in het Nederlands','8 april 2024'), le('recensie-staat-amp-slavernij-eindelijk-een-eerlijk-boek-over-de-oneerlijkheid-van-slavernij','Recensie: Staat en slavernij','13 juli 2023'), le('waar-vind-je-molukse-helden-en-heldinnen-in-het-nederlandse-straatbeeld','Molukse helden in het straatbeeld','13 oktober 2022')])
D[p.slug] = (p, 'Over de tijd na 1951 en de excuses van 2026 gaat het dossier <a href="/erkenning">Van excuses naar erkenning</a>.')

# 4 TAAL ---------------------------------------------------------------
p = P('moluks-maleis')
p.h(hero('h-blauw', 'Leer <em>Moluks Maleis</em>', 'De taal van thuis, van oma en van Ambon. Begin met een paar zinnen en kijk daarna waar je verder leert.'))
p.h('<h2>Zeg het <em>vandaag</em></h2><table><tbody>' + ''.join(f'<tr><td lang="abs">{a}</td><td>{b}</td></tr>' for a,b in [('Ale bae?','Gaat het goed met je?'),('Beta bae.','Het gaat goed met mij.'),('Dangke!','Dank je wel!'),('Beta pung nama …','Mijn naam is …'),('Beta seng tau.','Ik weet het niet.'),('Selamat ulang tahun','Gefeliciteerd met je verjaardag')]) + '</tbody></table>'
 '<p class="bron">Let op: <b>ale</b> en <b>ose</b> (jij) gebruik je bij vrienden en leeftijdgenoten. Bij ouderen gebruik je een familiewoord of titel. Er is geen vaste spelling, dus je ziet ook andere schrijfwijzen.</p>')
p.tegels([kb('hoe-zeg-je-hallo-en-dank-je-wel-in-het-moluks-maleis','Meer groeten en wensen'), kb('beleefd-praten-met-je-molukse-oma-of-opa-welke-woorden-gebruik-je','Beleefd praten met oma en opa')])
p.h('<h2>Tel tot <em>tien</em></h2><div class="tel">' + ''.join(f'<span><b>{i}</b><i lang="abs" style="font-style:normal">{w}</i></span>' for i,w in enumerate('satu dua tiga ampa lima anam tuju dalapang sambilang sapulu'.split(),1)) + '</div>')
p.h('<h2>Zo leer je <em>verder</em></h2><div class="g3">')
deel('1. Leer woorden','Schrijf op wat je thuis hoort en leer elke dag een paar woorden.',[kb('woordenlijst-moluks-maleis','Woordenlijst met 82 woorden'), kb('tellen-in-het-moluks-maleis-getallen-dagen-en-maanden','Getallen, dagen en maanden'), kb('nederlandse-woorden-in-het-moluks-maleis-welke-ken-je','Nederlandse woorden die je al kent')])
deel('2. Maak zinnen','Eerst wie iets doet, dan wat er gebeurt. Werkwoorden veranderen nooit.',[kb('zin-in-het-moluks-maleis-beta-pung-seng-su','Zo werkt een zin'), kb('moluks-maleis-voor-op-reis-zinnen-voor-in-ambon','Zinnen voor op reis')])
deel('3. Volg les','Er zijn cursussen, lesboeken en een app. Vraag familie om Maleis tegen je te praten.',[kb('hoe-leer-ik-ambonees-maleis','Cursus, lesboek of online'), kb('hoe-leer-je-je-kind-moluks-maleis','Zo leer je het je kind')])
p.h('</div>')
p.h('<h2>Woorden met een <em>verhaal</em></h2>')
p.tegels([kb('wat-betekent-ale-rasa-beta-rasa','Ale rasa beta rasa'), kb('wat-betekenen-molukse-uitroepen-zoals-sio','Sio en andere uitroepen'), kb('wat-betekent-pulang-terug-naar-huis-in-de-molukken','Pulang'), kb('molukse-spreekwoorden-en-uitdrukkingen-wat-betekenen-ze','Spreekwoorden'), kb('molukse-bijnamen-en-koosnaampjes-wat-betekenen-ze','Bijnamen en koosnaampjes'), kb('moluks-maleis-social-media-jongeren-woorden','Woorden van jongeren'), le('woord-van-de-week-rapat','Rapat','20 november 2026'), le('de-molukse-ik-hou-van-jou-die-hoor-je-niet-maar-voel-je-wl','De Molukse ‘ik hou van jou’','2 juli 2023')], 'g4')
p.h('<h2>Welke taal is het <em>eigenlijk</em>?</h2><div class="g2"><div class="k"><h3>Maleis is geen Indonesisch</h3><p>Allebei komen ze uit het Maleis, maar het zijn twee aparte talen. Moluks Maleis heeft veel woorden uit het Portugees en het Nederlands.</p>' + p.rij([kb('moluks-maleis-en-bahasa-indonesia-wat-is-het-verschil','Wat is het verschil?'), kb('welke-taal-spreken-molukkers','Welke taal spreken Molukkers?')]) + '</div><div class="k"><h3>De oude talen van de eilanden</h3><p>Naast het Maleis zijn er bahasa tanah, de talen van het dorp en het eiland.</p>' + p.rij([kb('hoe-leer-ik-de-oude-taal-van-mijn-dorp-bahasa-tanah','Hoe leer ik bahasa tanah?'), L('/kaarten/talen-molukken','Talen op de kaart','Kaart'), kb('papoea-talen-in-de-noord-molukken','Papoea-talen op Ternate en Halmahera')]) + '</div></div>')
p.h('<h2>Verhalen over de <em>taal</em></h2>')
p.tegels([le('leeswijzer-feestdagen-ambon-taal','Met de feestdagen naar Ambon: praat en zing mee','2 december 2026'), le('terugblik-op-lancering-taalplatform-totaal-moluks','Totaal Moluks: 4000 downloads in de eerste dagen','22 mei 2024'), le('het-gemak-van-moluks-maleis-leren-anno-2024','Het gemak van Moluks-Maleis leren','22 mei 2024'), le('7-vragen-aan-jamie-schaduw-over-investeren-in-het-moluks-maleis','7 vragen aan Jamie Schaduw','19 november 2022'), le('maleise-les-op-school-wat-was-het-en-waarom-is-het-er-niet-meer','Maleise les op school: waarom is het er niet meer?','2 juli 2022')], attr=NIEUWS % 'moluks maleis')
D[p.slug] = (p, 'Zoek je een woord uit de geschiedenis of de politiek? Kijk in de <a href="/begrippen">begrippenlijst</a>.')

# 5 FILM EN MUZIEK (geen artikelen over Joenoes Polnaija) ---------------
p = P('film-en-muziek')
p.h(hero('h-licht', 'Molukse film en <em>muziek</em>', 'Van Massada tot SMANDEM. en van De Punt tot films uit Ambon. Kijk, luister en leer de makers kennen.'))
p.h('<h2>Wat ga je <em>kijken</em>?</h2><div class="g3">')
deel('Films','De Punt (2009) gaat over de treinkaping. Pulang (2024) over een vader die teruggaat naar zijn oude wijk.',[kb('films-documentaires-podcasts-over-molukkers','Alle films, series en podcasts'), le('film-over-genegeerde-genocide-op-west-papoeas-draait-sinds-vandaag-in-de-bioscoop','The Promise, over West-Papoea','22 mei 2025')])
deel('Series en podcast','Willem Hully vraagt wat het Molukse verhaal betekent voor de vierde generatie. Kaja Sariwating zoekt naar thuis.',[le('dekat-di-hati-docuserie-tv-drenthe','Dekat di Hati','24 november 2026'), le('eerste-vier-afleveringen-rindu-te-zien-ik-ben-geen-filmmaker-ik-wil-gewoon-een-verhaal-vertellen-exfjm','RINDU: bekijk de afleveringen','13 september 2024'), le('podcast-over-molukkers-die-terugkeerden-genomineerd-voor-prijs-verhalen-die-zelden-worden-gehoord','Podcast over Molukkers die terugkeerden','19 juni 2025')])
deel('Films uit Ambon','Korte films in het Ambonees Maleis, met Nederlandse ondertiteling.',[le('pandangan-maluku-filmreeks-amp-filmavond-met-molukse-verhalen','Filmreeks Pandangan Maluku','22 mei 2025'), le('filmavond-maluku-shorts-met-totaal-moluks-deze-film-komt-wel-binnen','Filmavond Maluku Shorts','18 november 2023')])
p.h('</div>')
p.h('<h2>Maak kennis met de <em>makers</em></h2>')
p.tegels([le('eerste-molukse-filmmaker-op-het-international-film-festival-rotterdam-dit-is-een-droom-die-uitkomt','Uriël Matahelumual','Filmmaker'), le('crowdfunding-filmmaker-morris-maturbongs-voor-en-leid-ons-niet-in-bekoring','Morris Maturbongs','Filmmaker'), le('maak-de-documentaire-salam-sarane-op-maluku-mogelijk-en-doneer','Het team van Salam Sarane','Documentaire'), le('jooz-over-de-echtheid-van-zijn-muziek-de-juiste-mensen-bereiken-en-doen-wat-mij-gelukkig-maakt-dan-heb-ik-altijd-gewonnen','Jooz','Rapper en songwriter'),
 le('het-frisse-geluid-van-smandem-een-band-om-als-molukkers-trots-op-te-zijn','SMANDEM.','Band'), le('de-molukse-rockband-satu-garis-verlegt-met-een-nieuwe-single-wederom-de-grenzen-van-de-muziekscene-op-de-molukken','Satu Garis','Rockband van de Molukken'), kb('de-molukse-band-massada','Massada'), le('waarom-we-vaker-naar-molukse-theatermakers-moeten-gaan','Noreen Tatuhey en Menno Bandini','Theater')], 'g4')
p.h('<h2>Bijna honderd jaar <em>muziek</em></h2><div class="g2"><div class="k"><h3>Van Hawaiian tot hiphop</h3><p>Vanaf de jaren twintig speelden Molukse muzikanten een grote rol in de Hawaiian-muziek. In 1980 had Massada een nummer 1-hit met Sajang é.</p>' + p.rij([kb('wat-is-molukse-muziek-van-hawaiian-tot-hiphop','De geschiedenis in het kort'), kb('de-hawaiiangitaar-bij-molukkers-hoe-werd-hij-zo-populair','De Hawaiiangitaar'), kb('wat-is-lagu-lagu','Wat is lagu-lagu?'), kb('ambon-unesco-muziekstad','Ambon, muziekstad van UNESCO')]) + '</div><div class="k"><h3>Trom, gong en dans</h3><p>De tifa is de Molukse trom, totobuang is een gongspel. Wil je zelf leren spelen of dansen? Dat kan ook in Nederland.</p>' + p.rij([kb('wat-is-een-tifa','Wat is een tifa?'), kb('wat-is-totobuang','Wat is totobuang?'), kb('welke-traditionele-molukse-dansen-zijn-er-van-cakalele-tot-lenso','Welke dansen zijn er?'), kb('molukse-dans-of-tifa-leren-in-nederland','Dans of tifa leren in Nederland')]) + '</div></div>')
p.h('<h2>Op het <em>podium</em></h2>')
p.tegels([le('over-n-generatie-zijn-molukkers-een-eeuw-in-nederland-zijn-wij-moluks-genoeg-in-2051','Moluks in 2051: makers over de toekomst','5 december 2024'), le('handtohand-brengt-een-stedelijke-vibe-naar-ambon-cocktails-van-sopi-en-een-moshpit','HANDTOHAND: underground op Ambon','29 april 2024'), le('fotos-van-north-sea-jazz-ook-de-molukse-geschiedenis-klinkt-door-in-de-nederlandse-jazz-en-hiphop',"Foto's van North Sea Jazz",'14 juli 2023'), le('organisatie-moluccan-vibes-is-klaar-voor-3e-editie-in-de-laurenskerk','Moluccan Vibes in de Laurenskerk','18 januari 2023')], attr=NIEUWS % 'film en muziek')
D[p.slug] = (p, 'Wil je erheen? In de <a href="/evenementen">agenda</a> staan concerten, filmavonden en pesta’s.')

# Dossier erkenning bestaat al; deze artikelen horen daar vast bij
ERK = ['kabinet-erkenningstraject-molukkers-kitlv','uitkomst-peiling-onderzoek-75-jaar-molukkers','limo-bijeenkomst-alphen-aan-den-rijn-vervolg-excuses','papoeas-jetten-erkenning-molukse-jongeren','motie-ceder-erkenning-molukkers-motie-van-het-jaar','vier-maanden-na-de-excuses-nog-geen-instituut-onderzoek-molukse-geschiedenis','premier-jetten-biedt-molukse-gemeenschap-na-75-jaar-excuses-aan-namens-regering-u-wordt-gezien','weduwen-van-knil-militairen-krijgen-alsnog-25000-backpay','deze-week-toen-het-gebaar-2001','toelichting-op-weigering-van-salaris-en-pensioen-knil-militairen-zit-vol-gejok','staat-betaalt-salarissen-nog-steeds-niet-uit-aan-weduwen-dat-kost-2-miljard','nieuw-voorstel-backpayregeling-raakt-mogelijk-ook-honderden-molukse-weduwen']
waar = {'/lezen/'+s: 'erkenning' for s in ERK}
uit = pathlib.Path('dist/dossiers'); uit.mkdir(parents=True, exist_ok=True)
for slug, (p, slot) in D.items():
    for u in p.links:
        if u in waar: raise SystemExit(f'DUBBEL: {u} in {waar[u]} en {slug}')
        waar[u] = slug
    t = p.klaar(slot)
    if slug == 'film-en-muziek' and any(x in t.lower() for x in ('polnaija','joenoes','jang-padede','jones')): raise SystemExit('Joenoes op film-en-muziek')
    if t.count('<div') != t.count('</div>'): raise SystemExit('div niet gelijk: '+slug)
    (uit / f'{slug}.html').write_text(t); print(slug, len(t), len(p.links), 'links')
v = {u[7:]: s for u, s in waar.items() if u.startswith('/lezen/')}
pathlib.Path('dossiers/verdeling.json').write_text(json.dumps(v, indent=1, ensure_ascii=False)); print(len(v), 'artikelen verdeeld')

# zet de verdeling in bron/header.html (blok mz-dossier-js)
import re
h = pathlib.Path('bron/header.html'); x = h.read_text()
groep = {}
for a, d in v.items(): groep.setdefault(d, []).append(a)
nieuw = '/*VERDELING*/' + json.dumps(groep, ensure_ascii=False, separators=(',', ':')) + '/*EINDE*/'
x, n = re.subn(r'/\*VERDELING\*/.*?/\*EINDE\*/', lambda m: nieuw, x, flags=re.S)
if n != 1: raise SystemExit('VERDELING niet gevonden in header.html')
h.write_text(x)
