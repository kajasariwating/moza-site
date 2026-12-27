/* MOZA nieuwe voorpagina (testversie), gebouwd door thuis/bouw.py. Niet hier bewerken. */
(function(){
var PADEN=['/','/nieuwe-voorpagina'];
var d=document,H=d.documentElement,P=location.pathname.replace(/\/+$/,'')||'/';
if(PADEN.indexOf(P)<0||/squarespace\.com$/.test(location.hostname))return;
var gestart=0;
function start(){if(gestart)return;gestart=1;
if(d.getElementById('mzth-css'))return;
var D=__DATA__;
/* proefversie van de nieuwe opzet: alleen met ?proef=1 achter het adres */
var PB=/[?&]proef=1/.test(location.search)&&D.proef;if(PB){D.css+=D.proef.css;D.html=D.proef.html;D.img=''}
H.classList.add('mzth');
var s=d.createElement('style');s.id='mzth-css';s.textContent=D.css;d.head.appendChild(s);
if(D.img){var l=d.createElement('link');l.rel='preload';l.as='image';l.href=D.img;l.setAttribute('imagesrcset',D.set);l.setAttribute('imagesizes',D.siz);l.setAttribute('fetchpriority','high');d.head.appendChild(l)}
var T=null,KL=true; /* KL: was wachten op de omgezette kleuren, nu niet meer nodig */
function zet(){
 if(T)return true;var pg=d.getElementById('page');if(!pg)return false;
 T=d.createElement('div');T.id='mzth';T.innerHTML=D.html;pg.insertBefore(T,pg.firstChild);boven();leef();vraag();return true}
/* Vraag het MOZA (vraag/vraag.js) */
function vraag(){var s=d.createElement('script');s.src='https://live.moza.nu/vraag.js';s.async=true;d.head.appendChild(s)}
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
 /* vandaag: wat de site vandaag zelf meldt (donatie, familienaam, vlucht, live, agenda, nieuws) komt bovenaan, max 4 regels */
 var ul=q('[data-pb-vd]');if(ul&&window.mzVandaagP)window.mzVandaagP.then(function(L){var al={};qa('[data-pb-vd] a').forEach(function(a){al[a.getAttribute('href')]=1});
  var h='';L.forEach(function(x){if(x.k==='agenda')return;if(x.u&&(al[x.u]||/live\.moza\.nu\/[a-z-]*(wijk|loosdrecht|zuidoost-molukse)/.test(x.u)))return;h+='<li><a href="'+esc(x.u||'#')+'">'+esc(x.t)+'</a></li>'});
  if(h){ul.insertAdjacentHTML('afterbegin',h);var nk=function(li){var a=li.querySelector('a');return [(a.textContent||'').toLowerCase().replace(/^(uit maluku|nieuw[^:]*):/,'').replace(/[^a-z0-9]/g,''),(a.getAttribute('href')||'').split('?')[0].replace(/^https?:\/\/[^/]+/,'').replace(/\/$/,'')]};var zien={};[].slice.call(ul.children).forEach(function(li){var k=nk(li);if(zien[k[0]]||(k[1]&&k[1].length>1&&zien['u'+k[1]]))ul.removeChild(li);else{zien[k[0]]=1;if(k[1])zien['u'+k[1]]=1}});while(ul.children.length>6){var w=[].slice.call(ul.children).reverse().filter(function(li){return !li.hasAttribute('data-vast')})[0];if(!w)break;ul.removeChild(w)}}
  if(!ul.children.length)ul.parentNode.hidden=true});
 else if(ul&&!ul.children.length)ul.parentNode.hidden=true;
 /* dorpsbalk: jouw dorp (bewaard op dit apparaat) of het dorp van vandaag */
 var dw=q('[data-pb-dorp]');if(dw){var zet=function(x,eigen){var a=dw.querySelector('.pb-dorp');a.href='https://live.moza.nu/'+x.s+'/?utm_source=moza&utm_medium=voorpagina';dw.querySelector('[data-pb-dn]').textContent=x.n;
   var dv=dw.querySelector('[data-pb-dvd]');dv.textContent=eigen?'Jouw dorp':'Dorp van vandaag';dw.querySelector('[data-pb-kies]').textContent=eigen?'Ander dorp':'Kies jouw dorp';
   if(!eigen)return;fetch('https://live.moza.nu/'+x.s+'/kort.json').then(function(r){return r.ok?r.json():null}).then(function(k){if(!k)return;dw.querySelector('[data-pb-temp]').textContent=k.t!=null?k.t+'°':'';var b=(k.b&&k.b.s!=='nieuws'&&k.b.x)||(k.wt?k.wt.charAt(0).toUpperCase()+k.wt.slice(1):'')||'Brand, weer, zee en bevingen';dw.querySelector('[data-pb-db]').textContent=b}).catch(function(){})};
  var mijn=null;try{var m=/[?&]dorp=([a-z0-9-]+)/.exec(location.search);mijn=JSON.parse(localStorage.getItem('mz-dorp')||'null');if(m&&(!mijn||mijn.s!==m[1]))mijn={s:m[1],n:m[1].replace(/-/g,' ').replace(/\b\w/g,function(c){return c.toUpperCase()})}}catch(x){}
  if(mijn&&mijn.s)zet(mijn,1);
  var zd=dw.querySelector('.pb-zoekd'),inp=zd.querySelector('input'),ul2=zd.querySelector('ul'),Z=null;
  var toon=function(){var v=inp.value.trim().toLowerCase();if(!Z||v.length<2){ul2.innerHTML='';return}var r=Z.filter(function(x){return (x.n+' '+(x.o||'')).toLowerCase().indexOf(v)>-1}).sort(function(a,b){return (a.n.toLowerCase().indexOf(v)!==0)-(b.n.toLowerCase().indexOf(v)!==0)}).slice(0,6);
   ul2.innerHTML=r.map(function(x){return '<li><button type="button" data-s="'+esc(x.s)+'" data-n="'+esc(x.n)+'">'+esc(x.n)+'<small>'+esc(x.c+(x.g?' · '+x.g:''))+'</small></button></li>'}).join('')||'<li style="padding:8px 0;font-size:14px">Geen dorp gevonden</li>'};
  dw.querySelector('[data-pb-kies]').addEventListener('click',function(){zd.hidden=!zd.hidden;if(!zd.hidden){inp.focus();if(!Z)fetch('https://live.moza.nu/zoek.json').then(function(r){return r.json()}).then(function(j){Z=j;toon()})}});
  inp.addEventListener('input',toon);
  ul2.addEventListener('click',function(ev2){var b=ev2.target.closest('button[data-s]');if(!b)return;var x={s:b.getAttribute('data-s'),n:b.getAttribute('data-n')};try{localStorage.setItem('mz-dorp',JSON.stringify(x))}catch(y){}zd.hidden=true;inp.value='';ul2.innerHTML='';zet(x,1);ev('Nieuwe voorpagina klik',{blok:'dorp',naar:'kies'})})}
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
   vr.innerHTML='<p class="vq">'+(k==='w'?'Wat is <em>'+esc(x.q)+'</em>?':'In welk jaar? <b>'+esc(x.q)+'</b>')+'</p><div class="vo">'+x.a.map(function(a,i){return '<button type="button" data-i="'+i+'">'+esc(String(a))+'</button>'}).join('')+'</div><p class="vu" hidden></p>';
   var B=[].slice.call(vr.querySelectorAll('.vo button')),U=vr.querySelector('.vu');
   var klaar=function(gok){B.forEach(function(b,i){b.disabled=true;if(i===x.k)b.classList.add('goed');else if(i===gok)b.classList.add('fout')});
    var nk=['w','j'].filter(function(z){return S[z]===null})[0];U.hidden=false;U.innerHTML=(gok===x.k?'<b>Goed!</b> ':'<b>Helaas.</b> ')+'<a href="'+x.u+'">Lees meer →</a>'+(nk?' <button type="button" class="vn">Volgende vraag</button>':dorp()===null?' <a class="vn" href="'+DL+'">Nu het dorp →</a>':'');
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
  teken();window.addEventListener('focus',teken);window.addEventListener('pageshow',teken);if(location.hash==='#dagpuzzel')setTimeout(function(){pzE.scrollIntoView({block:'start'});scrollBy(0,-120)},300)})()}catch(x){}
 /* donkere stand: de gekleurde kaarten regelen hun eigen kleuren; de automatische omzetting van de site (dkfix) slaat ze over */
 qa('.pb-vriend,.pb-boek,.pb-reis,.pb-weet,.pb-puz,.pb-dorp,.pb-strook,.pb-peil,.pb-gel').forEach(function(x){x.setAttribute('data-nodk','')});
 var ontdk=function(){[].forEach.call(T.querySelectorAll('[data-nodk]'),function(r){[r].concat([].slice.call(r.querySelectorAll('[data-dkfix]'))).forEach(function(e){if(!e.hasAttribute('data-dkfix'))return;['background-color','color','border-top-color','border-color','stroke','fill'].forEach(function(p){e.style.removeProperty(p)});e.removeAttribute('data-dkfix')})})};
 [300,1500,4000].forEach(function(t){setTimeout(ontdk,t)});
 /* weet jij het */
 qa('.pb-weet .ant').forEach(function(b){b.addEventListener('click',function(){var o=b.getAttribute('aria-expanded')==='true';b.setAttribute('aria-expanded',o?'false':'true');b.textContent=o?'Tik om het antwoord te zien':b.getAttribute('data-ant');if(!o)ev('Nieuwe voorpagina klik',{blok:'weet jij het',naar:'antwoord'})})});
 /* weekbalk */
 qa('[data-pb-dag]').forEach(function(b){b.addEventListener('click',function(){var k=b.getAttribute('data-pb-dag');qa('[data-pb-dag]').forEach(function(x){x.setAttribute('aria-pressed',x===b?'true':'false')});qa('[data-pb-lijst]').forEach(function(x){x.hidden=x.getAttribute('data-pb-lijst')!==k})})});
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
 if(PB)try{proef()}catch(x){}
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
 /* nieuwer nieuws dan bij het bouwen: na het laden rustig bijwerken */
 function vers(){if(navigator.connection&&navigator.connection.saveData)return;
  fetch('/lezen?format=json&vers=1').then(function(r){return r.json()}).then(function(j){
   var nu=Date.now(),ul=T.querySelector('.lijst');if(!ul)return;
   (j.items||[]).filter(function(i){return i.publishOn>D.tot&&i.publishOn<=nu&&i.fullUrl&&!T.querySelector('.open a[href="'+i.fullUrl+'"]')}).sort(function(a,b){return a.publishOn-b.publishOn}).slice(-5).forEach(function(i){
    var li=ul.firstElementChild.cloneNode(true),x=d.createElement('textarea');x.innerHTML=i.title;
    li.querySelector('a').href=i.fullUrl;li.querySelector('h3').textContent=x.value;var L=li.querySelector('.lab');L.textContent=(i.categories||[])[0]||'nieuws';L.className='lab bl';li.querySelector('.st').textContent='nieuw';
    ul.insertBefore(li,ul.firstElementChild);if(ul.children.length>5)ul.lastElementChild.remove()})}).catch(function(){})}
 var na=function(){setTimeout(vers,4000)};if(d.readyState==='complete')na();else window.addEventListener('load',na)}
if(!zet()){var mo=new MutationObserver(function(){if(zet())mo.disconnect()});mo.observe(H,{childList:true,subtree:true})}
}
/* Snelle proef: met ?proef=1 de nieuwste proefbouw van de tak proef-thuis laden (geen wachten op de bouw van live.moza.nu). Lukt dat niet binnen 2,5 s, dan deze versie. */
if(/[?&]proef=1/.test(location.search)&&!window.__mzPbS){window.__mzPbS=1;var t0=setTimeout(start,4000);
 fetch('https://api.github.com/repos/kajasariwating/moza-site/commits/proef-thuis',{cache:'no-store'}).then(function(r){if(!r.ok)throw 0;return r.json()}).then(function(j){return fetch('https://raw.githubusercontent.com/kajasariwating/moza-site/'+j.sha+'/thuis.js')}).catch(function(){return fetch('https://raw.githubusercontent.com/kajasariwating/moza-site/proef-thuis/thuis.js?t='+Date.now(),{cache:'no-store'})}).then(function(r){if(!r.ok)throw 0;return r.text()}).then(function(t){clearTimeout(t0);if(gestart)return;gestart=1;(0,eval)(t)}).catch(function(){clearTimeout(t0);start()})}
else start();
})();
