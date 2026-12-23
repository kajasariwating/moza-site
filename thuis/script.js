/* MOZA nieuwe voorpagina (testversie), gebouwd door thuis/bouw.py. Niet hier bewerken. */
(function(){
var PADEN=['/nieuwe-voorpagina'];
var d=document,H=d.documentElement,P=location.pathname.replace(/\/+$/,'')||'/';
if(PADEN.indexOf(P)<0||/squarespace\.com$/.test(location.hostname))return;
if(d.getElementById('mzth-css'))return;
var D=__DATA__;
H.classList.add('mzth');
var s=d.createElement('style');s.id='mzth-css';s.textContent=D.css;d.head.appendChild(s);
if(D.img){var l=d.createElement('link');l.rel='preload';l.as='image';l.href=D.img;l.setAttribute('imagesrcset',D.set);l.setAttribute('imagesizes',D.siz);l.setAttribute('fetchpriority','high');d.head.appendChild(l)}
var T=null,KL=false;
/* Kleurproef: kop, menu en footer van de site omzetten naar palet "Sticker met geel", alleen op deze pagina.
   Bij een overstap gaan de kleuren in de bron zelf over en kan dit weg. */
var LI={'1F3BD1':'2A339C','E9F25A':'FFDD57','FF7AB6':'EE6AA4','F4F2EC':'FBF6EE','C9D3FF':'D9DCF5','E6E9FF':'D9DCF5','DFE3FF':'D9DCF5','93A4FF':'D9DCF5','9FB0FF':'D9DCF5','8FA0FF':'D9DCF5','6F86FF':'5A63C9','5B74FF':'5A63C9','111111':'1A1E45','111':'1A1E45'};
var DO={'12151F':'121433','17181D':'16183A','14151B':'16183A','14151A':'16183A','181C28':'16183A','1E2029':'23265A','25262D':'23265A','2C2F3A':'23265A','2E2E36':'23265A','24262D':'23265A','2A2C35':'23265A','1A1E2B':'23265A','1D1F27':'23265A'};
var HX=/(#|%23)([0-9a-f]{6}|111)(?![0-9a-f])/gi,RG=[[/31(\s*,\s*)59\1(?:209)(?![\d.])/g,'42$151$1156'],[/233(\s*,\s*)242\1(?:90)(?![\d.])/g,'255$1221$187'],[/255(\s*,\s*)122\1(?:182)(?![\d.])/g,'238$1106$1164'],[/244(\s*,\s*)242\1(?:236)(?![\d.])/g,'251$1246$1238']];
function zetom(s,dk){
 if(dk)s=s.replace(/(^|[^-\w])(color\s*:\s*)#(1F3BD1|6F86FF|AEBBFF|93A4FF|9DB0FF|8FA0FF)(?![0-9a-f])/gi,'$1$2#F9C6DC');
 s=s.replace(HX,function(m,h,c){c=c.toUpperCase();var n=LI[c]||DO[c];return n?h+n:m});
 RG.forEach(function(r){s=s.replace(r[0],r[1])});return s}
function css(t){return t.replace(/([^{}]*)\{([^{}]*)\}/g,function(m,k,b){return k+'{'+zetom(b,/moza-dark/.test(k))+'}'})}
function blad(s){if(s.id==='mzth-css'||s.__k===s.textContent)return;var n=css(s.textContent);if(n!==s.textContent)s.textContent=n;s.__k=s.textContent}
function el(x){if(x.nodeType!==1||x.id==='mzth'||(x.closest&&x.closest('#mzth')))return;var dk=H.classList.contains('moza-dark');
 ['style','fill','stroke'].forEach(function(a){var v=x.getAttribute(a);if(v&&/#|rgb/i.test(v)){var n=zetom(v,dk);if(n!==v)x.setAttribute(a,n)}})}
function boom(x){if(x.nodeType!==1||x.id==='mzth')return;if(x.tagName==='STYLE'){blad(x);return}el(x);[].forEach.call(x.querySelectorAll('style'),blad);[].forEach.call(x.querySelectorAll('[style],[fill],[stroke]'),el)}
function kleuren(){
 new MutationObserver(function(ms){ms.forEach(function(m){if(m.type==='attributes')el(m.target);else if(m.target.tagName==='STYLE')blad(m.target);else [].forEach.call(m.addedNodes,boom)})}).observe(H,{childList:true,subtree:true,attributes:true,attributeFilter:['style','fill','stroke']});
 boom(H);
 var l=d.querySelector('link[href*="/dist/header.css"]');if(!l){KL=true;return}
 fetch(l.href).then(function(r){return r.text()}).then(function(t){var s=d.createElement('style');s.textContent=css(t);s.__k=s.textContent;l.parentNode.insertBefore(s,l.nextSibling);KL=true}).catch(function(){KL=true})}
kleuren();
function zet(){
 if(T)return true;var pg=d.getElementById('page');if(!pg)return false;
 T=d.createElement('div');T.id='mzth';T.innerHTML=D.html;pg.insertBefore(T,pg.firstChild);boven();leef();return true}
/* De kop van de site staat vast bovenin en wordt met script opgebouwd. Ruimte houden tot de onderkant van de kop, en de pagina tonen zodra die staat. */
function boven(){var n=0,oud=0,gelijk=0;function meet(){
  var h=parseFloat(H.style.getPropertyValue('--moza-hb'))||0,top=T.getBoundingClientRect().top+window.pageYOffset;
  if(h>=150&&window.pageYOffset<5){var p=Math.max(0,Math.round(h-top));if(p!==oud){oud=p;T.style.paddingTop=p+'px';gelijk=0}else if(++gelijk>=3&&KL&&window.mzKlaar){window.mzKlaar();gelijk=-1e6}}
  if(++n<200)setTimeout(meet,n<120?40:500)}
 T.style.paddingTop=window.innerWidth<980?'191px':'127px';meet();window.addEventListener('resize',function(){n=150;meet()})}
function tijd(){var e=T.querySelector('[data-tijd]');if(!e)return;try{e.textContent=new Intl.DateTimeFormat('nl-NL',{timeZone:'Asia/Jayapura',hour:'2-digit',minute:'2-digit'}).format(new Date())}catch(x){}}
function ev(n,p){try{if(window.plausible)window.plausible(n,{props:p})}catch(e){}}
function leef(){
 /* reisblok links op brede schermen: zelfde blok als op de huidige voorpagina, bouw.py haalt het uit bron/footer.html */
 (function(){try{__REIS__}catch(x){}})();
 /* zolang dit de testpagina is: ook de nieuwe beeldbank laten zien */
 if(P!=='/')[].forEach.call(T.querySelectorAll('a[href="/beeldbank"]'),function(a){a.href='/beeldbank?nieuw'});
 tijd();setInterval(tijd,20000);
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
  setInterval(function(){if(!zie||muis||d.hidden)return;var o=i;i=(i+1)%N.length;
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
})();
