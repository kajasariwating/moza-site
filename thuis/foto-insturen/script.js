(function(){
/* Foto insturen voor de beeldbank (testversie, 23-12-2026). Vormgeving om het Squarespace-formulier heen. */
if(!/^\/foto-insturen\/?$/.test(location.pathname)||/squarespace\.com$/.test(location.hostname))return;
var H=document.documentElement;H.classList.add('mzu-on');
var ORDER=[[/kies je foto/i,1],[/wat zie je/i,2],[/waar is/i,3],[/wanneer/i,4],[/waarom/i,5],[/reeks/i,6],[/je naam/i,8],[/e-mail/i,9],[/telefoon/i,10],[/toestemming/i,12]];
function lab(it){var t=it.querySelector('legend .title, label.title, legend, .title');return t?t.textContent:''}
function sep(list,k,t,o){if(list.querySelector('.'+k))return;var s=document.createElement('div');s.className='mzu-sep '+k;s.textContent=t;s.style.order=o;list.appendChild(s)}
function tidy(form){var list=form.querySelector('.field-list');if(!list)return;
 [].forEach.call(list.children,function(it){if(!it.classList.contains('form-item'))return;var l=lab(it);for(var i=0;i<ORDER.length;i++)if(ORDER[i][0].test(l)){it.style.order=ORDER[i][1];break}});
 /* telefoon opent meteen de fotobibliotheek */
 var fi=list.querySelector('input[type=file]');if(fi&&fi.accept!=='image/*')fi.accept='image/*';
 [].forEach.call(list.querySelectorAll('.file-upload span'),function(x){if(x.textContent==='Voeg een bestand toe')x.textContent='Kies uit je foto’s'});
 sep(list,'mzs-j','Over jou',7);sep(list,'mzs-r','Afspraken over je foto',11);
 /* alle afspraken aanvinken voor je kunt versturen */
 if(!form.__af){form.__af=1;form.addEventListener('click',function(e){var b=e.target.closest('button[type=submit],.form-submit-button');if(!b)return;
  var v=[].filter.call(form.querySelectorAll('.form-item'),function(it){return /toestemming/i.test(lab(it))})[0];if(!v)return;
  var c=v.querySelectorAll('input[type=checkbox]'),mis=[].some.call(c,function(x){return !x.checked}),f=form.querySelector('.mzf-fout');
  if(mis){e.preventDefault();e.stopImmediatePropagation();if(!f){f=document.createElement('p');f.className='mzf-fout';f.setAttribute('role','alert');f.textContent='Vink alle afspraken aan. Dan mogen we je foto bewaren en laten zien.';v.appendChild(f)}v.scrollIntoView({behavior:'smooth',block:'center'})}else if(f)f.remove()},true)}}
function build(){var form=document.querySelector('#page form'),blk=form&&form.closest('.sqs-block'),host=document.querySelector('#page #sections')||document.querySelector('#page');
 if(!blk||!host)return false;if(document.getElementById('mzu'))return true;
 var w=document.createElement('div');w.id='mzu';
 w.innerHTML='<header class="hero"><div class="in"><span class="lbl">Voor de beeldbank van MOZA.nu</span><h1>Jouw foto, bewaard voor later</h1><p>Was je erbij en heb je er een foto van? Stuur hem in voor de beeldbank. Zo kan iedereen zien hoe Molukkers nu leven. Nu en later.</p></div></header>'+
 '<div class="body"><div class="in"><div class="card"><h2>Stuur je foto in</h2><p class="intro">Kies je foto, vertel er iets over en klaar. Heb je er meer dan vijf? Vul het formulier dan nog een keer in.</p><div class="slot"></div></div>'+
 '<aside class="side"><h2>Wat gebeurt er met je foto?</h2><ul class="steps">'+
 '<li><span class="n">1</span><span><b>De redactie bekijkt hem</b><span>Past hij bij de beeldbank? En weten we wat, waar en wanneer het was? Anders vragen we het je.</span></span></li>'+
 '<li><span class="n">2</span><span><b>Hij komt in de beeldbank</b><span>Met jouw naam erbij. Iedereen kan hem daar bekijken.</span></span></li>'+
 '<li><span class="n">3</span><span><b>We gebruiken hem bij artikelen</b><span>Ook dan staat jouw naam als fotograaf bij de foto.</span></span></li></ul>'+
 '<p class="na">Jij blijft de maker en houdt je rechten. We verkopen je foto niet zonder afspraak met jou. Wil je hem later toch weg hebben? Mail naar info@moza.nu.</p>'+
 '<div class="reeks"><h2>Heb je een hele reeks?</h2><p>Fotografeer je vaker of heb je een serie? Dan kan er ook een licentie op in de beeldbank. Kies in het formulier voor een reeks. We nemen contact met je op en maken samen een afspraak over de prijs.</p></div>'+
 '<p class="note">Je gegevens gebruiken we alleen voor je inzending. Lees de <a href="/privacyverklaring" style="color:inherit;text-decoration:underline">privacyverklaring</a>.</p></aside></div></div>';
 host.parentNode.insertBefore(w,host.nextSibling);w.querySelector('.slot').appendChild(blk);tidy(form);
 new MutationObserver(function(){var f=blk.querySelector('form');if(f)tidy(f)}).observe(blk,{childList:true,subtree:true});
 function klaar(){var t=blk.querySelector('.form-submission-text'),sl=w.querySelector('.slot');if(!t||sl.classList.contains('klaar'))return;sl.classList.add('klaar');
  w.querySelector('.card h2').textContent='Je foto is verstuurd';var i=w.querySelector('.card .intro');if(i)i.remove();
  var v=document.createElement('div');v.className='verder';v.innerHTML='<a href="/foto-insturen">Stuur nog een foto in</a><a href="/beeldbank">Bekijk de beeldbank</a>';sl.appendChild(v);
  setTimeout(function(){var hd=document.querySelector('#header'),y=w.querySelector('.card').getBoundingClientRect().top+window.scrollY-(hd?Math.min(120,hd.getBoundingClientRect().bottom):0)-20;window.scrollTo(0,Math.max(0,y))},80)}
 new MutationObserver(klaar).observe(blk,{childList:true,subtree:true});
 function pad(){var hd=document.querySelector('#header');if(!hd)return;var hb=hd.getBoundingClientRect().bottom,cur=parseFloat(w.style.marginTop)||0,wt=w.getBoundingClientRect().top-cur,need=window.scrollY<5?Math.max(0,Math.ceil(hb-wt)):cur;w.style.marginTop=need?need+'px':''}
 pad();setTimeout(pad,300);setTimeout(pad,1200);window.addEventListener('resize',pad);return true}
var t=0;(function go(){if(build()||++t>60)return;setTimeout(go,200)})();
})();
