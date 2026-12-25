/* Cloudflare Worker "moza-voorlezen": geeft index.json en de geluidsbestanden uit Workers KV door.
   De teller en andere gegevens blijven dicht. De koppeling (binding) naar de KV heet GELUID. */
export default {
  async fetch(req, env) {
    const kop = new Headers({ 'Access-Control-Allow-Origin': '*' });
    const fout = (t, s) => new Response(t, { status: s, headers: kop });
    if (req.method !== 'GET' && req.method !== 'HEAD') return fout('Niet toegestaan', 405);
    let k; try { k = decodeURIComponent(new URL(req.url).pathname.slice(1)); } catch (e) { return fout('Niet gevonden', 404); }
    const lijst = k === 'index.json';
    if (!lijst && !/^geluid\/(lezen|kennisbank)\/[^/]+\.mp3$/.test(k)) return fout('Niet gevonden', 404);
    const d = await env.GELUID.get(k, { type: 'arrayBuffer' });
    if (!d) return fout('Niet gevonden', 404);
    kop.set('Content-Type', lijst ? 'application/json; charset=utf-8' : 'audio/mpeg');
    kop.set('Cache-Control', lijst ? 'public, max-age=300' : 'public, max-age=31536000, immutable');
    kop.set('Accept-Ranges', 'bytes');
    const n = d.byteLength, m = /^bytes=(\d*)-(\d*)$/.exec(req.headers.get('range') || '');
    let van = 0, tot = n - 1, status = 200;
    if (m && (m[1] || m[2])) {                    // Safari speelt geluid alleen af met deelverzoeken
      if (m[1]) { van = +m[1]; if (m[2]) tot = Math.min(+m[2], n - 1); } else van = Math.max(0, n - +m[2]);
      if (van > tot) { kop.set('Content-Range', `bytes */${n}`); return fout('Bereik klopt niet', 416); }
      kop.set('Content-Range', `bytes ${van}-${tot}/${n}`); status = 206;
    }
    kop.set('Content-Length', String(tot - van + 1));
    return new Response(req.method === 'HEAD' ? null : status === 206 ? d.slice(van, tot + 1) : d, { status, headers: kop });
  }
};
