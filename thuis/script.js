/* MOZA voorpagina, gebouwd door thuis/bouw.py. Niet hier bewerken. De vorige voorpagina staat bewaard in de tak voorpagina-klassiek. */
(function(){
var PADEN=['/','/nieuwe-voorpagina'];
var d=document,H=d.documentElement,P=location.pathname.replace(/\/+$/,'')||'/';
if(PADEN.indexOf(P)<0||/squarespace\.com$/.test(location.hostname))return;
var gestart=0;
function start(){if(gestart)return;gestart=1;
if(d.getElementById('mzth-css'))return;
var D=__DATA__;
H.classList.add('mzth');
var s=d.createElement('style');s.id='mzth-css';s.textContent=D.css;d.head.appendChild(s);
var T=null,KL=true; /* KL: was wachten op de omgezette kleuren, nu niet meer nodig */
function zet(){
 if(T)return true;var pg=d.getElementById('page');if(!pg)return false;
 T=d.createElement('div');T.id='mzth';T.innerHTML=D.html;pg.insertBefore(T,pg.firstChild);boven();leef();return true}
/* De kop van de site staat vast bovenin en wordt met script opgebouwd. Daar wachten we niet meer op: de pagina is meteen te zien, met de goede ruimte erboven, en de kop komt erbij zodra hij klaar is. */
function boven(){var th=window.mzToenH||0,K='mzthp'+th,b=window.innerWidth,oud=0,gelijk=0,n=0,kop=false,on=null;
 try{var o=JSON.parse(localStorage.getItem(K));if(o&&Math.abs(o[0]-b)<40)on=o[1]}catch(x){}
 oud=on||(b<980?139+th:208);T.style.paddingTop=oud+'px';
 /* telefoon: meteen een stilstaande kop in precies dezelfde maten; de echte schuift er zonder sprong overheen */
 var nep=null;if(b<980)try{nep=d.createElement('div');nep.id='mzth-nep';
  var S=function(p,w){return '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="'+(w||2.2)+'" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'+p+'</svg>'},ct=d.querySelector('#header .icon-cart-quantity'),fe=window.mzFeest;
  nep.innerHTML='<div class="r1"><a class="logo" href="/" aria-label="MOZA voorpagina"><span class="moza-logo"></span></a><span class="sp"></span><span class="ib">'+S('<path d="M3 19 8 5l5 14M4.8 14h6.4"/><path d="M15 19l3.5-9 3.5 9M16 16.5h5"/>')+'</span><span class="ib">'+S('<path d="M20 14.5A8 8 0 1 1 9.5 4a6.5 6.5 0 0 0 10.5 10.5z"/>')+'</span><a class="cart" href="/cart" aria-label="Winkelmandje">'+S('<path d="M6 8h12l-1 13H7z"/><path d="M9 8V6a3 3 0 0 1 6 0v2"/>')+'<b>'+((ct&&parseInt(ct.textContent,10))||0)+'</b></a><a class="don" href="/doneer">Doneer</a></div><div class="r2"></div><div class="zw"><a class="zm" href="/search">'+S('<circle cx="10.5" cy="10.5" r="6.5"/><path d="M20 20l-4.8-4.8"/>',2.8)+'<span>Zoek op MOZA</span></a>'+(th?'<div class="vd" style="height:'+th+'px">'+(fe&&fe.t?'<i>Vandaag</i><b></b>':'')+'</div>':'')+'</div>';
  if(fe&&fe.t&&th)nep.querySelector('.vd b').textContent=fe.t;d.body.appendChild(nep)}catch(x){}
 function toon(){if(kop)return;kop=true;H.classList.remove('mzth-kop');if(nep)setTimeout(function(){nep.remove()},300)}
 H.classList.add('mzth-kop');setTimeout(toon,3000);if(window.mzKlaar)window.mzKlaar();
 function meet(){if(window.pageYOffset>4){toon();return}
  var h=parseFloat(H.style.getPropertyValue('--moza-hb'))||0;if(h<150)return;
  var p=Math.max(0,Math.round(h-T.getBoundingClientRect().top-window.pageYOffset));
  /* zolang de kop nog groeit niet meebewegen, anders verspringt de pagina */
  if(p===gelijk){if(p!==oud&&(kop||p>=oud||n>14)){oud=p;T.style.paddingTop=p+'px'}if(p===oud){toon();try{localStorage.setItem(K,JSON.stringify([window.innerWidth,p]))}catch(x){}}}
  gelijk=p}
 (function tik(){meet();if(++n<30)setTimeout(tik,n<20?120:500)})();
 window.addEventListener('resize',function(){setTimeout(meet,60);setTimeout(meet,250)});}
function proef(){
 var q=function(s){return T.querySelector(s)},qa=function(s){return [].slice.call(T.querySelectorAll(s))};
 /* groet: tijd van de dag, of de feestgroet; voornaam alleen als je bent ingelogd in Mijn MOZA */
 var n=new Date(),u=+new Intl.DateTimeFormat('en-GB',{timeZone:'Europe/Amsterdam',hour:'numeric',hourCycle:'h23'}).format(n);
 var dl=q('[data-pb-datum]');if(dl)dl.textContent=new Intl.DateTimeFormat('nl-NL',{timeZone:'Europe/Amsterdam',weekday:'long',day:'numeric',month:'long'}).format(n);
 var nm='';try{if(/SiteUserInfo=[^;]*authenticated(%22%3A|":)true/.test(d.cookie))nm=(localStorage.getItem('mz-fn')||window.__mzFn||'').trim().split(' ')[0].slice(0,30)}catch(x){}
 var g=q('[data-pb-groet]'),fe=window.mzFeest,esc=function(s){return String(s).replace(/[&<>"]/g,function(c){return{'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]})};
 if(g){if(fe&&fe.t&&/^Selamat/.test(fe.t)){var m=/^(.*?)(\.|,\s*(.*))?\s*$/.exec(fe.t);g.innerHTML='<em>'+esc(m[1])+'</em>'+(nm?', '+esc(nm):'')}
  else g.innerHTML='<em>Selamat '+(u<4||u>=18?'malam':u<11?'pagi':u<15?'siang':'sore')+'</em>'+(nm?', '+esc(nm):'')}
 /* labels in Vandaag en sinds gisteren: label · titel · waar het staat (zelfde vorm voor elke regel) */
 var IC={live:'<circle cx="12" cy="12" r="5" fill="currentColor"/>',nieuw:'<path d="M12 4v16M4 12h16"/>',bij:'<path d="M4 20l4-1 11-11-3-3L5 16z"/>',dag:'<rect x="4" y="5" width="16" height="15"/><path d="M4 10h16M9 3v4M15 3v4"/>',lezer:'<circle cx="12" cy="8" r="4"/><path d="M4 21c1-5 15-5 16 0"/>',gel:'<path d="M4 20V10M10 20V4M16 20v-8M22 20H2"/>',kb:'<path d="M4 5h7v15H4zM13 5h7v15h-7z"/>',toe:'<path d="M4 6h16M4 12h16M4 18h9M18 15v6M15 18h6"/>',nws:'<path d="M4 5h13v14H6a2 2 0 0 1-2-2zM17 9h3v8a2 2 0 0 1-2 2M8 9h5M8 13h5"/>'};
 var LN={live:'Live',nieuw:'Nieuw',bij:'Bijgewerkt',dag:'Op deze dag',lezer:'Van een lezer',gel:'Veel gelezen',kb:'Uit de kennisbank',toe:'Toegevoegd',nws:'Nieuws'};
 var waarU=function(u){u=(u||'').replace(/^https?:\/\/(www\.)?moza\.nu/,'');return /^\/kennisbank\//.test(u)?'Kennisbank':/^\/lezen\//.test(u)?'Nieuws op MOZA.nu':/^\/jaartallen/.test(u)?'Jaartallen':/^\/organisaties/.test(u)?'Organisaties':/^\/onderzoek/.test(u)?'Onderzoek':/^\/evenementen/.test(u)?'Agenda':/^\/beeldbank/.test(u)?'Levend archief':/^\/kaarten\/vluchten/.test(u)?'Vluchten Ambon':/live\.moza\.nu\//.test(u)?'Kabar Maluku':''};
 var soort=function(t,u,k){var m;
  if(m=/^Nieuw bij de organisaties: (.+?)(?: in (.+))?$/.exec(t))return ['toe',m[1],'Organisaties'+(m[2]?' · '+m[2]:'')];
  if(m=/^Nieuw onderzoek: (.+)$/.exec(t))return ['toe',m[1],'Onderzoek'];
  if(m=/^Toegevoegd aan het festivaloverzicht: (.+)$/.exec(t))return ['toe',m[1],'Festivals en pasar malams'];
  if(m=/^Nieuw in de agenda: (.+?)(?: in (.+))?$/.exec(t))return ['toe',m[1],'Agenda'+(m[2]?' · '+m[2]:'')];
  if(m=/^Nieuw in de beeldbank: (.+)$/.exec(t))return ['toe',m[1],'Levend archief'];
  if(m=/^Uit de kennisbank: (.+)$/.exec(t))return ['kb',m[1],'Kennisbank'];
  if(m=/^Bijgewerkt: (.+)$/.exec(t))return ['bij',m[1],waarU(u)];
  if(m=/^Nieuw: (.+)$/.exec(t))return ['nieuw',m[1],waarU(u)];
  if(m=/^Op deze dag in (\d{3,4}): (.+)$/.exec(t))return ['dag',m[1]+': '+m[2],'Jaartallen'];
  if(m=/^Vandaag (\d+) jaar geleden op MOZA\.nu: (.+)$/.exec(t))return ['dag',m[2],'MOZA.nu, '+m[1]+' jaar geleden'];
  if(m=/^Lezer vulde een familienaam aan bij (.+)$/.exec(t))return ['lezer','Nieuwe familienaam bij '+m[1],'Dorpspagina '+m[1]];
  if(m=/^Lezer vulde info aan voor (.+)$/.exec(t))return ['lezer','Nieuwe informatie over '+m[1],'Dorpspagina '+m[1]];
  if(m=/^Lezer vulde info aan over (.+)$/.exec(t))return ['lezer','Nieuwe informatie over '+m[1],'Kennisbank · Molukse wijken'];
  if(m=/^(Vandaag veel gelezen|Meest gelezen) in de kennisbank[^:]*: (.+)$/.exec(t))return ['gel',m[2],(waarU(u)||'MOZA.nu')+' · '+(m[1][0]==='V'?'vandaag':'deze week')];
  if(m=/^Uit Maluku: (.+)$/.exec(t))return ['live',m[1].charAt(0).toUpperCase()+m[1].slice(1),'Kabar Maluku'];
  if(k==='kop')return ['nws',t,waarU(u)||'MOZA.nu'];
  if(k==='doneer')return ['lezer',t,'Doneer'];
  if(k==='vlucht'||/vlucht/.test(t)&&/uitgevallen/.test(t))return ['live',t,'Vluchten Ambon'];
  if(k==='live'||/live\.moza\.nu\//.test(u)&&!/#h-fam/.test(u))return ['live',t,'Kabar Maluku'];
  if(/^\/lezen\//.test((u||'').replace(/^https?:\/\/(www\.)?moza\.nu/,'')))return ['nws',t,'Nieuws op MOZA.nu'];
  return null};
 var labels=function(){qa('[data-pb-vd] li').forEach(function(li){if(li.hasAttribute('data-l'))return;var a=li.querySelector('a');if(!a)return;var r=soort((a.textContent||'').trim(),a.getAttribute('href'),li.getAttribute('data-k'));li.setAttribute('data-l',r?r[0]:'');if(!r)return;
  a.innerHTML='<span class="pb-lr"><span class="pb-lb pb-lb-'+r[0]+'"><svg width="11" height="11" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="3" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'+IC[r[0]]+'</svg>'+LN[r[0]]+'</span>'+(r[2]?'<small class="pb-lw">'+esc(r[2])+'</small>':'')+'</span><span class="pb-lt">'+esc(r[1])+'</span>'})};
 labels();
 /* Veel gelezen niet dubbel: staat het al in het blok Meest gelezen, dan weg uit Vandaag */
 var zonderDubbel=function(){var g={};qa('.pb-gel a').forEach(function(a){g[a.getAttribute('href')]=1});qa('[data-pb-vd] li[data-l="gel"]').forEach(function(li){if(/· vandaag$/.test((li.querySelector('.pb-lw')||{}).textContent||''))return;var a=li.querySelector('a');if(a&&g[a.getAttribute('href')])li.parentNode.removeChild(li)})};zonderDubbel();
 /* vandaag: wat de site vandaag zelf meldt (donatie, familienaam, vlucht, live, agenda, nieuws) komt bovenaan, max 4 regels */
 var ul=q('[data-pb-vd]');
 /* minstens 5 regels op desktop (4 op telefoon): vul aan uit de reserve, zonder dubbele met Meest gelezen */
 var vul=function(){if(!ul)return;var min=window.matchMedia&&matchMedia('(min-width:980px)').matches?5:4,g={},zien={},vast=ul.querySelector('li[data-vast]:not([data-reserve])'),n=0;qa('.pb-gel a').forEach(function(a){g[(a.getAttribute('href')||'').split('?')[0]]=1});
  [].slice.call(ul.children).forEach(function(li){if(li.hasAttribute('data-reserve'))return;n++;var a=li.querySelector('a');if(a)zien[(a.getAttribute('href')||'').split('?')[0]]=1});
  [].slice.call(ul.querySelectorAll('li[data-reserve]')).forEach(function(li){var a=li.querySelector('a'),h=a?(a.getAttribute('href')||'').split('?')[0]:'';if(n<min&&h&&!g[h]&&!zien[h]){li.removeAttribute('data-reserve');li.hidden=false;if(vast)ul.insertBefore(li,vast);zien[h]=1;n++}else li.parentNode.removeChild(li)});
  labels();if(ul.children.length)ul.parentNode.hidden=false};
 var ul=q('[data-pb-vd]');if(ul&&window.mzVandaagP)window.mzVandaagP.then(function(L){var al={};qa('[data-pb-vd] a').forEach(function(a){al[a.getAttribute('href')]=1});
  var h='';L.forEach(function(x){if(x.k==='agenda')return;if(x.u&&(al[x.u]||/live\.moza\.nu\/[a-z-]*(wijk|loosdrecht|zuidoost-molukse)/.test(x.u)))return;h+='<li data-k="'+esc(x.k||'')+'"><a href="'+esc(x.u||'#')+'">'+esc(x.t)+'</a></li>'});
  if(h){ul.insertAdjacentHTML('afterbegin',h);var nk=function(li){var a=li.querySelector('a');return [(a.textContent||'').toLowerCase().replace(/^(uit maluku|nieuw[^:]*):/,'').replace(/[^a-z0-9]/g,''),(a.getAttribute('href')||'').split('?')[0].replace(/^https?:\/\/[^/]+/,'').replace(/\/$/,'')]};var zien={};[].slice.call(ul.children).forEach(function(li){var k=nk(li);if(zien[k[0]]||(k[1]&&k[1].length>1&&zien['u'+k[1]]))ul.removeChild(li);else{zien[k[0]]=1;if(k[1])zien['u'+k[1]]=1}});while(ul.children.length>8){var w=[].slice.call(ul.children).reverse().filter(function(li){return !li.hasAttribute('data-vast')})[0];if(!w)break;ul.removeChild(w)}labels();zonderDubbel()}
  vul();if(!ul.children.length)ul.parentNode.hidden=true;veel()});
 else if(ul){vul();if(!ul.children.length)ul.parentNode.hidden=true;veel()}
 /* vandaag 10 keer of vaker gelezen in de kennisbank: live opgehaald en altijd bovenaan, ook als het al bij Meest gelezen staat */
 function veel(){if(!window.fetch)return;fetch('https://moza-stats.frosty-darkness-0a9d.workers.dev/top?d=1').then(function(r){return r.json()}).then(function(L){
  var x=(L||[]).filter(function(x){return x.n>=10&&/^\/kennisbank\/./.test(x.u||'')})[0];if(!x)return;
  if(qa('[data-pb-vd] li[data-k="kop"] a').some(function(a){return (a.getAttribute('href')||'').split('?')[0]===x.u}))return;
  var zet=function(t){if(!t)return;qa('[data-pb-vd] a').forEach(function(a){if((a.getAttribute('href')||'').split('?')[0]===x.u){var li=a.parentNode;li.parentNode.removeChild(li)}});
   ul.insertAdjacentHTML('afterbegin','<li><a href="'+esc(x.u)+'">Vandaag veel gelezen in de kennisbank: '+esc(t)+'</a></li>');labels();ul.parentNode.hidden=false;
   while(ul.children.length>8){var w=[].slice.call(ul.children).reverse().filter(function(li){return !li.hasAttribute('data-vast')})[0];if(!w)break;ul.removeChild(w)}};
  var s=qa('.pb-gel a').filter(function(a){return a.getAttribute('href')===x.u})[0];s=s&&s.querySelector('span');if(s)return zet(s.textContent.trim());
  return fetch('https://live.moza.nu/kb.json').then(function(r){return r.json()}).then(function(K){zet((K.filter(function(k){return k.u===x.u})[0]||{}).t)})}).catch(function(){})}
 /* dorpsbalk: jouw dorpen (tot 3, bewaard op dit apparaat, veeg om te wisselen) of het dorp van vandaag */
 var dw=q('[data-pb-dorp]');if(dw){var dSl=dw.querySelector('[data-pb-dsl]'),dst=dw.querySelector('[data-pb-dstip]'),dTpl=dSl.querySelector('.pb-dorp').cloneNode(true),dMax=3;
  var dNaam=function(s){return s.replace(/-/g,' ').replace(/\b\w/g,function(c){return c.toUpperCase()})};
  var dLees=function(){var l=null;try{l=JSON.parse(localStorage.getItem('mz-dorpen')||'null')}catch(x){}if(!Array.isArray(l)){l=[];try{var o=JSON.parse(localStorage.getItem('mz-dorp')||'null');if(o&&o.s)l=[o]}catch(x){}}return l.filter(function(x){return x&&x.s}).slice(0,dMax)};
  var dBewaar=function(l){try{localStorage.setItem('mz-dorpen',JSON.stringify(l));if(l.length)localStorage.setItem('mz-dorp',JSON.stringify(l[0]));else localStorage.removeItem('mz-dorp')}catch(x){}};
  var dVul=function(a,x){a.href='https://live.moza.nu/'+x.s+'/?utm_source=moza&utm_medium=voorpagina';a.querySelector('[data-pb-dn]').textContent=x.n;a.querySelector('[data-pb-temp]').textContent='';a.querySelector('[data-pb-db]').textContent='Brand, weer, zee en bevingen';
   fetch('https://live.moza.nu/'+x.s+'/kort.json').then(function(r){return r.ok?r.json():null}).then(function(k){if(!k)return;a.querySelector('[data-pb-temp]').textContent=k.t!=null?k.t+'°':'';a.querySelector('[data-pb-db]').textContent=(k.b&&k.b.s!=='nieuws'&&k.b.x)||(k.wt?k.wt.charAt(0).toUpperCase()+k.wt.slice(1):'')||'Brand, weer, zee en bevingen'}).catch(function(){})};
  var dLx=dLees();try{var m=/[?&]dorp=([a-z0-9-]+)/.exec(location.search);if(m&&!dLx.some(function(x){return x.s===m[1]}))dLx=[{s:m[1],n:dNaam(m[1])}].concat(dLx).slice(0,dMax)}catch(x){}
  var dZd=dw.querySelector('.pb-zoekd'),dInp=dZd.querySelector('input'),dUl2=dZd.querySelector('[data-pb-dl]'),dMj=dZd.querySelector('[data-pb-dmijn]'),dLab=dZd.querySelector('label'),dZx=null;
  var dStip=function(){if(dst.hidden)return;var w=dSl.firstChild?dSl.firstChild.offsetWidth+8:1,n=Math.round(dSl.scrollLeft/w);[].forEach.call(dst.children,function(b,k){b.classList.toggle('aan',k===n)})};
  var dTeken=function(){var eigen=dLx.length>0;dw.querySelector('[data-pb-dvd]').textContent=eigen?(dLx.length>1?'Jouw dorpen · veeg':'Jouw dorp'):'Dorp van vandaag';dw.querySelector('[data-pb-kies]').textContent=eigen?'Dorpen kiezen':'Kies jouw dorp';
   if(eigen){dSl.innerHTML='';dLx.forEach(function(x){var a=dTpl.cloneNode(true);dVul(a,x);dSl.appendChild(a)});try{tijd()}catch(x){}}
   dSl.classList.toggle('meer',dLx.length>1);dst.hidden=dLx.length<2;dst.innerHTML=dLx.length>1?dLx.map(function(x,k){return '<button type="button" aria-label="'+esc(x.n)+'"'+(k?'':' class="aan"')+'></button>'}).join(''):'';dSl.scrollLeft=0;
   dMj.innerHTML=dLx.map(function(x,k){return '<li>'+esc(x.n)+'<button type="button" data-weg="'+k+'" aria-label="'+esc(x.n)+' weghalen">×</button></li>'}).join('');
   var vol=dLx.length>=dMax;dInp.hidden=vol;dLab.textContent=vol?'Je hebt al 3 dorpen. Haal er eerst een weg met ×.':(dLx.length?'Zoek een dorp om toe te voegen':'Zoek je dorp');dLab.className=vol?'pb-dvol':''};
  dSl.addEventListener('scroll',function(){clearTimeout(dSl._t);dSl._t=setTimeout(dStip,60)},{passive:true});
  dst.addEventListener('click',function(e2){var b=e2.target.closest('button');if(!b)return;var k=[].indexOf.call(dst.children,b);dSl.scrollTo({left:k*(dSl.firstChild.offsetWidth+8),behavior:'smooth'})});
  dTeken();
  /* tellen zonder namen: één keer per bezoek of deze lezer eigen dorpen heeft ingesteld */
  try{if(!sessionStorage.getItem('mz-dorpstel')){sessionStorage.setItem('mz-dorpstel','1');var tl=function(){ev('Voorpagina met dorp',{dorp:dLx.length?'ja':'nee',aantal:String(dLx.length)})};if(window.plausible)tl();else setTimeout(tl,3000)}}catch(x){}
  var dToon=function(){var v=dInp.value.trim().toLowerCase();if(!dZx||v.length<2){dUl2.innerHTML='';return}var r=dZx.filter(function(x){return (x.n+' '+(x.o||'')).toLowerCase().indexOf(v)>-1}).sort(function(a,b){return (a.n.toLowerCase().indexOf(v)!==0)-(b.n.toLowerCase().indexOf(v)!==0)}).slice(0,6);
   dUl2.innerHTML=r.map(function(x){return '<li><button type="button" data-s="'+esc(x.s)+'" data-n="'+esc(x.n)+'">'+esc(x.n)+'<small>'+esc(x.c+(x.g?' · '+x.g:''))+'</small></button></li>'}).join('')||'<li style="padding:8px 0;font-size:14px">Geen dorp gevonden</li>'};
  dw.querySelector('[data-pb-kies]').addEventListener('click',function(){dZd.hidden=!dZd.hidden;if(!dZd.hidden){if(!dInp.hidden)dInp.focus();if(!dZx)fetch('https://live.moza.nu/zoek.json').then(function(r){return r.json()}).then(function(j){dZx=j;dToon()})}});
  dInp.addEventListener('input',dToon);
  dMj.addEventListener('click',function(e2){var b=e2.target.closest('[data-weg]');if(!b)return;dLx.splice(+b.getAttribute('data-weg'),1);dBewaar(dLx);if(!dLx.length){location.reload();return}dTeken();ev('Nieuwe voorpagina klik',{blok:'dorp',naar:'weg'})});
  dUl2.addEventListener('click',function(ev2){var b=ev2.target.closest('button[data-s]');if(!b)return;var x={s:b.getAttribute('data-s'),n:b.getAttribute('data-n')};dLx=dLx.filter(function(y){return y.s!==x.s});dLx.push(x);dLx=dLx.slice(-dMax);dBewaar(dLx);ev('Dorp gekozen',{aantal:String(dLx.length)});dInp.value='';dUl2.innerHTML='';dZd.hidden=true;dTeken();dSl.scrollTo({left:dSl.scrollWidth,behavior:'smooth'});ev('Nieuwe voorpagina klik',{blok:'dorp',naar:'kies'})})}
 /* stand Vrienden van MOZA.nu live bijwerken met de teller uit de header */
 var vr=q('.pb-vriend');if(vr&&window.MZ&&MZ.donStand)try{MZ.donStand(vr)}catch(x){}
 /* peiling: het MOZA-panel zoals onder artikelen (meteen een antwoord kiezen), anders de peiling die het eerst sluit */
 var pl=q('.pb-peil');if(pl){var zp=function(){var M=window.MZPOLL;if(!M)return false;var k=M.panelCard&&M.panelCard('erkenning');
   if(k){k.classList.add('pb-peilk');k.setAttribute('data-nodk','');k.insertAdjacentHTML('beforeend','<span class="pb-pex"><a href="/erkenning"><small>Meer weten</small><b>Dossier: van excuses naar erkenning →</b><span class="ds">Wat is er beloofd, wat gebeurt er en wat is nog open? Met tijdlijn en al het nieuws.</span></a><a href="/lezen/uitkomst-peiling-onderzoek-75-jaar-molukkers"><small>Uitslag vorige peiling · 176 reacties</small><b>Waren de excuses voldoende?</b><span class="br"><i style="width:70%"></i></span><span class="bt">70% zegt nee →</span></a></span>');pl.parentNode.replaceChild(k,pl);return true}
   var p=M.pick&&M.pick('',false);if(p){pl.querySelector('h2').textContent=p.q;pl.querySelector('p').textContent=(p.d?p.d+' · ':'')+(p.m||'').toLowerCase();var b=pl.querySelector('.pb-knop');b.href=p.u;b.addEventListener('click',function(){try{M.mark(p.u)}catch(x){}})}return true};
  if(!zp()){var nz=0;(function w(){if(!zp()&&++nz<20)setTimeout(w,250)})()}}
 /* dagpuzzel: Dorp = Raad het dorp (leest de uitslag van dat spel), Woord en Jaar hier op de pagina */
 var pzE=q('[data-puz]');if(pzE)try{(function(){
  var PZ=JSON.parse(pzE.getAttribute('data-puz')),K='mz-dagpuzzel',KR='mz-dagpuzzel-reeks';
  var dagStr=function(t){return new Intl.DateTimeFormat('en-CA',{timeZone:'Europe/Amsterdam'}).format(t||new Date())};
  var VD=dagStr(),GIS=dagStr(new Date(Date.now()-864e5));
  var ls=function(k,v){try{if(v===undefined)return JSON.parse(localStorage.getItem(k)||'null');localStorage.setItem(k,JSON.stringify(v))}catch(x){return null}};
  var S=ls(K);if(!S||S.d!==VD)S={d:VD,w:null,j:null};
  var dorp=function(){var x=ls('mozaDorp.dag.v1'),n=new Date(Date.now()-6*36e5),dn=Math.floor((Date.UTC(n.getFullYear(),n.getMonth(),n.getDate())-Date.UTC(2026,11,22))/864e5);return x&&x.dag===dn&&x.klaar?(x.gewonnen?1:0):null};
  var NM={dorp:'Dorp',w:'Woord',j:'Jaar'},cel=function(k){return pzE.querySelector('[data-pz="'+k+'"]')},vr=pzE.querySelector('[data-pz-vraag]'),go=pzE.querySelector('[data-pz-go]');
  var stand=function(){return {dorp:dorp(),w:S.w,j:S.j}};
  var teken=function(){var st=stand(),n=0,nog=[];['w','j','dorp'].forEach(function(k,i){var c=cel(k),v=st[k];c.classList.toggle('af',v!==null);c.querySelector('span').textContent=v===null?(k==='dorp'?'Raad het dorp':k==='w'?'Wat betekent het?':'Welk jaar?'):(v?'Goed ✓':'Fout ✗');if(v!==null)n++;else nog.push(NM[k].toLowerCase());pzE.querySelectorAll('.pb-pbar i')[i].classList.toggle('vol',v!==null)});
   var t=pzE.querySelector('[data-pz-st]');t.textContent=n===3?'Klaar voor vandaag. Morgen om 06:00 een nieuwe puzzel.':n?n+' van 3 gedaan · nog: '+nog.join(' en '):'Eerst een woord, dan een jaartal, en als laatste raad je het dorp.';
   go.textContent=n===3?'Deel je uitslag':n?'Ga verder met de puzzel':'Speel mee';
   if(n===3){var R=ls(KR)||{};if(R.laatst!==VD){R.n=R.laatst===GIS?(R.n||0)+1:1;R.laatst=VD;ls(KR,R);ev('Dagpuzzel klaar',{reeks:String(R.n)})}}
   var R2=ls(KR),re=pzE.querySelector('[data-pz-reeks]');if(R2&&(R2.laatst===VD||R2.laatst===GIS)&&R2.n){re.hidden=false;re.textContent='Reeks '+R2.n}};
  var vraag=function(k){var x=PZ[k];if(!x)return;vr.hidden=false;var al=S[k]!==null;
   vr.innerHTML='<p class="vq">'+(k==='w'?'Wat betekent <em lang="ms">'+esc(x.q)+'</em>?':'In welk jaar? <b>'+esc(x.q)+'</b>')+'</p><div class="vo">'+x.a.map(function(a,i){return '<button type="button" data-i="'+i+'">'+esc(String(a))+'</button>'}).join('')+'</div><p class="vu" hidden></p>';
   var B=[].slice.call(vr.querySelectorAll('.vo button')),U=vr.querySelector('.vu');
   var klaar=function(gok){B.forEach(function(b,i){b.disabled=true;if(i===x.k)b.classList.add('goed');else if(i===gok)b.classList.add('fout')});
    var nk=['w','j'].filter(function(z){return S[z]===null})[0];U.hidden=false;U.innerHTML=(S[k]===1?'<b>Goed!</b> ':'<b>Helaas.</b> ')+'<a href="'+x.u+'">Lees meer →</a>'+(nk?' <button type="button" class="vn">Volgende vraag</button>':dorp()===null?' <a class="vn" href="'+DL+'">Nu het dorp →</a>':'');
    var vn=U.querySelector('button.vn');if(vn)vn.addEventListener('click',function(){vraag(nk)})};
   if(al)klaar(-1);else B.forEach(function(b){b.addEventListener('click',function(){var g=+b.getAttribute('data-i');S[k]=g===x.k?1:0;ls(K,S);ev('Dagpuzzel antwoord',{vraag:k,goed:String(S[k])});klaar(g);teken()})});
   vr.scrollIntoView({block:'nearest',behavior:'smooth'})};
  var DL='/spellen/raad-het-dorp?van=dagpuzzel&terug='+encodeURIComponent(location.pathname+location.search+'#dagpuzzel');cel('dorp').href=DL;
  ['w','j'].forEach(function(k){cel(k).addEventListener('click',function(e2){e2.preventDefault();vraag(k)})});
  go.addEventListener('click',function(e2){var st=stand();var nk=['w','j'].filter(function(z){return st[z]===null})[0];
   if(nk){e2.preventDefault();vraag(nk);return}
   if(st.dorp===null){go.href=DL;return}
   e2.preventDefault();var d=new Date(VD+'T12:00:00'),txt='MOZA.nu dagpuzzel '+d.getDate()+' '+['jan','feb','mrt','apr','mei','jun','jul','aug','sep','okt','nov','dec'][d.getMonth()]+'\n'+['w','j','dorp'].map(function(z){return NM[z]+' '+(st[z]?'🟩':'🟥')}).join(' ')+'\nSpeel mee op https://www.moza.nu';
   if(navigator.share)navigator.share({text:txt}).catch(function(){});else location.href='https://wa.me/?text='+encodeURIComponent(txt)});
  teken();window.addEventListener('focus',teken);window.addEventListener('pageshow',teken);var hz=/^#dagpuzzel(?:-(w|j))?$/.exec(location.hash);if(hz)setTimeout(function(){pzE.scrollIntoView({block:'start'});scrollBy(0,-120);if(hz[1]&&S[hz[1]]===null)try{vraag(hz[1])}catch(x){}},300)})()}catch(x){}
 /* donkere stand: de gekleurde kaarten regelen hun eigen kleuren; de automatische omzetting van de site (dkfix) slaat ze over */
 qa('.pb-vriend,.pb-boek,.pb-reis,.pb-weet,.pb-puz,.pb-dorp,.pb-strook,.pb-peil,.pb-gel').forEach(function(x){x.setAttribute('data-nodk','')});
 var ontdk=function(){[].forEach.call(T.querySelectorAll('[data-nodk]'),function(r){[r].concat([].slice.call(r.querySelectorAll('[data-dkfix]'))).forEach(function(e){if(!e.hasAttribute('data-dkfix'))return;['background-color','color','border-top-color','border-color','stroke','fill'].forEach(function(p){e.style.removeProperty(p)});e.removeAttribute('data-dkfix')})})};
 [300,1500,4000].forEach(function(t){setTimeout(ontdk,t)});
 /* weet jij het */
 qa('.pb-weet .ant').forEach(function(b){b.addEventListener('click',function(){var o=b.getAttribute('aria-expanded')==='true';b.setAttribute('aria-expanded',o?'false':'true');b.textContent=o?'Tik om het antwoord te zien':b.getAttribute('data-ant');if(!o)ev('Nieuwe voorpagina klik',{blok:'weet jij het',naar:'antwoord'})})});
 /* weekbalk */
 qa('[data-pb-dag]').forEach(function(b){b.addEventListener('click',function(){var k=b.getAttribute('data-pb-dag');qa('[data-pb-dag]').forEach(function(x){x.setAttribute('aria-pressed',x===b?'true':'false')});qa('[data-pb-lijst]').forEach(function(x){x.hidden=x.getAttribute('data-pb-lijst')!==k})})});
 qa('[data-pb-wkn]').forEach(function(b){b.addEventListener('click',function(){var w=b.getAttribute('data-pb-wkn');qa('[data-pb-wkn]').forEach(function(x){x.setAttribute('aria-pressed',x===b?'true':'false')});qa('[data-pb-wk]').forEach(function(x){x.hidden=x.getAttribute('data-pb-wk')!==w});var t=q('[data-pb-wkt]');if(t)t.textContent=w==='1'?'Volgende week te doen':'Deze week te doen';var bs=qa('[data-pb-wk="'+w+'"] button'),f=bs.filter(function(x){return x.querySelector('i').textContent})[0]||bs[0];if(f)f.click();ev('Nieuwe voorpagina klik',{blok:'week',naar:w==='1'?'volgende':'deze'})})});
 /* beeldbank: eerste foto in het midden, links half de uploadkaart, rechts half de volgende foto */
 var st=q('[data-pb-strook]');if(st){var K=[].slice.call(st.children),S=qa('.pb-stip span'),breed=function(){return window.innerWidth>=980};
  var midden=function(el){return el.offsetLeft-st.offsetLeft-(st.clientWidth-el.offsetWidth)/2};
  var begin=function(){if(!K[1]||st.__aan)return;st.scrollLeft=breed()?K[1].offsetLeft-st.offsetLeft-90:midden(K[1])};begin();requestAnimationFrame(begin);setTimeout(begin,400);st.addEventListener('pointerdown',function(){st.__aan=1},{once:true,passive:true});st.addEventListener('touchstart',function(){st.__aan=1},{once:true,passive:true});
  var stip=function(){var c=st.scrollLeft+st.clientWidth/2,b=0,bd=1e9;K.forEach(function(el,i){var x=Math.abs(el.offsetLeft-st.offsetLeft+el.offsetWidth/2-c);if(x<bd){bd=x;b=i}});b=Math.min(b,S.length-1);S.forEach(function(s,i){s.classList.toggle('aan',i===b&&i>0)})};
  stip();st.addEventListener('scroll',function(){clearTimeout(st.__t);st.__t=setTimeout(stip,80)},{passive:true});
  qa('[data-pb-pijl]').forEach(function(b){b.addEventListener('click',function(){st.__aan=1;st.scrollBy({left:(+b.getAttribute('data-pb-pijl'))*(K[1]?K[1].offsetWidth+14:240),behavior:'smooth'})})})}
}
function tijd(){var L=T.querySelectorAll('[data-tijd]');if(!L.length)return;try{var t=new Intl.DateTimeFormat('nl-NL',{timeZone:'Asia/Jayapura',hour:'2-digit',minute:'2-digit'}).format(new Date());[].forEach.call(L,function(e){e.textContent=t})}catch(x){}}
function ev(n,p){try{if(window.plausible)window.plausible(n,{props:p})}catch(e){}}
function leef(){
 /* reisblok links op brede schermen: zelfde blok als op de huidige voorpagina, bouw.py haalt het uit bron/footer.html */
 (function(){try{__REIS__}catch(x){}})();
 /* zolang dit de testpagina is: ook de nieuwe beeldbank laten zien */
 if(P!=='/')[].forEach.call(T.querySelectorAll('a[href="/beeldbank"]'),function(a){a.href='/beeldbank?nieuw'});
 tijd();setInterval(tijd,20000);
 try{proef()}catch(x){}
 /* de site kleurt in nachtstand zelf witte vlakken om (data-dkfix); dit blok heeft eigen nachtkleuren */
 new MutationObserver(function(ms){ms.forEach(function(m){var x=m.target;if(!x.hasAttribute('data-dkfix'))return;['background-color','color','border-top-color','border-color','stroke','fill'].forEach(function(q){x.style.removeProperty(q)});x.removeAttribute('data-dkfix')})}).observe(T,{attributes:true,subtree:true,attributeFilter:['data-dkfix']});
 T.addEventListener('click',function(e){
  var b=e.target.closest('[data-wd]');
  if(b){var a=b.__a||(b.__a=new Audio(b.getAttribute('data-wd')));a.onended=function(){b.classList.remove('speelt')};a.currentTime=0;b.classList.add('speelt');var p=a.play();if(p&&p.catch)p.catch(function(){b.classList.remove('speelt')});return}
  var k=e.target.closest('a');if(k){var s=k.closest('[data-b]');ev('Nieuwe voorpagina klik',{blok:s?s.getAttribute('data-b'):'?',naar:(k.getAttribute('href')||'').slice(0,100)})}
 });
 /* dorpen wisselen: elke wissel wordt helemaal afgemaakt. Pauze alleen buiten beeld, bij een muis erop of als iemand beweging uit heeft staan. */
 (function(){var n=T.querySelector('.nt');if(!n)return;var N=n.querySelectorAll('.dr>span'),S=n.querySelectorAll('.dp'),i=0,zie=true,muis=false;
  if(N.length<2||(window.matchMedia&&matchMedia('(prefers-reduced-motion:reduce)').matches))return;
  if('IntersectionObserver' in window)new IntersectionObserver(function(es){zie=es[es.length-1].isIntersecting}).observe(n);
  n.addEventListener('pointerenter',function(e){muis=e.pointerType==='mouse'});n.addEventListener('pointerleave',function(){muis=false});
  setInterval(function(){if(!zie||muis||d.hidden||H.classList.contains('mz-still'))return;var o=i;i=(i+1)%N.length;
   [].forEach.call(N,function(x,k){x.classList.toggle('aan',k===i);x.classList.toggle('weg',k===o)});[].forEach.call(S,function(x,k){x.classList.toggle('aan',k===i)})},2600)})();
}
if(!zet()){var mo=new MutationObserver(function(){if(zet())mo.disconnect()});mo.observe(H,{childList:true,subtree:true})}
}
start();
})();
