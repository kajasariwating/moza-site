/* MOZA: rekent oude kleuren in losse paginacode om naar palet "Sticker met geel".
   Hoort als eerste, gewoon in de tekst, in de header-injectie (geen src, defer of async): dan is alles om voor het in beeld komt.
   Met rust laten: zet data-kleur-vast op een element of een van zijn ouders. Alles wat met canvas getekend wordt blijft ook zoals het is. */
(function(){
var d=document,H=d.documentElement,w=window;
/* niet in de editor van Squarespace: die kan omgerekende stijl per ongeluk opslaan */
if(w.mzOmzet||/squarespace\.com$/.test(location.hostname))return;
/* nieuw: oud, oud, ... Gelijk aan tools/stijl/omzetten.py */
var N={},K=[];
'2A339C 1F3BD1|FFDD57 E9F25A|EE6AA4 FF7AB6|FBF6EE F4F2EC|1A1E45 111111 111|D9DCF5 C9D3FF E6E9FF DFE3FF 93A4FF 9FB0FF 8FA0FF|5A63C9 6F86FF 5B74FF|121433 12151F|16183A 17181D 14151B 14151A 181C28|23265A 1E2029 25262D 2C2F3A 2E2E36 24262D 2A2C35 1A1E2B 1D1F27'
 .split('|').forEach(function(r){r=r.split(' ');var n=r.shift();r.forEach(function(o){N[o]=n;K.push(o)})});
var R={'31,59,209':[42,51,156],'233,242,90':[255,221,87],'255,122,182':[238,106,164],'244,242,236':[251,246,238],'17,17,17':[26,30,69]};
var HX=new RegExp('(#|%23)('+K.join('|')+')(?![0-9a-f])','gi'),
 RG=/(\(\s*|:\s*)(31|233|255|244|17)([\s,]+)(59|242|122|17)([\s,]+)(209|90|182|236|17)(?![\d.])/g,
 DT=/(^|[^-\w])(color\s*:\s*)#(1F3BD1|6F86FF|AEBBFF|93A4FF|9DB0FF|8FA0FF)(?![0-9a-f])/gi,
 DK=/moza-dark[^{}]*\{[^{}]*\}/g;
function zet(s){
 return s.replace(HX,function(m,h,c){return h+N[c.toUpperCase()]})
  .replace(RG,function(m,v,a,x,b,y,c){var n=R[a+','+b+','+c];return n?v+n[0]+x+n[1]+y+n[2]:m})}
/* In regels voor de nachtstand wordt blauwe tekst lichtroze. */
function css(t){
 t=t.replace(DK,function(m){return m.replace(DT,'$1$2#F9C6DC').replace(/#(?:1a1a1a|1e1e1e|222222|222|2a2a2a|3b3226)(?![0-9a-f])/gi,'#23265A')});
 return zet(t)}
/* Zet een ander script steeds de oude kleur terug, dan stoppen we na 8 keer in 2 seconden: zo ontstaat nooit een lus. */
var T=new WeakMap;
function mag(x){
 if(x.closest('[data-kleur-vast]'))return false;
 var n=performance.now(),t=T.get(x);if(!t||n-t[0]>2000)T.set(x,t=[n,0]);return ++t[1]<9}
var A=['style','fill','stroke','stop-color'],Q='style,[style],[fill],[stroke],[stop-color]';
function attr(x,a){var v=x.getAttribute(a),n;if(v&&v.length>3&&(n=zet(v))!==v&&mag(x))x.setAttribute(a,n)}
function een(x){
 if(/^style$/i.test(x.nodeName)){
  /* een blok dat nog binnenkomt wacht tot het af is */
  if(d.readyState==='loading'){for(var p=x;p&&!p.nextSibling;)p=p.parentNode;if(!p){W.push(x);return}}
  var t=x.textContent,n=css(t);if(n!==t&&mag(x))x.textContent=n
 }else for(var i=0;i<4;i++)attr(x,A[i])}
function boom(x){een(x);if(x.firstElementChild)[].forEach.call(x.querySelectorAll(Q),een)}
var W=[],mo=new MutationObserver(werk);
function werk(ms){
 var S=new Set,w0=W;W=[];w0.forEach(een);
 ms.forEach(function(m){
  var x=m.target;
  if(m.attributeName)attr(x,m.attributeName);
  else if(/^style$/i.test(x.nodeName))S.add(x);
  else m.addedNodes.forEach(function(n){if(n.nodeType===1)S.add(n)})});
 /* zit de ouder er ook bij, dan is dit stuk daar al meegenomen */
 S.forEach(function(x){if(x.isConnected&&!S.has(x.parentNode))boom(x)});
 mo.takeRecords() /* onze eigen wijzigingen niet nog eens bekijken */}
w.mzOmzet=zet;
mo.observe(H,{childList:true,subtree:true,attributes:true,attributeFilter:A});
boom(H);mo.takeRecords();
d.addEventListener('DOMContentLoaded',function(){werk(mo.takeRecords())});
})();
