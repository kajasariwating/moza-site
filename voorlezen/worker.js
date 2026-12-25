/* Cloudflare Worker: geeft index.json en de geluidsbestanden uit R2 door. De teller en andere bestanden blijven dicht.
   Koppeling (binding) naar de bucket heet GELUID. */
export default {
  async fetch(req, env) {
    const kop = new Headers({ 'Access-Control-Allow-Origin': '*' });
    if (req.method !== 'GET' && req.method !== 'HEAD') return new Response('Niet toegestaan', { status: 405, headers: kop });
    const k = decodeURIComponent(new URL(req.url).pathname.slice(1));
    if (k !== 'index.json' && !/^geluid\/(lezen|kennisbank)\/[^/]+\.mp3$/.test(k)) return new Response('Niet gevonden', { status: 404, headers: kop });
    const wil = req.headers.get('range');
    let o;
    try { o = req.method === 'HEAD' ? await env.GELUID.head(k) : await env.GELUID.get(k, wil ? { range: req.headers } : {}); }
    catch (e) { return new Response('Bereik klopt niet', { status: 416, headers: kop }); }
    if (!o) return new Response('Niet gevonden', { status: 404, headers: kop });
    o.writeHttpMetadata(kop);
    kop.set('ETag', o.httpEtag);
    kop.set('Accept-Ranges', 'bytes');
    kop.set('Cache-Control', k === 'index.json' ? 'public, max-age=300' : 'public, max-age=31536000, immutable');
    let status = 200, lengte = o.size;
    if (wil && o.range && req.method === 'GET') {           // Safari speelt geluid alleen af met deelverzoeken
      const start = o.range.suffix != null ? Math.max(0, o.size - o.range.suffix) : (o.range.offset || 0);
      lengte = o.range.suffix != null ? o.size - start : (o.range.length ?? o.size - start);
      kop.set('Content-Range', `bytes ${start}-${start + lengte - 1}/${o.size}`); status = 206;
    }
    kop.set('Content-Length', String(lengte));
    return new Response(req.method === 'HEAD' ? null : o.body, { status, headers: kop });
  }
};
