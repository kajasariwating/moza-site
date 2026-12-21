// Inkorten van script- en style-blokken voor bouw.py. Leest JSON [{t:'js'|'css', c:'...'}] van stdin,
// schrijft JSON [{c:'...', ok:true|false, fout:'...'}]. Top-level namen blijven staan (geen bundel, geen format),
// zodat pagina-codeblokken MZ.* en andere globale functies kunnen blijven aanroepen.
const esbuild = require('esbuild');
let invoer = '';
process.stdin.on('data', d => invoer += d);
process.stdin.on('end', () => {
  const blokken = JSON.parse(invoer);
  const uit = blokken.map(b => {
    try {
      const r = esbuild.transformSync(b.c, {
        loader: b.t === 'css' ? 'css' : 'js', minify: true, target: 'esnext', charset: 'utf8', legalComments: 'none'
      });
      return { c: r.code.trim(), ok: true };
    } catch (e) {
      return { c: b.c, ok: false, fout: String(e.message || e).slice(0, 300) };
    }
  });
  process.stdout.write(JSON.stringify(uit));
});
