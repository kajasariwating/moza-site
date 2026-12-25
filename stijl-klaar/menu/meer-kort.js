/* Kort Meer-menu op telefoon: onderwerpen achter één knop, menukeuzes als tegels in twee kolommen. Mijn MOZA, Leeshulp, Doneer, Over MOZA en WhatsApp blijven eronder. */
(function(){
 if(window.__mzKort)return;window.__mzKort=1;
 var css=`.mz-mm.mz-kort .mm-kabar{margin-bottom:8px!important;padding:7px 12px!important}
html body .mz-mm.mz-kort{gap:10px!important}.mz-mm.mz-kort .mm-main~*{margin-top:8px}html body .mz-mm.mz-kort .ow-mm{margin:0!important;padding:0;border:0}
.mz-mm.mz-kort .ow-mm h2,.mz-mm.mz-kort .ow-mm>p{display:none}
.mz-mm.mz-kort .ow-kop{display:flex;align-items:center;gap:10px;width:100%;box-sizing:border-box;min-height:48px;margin:0;padding:4px 12px;background:#2A339C;color:#fff;border:2px solid #1A1E45;border-radius:0;box-shadow:4px 4px 0 #FFDD57;font:inherit;text-align:left;cursor:pointer}
html.moza-dark .mz-mm.mz-kort .ow-kop{border-color:#fff}
.mz-mm.mz-kort .ow-kop b{display:block;font-size:17px;font-weight:900;line-height:1.2}.mz-mm.mz-kort .ow-kop small{display:block;font-size:13px;font-weight:600;line-height:1.25;opacity:.9}
.mz-mm.mz-kort .ow-kop svg{flex:none;width:22px;height:22px;margin-left:auto;fill:none!important;stroke:#fff!important;transition:transform .15s}.mz-mm.mz-kort .ow-kop[aria-expanded=true] svg{transform:rotate(180deg)}
.mz-mm.mz-kort .ow-mm-grid{padding-top:12px}.mz-mm.mz-kort .ow-mm:not(.open) .ow-mm-grid{display:none}
html body .mz-mm.mz-kort .mm-main{display:grid!important;grid-template-columns:1fr 1fr;gap:6px;margin:0 0 8px!important;padding:0!important;border:0!important}
html body .mz-mm.mz-kort .mm-main a{display:flex!important;align-items:center;box-sizing:border-box!important;height:44px!important;min-height:0!important;margin:0!important;padding:0 11px!important;border:2px solid currentColor!important;background:none;box-shadow:none!important}
html body .mz-mm.mz-kort .mm-main a b{font-size:16px!important;line-height:1.15!important;font-weight:800!important;letter-spacing:0!important}
html body .mz-mm.mz-kort .mm-main a span,html body .mz-mm.mz-kort .mm-main .mm-tip{display:none!important}
html body .mz-mm.mz-kort .mm-main a.mm-rz{grid-column:auto}
html.mz-still body :is(.ow-mm-grid button,.kn-it) i{background:#2A339C!important}html.mz-still.moza-dark body :is(.ow-mm-grid button,.kn-it) i{background:#B9C3F5!important}
html.mz-still body :is(.ow-mm-grid button,.zv-m){outline:2px solid currentColor;outline-offset:-2px}html.mz-still body .zv-m{outline-color:#1A1E45}html.mz-still.moza-dark body .zv-m{outline-color:#B9C3F5}`;
 var s=document.createElement('style');s.textContent=css;document.head.appendChild(s);
 if(window.matchMedia&&matchMedia('(hover:hover) and (pointer:fine)').matches)return;

 function doe(){var m=document.querySelector('.mz-mm'),o=m&&m.querySelector('.ow-mm'),n=m&&m.querySelector('.mm-main');if(!o||!n)return;
  var r=n.querySelector('.mm-rz b');if(r&&r.textContent!=='Reischecklist')r.textContent='Reischecklist';
  if(o.querySelector('.ow-kop'))return;m.classList.add('mz-kort');
  var b=document.createElement('button');b.type='button';b.className='ow-kop';b.setAttribute('aria-expanded','false');
  b.innerHTML='<span><b>Zoek op onderwerp</b><small>Geschiedenis, cultuur, familie en meer</small></span><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="3" aria-hidden="true"><path d="m6 9 6 6 6-6"/></svg>';
  b.onclick=function(){b.setAttribute('aria-expanded',o.classList.toggle('open'))};o.insertBefore(b,o.firstChild);
  var B=m.querySelector('.mm-beeld');if(B&&!n.querySelector('a[href="/beeldbank"]')){var a=document.createElement('a');a.href='/beeldbank';a.innerHTML='<b>Beeldbank</b>';n.insertBefore(a,n.querySelector('a[href="/podium"]'));B.style.display='none'}
 }
 doe();new MutationObserver(doe).observe(document.body,{childList:true,subtree:true});
})();
