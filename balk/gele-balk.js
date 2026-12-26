
/* Gele balk onder het menu. Telefoon: tijd en weer, steun, nieuws en live om en om, met pauzeknop. Computer: steun, nieuws en live wisselen, tijd en weer staan ernaast.
   Nieuws (nieuwste grote stuk) en live (laatste brand, beving of nieuws in een dorp) komen elk uur uit https://live.moza.nu/balk.json, zie dorp/balk.py op GitHub. */
(function(){
var URL='/store/p/vriend-van-mozanu',UTM='?utm_source=moza&utm_medium=gele-balk',SEC=7000;
/* Zelf een nieuwsstuk vastzetten? Zet het hier met een einddatum (jjjj-mm-dd). Dan gaat dit voor het nieuwste stuk.
   Voorbeeld: {u:'/lezen/adres-van-het-stuk',TOT:'2027-01-15',t:'Titel in de balk'} */
var VAST=[];
var H=document.documentElement,P=location.pathname.replace(/\/$/,''),pauze=false;
function dag(d){try{return new Intl.DateTimeFormat('en-CA',{timeZone:'Europe/Amsterdam',year:'numeric',month:'2-digit',day:'2-digit'}).format(d)}catch(e){return d.toISOString().slice(0,10)}}
var NU=new Date(),vandaag=dag(NU);
function esc(s){return String(s==null?'':s).replace(/[&<>"]/g,function(c){return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]})}
function wanneer(t){var d=new Date(t),n=Math.round((Date.parse(vandaag)-Date.parse(dag(d)))/864e5);if(n<=0)return 'vandaag';if(n===1)return 'gisteren';
 try{return new Intl.DateTimeFormat('nl-NL',{timeZone:'Europe/Amsterdam',weekday:'long'}).format(d)}catch(e){return n+' dagen geleden'}}
/* lange titel op de telefoon: het deel voor de dubbele punt als dat genoeg zegt, anders het deel erna */
function kort(t){var i=t.indexOf(': ');if(t.length<=60||i<0)return t;return i>=25?t.slice(0,i):t.charAt(i+2).toUpperCase()+t.slice(i+3)}
var HART='<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 20s-7-4.4-7-10a4 4 0 0 1 7-2.6A4 4 0 0 1 19 10c0 5.6-7 10-7 10z"/></svg>',KRANT='<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 5h13v14H6a2 2 0 0 1-2-2V5zM17 9h3v8a2 2 0 0 1-2 2M7 9h7M7 13h7M7 16h4"/></svg>',STIP='<span class="mzt-stip" aria-hidden="true"></span>';
var P_IC='<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M6 4h4v16H6zM14 4h4v16h-4z"/></svg>',S_IC='<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M6 4l14 8-14 8z"/></svg>';
/* l=label ic=icoon k=klein vet d=tekst computer m=tekst telefoon */
var T=[{soort:'steun',u:URL,ev:'balk-tip',ic:HART,l:'Steun MOZA',lm:'Steun',k:'€ 20 per jaar',d:'Word vriend van MOZA.nu en houd de website gratis voor iedereen',m:'<b>Word vriend</b> van MOZA.nu, €&nbsp;20&nbsp;per&nbsp;jaar',a:'Steun MOZA: word vriend van MOZA.nu voor 20 euro per jaar'}];
function nieuwsTip(u,t){return {soort:'nieuws',u:u+UTM,ev:'balk-nieuws',ic:KRANT,l:'Nieuws',lm:'Nieuws',k:'',d:esc(t),m:esc(kort(t)),a:'Nieuws: '+esc(t)}}
/* Valt er veel uit op Ambon, dan staat dat vooraan (data/vluchten-melding.json op GitHub, via balk.json) */
var VLIEG='<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M3 11l18-7-7 18-3-8z"/></svg>';
/* Elke dag de stand van de vluchten van en naar Ambon (Worker moza-vluchten): ook 'geen uitval gezien' is nieuws */
function vluchtTip(g){var z=g&&NU-g.t<8*36e5&&(g.zin||(g.gisteren&&g.gisteren.zeker&&g.gisteren));if(!z||!z.kort||P==='/kaarten/vluchten')return null;
 /* 'Vandaag al 14 vluchten, …' wordt 'Vandaag 14 van en naar Ambon, …' (het label ervoor is 'Vluchten') */
 var s=esc(z.kort.replace(/^Vandaag al /,'Vandaag ').replace(/ vlucht(en)?,/,' van en naar Ambon,'));
 return {uit:((g.zin?g.vandaag:g.gisteren).uit||0),tip:{soort:'nieuws',u:'/kaarten/vluchten'+UTM,ev:'balk-vlucht',ic:VLIEG,l:'Vluchten',lm:'Vluchten',k:'',d:s,m:s,a:'Vluchten: '+s}}}
function laden(j,g){
 var f=j&&j.vlucht;
 if(f&&f.t&&Date.parse(f.tot)>+NU&&P!=='/kaarten/vluchten')T.unshift({soort:'nieuws',u:'/kaarten/vluchten'+UTM,ev:'balk-vlucht',ic:VLIEG,l:'Vluchten Ambon',lm:'Vluchten',k:'',d:esc(f.t),m:esc(f.t),a:'Vluchten Ambon: '+esc(f.t)});
 var v=VAST.filter(function(n){return vandaag<=n.TOT&&n.u!==P})[0]||((j&&j.nieuws)||[]).filter(function(n){return n&&/^\/lezen\/[\w%.-]+$/.test(n.u)&&n.u!==P})[0];
 if(v)T.push(nieuwsTip(v.u,v.t));
 var vt=(f&&f.t)?null:vluchtTip(g);if(vt){if(vt.uit>2)T.unshift(vt.tip);else T.push(vt.tip)}
 var x=j&&j.live&&j.live[0];
 if(x&&/^[a-z0-9-]+$/.test(x.s||'')&&NU-new Date(j.gebouwd)<864e5&&NU-new Date(x.t)<7*864e5){var w=wanneer(x.t),x1=x.x.charAt(0).toLowerCase()+x.x.slice(1),
  /* beving: 'Zondag licht voelbaar bij …'; brand en nieuws: dag achteraan */
  dz=x.k==='beving'?w.charAt(0).toUpperCase()+w.slice(1)+' '+x1:x.x+', '+w,mz=x.k==='beving'?w+' '+x1:(x.k==='nieuws'?x.x:x1)+', '+w;
  T.push({soort:'live',u:'https://live.moza.nu/'+x.s+'/'+UTM,ev:'balk-live',ic:STIP,l:'Live',lm:'Live',k:esc(x.kop),d:esc(dz),m:'<b>'+esc(x.kop)+':</b> '+esc(mz),a:'Live: '+esc(x.kop)+', '+esc(mz)})}
 /* Wat vandaag in de strook Vandaag staat (mz-vandaag-js), komt hier niet nog eens: donatie, vluchten, live en hetzelfde nieuwsstuk */
 var vp=window.mzVandaagP;if(!vp)return start();
 var t0=setTimeout(start,3000);
 vp.then(function(L){clearTimeout(t0);if(gestart)return;var k={};(L||[]).forEach(function(x){k[x.k]=x});
  T=T.filter(function(n){if(k.doneer&&n.ev==='balk-tip')return false;if(k.vlucht&&n.ev==='balk-vlucht')return false;if(k.live&&n.ev==='balk-live')return false;if(k.lezen&&n.ev==='balk-nieuws'&&n.u.split('?')[0]===k.lezen.u)return false;return true});
  start()},function(){clearTimeout(t0);start()})}
function zie(el,aan){if(aan)el.style.removeProperty('display');else el.style.setProperty('display','none','important')}
function desk(){var t=document.querySelector('#header .moza-toko');if(!t)return false;if(t.querySelector('.mzt-d'))return true;
 var els=T.map(function(n,i){var a=document.createElement('a');a.className='mzt-d mzt-'+n.soort;a.href=n.u;a.setAttribute('data-ev',n.ev);
  a.innerHTML=n.ic+'<b>'+n.l+'</b>'+(n.k?'<small>'+n.k+'</small>':'')+'<span class="lg">'+n.d+'</span><span class="ar" aria-hidden="true">→</span>';zie(a,i===0);return a});
 for(var i=els.length-1;i>=0;i--)t.insertBefore(els[i],t.firstChild);
 H.classList.add('mztip-on');var k=0,stil=false;
 t.addEventListener('mouseover',function(e){stil=!!e.target.closest('.mzt-d')});t.addEventListener('mouseleave',function(){stil=false});
 if(els.length>1)setInterval(function(){if(pauze||stil||document.hidden||t.querySelector('.mzt-d:focus'))return;zie(els[k],false);k=(k+1)%els.length;zie(els[k],true)},SEC);
 return true}
function mob(){var r=document.querySelector('#mz-kop .r2');if(!r)return false;if(r.querySelector('.mzt-m'))return true;
 var z=r.querySelector('.zk');
 var tips=T.map(function(n,i){var a=document.createElement('a');a.className='mzt-m mzt-'+n.soort;a.href=n.u;a.setAttribute('data-ev',n.ev);a.setAttribute('aria-label',n.a.replace(/&amp;/g,'&').replace(/&quot;/g,'"'));
  a.innerHTML='<span class="lb">'+n.lm.toUpperCase()+'</span><span class="tx">'+n.m+'</span><span class="ar" aria-hidden="true">→</span>';zie(a,i===0);return a});
 var p=document.createElement('button');p.type='button';p.className='mzt-p';p.setAttribute('aria-label','Wisselen pauzeren');p.innerHTML=P_IC;
 p.addEventListener('click',function(){pauze=!pauze;p.innerHTML=pauze?S_IC:P_IC;p.setAttribute('aria-label',pauze?'Wisselen hervatten':'Wisselen pauzeren')});
 tips.forEach(function(x){r.insertBefore(x,z)});r.insertBefore(p,z);
 var s=0; /* stap 0 = tijd en weer, daarna de rest om de beurt */
 setInterval(function(){if(pauze||document.hidden)return;s=(s+1)%(tips.length+1);
  if(s===0)r.classList.remove('mzt-tip');else{r.classList.add('mzt-tip');tips.forEach(function(x,i){zie(x,i===s-1)})}},SEC);return true}
var gestart=false;
function start(){if(gestart)return;gestart=true;var n=0;(function k(){var d=desk(),m=mob();if((d&&m)||++n>80)return;setTimeout(k,250)})()}
/* Lukt het ophalen niet binnen 2,5 seconde, dan draait de balk zonder live */
var klaar=false,BJ=null,VJ=null;function een(){if(klaar)return;klaar=true;laden(BJ,VJ)}
setTimeout(een,2500);
try{var haal=function(u){return fetch(u).then(function(r){return r.ok?r.json():null}).catch(function(){return null})};
 Promise.all([haal('https://live.moza.nu/balk.json').then(function(x){BJ=x}),haal('https://moza-vluchten.frosty-darkness-0a9d.workers.dev/dag').then(function(x){VJ=x})]).then(een)}catch(e){een()}
/* Blok met de vluchten van en naar Ambon (nieuw/vlucht.js) op de voorpagina, /reizen, de vluchtenkaart en deze kennisbankartikelen */
var VK=['vluchten-ambon-uitgevallen-door-rook','binnenlandse-vluchten-molukken-boeken','vlucht-naar-ambon-vertraagd-of-geannuleerd-wat-zijn-je-rechten','aankomen-op-luchthaven-pattimura-in-ambon-van-vliegveld-naar-de-stad','hoelang-is-het-vliegen-naar-de-molukken','hoe-vaak-hebben-vluchten-naar-ambon-vertraging'];
if((/^\/?$|^\/reizen$|^\/kaarten\/vluchten$/.test(P)||(P.indexOf('/kennisbank/')===0&&VK.indexOf(P.slice(12))>=0))&&window.top===window){var vs=document.createElement('script');vs.src='https://live.moza.nu/reserve/nieuw/vlucht.js';vs.async=true;document.head.appendChild(vs)}
})();
