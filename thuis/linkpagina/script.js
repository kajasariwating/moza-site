/* MOZA linkpagina (/instagram), gebouwd door thuis/linkpagina/bouw.py. Niet hier bewerken op live.moza.nu. */
(function(){
if(!/^\/instagram\/?$/.test(location.pathname)||/squarespace\.com$/.test(location.hostname)||document.getElementById('mzlp'))return;
var D=__DATA__,B='https://live.moza.nu/linkpagina/',KL={geel:'#FFDD57',roze:'#EE6AA4',mint:'#8EE6C4',blauw:'#2A339C',wit:'#fff',creme:'#FBF6EE'};
var esc=function(s){return String(s==null?'':s).replace(/[&<>"']/g,function(c){return'&#'+c.charCodeAt(0)+';'})};
var tel=function(d){try{window.MZ&&MZ.gc&&MZ.gc('linkpagina-'+d)}catch(e){}};
var P=[{id:'vandaag',soort:'vandaag',kleur:'creme',schaduw:'geel',label:D.dag,titel:'Vandaag op <i>MOZA.nu</i>',kop:'Vandaag en sinds gisteren',tekst:'Elke dag zie je hier wat er nieuw is, wat is bijgewerkt en wat er op deze dag gebeurde.',knop:'Bekijk alles',naar:'mzlp-vandaag',rij:D.vd.slice(0,3)}].concat(D.p.map(function(p){
 if(p.soort==='agenda')return{id:'agenda',kleur:'roze',schaduw:'geel',ag:D.ag,kop:'Molukse activiteiten in Nederland',tekst:'Dit staat de komende twee weken in de agenda. Weet jij nog iets? Laat het ons weten.',knop:'Naar de agenda',link:'/evenementen'};
 if(p.soort==='puzzel')return{id:'dagpuzzel',beeld:p.beeld,schaduw:'roze',label:'Elke dag nieuw',sticker:'Dag-<br>puzzel',titel:'Drie vragen, één <i>minuut</i>',tekstjes:['1. Wat betekent dit woord?','2. Welk jaar was het?','3. Raad het dorp'],kop:'Speel de dagpuzzel',tekst:'Eerst een woord, dan een jaartal en als laatste raad je het dorp. Elke dag zijn er nieuwe vragen.',knop:'Speel mee',naar:'mzlp-puzzel'};
 return p}));
var lab=function(v){return'<em style="background:'+KL[v.k]+';color:'+(v.k==='blauw'?'#fff':'#1A1E45')+'">'+esc(v.l)+'</em>'};
/* agendacover: de vormgeving van de reel Dit weekend te doen, met de agenda van nu */
var agk=function(x,i){var A=x.ag;return'<div class="c agc" data-i="'+i+'" style="--b:#EE6AA4;--s:#FFDD57"><div class="sc aan"><div class="lb">'+esc(A.van)+'</div><div class="lb re">Agenda</div><div class="mid"><div class="st"><span>Te<br>doen</span></div><div class="t">Wat ga jij <i>doen?</i></div></div>'+(A.namen?'<div class="zw">'+esc(A.namen)+'</div>':'')+'</div>'+
 A.d.map(function(d,n){return'<div class="sc"><div class="chs">'+A.d.map(function(e,m){return'<span'+(m===n?' class="nu"':'')+'>'+esc(e.c)+'</span>'}).join('')+'</div><div class="t dg">'+esc(d.n)+'</div><div class="dm">'+esc(d.m)+'</div>'+d.i.map(function(v){return'<div class="blk">'+(v.t?'<small>'+esc(v.t)+'</small>':'')+'<b>'+esc(v.n)+'</b><span>'+esc(v.p)+'</span></div>'}).join('')+'</div>'}).join('')+
 '<div class="sc gee"><div class="mid"><div class="st"><span>Agenda</span></div><div class="t">Wie neem jij <i>mee?</i></div></div><div class="blk ond"><b>Tag je kaka, je kawan of Mama Ani.</b><span>Alle tijden en adressen op MOZA.nu</span></div></div><div class="wis"></div></div>'};
var kaart=function(x,i){if(x.ag)return agk(x,i);return'<div class="c'+(x.rij?' lj':'')+(x.kleur&&x.kleur!=='blauw'?' dk':'')+'" data-i="'+i+'" style="--b:'+(KL[x.kleur]||'#1A1E45')+';--s:'+KL[x.schaduw||'geel']+'">'+
 (x.beeld?'<img class="f'+(x.half?' hf':'')+'" src="'+B+x.beeld+'" alt="" draggable="false">'+(x.half||x.video?'':'<div class="sh"></div>'):'')+
 (x.stapel||[]).map(function(b,n){return'<img class="bk bk'+(n+1)+'" src="'+B+b+'" alt="" draggable="false">'}).join('')+
 (x.rij?'<div class="vl">'+x.rij.map(function(v){return'<div>'+lab(v)+'<span>'+esc(v.t)+'</span></div>'}).join('')+'</div>':'')+
 (x.groot?'<div class="nr'+(x.groot.length>2?' d3':'')+'">'+esc(x.groot)+'</div>':'')+
 (x.video?'<div class="gl">Tik voor geluid</div>':(x.tekstjes?'<div class="cp">'+x.tekstjes.map(function(s){return'<span><b>'+esc(s)+'</b></span>'}).join('')+'</div>':'')+
 '<div class="lb">'+esc(x.label)+'</div><div class="ft">'+(x.sticker?'<div class="st"><span>'+x.sticker+'</span></div>':'')+'<div class="t">'+x.titel+'</div></div>')+'</div>'};
var pijl=function(d){return'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="3" aria-hidden="true"><path d="'+d+'"/></svg>'};
function start(){
 var ig=document.getElementById('mz-ig');if(!ig)return false;
 if(innerWidth<980&&n<20&&!(document.getElementById('mz-onder')&&document.getElementById('mz-kop')))return false; /* wacht op de vaste kop, voor de juiste hoogte */
 if(window.scrollY>80)return true; /* iemand leest al: laat de pagina dan met rust */
 var st=document.createElement('style');st.id='mzlp-css';st.textContent=D.css;document.head.appendChild(st);
 var R=document.createElement('div');R.id='mzlp';R.setAttribute('data-nodk','');
 R.innerHTML='<div class="bv"><h1 class="vb">Vandaag op MOZA.nu</h1><div class="kp"><a class="wr" data-t="weer"><b class="gr"></b><span><small>In <span class="dn"></span> is het <span class="tj"></span></small><strong></strong></span></a></div>'+
  '<section class="rl" aria-label="Posts. Veeg of gebruik de pijltjestoetsen"><div class="sg">'+P.map(kaart).join('')+'</div>'+
  '<div class="nv"><button type="button" class="ar" aria-label="Vorige">'+pijl('M15 4l-8 8 8 8')+'</button>'+P.map(function(x,i){return'<button type="button" class="d" data-d="'+i+'" aria-label="'+esc(x.kop)+'"></button>'}).join('')+'<button type="button" class="ar" aria-label="Volgende">'+pijl('M9 4l8 8-8 8')+'</button></div></section>'+
  '<div class="in"></div><p class="tk"></p></div>'+
  '<div class="tw"><section id="mzlp-vandaag"><h2>Vandaag en sinds <i>gisteren</i></h2><div class="vg">'+D.vd.map(function(v){return'<a data-t="update" href="'+esc(v.u)+'">'+lab(v)+'<strong>'+esc(v.t)+'</strong></a>'}).join('')+'</div></section>'+
  (D.pz?'<section class="pz" id="mzlp-puzzel"><div class="a"><h2>De dag<i>puzzel</i></h2><p class="ps"></p></div><div class="q"></div><div class="s3"><button type="button" data-v="w" style="background:#2A339C;color:#fff"><span>1 · Woord</span><b></b></button><button type="button" data-v="j" style="background:#EE6AA4"><span>2 · Jaar</span><b></b></button><a style="background:#FFDD57"><span>3 · Dorp</span><b></b></a></div></section>':'')+'<div id="mzlp-panel" hidden></div></div>';
 ig.parentNode.insertBefore(R,ig);
 ig.classList.add('mzlp-kort');[].forEach.call(ig.querySelectorAll('.kick,h1,.sub'),function(x){x.remove()});var po=ig.querySelector('.post');if(po)po.closest('li').remove();
 var q=function(s){return R.querySelector(s)},qa=function(s){return[].slice.call(R.querySelectorAll(s))};
 var N=P.length,C=qa('.c'),DD=qa('.d'),rl=q('.rl'),calm=matchMedia('(prefers-reduced-motion:reduce)').matches;
 /* weerbericht: jouw eigen dorp (gekozen op de voorpagina), anders het dorp van vandaag */
 (function(){var w=q('.wr'),dp=null;try{var l=JSON.parse(localStorage.getItem('mz-dorpen')||'null');dp=Array.isArray(l)&&l[0]||JSON.parse(localStorage.getItem('mz-dorp')||'null')}catch(e){}
  if(!dp||!dp.s||!/^[\w-]+$/.test(dp.s))dp=D.dv;
  var zet=function(k){k=k||{};var x=(k.b&&k.b.s!=='nieuws'&&k.b.x)||(k.wt?k.wt.charAt(0).toUpperCase()+k.wt.slice(1):'')||'Brand, weer, zee en bevingen';w.querySelector('.gr').textContent=k.t!=null?k.t+'°':'–';w.querySelector('strong').textContent=x};
  w.href='https://live.moza.nu/'+dp.s+'/?utm_source=moza&utm_medium=linkpagina';w.querySelector('.dn').textContent=dp.n||dp.s;zet(dp.s===D.dv.s?D.dv.k:null);
  var tk=function(){try{w.querySelector('.tj').textContent=new Intl.DateTimeFormat('nl-NL',{timeZone:'Asia/Jayapura',hour:'2-digit',minute:'2-digit'}).format(new Date())}catch(e){}};tk();setInterval(tk,20000);
  fetch('https://live.moza.nu/'+dp.s+'/kort.json').then(function(r){return r.ok?r.json():null}).then(function(k){if(k)zet(k)}).catch(function(){})})();
 var mod=function(a){return((a%N)+N)%N},pos=0,goal=0,cur=-1,drag=null,raf=0,step=220,clicked=false;
 R.addEventListener('click',function(e){var a=e.target.closest('[data-t]');if(a)tel(a.getAttribute('data-t'))});
 var naar=function(id,u){var el=document.getElementById(id);if(!el||el.hidden){if(u)location.href=u;return}var k=document.getElementById('mz-kop'),h=k&&k.getBoundingClientRect().height||0;scrollTo({top:el.getBoundingClientRect().top+scrollY-h-18,behavior:calm?'auto':'smooth'})};
 /* echte reels: spelen vanzelf, zonder geluid */
 P.forEach(function(x,i){if(!x.video)return;var v=document.createElement('video');v.className='f';v.muted=true;v.loop=true;v.playsInline=true;v.setAttribute('playsinline','');v.preload='none';v.src=B+x.video;v.style.opacity=0;v.onplaying=function(){v.style.opacity=1};C[i].insertBefore(v,C[i].querySelector('.gl'));x.v=v});
 var agt=0,agn=0,ags=function(c,n){[].forEach.call(c.querySelectorAll('.sc'),function(s,m){s.classList.toggle('aan',m===n)})};
 var show=function(i){if(i===cur)return;cur=i;var x=P[i];
  clearInterval(agt);var ac=q('.agc');if(ac){agn=0;ags(ac,0);ac.classList.remove('wi');if(x.ag&&!calm)agt=setInterval(function(){if(drag||document.hidden)return;agn=(agn+1)%(x.ag.d.length+2);ac.classList.remove('wi');void ac.offsetWidth;ac.classList.add('wi');setTimeout(function(){if(cur===i)ags(ac,agn)},220)},3000)}
  C.forEach(function(c,n){c.classList.toggle('on',n===i)});DD.forEach(function(d,n){d.setAttribute('aria-current',n===i)});
  q('.in').innerHTML='<h2>'+esc(x.kop)+'</h2><div class="bt">'+(x.naar?'<button type="button" class="kn g ga">'+esc(x.knop)+'</button>':'<a class="kn g" data-t="'+esc(x.id)+'" href="'+esc(x.link)+'">'+esc(x.knop)+'</a>')+(x.instagram?'<a class="kn" data-t="'+esc(x.id)+'-instagram" href="'+esc(x.instagram)+'">Instagram</a>':'<button type="button" class="kn dl">Deel</button>')+'</div>';
  q('.tk').textContent=x.tekst;
  if(q('.ga'))q('.ga').onclick=function(){tel(x.id);naar(x.naar,x.link)};
  if(q('.dl'))q('.dl').onclick=function(e){var b=e.currentTarget,u='https://www.moza.nu'+(x.link||'/instagram');tel(x.id+'-deel');
   if(navigator.share){navigator.share({title:x.kop,url:u}).catch(function(){});return}
   navigator.clipboard.writeText(u).then(function(){b.textContent='Link gekopieerd'},function(){b.textContent='Lukt niet'});setTimeout(function(){b.textContent='Deel'},1800)};
  P.forEach(function(p,n){if(!p.v)return;if(n===i&&!calm)p.v.play().catch(function(){});else{p.v.pause();p.v.muted=true;C[n].querySelector('.gl').textContent='Tik voor geluid'}})};
 var draw=function(){C.forEach(function(c,i){var d=mod(i-pos+N/2)-N/2,a=Math.abs(d);c.style.visibility=a>2.6?'hidden':'visible';c.style.zIndex=20-Math.round(a*4);
   c.style.transform='translateX('+d*step+'px) translateZ('+-Math.min(a,1)*70+'px) rotateY('+-Math.max(-1.6,Math.min(1.6,d))*24+'deg)';c.style.opacity=1-Math.min(.35,a*.25)});show(mod(Math.round(pos)))};
 var size=function(){var on=document.getElementById('mz-onder'),b=on&&getComputedStyle(on).display!=='none'?on.getBoundingClientRect().height:0,t=R.getBoundingClientRect().top+scrollY;
  var v=innerHeight-t-b,kl=v<560;R.classList.toggle('kl',kl);var h=Math.min(Math.max(280,v-(kl?256:264)),580,innerWidth*1.14);R.style.setProperty('--h',Math.round(h)+'px');step=C[0].offsetWidth*1.13};
 var loop=function(){raf=0;if(!drag){var v=goal-pos;if(Math.abs(v)<.002){pos=goal;draw();return}pos+=calm?v:v*.16}draw();if(!drag)raf=requestAnimationFrame(loop)};
 var kick=function(){if(!raf)raf=requestAnimationFrame(loop)},go=function(n){goal=n;kick()};
 var bij=function(i){return Math.round(pos)+(mod(i-Math.round(pos)+Math.floor(N/2))-Math.floor(N/2))};
 var down=function(x,y){clicked=false;drag={x:x,y:y,p:pos,ax:null,l:x,t:performance.now(),v:0}};
 var move=function(x,y,e){if(!drag)return;var dx=x-drag.x,dy=y-drag.y;if(!drag.ax&&Math.hypot(dx,dy)>6)drag.ax=Math.abs(dx)>=Math.abs(dy)?'x':'y';
  if(drag.ax==='y'){drag=null;go(Math.round(pos));return}
  if(drag.ax==='x'){if(e.cancelable)e.preventDefault();var n=performance.now();drag.v=.6*drag.v+.4*((x-drag.l)/Math.max(1,n-drag.t));drag.l=x;drag.t=n;pos=drag.p-dx/step;draw()}};
 var up=function(){if(!drag)return;var g=drag;drag=null;clicked=g.ax==='x';if(!clicked){kick();return}
  var b=Math.round(g.p),m=pos-b,n=Math.round(pos);if(n===b&&(Math.abs(g.v)>.25||Math.abs(m)>.18))n=b+(Math.abs(g.v)>.25?-Math.sign(g.v):Math.sign(m));go(n);tel('veeg')};
 rl.addEventListener('touchstart',function(e){if(e.touches.length===1)down(e.touches[0].clientX,e.touches[0].clientY);else up()},{passive:true});
 rl.addEventListener('touchmove',function(e){move(e.touches[0].clientX,e.touches[0].clientY,e)},{passive:false});
 rl.addEventListener('touchend',up);rl.addEventListener('touchcancel',up);
 rl.addEventListener('mousedown',function(e){if(e.button===0&&!e.target.closest('button')){e.preventDefault();down(e.clientX,e.clientY);rl.classList.add('gr')}});
 addEventListener('mousemove',function(e){move(e.clientX,e.clientY,e)});addEventListener('mouseup',function(){rl.classList.remove('gr');up()});
 rl.addEventListener('click',function(e){if(clicked){clicked=false;return}var c=e.target.closest('.c');if(!c)return;var i=+c.getAttribute('data-i'),x=P[i];if(i!==cur){go(bij(i));return}
  if(x.v){x.v.muted=!x.v.muted;C[i].querySelector('.gl').textContent=x.v.muted?'Tik voor geluid':'Geluid aan';x.v.play().catch(function(){});return}
  tel(x.id+'-cover');if(x.naar)naar(x.naar,x.link);else location.href=x.link});
 var wl=0;rl.addEventListener('wheel',function(e){if(Math.abs(e.deltaX)<=Math.abs(e.deltaY))return;e.preventDefault();if(Math.abs(e.deltaX)>12&&e.timeStamp-wl>350){wl=e.timeStamp;go(Math.round(goal)+Math.sign(e.deltaX))}},{passive:false});
 DD.forEach(function(d,i){d.onclick=function(){go(bij(i))}});var AR=qa('.ar');AR[0].onclick=function(){go(Math.round(goal)-1)};AR[1].onclick=function(){go(Math.round(goal)+1)};
 addEventListener('keydown',function(e){if(/INPUT|TEXTAREA|SELECT/.test((e.target||{}).tagName))return;if(R.getBoundingClientRect().bottom<200)return;if(e.key==='ArrowRight')go(Math.round(goal)+1);if(e.key==='ArrowLeft')go(Math.round(goal)-1)});
 var bw=innerWidth;addEventListener('resize',function(){if(innerWidth===bw)return;bw=innerWidth;size();draw()});
 size();if(!calm)pos=-.45;draw();kick();[300,900,2000,4000].forEach(function(ms){setTimeout(function(){if(scrollY<20&&!drag){size();draw()}},ms)});
 /* MOZA-panel: dezelfde kaart als op de voorpagina en onder artikelen */
 (function(){var E=document.getElementById('mzlp-panel'),n=0;(function w(){var M=window.MZPOLL,k=null;try{k=M&&M.panelCard&&M.panelCard('erkenning')}catch(e){}if(k){k.insertAdjacentHTML('beforeend',D.px);E.appendChild(k);E.hidden=false}else if(++n<20)setTimeout(w,250)})();E.addEventListener('click',function(e){if(e.target.closest('a'))tel('panel-antwoord')})})();
 /* dagpuzzel: zelfde vragen en zelfde stand (localStorage) als op de voorpagina */
 if(D.pz)(function(){var K='mz-dagpuzzel',KR='mz-dagpuzzel-reeks',E=document.getElementById('mzlp-puzzel'),Q=E.querySelector('.q'),PZ=D.pz;
  var dg=function(t){return new Intl.DateTimeFormat('en-CA',{timeZone:'Europe/Amsterdam'}).format(t||new Date())},VD=dg(),GIS=dg(new Date(Date.now()-864e5));
  var ls=function(k,v){try{if(v===undefined)return JSON.parse(localStorage.getItem(k)||'null');localStorage.setItem(k,JSON.stringify(v))}catch(x){return null}};
  var S=ls(K);if(!S||S.d!==VD)S={d:VD,w:null,j:null};
  var dorp=function(){var x=ls('mozaDorp.dag.v1'),n=new Date(Date.now()-6*36e5),dn=Math.floor((Date.UTC(n.getFullYear(),n.getMonth(),n.getDate())-Date.UTC(2026,11,22))/864e5);return x&&x.dag===dn&&x.klaar?(x.gewonnen?1:0):null};
  var DL='/spellen/raad-het-dorp?van=dagpuzzel&terug='+encodeURIComponent('/instagram');E.querySelector('.s3 a').href=DL;
  var teken=function(){var t={w:S.w,j:S.j,dorp:dorp()},b=E.querySelectorAll('.s3 b'),n=0;['w','j','dorp'].forEach(function(k,i){if(t[k]!==null)n++;b[i].textContent=t[k]===null?['Wat betekent het?','Welk jaar?','Raad het dorp'][i]:t[k]?'Goed ✓':'Fout ✗'});
   E.querySelector('.ps').textContent=n===3?'Klaar voor vandaag. Morgen om 06:00 een nieuwe puzzel.':n?n+' van de 3 gedaan.':'Drie vragen, één minuut. Elke dag om 06:00 nieuw.';
   if(n===3){var r=ls(KR)||{};if(r.laatst!==VD){r.n=r.laatst===GIS?(r.n||0)+1:1;r.laatst=VD;ls(KR,r)}}};
  var vraag=function(k){var x=PZ[k];if(!x)return;Q.innerHTML='<strong>'+(k==='w'?'Wat is <i>'+esc(x.q)+'</i>?':'In welk jaar? '+esc(x.q))+'</strong>'+x.a.map(function(a,i){return'<button type="button" class="o" data-i="'+i+'">'+esc(a)+'</button>'}).join('')+'<div class="u" aria-live="polite"></div>';
   var O=[].slice.call(Q.querySelectorAll('.o')),U=Q.querySelector('.u');
   var klaar=function(g){O.forEach(function(b,i){b.disabled=true;if(i===x.k)b.classList.add('ok');else if(i===g)b.classList.add('no')});
    var nk=['w','j'].filter(function(z){return S[z]===null})[0];U.innerHTML='<span>'+(S[k]?'Goed!':'Helaas.')+'</span><a href="'+esc(x.u)+'">Lees meer</a>'+(nk?'<button type="button" class="kn g">Volgende vraag</button>':dorp()===null?'<a class="kn g" href="'+DL+'">Nu het dorp</a>':'');
    var v=U.querySelector('button');if(v)v.onclick=function(){vraag(nk)}};
   if(S[k]!==null)klaar(-1);else O.forEach(function(b){b.onclick=function(){var g=+b.getAttribute('data-i');S[k]=g===x.k?1:0;ls(K,S);tel('puzzel-'+k);klaar(g);teken()}})};
  [].forEach.call(E.querySelectorAll('[data-v]'),function(b){b.onclick=function(){vraag(b.getAttribute('data-v'))}});
  vraag(S.w===null?'w':'j');teken();addEventListener('pageshow',teken)})();
 return true}
var n=0;(function wacht(){if(!start()&&++n<50)setTimeout(wacht,100)})();
})();
