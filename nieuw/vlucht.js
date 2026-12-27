/* Vluchten van en naar Ambon: stand van vandaag en de laatste 30 dagen. Bron: Worker moza-vluchten (/dag), gegevens van Flightradar24.
   Wordt geladen door de gele balk (balk/gele-balk.js) op: de voorpagina, /reizen, /kaarten/vluchten en de kennisbankartikelen in KB hieronder.
   Zeg alleen "waarschijnlijk uitgevallen": Flightradar24 meldt geen annulering, we zien alleen dat een vlucht niet is vertrokken. */
(function(){
if(window.mzVlucht)return;window.mzVlucht=1;
var d=document,P=location.pathname.replace(/\/+$/,'')||'/',W='https://moza-vluchten.frosty-darkness-0a9d.workers.dev',K='/kaarten/vluchten?utm_source=moza&utm_medium=vluchtblok';
var AL={JT:'Lion Air',ID:'Batik Air',QG:'Citilink',GA:'Garuda Indonesia',IW:'Wings Air'},PL={CGK:'Jakarta',UPG:'Makassar',SUB:'Surabaya',LUV:'Langgur',DOB:'Dobo',SXK:'Saumlaki',NAM:'Namlea',NRE:'Namrole',JIO:'Tiakur',TTE:'Ternate',SQN:'Sanana',SOQ:'Sorong',NBX:'Nabire'};
var WK=['zondag','maandag','dinsdag','woensdag','donderdag','vrijdag','zaterdag'];
function duur(m){m=Math.round(m/5)*5;return m<60?m+' minuten':Math.floor(m/60)+' uur'+(m%60?' en '+(m%60)+' minuten':'')}
function een(n,a,b){return n===1?a:b}
function css(){if(d.getElementById('mzvl-css'))return;var s=d.createElement('style');s.id='mzvl-css';s.textContent=
'.mzvl{box-sizing:border-box;font-family:"Hanken Grotesk",system-ui,sans-serif;border:3px solid #1A1E45;background:#fff;color:#1A1E45;padding:20px;margin:0 0 32px;box-shadow:6px 6px 0 #EE6AA4;text-align:left}html body .mzvl.mzvl.mzvl *{box-sizing:border-box}'+
'html body .mzvl.mzvl.mzvl h2,html body .mzvl.mzvl.mzvl h3{font-family:inherit!important;font-size:clamp(22px,3vw,28px)!important;line-height:1.15!important;font-weight:900!important;letter-spacing:-.01em;margin:0 0 6px!important;color:#1A1E45!important}'+
'html body .mzvl.mzvl.mzvl p{margin:0!important;padding:0!important;border:0!important;background:none!important;box-shadow:none!important;font-style:normal!important;opacity:1!important;max-width:none!important;font-weight:400!important;font-size:16px!important;line-height:1.45!important;color:#1A1E45!important}.mzvl .mzvl-dg{font-weight:800}'+
'html body .mzvl.mzvl.mzvl ul.mzvl-g{list-style:none!important;display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:10px;margin:14px 0!important;padding:0!important}html body .mzvl.mzvl.mzvl ul.mzvl-g li{margin:0!important;padding:12px!important;border:2px solid #1A1E45;font-size:14px!important;line-height:1.25!important;font-weight:700;color:#1A1E45!important;overflow-wrap:normal!important;word-break:normal!important;hyphens:manual!important}html body .mzvl.mzvl.mzvl ul.mzvl-g li:before{content:none!important}html body .mzvl.mzvl.mzvl ul.mzvl-g b{display:block;font-size:32px!important;line-height:1!important;color:#1A1E45!important;font-weight:900;margin-bottom:4px}'+
'html body .mzvl.mzvl.mzvl li.mzvl-m{background:#8EE6C4}html body .mzvl.mzvl.mzvl li.mzvl-y{background:#FFDD57}html body .mzvl.mzvl.mzvl li.mzvl-r{background:#EE6AA4}'+
'html body .mzvl.mzvl.mzvl p.mzvl-n{font-size:14px!important;margin-top:10px!important}html body .mzvl.mzvl.mzvl a.mzvl-b{display:inline-block;margin-top:14px;background:#2A339C;color:#fff!important;font-weight:800;font-size:16px;padding:11px 16px;text-decoration:none!important}html body .mzvl.mzvl.mzvl a.mzvl-b:hover{background:#1A1E45}'+
'html.moza-dark .mzvl{background:#16183A;border-color:#ECECF1}html.moza-dark body .mzvl.mzvl.mzvl h2,html.moza-dark body .mzvl.mzvl.mzvl h3,html.moza-dark body .mzvl.mzvl.mzvl>p{color:#ECECF1!important}'+
'#mzv-bord .mzvl{background:transparent;border:0;box-shadow:none;padding:0;margin:0 0 20px}html body #mzv-bord .mzvl.mzvl.mzvl p{color:#fff!important}html body #mzv-bord .mzvl.mzvl.mzvl ul.mzvl-g{max-width:640px}html body #mzv-bord .mzvl.mzvl.mzvl h2{display:none}'+
'.mzvl-vl{width:26px;height:26px;margin:-13px 0 0 -13px}.mzvl-vl svg{display:block;width:26px;height:26px}'+
'@media (max-width:480px){.mzvl{padding:16px}html body .mzvl.mzvl.mzvl ul.mzvl-g{gap:6px}html body .mzvl.mzvl.mzvl ul.mzvl-g li{padding:9px 7px!important;font-size:13px!important}html body .mzvl.mzvl.mzvl ul.mzvl-g b{font-size:27px!important}}';d.head.appendChild(s)}
function vakken(s){return '<ul class="mzvl-g"><li class="mzvl-m"><b>'+s.weg+'</b>vertrokken of geland</li><li class="'+(s.later?'mzvl-y':'mzvl-m')+'"><b>'+s.later+'</b>later dan gepland</li><li class="'+(s.uit?'mzvl-r':'mzvl-m')+'"><b>'+s.uit+'</b>waar&shy;schijnlijk uitgevallen</li></ul>'}
function ergst(s){var e=s.ergst;if(!e||e[3]<60)return '';var p=PL[e[2]]||e[2],n=e[1].slice(0,2)+' '+e[1].slice(2);return ' De grootste vertraging: '+n+(e[0]==='V'?' naar ':' uit ')+p+(e[0]==='V'?' vertrok ':' kwam ')+duur(e[3])+' later'+(e[0]==='V'?'.':' aan.')}
function zeg(j){ /* [kop, uitleg, telling] */
 if(j.zin)return ['Vandaag',(j.vandaag.uit?een(j.vandaag.uit,'er is waarschijnlijk 1 vlucht uitgevallen.','er zijn waarschijnlijk '+j.vandaag.uit+' vluchten uitgevallen.'):'tot nu toe geen uitval gezien.')+ergst(j.vandaag),j.vandaag];
 if(j.gisteren&&j.gisteren.zeker)return [j.gisteren.dag.charAt(0).toUpperCase()+j.gisteren.dag.slice(1),(j.gisteren.uit?een(j.gisteren.uit,'er is waarschijnlijk 1 vlucht uitgevallen.','er zijn waarschijnlijk '+j.gisteren.uit+' vluchten uitgevallen.'):'geen uitval gezien.')+ergst(j.gisteren),j.gisteren];
 return null}
function maand(j){var m=j.maand;if(!m||m.dagen<14||m.gemeten<100)return '';
 var a=Object.keys(m.al).filter(function(k){return AL[k]&&m.al[k].gemeten>=20}).map(function(k){return [AL[k],Math.round(m.al[k].optijd/m.al[k].gemeten*100)]}).sort(function(x,y){return y[1]-x[1]});
 return '<p class="mzvl-n"><b>De laatste '+m.dagen+' dagen:</b> '+Math.round(m.optijd/m.gemeten*100)+'% van de vluchten was op tijd.'+(a.length>1?' '+a.map(function(x){return x[0]+' '+x[1]+'%'}).join(', ')+'.':'')+' Op tijd is binnen een kwartier. Dit is een eigen telling van MOZA.nu.</p>'}
/* welke vluchten vandaag waarschijnlijk zijn uitgevallen, bij naam (ze staan niet op het vluchtenbord, want daar komen alleen vluchten die Flightradar24 ziet) */
function welke(j,z){if(!z||z[0]!=='Vandaag'||!j.lijst)return '';var u=j.lijst.filter(function(x){return x[4]==='uit'});if(!u.length)return '';
 return '<p class="mzvl-n" id="uitgevallen"><b>Waarschijnlijk uitgevallen:</b> '+u.map(function(x){var t=new Date(x[3]+9*36e5).toISOString().slice(11,16),n=x[1].slice(0,2)+' '+x[1].slice(2);return (AL[x[1].slice(0,2)]?AL[x[1].slice(0,2)]+' ':'')+n+(x[0]==='V'?' naar ':' uit ')+(PL[x[2]]||x[2])+' (gepland '+t+' uur Ambon-tijd)'}).join(', ')+'. Er is geen vertrek of landing van gezien.</p>'}
var UIT='<p class="mzvl-n">Bron: Flightradar24. Van Trigana Air, Smart Air en een deel van Wings Air zijn er geen gegevens. Je maatschappij weet het als eerste.</p>';
function blok(j,tag,extra,knop){var z=zeg(j);if(!z&&!extra)return null;css();var e=d.createElement('section');e.className='mzvl';e.setAttribute('aria-label','Vluchten van en naar Ambon');
 e.innerHTML='<'+tag+'>Vluchten van en naar Ambon</'+tag+'>'+(z?'<p><span class="mzvl-dg">'+z[0]+':</span> '+z[1]+'</p>'+vakken(z[2])+welke(j,z):'')+(extra?maand(j):'')+UIT+(knop?'<a class="mzvl-b" href="'+K+'">Bekijk het vluchtenbord →</a>':'');return e}
/* wachten tot een plek op de pagina bestaat */
function wacht(zoek,doe){var n=0;(function k(){var x=zoek();if(x)return doe(x);if(++n<60)setTimeout(k,250)})()}
/* vliegtuigen die nu onderweg zijn op de kaart: plek geschat uit de vertrektijd en de gewone vliegtijd */
var TIJD={CGK:195,UPG:90,SUB:150,LUV:70,DOB:105,SXK:95,NAM:30,TTE:75,SOQ:55,NBX:90};
function kaart(){wacht(function(){return window._mzvX&&window._mzvX.map&&window._mzvX},function(X){var laag=X.L.layerGroup().addTo(X.map),AMQ=[-3.7103,128.089],P0={CGK:[-6.1256,106.656],UPG:[-5.0755,119.5537],SUB:[-7.3798,112.787],LUV:[-5.7603,132.7594],DOB:[-5.7737,134.2092],SXK:[-7.8484,131.3371],NAM:[-3.1432,126.9765],TTE:[.831,127.3816],SOQ:[-.894,131.287],NBX:[-3.398,135.3931]};
 function zet(){Promise.all([fetch(W+'/status').then(function(r){return r.json()}),fetch(W+'/dag').then(function(r){return r.json()})]).then(function(a){laag.clearLayers();var nu=Date.now();
  if(nu-a[0].t>36e5)return;
  a[0].v.forEach(function(v){if(!v[2]||v[3])return;var x=(a[1].lijst||[]).filter(function(q){return q[0]===v[0]&&q[1]===v[1]})[0];if(!x||!P0[x[2]])return;var f=(nu-v[2])/6e4/TIJD[x[2]];if(f<0||f>1.05)return;f=Math.min(.97,f);
   var van=v[0]==='V'?AMQ:P0[x[2]],naar=v[0]==='V'?P0[x[2]]:AMQ,p=[van[0]+(naar[0]-van[0])*f,van[1]+(naar[1]-van[1])*f],h=Math.atan2(naar[1]-van[1],naar[0]-van[0])*180/Math.PI,n=v[1].slice(0,2)+' '+v[1].slice(2),pn=PL[x[2]];
   X.L.marker(p,{zIndexOffset:900,title:n,icon:X.L.divIcon({className:'mzvl-vl',iconSize:null,html:'<svg viewBox="0 0 24 24" aria-hidden="true" style="transform:rotate('+h+'deg)"><path d="M12 1.5c1 0 1.7 1.2 1.7 3v4.3l8 5v2.3l-8-2.5v4.6l2.4 1.8v1.9L12 20.8l-4.1 1.1V20l2.4-1.8v-4.6l-8 2.5v-2.3l8-5V4.5c0-1.8.7-3 1.7-3z" fill="#FFDD57" stroke="#1A1E45" stroke-width="1.4"/></svg>'})}).bindPopup('<b>'+n+'</b> '+(AL[v[1].slice(0,2)]||'')+'<br>'+(v[0]==='V'?'Ambon → '+pn:pn+' → Ambon')+'<br>Nu onderweg. De plek is geschat.').addTo(laag)})}).catch(function(){})}
 css();zet();setInterval(function(){if(!d.hidden)zet()},12e4)})}
fetch(W+'/dag').then(function(r){return r.json()}).then(function(j){if(!j||!j.t||Date.now()-j.t>8*36e5)return;
 if(P==='/')wacht(function(){return d.querySelector('#mzth [data-b="reizen"]')},function(x){var e=blok(j,'h2',0,1);if(!e)return;var s=d.createElement('section');s.className='vak lui';s.setAttribute('data-b','vluchten');e.style.marginBottom='0';s.appendChild(e);x.parentNode.insertBefore(s,x)});
 else if(P==='/reizen')wacht(function(){return d.getElementById('mzrz-tools')},function(x){var e=blok(j,'h2',1,1);if(e){e.style.marginTop='28px';x.parentNode.insertBefore(e,x)}});
 else if(P==='/kaarten/vluchten')wacht(function(){return d.querySelector('#mzv-bord .bar')},function(x){var e=blok(j,'h2',1,0);if(e){e.querySelector('.mzvl-n:last-child').remove();x.parentNode.insertBefore(e,x)}});
 else if(P.indexOf('/kennisbank/')===0)wacht(function(){return d.querySelector('.blog-item-content .sqs-html-content h3')},function(x){var e=blok(j,'h2',1,1);if(e){e.style.margin='28px 0 36px';x.parentNode.insertBefore(e,x)}})
}).catch(function(){});
if(P==='/kaarten/vluchten')kaart();
})();
