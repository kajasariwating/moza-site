/* MOZA: oproep en invulformulier voor familienamen per dorp.
   Gebruikt op live.moza.nu (dorpspagina's en startpagina) en in de zoeker op moza.nu.
   MZA.vak(element, {dorp, slug, plek, leeg, naam, vrijDorp, klein})
   Inzendingen gaan naar de web-app in aanvul.json (post). Is die er niet, dan opent een klaargezette mail.
   Op de pagina tonen we alleen aantallen en datums, nooit wat iemand instuurde. */
(function(){
if(window.MZA)return;
var BASIS='https://live.moza.nu',CFG=null,CFGP=null,ZOEK=null,ZOEKP=null,nr=0;
function esc(s){return String(s==null?'':s).replace(/[&<>"]/g,function(c){return{'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]})}
function ev(n,p){try{if(window.plausible)window.plausible(n,{props:p})}catch(e){}}
function cfg(){if(CFGP)return CFGP;return CFGP=fetch(BASIS+'/aanvul.json',{cache:'no-cache'}).then(function(r){if(!r.ok)throw 0;return r.json()}).then(function(j){CFG=j;return j}).catch(function(){CFG={post:'',t:{},bouw:''};return CFG})}
function zoek(){if(ZOEKP)return ZOEKP;return ZOEKP=fetch(BASIS+'/zoek.json').then(function(r){return r.json()}).then(function(j){ZOEK=j;return j}).catch(function(){ZOEK=[];return ZOEK})}
var MAAND=['januari','februari','maart','april','mei','juni','juli','augustus','september','oktober','november','december'];
function datum(iso){var d=String(iso||'').split('-');return d.length===3?(+d[2])+' '+MAAND[+d[1]-1]+' '+d[0]:''}
function lokaal(k){try{return JSON.parse(localStorage.getItem('mza:'+k)||'[]')}catch(e){return []}}
function bewaar(k){try{var L=lokaal(k);L.push(Date.now());localStorage.setItem('mza:'+k,JSON.stringify(L.slice(-20)))}catch(e){}}
function stand(k,naam){var c=CFG||{t:{}},t=(c.t||{})[k]||[0,''],b=c.bouw?Date.parse(c.bouw):0;
 var eigen=lokaal(k).filter(function(x){return x>b}).length,open=(t[0]||0)+eigen;
 if(open===1)return 'Er is een aanvulling binnen voor '+esc(naam)+'. We bekijken en verwerken die.';
 if(open>1)return 'Er zijn '+open+' aanvullingen binnen voor '+esc(naam)+'. We bekijken en verwerken ze.';
 if(t[1])return 'Bijgewerkt op '+datum(t[1])+' dankzij aanvullingen van lezers.';
 return ''}
var WA='<svg width="20" height="20" viewBox="0 0 24 24" aria-hidden="true"><path fill="currentColor" d="M12 2a10 10 0 0 0-8.6 15.1L2 22l5-1.3A10 10 0 1 0 12 2zm0 18.2c-1.5 0-3-.4-4.3-1.2l-.3-.2-3 .8.8-2.9-.2-.3A8.2 8.2 0 1 1 12 20.2zm4.5-6.1c-.2-.1-1.5-.7-1.7-.8s-.4-.1-.6.1-.7.8-.8 1-.3.2-.5.1a6.7 6.7 0 0 1-3.3-2.9c-.3-.4.2-.4.7-1.3.1-.2 0-.3 0-.4l-.8-1.8c-.2-.5-.4-.4-.6-.4h-.5a1 1 0 0 0-.7.3 3 3 0 0 0-.9 2.2 5.2 5.2 0 0 0 1.1 2.7 11.8 11.8 0 0 0 4.5 4c1.7.7 2.3.8 3.2.6.5-.1 1.5-.6 1.7-1.2s.2-1.1.2-1.2-.2-.2-.5-.3z"/></svg>';
function waLink(dorp,slug){var u=BASIS+'/'+(slug?encodeURIComponent(slug)+'/':'')+'?utm_source=whatsapp&utm_medium=stuur-door&utm_campaign=familienamen';
 var t=(dorp?'Ken jij families uit '+dorp+'? ':'Ken jij Molukse families en hun dorp? ')+'MOZA maakt een lijst van familienamen per Moluks dorp. Kijk of jouw familie erbij staat en vul de lijst aan. Heb je een bron, zoals een boek of website? Zet die erbij. '+u;
 return 'https://wa.me/?text='+encodeURIComponent(t)}
var CSS='.mza{margin:18px 0;padding:18px;background:#FFDD57;color:#1A1E45;border:3px solid #1A1E45;box-shadow:6px 6px 0 #1A1E45;border-radius:0;font-size:16px;line-height:1.45;max-width:100%;box-sizing:border-box;text-align:left}'
+'.mza form.mza-f{display:block!important;margin:0!important;padding:0!important;border:0!important;background:none!important;box-shadow:none!important;position:static!important;height:auto!important}.mza form.mza-f[hidden],.mza .mza-dank[hidden]{display:none!important}'
+'.mza label.mza-l{display:block!important;width:auto!important}.mza .mza-knop,.mza .mza-rij{width:100%}'
+'.mza *{box-sizing:border-box}.mza-klein{padding:14px;box-shadow:4px 4px 0 #1A1E45;margin:12px 0}'
+'.mza-st{display:flex;gap:8px;align-items:flex-start;margin:0 0 12px;padding:6px 10px;background:#fff;border:2px solid #1A1E45;font-weight:800;font-size:15px}'
+'.mza-st[hidden]{display:none}.mza-st i{flex:0 0 12px;width:12px;height:12px;margin-top:5px;border-radius:50%;background:#8EE6C4;border:2px solid #1A1E45}'
+'.mza h3.mza-k{margin:0 0 6px;font-size:22px;line-height:1.2;font-weight:900;color:#1A1E45;letter-spacing:0}.mza-klein h3.mza-k{font-size:19px}'
+'.mza p{margin:0 0 12px!important;color:#1A1E45}.mza-l{display:block;font-weight:800;margin:0 0 6px;color:#1A1E45}.mza-l small,.mza-meer small{font-weight:600}'
+'.mza textarea,.mza input[type=text]{display:block!important;width:100%!important;max-width:100%!important;min-height:48px!important;height:auto;font-family:inherit!important;font-size:16px!important;font-weight:500!important;line-height:1.4!important;padding:10px 12px!important;border:2px solid #1A1E45!important;border-radius:0!important;background:#fff!important;color:#1A1E45!important;margin:0 0 10px!important;box-shadow:none!important;-webkit-appearance:none;appearance:none;flex:none!important;position:static!important;opacity:1!important}'
+'.mza input.mza-hp{position:absolute!important;left:-9999px!important;width:1px!important;height:1px!important;min-height:0!important;opacity:0!important}'
+'.mza textarea{min-height:120px!important;resize:vertical}.mza textarea:focus,.mza input:focus{outline:3px solid #2A339C;outline-offset:1px}'
+'.mza-rij{display:flex;flex-wrap:wrap;gap:10px;margin:0 0 4px}'
+'.mza button,.mza a.mza-wa{font:inherit;font-weight:800;font-size:16px;min-height:48px;border-radius:0;cursor:pointer;text-decoration:none!important}'
+'.mza .mza-fout{background:transparent;border:0;padding:0 2px;color:#1A1E45!important;text-decoration:underline!important;text-underline-offset:3px;min-height:44px}'
+'.mza .mza-fout[aria-pressed=true]{background:#fff;border:2px solid #1A1E45;padding:0 10px}'
+'.mza-meer{margin:0 0 12px}.mza-meer summary{cursor:pointer;font-weight:800;min-height:44px;display:flex;align-items:center;list-style:none}.mza-meer summary::-webkit-details-marker{display:none}.mza-meer summary:before{content:"+";display:inline-block;width:22px;font-weight:900}.mza-meer[open] summary:before{content:"–"}'
+'.mza .mza-go{display:block;width:100%;background:#1A1E45;color:#fff!important;border:3px solid #1A1E45;padding:10px 16px}.mza .mza-go:hover{background:#2A339C;border-color:#2A339C}.mza .mza-go[disabled]{opacity:.6}'
+'.mza a.mza-wa{display:flex;align-items:center;justify-content:center;gap:8px;width:100%;margin-top:12px;background:#fff;color:#1A1E45!important;border:3px solid #1A1E45;box-shadow:4px 4px 0 #1A1E45;padding:10px 16px}.mza a.mza-wa:hover{background:#8EE6C4}'
+'.mza-hp{position:absolute!important;left:-9999px!important;width:1px!important;height:1px!important;opacity:0}'
+'.mza-dank{padding:12px;background:#fff;border:2px solid #1A1E45;margin:0 0 2px}.mza-dank[hidden],.mza-f[hidden]{display:none}.mza-dank p{margin:0}.mza-dank b{font-size:19px}'
+'.mza p.mza-uitleg{font-size:14px;font-weight:600;margin:-4px 0 10px}'
+'.mza-fb{font-size:14px;font-weight:700;margin:6px 0 0}.mza-fb:empty{display:none}'
+'@media(min-width:620px){.mza-knop{display:flex;gap:12px;align-items:stretch}.mza-knop .mza-go{flex:1}.mza-knop a.mza-wa{flex:1;margin-top:0}}'
+'html.moza-dark .mza textarea,html.moza-dark .mza input[type=text],html body .mza textarea,html body .mza input[type=text]{background:#fff!important;color:#1A1E45!important;border-color:#1A1E45!important;-webkit-text-fill-color:#1A1E45}html .mza ::placeholder{color:#6b6b6b!important;opacity:1}'
+'html body .mza .mza-go{background:#1A1E45!important;color:#fff!important;border:3px solid #1A1E45!important}html body .mza .mza-go:hover{background:#2A339C!important;border-color:#2A339C!important}html body .mza a.mza-wa{background:#fff!important;color:#1A1E45!important;border:3px solid #1A1E45!important}html.moza-dark .mza h3.mza-k,html.moza-dark .mza p,html.moza-dark .mza .mza-l,html.moza-dark .mza summary,html.moza-dark .mza .mza-fout{color:#1A1E45!important}'
+'html.moza-dark .mza{box-shadow:6px 6px 0 #8EE6C4}html.moza-dark .mza-klein{box-shadow:4px 4px 0 #8EE6C4}';
function css(){if(document.getElementById('mza-css'))return;var s=document.createElement('style');s.id='mza-css';s.textContent=CSS;document.head.appendChild(s)}
function vak(host,o){
 css();o=o||{};var id='mza'+(++nr),dorp=o.dorp||'',plek=o.plek||'dorpspagina';
 var kop,tekst;
 if(o.vrijDorp){kop='Ken je deze familie?';tekst='Uit welk dorp komt deze familie? En ken je meer families uit dat dorp? Vul aan.'}
 else if(o.leeg){kop='Welke families komen uit '+esc(dorp)+'?';tekst='We hebben nog geen familienamen voor '+esc(dorp)+'. Help jij mee? Stuur er gerust meerdere tegelijk, hoe meer hoe beter. We verwerken je aanvulling snel.'}
 else{kop='Ken jij de families uit '+esc(dorp)+'?';tekst='Deze lijst is nog niet compleet. Weet jij welke families uit '+esc(dorp)+' komen? Stuur er gerust meerdere tegelijk, hoe meer hoe beter. Klopt er iets niet? Laat het ook weten. We verwerken je aanvulling snel.'}
 var label=o.vrijDorp?'Familienamen uit dat dorp':'Familienamen uit '+esc(dorp);
 host.innerHTML='<div class="mza'+(o.klein?' mza-klein':'')+'" data-plek="'+esc(plek)+'">'
 +'<p class="mza-st" hidden><i aria-hidden="true"></i><span></span></p>'
 +'<h3 class="mza-k">'+kop+'</h3><p>'+tekst+'</p>'
 +'<form class="mza-f" novalidate>'
 +(o.vrijDorp?'<label class="mza-l" for="'+id+'d">Dorp</label><input type="text" id="'+id+'d" name="dorp" list="'+id+'l" autocapitalize="words" autocomplete="off" enterkeyhint="next" maxlength="80" placeholder="Naam van het dorp" value="'+esc(dorp)+'"><datalist id="'+id+'l"></datalist>':'')
 +'<label class="mza-l" for="'+id+'n"><span class="mza-lt">'+label+'</span> <small>één per regel</small></label>'
 +'<textarea id="'+id+'n" name="namen" rows="4" maxlength="2000" autocapitalize="words" autocomplete="off" enterkeyhint="enter" placeholder="Familienaam 1&#10;Familienaam 2&#10;Familienaam 3" required>'+esc(o.naam||'')+'</textarea>'
 +'<label class="mza-l" for="'+id+'b">Bron <small>(helpt ons het snelst)</small></label><input type="text" id="'+id+'b" name="bron" maxlength="300" inputmode="text" autocapitalize="off" autocomplete="off" enterkeyhint="next" placeholder="Link, boek of document, bijv. website van de kumpulan of een dorpsboek">'
 +'<p class="mza-uitleg">MOZA noemt altijd de bron. Met een openbare bron kunnen we je aanvulling sneller verwerken. Geen bron? Stuur het toch, dan zoeken we mee.</p>'
 +'<div class="mza-rij"><button type="button" class="mza-fout" aria-pressed="false">Klopt er iets niet?</button></div>'
 +'<details class="mza-meer"><summary>Meer vertellen (mag ook niet)</summary>'
 +'<label class="mza-l" for="'+id+'h">Hoe weet je dit? <small>bijvoorbeeld familie, kumpulan of een boek</small></label><input type="text" id="'+id+'h" name="hoe" maxlength="300" enterkeyhint="next" autocomplete="off">'
 +'<label class="mza-l" for="'+id+'c">Je naam of telefoon, als we vragen hebben <small>(mag leeg blijven)</small></label><input type="text" id="'+id+'c" name="contact" maxlength="120" enterkeyhint="send" autocomplete="name"></details>'
 +'<input type="text" name="website" class="mza-hp" tabindex="-1" autocomplete="off" aria-hidden="true">'
 +'<div class="mza-knop"><button type="submit" class="mza-go">Verstuur</button><a class="mza-wa" href="'+waLink(dorp,o.slug)+'" target="_blank" rel="noopener">'+WA+'<span>Stuur door via WhatsApp</span></a></div>'
 +'<p class="mza-fb" role="status" aria-live="polite"></p></form>'
 +'<div class="mza-dank" hidden role="status"><p><b>Dank je!</b> We verwerken je aanvulling snel.</p></div>'
 +'</div>';
 var box=host.firstChild,f=box.querySelector('form'),ta=f.querySelector('textarea'),fout=f.querySelector('.mza-fout'),st=box.querySelector('.mza-st'),fb=f.querySelector('.mza-fb'),wa=f.querySelector('.mza-wa'),soort='aanvulling',geopend=false,slug=o.slug||'';
 function zetStand(){var t=stand(slug||dorp,dorp);st.hidden=!t;st.querySelector('span').innerHTML=t}
 if(!o.vrijDorp)cfg().then(zetStand);else cfg();
 function open(){if(geopend)return;geopend=true;ev('Familienaam aanvullen',{plek:plek,stap:'open',dorp:dorp||'-'})}
 f.addEventListener('focusin',open);
 fout.addEventListener('click',function(){var aan=fout.getAttribute('aria-pressed')!=='true';fout.setAttribute('aria-pressed',aan?'true':'false');soort=aan?'correctie':'aanvulling';
  var lt=f.querySelector('.mza-lt');lt.textContent=aan?'Wat klopt er niet?':(o.vrijDorp?'Familienamen uit dat dorp':'Familienamen uit '+dorp);
  lt.nextElementSibling.hidden=aan;ta.placeholder=aan?'Schrijf wat er niet klopt':'Familienaam 1\nFamilienaam 2\nFamilienaam 3';ta.focus()});
 if(o.vrijDorp){var di=f.querySelector('input[name=dorp]'),dl=f.querySelector('datalist'),vul=function(){zoek().then(function(Z){if(dl.childElementCount)return;var seen={},h='';Z.forEach(function(x){if(!seen[x.n]){seen[x.n]=1;h+='<option value="'+esc(x.n)+'">'}});dl.innerHTML=h})};
  di.addEventListener('focus',vul);
  di.addEventListener('change',function(){dorp=di.value.trim();var m=(ZOEK||[]).filter(function(x){return x.n.toLowerCase()===dorp.toLowerCase()});slug=m.length===1?m[0].s:'';wa.href=waLink(dorp,slug)})}
 wa.addEventListener('click',function(){ev('Familienaam doorsturen',{plek:plek,dorp:dorp||'-'})});
 f.addEventListener('submit',function(e){e.preventDefault();
  var namen=ta.value.replace(/<[^>]*>/g,'').trim().slice(0,2000);
  if(o.vrijDorp){dorp=f.querySelector('input[name=dorp]').value.replace(/<[^>]*>/g,'').trim().slice(0,80)}
  if(!namen){fb.textContent=soort==='correctie'?'Schrijf eerst wat er niet klopt.':'Vul eerst een of meer familienamen in.';ta.focus();return}
  if(o.vrijDorp&&!dorp){fb.textContent='Vul ook het dorp in.';f.querySelector('input[name=dorp]').focus();return}
  if(f.website.value){return}
  var d={dorp:dorp,slug:slug,namen:namen,bron:f.bron.value.replace(/<[^>]*>/g,'').trim().slice(0,300),hoe:f.hoe.value.trim().slice(0,300),contact:f.contact.value.trim().slice(0,120),soort:soort,plek:plek,website:''};
  var knop=f.querySelector('.mza-go');knop.disabled=true;fb.textContent='Even geduld…';
  function klaar(viaMail){bewaar(slug||dorp);ev('Familienaam aanvullen',{plek:plek,stap:'verstuurd',dorp:dorp||'-'});
   var dank=box.querySelector('.mza-dank');dank.hidden=false;if(viaMail)dank.querySelector('p').innerHTML='<b>Dank je!</b> Je mail staat klaar. Druk daar nog op versturen. We verwerken je aanvulling snel.';
   f.hidden=true;var w=wa.cloneNode(true);w.addEventListener('click',function(){ev('Familienaam doorsturen',{plek:plek,dorp:dorp||'-'})});w.href=waLink(dorp,slug);dank.appendChild(w);
   if(!o.vrijDorp)zetStand();else{st.hidden=false;st.querySelector('span').textContent='Je aanvulling voor '+dorp+' is binnen. We bekijken en verwerken die.'}}
  function mail(){var b='Dorp: '+dorp+'\n\n'+(soort==='correctie'?'Wat klopt er niet:\n':'Familienamen uit dit dorp:\n')+namen+'\n\nBron: '+d.bron+'\nHoe weet je dit? '+d.hoe+'\nNaam of telefoon: '+d.contact+'\n';
   location.href='mailto:info@moza.nu?subject='+encodeURIComponent('Familienamen '+dorp)+'&body='+encodeURIComponent(b);klaar(true)}
  cfg().then(function(c){if(!c.post){mail();return}
   return fetch(c.post,{method:'POST',mode:'no-cors',headers:{'Content-Type':'text/plain;charset=utf-8'},body:JSON.stringify(d)}).then(function(){klaar(false)}).catch(function(){knop.disabled=false;fb.textContent='Versturen lukte niet. We zetten een mail voor je klaar.';setTimeout(mail,800)})})});
 return box}
window.MZA={vak:vak,cfg:cfg,waLink:waLink};
try{document.dispatchEvent(new Event('mza-klaar'))}catch(e){}
})();
