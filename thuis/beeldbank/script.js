(function(){
/* Nieuwe beeldbank (test, 23-12-2026). Alle foto's meteen in beeld, drie naast elkaar, geen tekst over de foto. Zie bouw.py. */
var P=location.pathname.replace(/\/$/,'');
if(!/^\/beeldbank(\/(?!p\/)[^\/]+)?$/.test(P)||/squarespace\.com$/.test(location.hostname)||window.__mzbb)return;window.__mzbb=1;
var D=/*DATA*/null,CSS=/*CSS*/"",H=document.documentElement,PRE='https://images.squarespace-cdn.com/content/v1/628d431ddfd99d21e74e153d/';
var TEST=/[?&]nieuw/.test(location.search)?'?nieuw':'';
H.classList.add('mzbb-on');
var st=document.createElement('style');st.textContent=CSS;document.head.appendChild(st);
function esc(s){return String(s==null?'':s).replace(/[&<>"]/g,function(c){return{'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]})}
function norm(s){return String(s||'').toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g,'')}
function nl(n){return n.toLocaleString('nl-NL')}
var S={q:'',mk:'',so:'mix',t:P.split('/')[2]||''},vol=false,lijst=[],n=0,auto=0,root,kol=[],hoog=[],STAP=24,laden;
if(S.t&&!D.c.some(function(c){return c[0]===S.t}))S.t='';
function url(t){return '/beeldbank'+(t?'/'+t:'')+TEST}
function themas(){return '<a href="'+url('')+'" data-t=""'+(S.t?'':' aria-current="true"')+'>Alles</a>'+D.c.filter(function(c){return c[2]>2||c[0]===S.t}).map(function(c){return '<a href="'+url(c[0])+'" data-t="'+c[0]+'"'+(S.t===c[0]?' aria-current="true"':'')+'>'+esc(c[1])+'</a>'}).join('')}
function foto(f,i){var a=f[2].indexOf('http')?PRE+f[2]:f[2],mk=D.m[f[4]],eu=f[6]?'€ '+f[6].toFixed(2).replace('.',','):'';
 var w=innerWidth<760?'(max-width:759px) 50vw':'(max-width:1440px) 33vw,460px';
 return '<a class="ft" href="/beeldbank/p/'+esc(f[1])+'"><span class="im" style="aspect-ratio:'+Math.max(.6,f[3])+'"><img src="'+esc(a)+'?format=500w" srcset="'+[300,500,750,1000].map(function(x){return esc(a)+'?format='+x+'w '+x+'w'}).join(',')+'" sizes="'+w+'" alt="'+esc(f[0]+'. Foto: '+mk)+'" '+(i<4?'fetchpriority="high"':'loading="lazy"')+' decoding="async"><span class="mk">Foto: '+esc(mk)+'</span>'+(eu?'<span class="li">Licentie '+eu+'</span>':'')+'</span><span class="ti">'+esc(f[0])+'</span></a>'}
function kolommen(){var k=innerWidth<760?2:3,g=root.querySelector('.kol');g.innerHTML='';kol=[];hoog=[];for(var i=0;i<k;i++){var d=document.createElement('div');g.appendChild(d);kol.push(d);hoog.push(0)}}
function erbij(html,h){var i=hoog.indexOf(Math.min.apply(null,hoog));kol[i].insertAdjacentHTML('beforeend',html);hoog[i]+=h}
function toon(aant){var tot=Math.min(lijst.length,n+aant);for(;n<tot;n++){
  if(n===10&&!S.q&&!S.mk)erbij('<a class="oproep" href="/foto-insturen"><b>Heb jij ook een foto?</b>Stuur hem in voor de beeldbank. Jouw naam staat erbij.<br><u>Stuur een foto in</u></a>',.7);
  var f=lijst[n];erbij(foto(f,n),1/Math.max(.6,f[3])+.18)}
 root.querySelector('.meer').hidden=vol?n>=lijst.length:false}
function kies(){var q=norm(S.q.trim()).split(/\s+/).filter(Boolean),ti=D.c.findIndex(function(c){return c[0]===S.t});
 lijst=D.f.filter(function(f){if(ti>=0&&f[7].indexOf(ti)<0)return false;if(S.mk!==''&&f[4]!==+S.mk)return false;if(S.so==='lic'&&!f[6])return false;
  if(q.length){var z=f.z||(f.z=norm(f[0]+' '+D.m[f[4]]+' '+f[8]+' '+String(f[5]).slice(0,4)+' '+f[7].map(function(c){return D.c[c][1]}).join(' ')));return q.every(function(w){return z.indexOf(w)>=0})}return true});
 if(S.so==='nieuw')lijst=lijst.slice().sort(function(a,b){return b[5]-a[5]});if(S.so==='oud')lijst=lijst.slice().sort(function(a,b){return (a[5]||1e9)-(b[5]||1e9)});
 n=0;auto=0;kolommen();
 var alles=!S.t&&!S.q&&S.mk===''&&S.so!=='lic',tel=root.querySelector('.tel');
 tel.textContent=vol||alles?nl(alles?D.n:lijst.length)+(lijst.length===1&&!alles?' foto':' foto’s'):'Foto’s laden…';
 if(!lijst.length&&vol)root.querySelector('.kol').innerHTML='<div class="leeg"><b>Geen foto’s gevonden.</b> Probeer een ander woord of kies een ander thema.</div>';else toon(STAP)}
function alles(){if(laden)return laden;return laden=fetch('https://live.moza.nu/beeldbank.json').then(function(r){if(!r.ok)throw 0;return r.json()}).then(function(j){
  var zelfde=!S.t&&!S.q&&S.mk===''&&S.so==='mix'&&j.f.slice(0,n).every(function(f,i){return D.f[i]&&f[1]===D.f[i][1]});D=j;vol=true;
  var m=root.querySelector('[data-mk]'),t={};j.f.forEach(function(f){t[f[4]]=(t[f[4]]||0)+1});m.innerHTML='<option value="">Alle fotografen</option>'+Object.keys(t).sort(function(a,b){return t[b]-t[a]}).map(function(k){return '<option value="'+k+'">'+esc(j.m[k])+'</option>'}).join('');
  if(zelfde){lijst=D.f;root.querySelector('.tel').textContent=nl(D.n)+' foto’s'}else kies()}).catch(function(){laden=null})}
function thema(t){S.t=t;try{history.replaceState(null,'',url(t))}catch(e){}root.querySelector('.themas').innerHTML=themas();var x=root.querySelector('.themas [aria-current]');if(x&&t)x.scrollIntoView({block:'nearest',inline:'center'});kies()}
function bouw(){
 var host=document.querySelector('#page');if(!host)return false;
 root=document.createElement('div');root.id='mzbb';
 root.innerHTML='<div class="kop"><div class="w"><h1>Beeldbank</h1><p>'+nl(D.n)+' foto’s van Molukkers en de Molukken van nu. Kijk rond, zoek een plek of een feest en ontdek het verhaal erachter.</p><a class="stuur" href="/foto-insturen">Stuur een foto in →</a></div></div>'+
 '<div class="balk"><div class="w"><input type="search" placeholder="Zoek een plek, feest of naam" aria-label="Zoek in de beeldbank" enterkeyhint="search"><select data-mk aria-label="Fotograaf"><option value="">Alle fotografen</option></select><select data-so aria-label="Volgorde"><option value="mix">Om en om</option><option value="nieuw">Nieuwste eerst</option><option value="oud">Oudste eerst</option><option value="lic">Met licentie te koop</option></select></div></div>'+
 '<div class="w onder"><nav class="themas" aria-label="Thema’s">'+themas()+'</nav><p class="tel" aria-live="polite"></p><div class="kol"></div><button type="button" class="meer">Meer foto’s</button></div>'+
 '<div class="lic"><div class="w"><div><h2>Een foto gebruiken?</h2><p>Bij foto’s met een geel label kun je meteen een licentie kopen. Na betaling mag je de foto één keer gebruiken, bijvoorbeeld in een boek, een scriptie of op een website. Wil je een andere foto gebruiken? <a href="/contact">Neem contact op</a>.</p></div><div><ul><li><b>€ 9,99</b> Basis: algemeen beeld van prima kwaliteit</li><li><b>€ 19,99</b> Premium: bijzonder beeld met een duidelijke Molukse uitstraling</li><li><b>€ 34,99</b> Speciaal: foto’s van personen die daar toestemming voor gaven</li></ul><p style="margin-top:12px!important"><a href="/tarieven">Bekijk de tarieven</a> en <a href="https://static1.squarespace.com/static/628d431ddfd99d21e74e153d/t/63e16c434fc44f00200016a8/1675717700380/Gebruikersvoorwaarden+beeldbank+MOZA.pdf">de voorwaarden</a></p></div></div></div>';
 host.insertBefore(root,host.firstChild);
 function kop(){var h=document.querySelector('#header');if(!h)return;var r=h.getBoundingClientRect(),v=/fixed|sticky/.test(getComputedStyle(h).position);
  if(scrollY<5){root.style.paddingTop='0px';var x=r.bottom-root.getBoundingClientRect().top;root.style.paddingTop=v&&x>0?Math.ceil(x)+'px':'0px'}}
 kop();[300,1200,2500].forEach(function(t){setTimeout(kop,t)});addEventListener('resize',kop);
 kies();alles();
 var tm;root.querySelector('input').addEventListener('input',function(){var v=this.value;clearTimeout(tm);tm=setTimeout(function(){S.q=v;kies()},180)});
 root.querySelector('[data-mk]').addEventListener('change',function(){S.mk=this.value;kies()});
 root.querySelector('[data-so]').addEventListener('change',function(){S.so=this.value;kies()});
 root.querySelector('.themas').addEventListener('click',function(e){var a=e.target.closest('a');if(!a||e.metaKey||e.ctrlKey||e.shiftKey)return;e.preventDefault();thema(a.getAttribute('data-t'))});
 var meer=root.querySelector('.meer');meer.addEventListener('click',function(){auto=0;toon(STAP*2);if(!vol)alles()});
 /* vanzelf doorladen; na zes keer een knop, zodat je ook onderaan de pagina kunt komen */
 new IntersectionObserver(function(e){if(!e[0].isIntersecting||meer.hidden)return;if(!vol){alles();return}if(auto++<6)toon(STAP)},{rootMargin:'1200px'}).observe(meer);
 setInterval(function(){if(!vol||meer.hidden||auto>=6)return;if(meer.getBoundingClientRect().top<innerHeight+1200){auto++;toon(STAP)}},600);
 var bw=innerWidth<760;addEventListener('resize',function(){if((innerWidth<760)!==bw){bw=!bw;var w=n;kies();toon(Math.max(0,w-n))}});
 return true}
var t=0;(function go(){if(bouw()||++t>100)return;setTimeout(go,60)})();
})();
