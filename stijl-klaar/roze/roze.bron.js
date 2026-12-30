/* MOZA: rustige stijl (30-12-2026). Blauw #2A339C als hoofdkleur, roze #EE6AA4 als enig accent, verdeling volgens de gulden snede.
   Rekent alle opmaak om: geel wordt lichtblauw, mint lichtroze, harde schaduwen weg, zwarte kaders worden een dunne lijn.
   Draait als eerste in de header-injectie en ook in stijl-klaar/roze/bouw.mjs voor de vaste css-bestanden.
   Terug naar de oude stijl: haal de regel met mz-roze-js uit de header-injectie en zet de drie css-links terug. Met rust laten: data-kleur-vast. */
(function(g){
var ZACHT='#E4E7FA',LROZE='#F9C6DC',ROZE='#EE6AA4',LIJN='rgba(122,130,190,.42)';
var INK='(?:#1A1E45|#16183A|#121433|#111|#FBF6EE|#F1F1EC|#ECECF1|#8F95C9|#fff(?:fff)?|var\\(--(?:ink|line|fg|zw|k|z|b|black|ln|rand)(?:\\s*,[^()]*)?\\))';
var KADER=new RegExp('^(\\s*(?:1\\.5|[2-6])px\\s+solid\\s+)'+INK+'(?![0-9a-f])','i'),RK=new RegExp('^\\s*'+INK+'(\\s*!important)?\\s*$','i');
var VELD=/input|select|textarea|field|zoek|search|checkbox|radio|toggle/i,KAART=/leaflet|data-kleur-vast|#mzk-|\.mzk-|legend/i,AAN=/:hover|:focus|:active|\bactive|aria-|\.on\b|\.aan\b|\.nu\b|\.sel|mark\b|highlight|current/i;
var HARD=/^\s*-?[\d.]+px\s+-?[\d.]+px(?:\s+0(?:px)?){0,2}\s+(?:#|var|rgb|current|[a-z])/i;
var DECL=/(^|;|\*\/)(\s*)([-\w]+)(\s*:)((?:[^;"'()]|"[^"]*"|'[^']*'|\((?:[^()"']|"[^"]*"|'[^']*'|\((?:[^()]|\([^()]*\))*\))*\))*)/g;
function lagen(v){return v.split(/,(?![^(]*\))/)}
function kleur(v,geel,mint){
 return v.replace(/(#|%23)FFDD57(?![0-9a-f])/gi,function(m,h){return h+geel.slice(1)}).replace(/(#|%23)8EE6C4(?![0-9a-f])/gi,function(m,h){return h+mint.slice(1)})
  .replace(/\(\s*255\s*,\s*221\s*,\s*87/g,'(228,231,250').replace(/\(\s*142\s*,\s*230\s*,\s*196/g,'(249,198,220')}
function decl(sel,body){
 if(KAART.test(sel))return body;
 return body.replace(DECL,function(m,a,ws,p,c,v){
  var q=p.toLowerCase(),imp=/!important/i.test(v)?'!important':'',n=v;
  if(q==='box-shadow'||q==='text-shadow'){
   var L=lagen(v.replace(/!important/i,'')),K=L.filter(function(x){return !(HARD.test(x)&&!/^\s*0(?:px)?\s+0(?:px)?\s/.test(x))});
   if(K.length<L.length)n=(K.length?K.join(','):'none')+imp;
   n=kleur(n,ROZE,LROZE)}
  else if(q==='color'||q==='-webkit-text-fill-color')n=kleur(v,'#FFFFFF',LROZE);
  else if(/^border(-color)?$/.test(q)&&!VELD.test(sel)){n=q==='border'?v.replace(KADER,'$1'+LIJN):RK.test(v)?LIJN+imp:v;n=kleur(n,ZACHT,LROZE)}
  else n=kleur(v,AAN.test(sel)?LROZE:ZACHT,LROZE);
  return a+ws+p+c+n})}
function css(t){t=t.replace(/#FFF5CC(?![0-9a-f])/gi,'#E4E7FA').replace(/#E9F25A(?![0-9a-f])/gi,'#FFDD57').replace(/\(\s*233\s*,\s*242\s*,\s*90/g,'(255,221,87');return /FFDD57|8EE6C4|shadow|border|255,|142,/i.test(t)?t.replace(/([^{}]*)\{([^{}]*)\}/g,function(m,s,b){return s+'{'+decl(s,b)+'}'}):t}
if(typeof document==='undefined'){g.css=css;return}
var d=document,H=d.documentElement;
/* niet in de editor van Squarespace: die kan omgerekende stijl per ongeluk opslaan */
if(g.mzRoze||/squarespace\.com$/.test(location.hostname))return;
g.mzRoze=1;H.classList.add('mz-roze');
var KP=/^\/kaarten\/./.test(location.pathname),T=new WeakMap;
function vast(x){return x.closest&&x.closest('[data-kleur-vast],.leaflet-container')}
function mag(x){if(vast(x))return false;var n=performance.now(),t=T.get(x);if(!t||n-t[0]>2000)T.set(x,t=[n,0]);return ++t[1]<9}
var A=['style','fill','stroke'],Q='link[rel=stylesheet],style,[style],[fill],[stroke]';
function attr(x,a){if(KP&&a!=='style')return;var v=x.getAttribute(a),n;if(!v||v.length<4)return;n=a==='style'?(KP?v:decl('',v)):kleur(v,ZACHT,LROZE);if(n!==v&&mag(x))x.setAttribute(a,n)}
var W=[];
/* later geladen opmaak van onszelf (menu, onderbalk) ook omrekenen */
function link(x){var u=x.href;if(x.rel!=='stylesheet'||x.__rz||!/moza-site@[^/]+\/(?!.*\/roze\/)|live\.moza\.nu\/(?!.*roze\/).*\.css/.test(u)||/custom-link|correcties|dist\/header/.test(u))return;x.__rz=1;
 fetch(u).then(function(r){return r.ok?r.text():''}).then(function(t){if(!t)return;var s=d.createElement('style');s.textContent=css(t);x.parentNode.insertBefore(s,x.nextSibling);x.disabled=true}).catch(function(){})}
function een(x){
 if(x.nodeName==='LINK')return link(x);
 if(/^style$/i.test(x.nodeName)){
  if(d.readyState==='loading'){for(var p=x;p&&!p.nextSibling;)p=p.parentNode;if(!p){W.push(x);return}}
  var t=x.textContent,n=css(t);if(n!==t&&mag(x))x.textContent=n
 }else for(var i=0;i<3;i++)attr(x,A[i])}
function boom(x){een(x);if(x.firstElementChild)[].forEach.call(x.querySelectorAll(Q),een)}
var mo=new MutationObserver(werk);
function werk(ms){
 var S=new Set,w0=W;W=[];w0.forEach(een);
 ms.forEach(function(m){var x=m.target;if(m.attributeName)attr(x,m.attributeName);else if(/^style$/i.test(x.nodeName))S.add(x);else m.addedNodes.forEach(function(n){if(n.nodeType===1)S.add(n)})});
 S.forEach(function(x){if(x.isConnected&&!S.has(x.parentNode))boom(x)});mo.takeRecords()}
mo.observe(H,{childList:true,subtree:true,attributes:true,attributeFilter:A});boom(H);mo.takeRecords();
d.addEventListener('DOMContentLoaded',function(){werk(mo.takeRecords())});
})(typeof globalThis!=='undefined'?globalThis:window);
