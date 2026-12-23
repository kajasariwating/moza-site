/* Overstap naar de nieuwe stijl. Draait in de editor van Squarespace (/config/pages/code-injection), verandert zelf niets.
   mzOverstap(g, sha, omzetJs) geeft de nieuwe header, footer en orderStatus terug, met controles. */
window.mzOverstap=function(g,sha,omz){
 var N={},K=[];'2A339C 1F3BD1|FFDD57 E9F25A|EE6AA4 FF7AB6|FBF6EE F4F2EC|B9C3F5 EDDCB8|1A1E45 111111 111|D9DCF5 C9D3FF E6E9FF DFE3FF 93A4FF 9FB0FF 8FA0FF|5A63C9 6F86FF 5B74FF|121433 12151F|16183A 17181D 14151B 14151A 181C28|23265A 1E2029 25262D 2C2F3A 2E2E36 24262D 2A2C35 1A1E2B 1D1F27'
 .split('|').forEach(function(r){r=r.split(' ');var n=r.shift();r.forEach(function(o){N[o]=n;K.push(o)})});
 var HX=new RegExp('(#|%23)('+K.join('|')+')(?![0-9a-f])','gi'),R=[[/(^|[^\d.])31(\s*,\s*)59(\s*,\s*)209(?![\d.])/g,'42','51','156'],[/(^|[^\d.])233(\s*,\s*)242(\s*,\s*)90(?![\d.])/g,'255','221','87'],[/(^|[^\d.])255(\s*,\s*)122(\s*,\s*)182(?![\d.])/g,'238','106','164'],[/(^|[^\d.])244(\s*,\s*)242(\s*,\s*)236(?![\d.])/g,'251','246','238'],[/(^|[^\d.])17(\s*,\s*)17(\s*,\s*)17(?![\d.])/g,'26','30','69']];
 function zet(s){s=s.replace(HX,function(m,h,c){return h+N[c.toUpperCase()]});R.forEach(function(r){s=s.replace(r[0],function(m,v,x,y){return v+r[1]+x+r[2]+y+r[3]})});return s}
 function tekst(t){var d=t.split(/([{}])/);for(var k=2;k<d.length-1;k+=2)if(d[k-1]==='{'&&d[k+1]==='}'&&d[k-2].indexOf('moza-dark')>=0)d[k]=d[k].replace(/(^|[^-\w])(color\s*:\s*)#(1F3BD1|6F86FF|AEBBFF|93A4FF|9DB0FF|8FA0FF)(?![0-9a-f])/gi,'$1$2#F9C6DC').replace(/#(?:1a1a1a|1e1e1e|222222|222|2a2a2a|3b3226)(?![0-9a-f])/gi,'#23265A');return zet(d.join(''))}
 var fout=[],C='https://cdn.jsdelivr.net/gh/kajasariwating/moza-site@'+sha+'/';
 function een(t,a,b,naam){var n=t.split(a).length-1;if(n!==1)fout.push(naam+': '+n+'x');return t.split(a).join(b)}
 function pin(t,f){var r=new RegExp('(moza-site@)[0-9a-f]{40}(/dist/'+f.replace('.','\\.')+')','g'),n=(t.match(r)||[]).length;if(n!==1)fout.push('pin '+f+': '+n+'x');return t.replace(r,'$1'+sha+'$2')}
 var h=g.header,f=g.footer;
 if(/mz-omzet-js/.test(h))fout.push('header is al omgezet');
 h=tekst(h);f=tekst(f);
 h=pin(pin(h,'header.css'),'header.js');f=pin(f,'footer.js');
 /* Podium: code pas tonen als er eerst een formulier stond */
 var a='if(hasFields||!/Makasih|Bedankt|binnen/i.test(txt))return;',wh=h.indexOf(a)>=0;
 if(wh)h=een(h,a,'if(hasFields){window.__mzPodF=1;return}if(!window.__mzPodF||!/Makasih|Bedankt|binnen/i.test(txt))return;','podium');else f=een(f,a,'if(hasFields){window.__mzPodF=1;return}if(!window.__mzPodF||!/Makasih|Bedankt|binnen/i.test(txt))return;','podium');
 h='<link rel="stylesheet" href="'+C+'stijl-klaar/custom-link.css">\n<script id="mz-omzet-js">'+omz.trim()+'<\/script>\n'+h+'\n<link rel="stylesheet" href="'+C+'stijl-klaar/correcties.css">\n';
 return {header:h,footer:f,fout:fout}};
