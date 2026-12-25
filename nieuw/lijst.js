/* MOZA mz-lijst-js: lichte lijsten. Staat bovenaan de header-injectie (vóór alle andere code).
   Veel onderdelen halen /lezen?format=json of /kennisbank?format=json op. Squarespace stuurt dan per 20 artikelen
   ~700 kB mee (hele tekst plus per-artikel-code). Dit vangt die lijst-verzoeken af en beantwoordt ze uit
   live.moza.nu/lijst-<blog>.json (elk uur gebouwd, zonder tekst), met dezelfde vorm: items, pagination, collection.
   Filters die we kennen: offset, category, tag, month, author. Al het andere gaat gewoon naar Squarespace.
   Uitzondering: de eerste pagina zonder filters op de voorpagina blijft vers van Squarespace (nieuwste nieuws).
   Faalt live.moza.nu, dan gaat het verzoek ook gewoon naar Squarespace. Uitzetten voor jezelf: #geenlijst */
(function(){
 var W=window;if(!W.fetch||W.__mzLijst)return;W.__mzLijst=1;
 try{if(/geenlijst/.test(location.hash)||/squarespace\.com$/.test(location.hostname))return}catch(e){return}
 var of=W.fetch,BASE='https://live.moza.nu/lijst-',BLOG={lezen:1,kennisbank:1},P={},KEN={format:1,offset:1,category:1,tag:1,month:1,author:1,v:1,t:1,cache:1};
 var MND=['january','february','march','april','may','june','july','august','september','october','november','december'];
 var NL=['januari','februari','maart','april','mei','juni','juli','augustus','september','oktober','november','december'];
 function idx(b){
  /* geen localStorage (te groot); de browser bewaart het bestand zelf (cache van live.moza.nu) */
  if(P[b])return P[b];
  return P[b]=of.call(W,BASE+b+'.json').then(function(r){if(!r.ok)throw 0;return r.json()}).then(function(j){if(!j||!j.items||!j.items.length)throw 0;return vers(b,j)})
   .catch(function(e){P[b]=null;throw e});
 }
 /* overzichten: is het bestand ouder dan 20 minuten, dan de nieuwste 20 stukken vers erbij (hooguit 4 s wachten) */
 function vers(b,j){
  var g=typeof j.gebouwd==='number'?j.gebouwd:Date.parse(j.gebouwd),p=location.pathname.replace(/\/+$/,'');
  if(!(b==='kennisbank'?p==='/weten'||p==='/kennisbank':p==='/lezen')||Date.now()-g<12e5)return j;
  return new Promise(function(ok){
   var t=setTimeout(function(){ok(j)},4000);
   of.call(W,'/'+b+'?format=json').then(function(r){if(!r.ok)throw 0;return r.json()}).then(function(n){
    var ids={},lijst=(n.items||[]).map(function(i){var c={};for(var k in i)if(k!=='body'&&k!=='postItemInjectCode')c[k]=i[k];ids[i.id]=1;return c});
    if(lijst.length){var c={};for(var k in j)c[k]=j[k];c.items=lijst.concat(j.items.filter(function(i){return !ids[i.id]}));j=c}
    clearTimeout(t);ok(j)}).catch(function(){clearTimeout(t);ok(j)})});
 }
 var MF=null;function maand(ms){try{if(!MF)MF=new Intl.DateTimeFormat('en-GB',{timeZone:'Europe/Amsterdam',year:'numeric',month:'numeric'});var p=MF.formatToParts(new Date(ms)),m=0,y=0;p.forEach(function(x){if(x.type==='month')m=+x.value;if(x.type==='year')y=+x.value});return [m,y]}catch(e){var d=new Date(ms);return [d.getMonth()+1,d.getFullYear()]}}
 function leesMaand(v){var m=/^(\d{1,2})-(\d{4})$/.exec(v);if(m)return [+m[1],+m[2]];m=/^([a-z]+)-(\d{4})$/i.exec(v);if(m){var n=m[1].toLowerCase(),i=MND.indexOf(n);if(i<0)i=NL.indexOf(n);if(i>=0)return [i+1,+m[2]]}return null}
 function lc(s){return String(s==null?'':s).toLowerCase()}
 function ontleed(input,init){
  if(init&&init.method&&String(init.method).toUpperCase()!=='GET')return null;
  if(typeof input!=='string'){if(input&&input.url&&(!input.method||input.method==='GET'))input=input.url;else return null}
  var u;try{u=new URL(input,location.href)}catch(e){return null}
  if(u.origin!==location.origin||u.searchParams.get('format')!=='json')return null;
  var p=u.pathname.replace(/\/+$/,''),m=/^\/(lezen|kennisbank)(?:\/(tag|category)\/([^\/]+))?$/.exec(p);if(!m||!BLOG[m[1]])return null;
  var q={b:m[1],f:{}},ok=true;
  u.searchParams.forEach(function(v,k){if(!KEN[k])ok=false;else if(k!=='format'&&k!=='v'&&k!=='t'&&k!=='cache')q.f[k]=v});
  if(!ok)return null;
  if(m[2])q.f[m[2]]=decodeURIComponent(m[3].replace(/\+/g,' '));
  if(q.f.month&&!leesMaand(q.f.month))return null;
  if(q.f.offset&&!/^\d+$/.test(q.f.offset))return null;
  /* voorpagina: nieuwste nieuws altijd vers */
  if(q.b==='lezen'&&!Object.keys(q.f).length&&(location.pathname==='/'||location.pathname===''))return null;
  return q;
 }
 function antwoord(j,q){
  var f=q.f,mo=f.month?leesMaand(f.month):null,off=f.offset?+f.offset:0,cat=f.category!=null?lc(f.category):null,tag=f.tag!=null?lc(f.tag):null,au=f.author!=null?lc(f.author):null;
  var it=j.items.filter(function(i){
   if(off&&!((i.publishOn||0)<off))return false;
   if(cat!=null&&!(i.categories||[]).some(function(c){return lc(c)===cat}))return false;
   if(tag!=null&&!(i.tags||[]).some(function(t){return lc(t)===tag}))return false;
   if(au!=null&&lc(i.authorId)!==au&&lc(i.author&&i.author.displayName)!==au&&lc(i.author&&i.author.id)!==au)return false;
   if(mo){var x=maand(i.publishOn||0);if(x[0]!==mo[0]||x[1]!==mo[1])return false}
   return true});
  it.sort(function(a,b){return (b.publishOn||0)-(a.publishOn||0)});
  var n=(j.collection&&j.collection.pageSize)||20,pg=it.slice(0,n),meer=it.length>n,pag={nextPage:meer,pageSize:n};
  if(meer){var lo=pg[pg.length-1].publishOn,rest=[];['category','tag','month','author'].forEach(function(k){if(f[k]!=null)rest.push(k+'='+encodeURIComponent(f[k]))});
   pag.nextPageOffset=lo;pag.nextPageUrl='/'+q.b+'?offset='+lo+(rest.length?'&'+rest.join('&'):'')}
  var uit={collection:j.collection||{},items:pg.map(function(i){var c={};for(var k in i)c[k]=i[k];if(!c.author)c.author={};return c}),pagination:pag,empty:!pg.length,mzLijst:1};
  return new Response(JSON.stringify(uit),{status:200,headers:{'Content-Type':'application/json; charset=utf-8'}});
 }
 W.fetch=function(input,init){
  var q=null;try{q=ontleed(input,init)}catch(e){q=null}
  if(!q)return of.apply(W,arguments);
  var a=arguments;
  return idx(q.b).then(function(j){return antwoord(j,q)}).catch(function(){return of.apply(W,a)});
 };
 W.MZ=W.MZ||{};W.MZ.lijst=function(b){return idx(b)};
})();
