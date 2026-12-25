/* Cloudflare Worker moza-vluchten: haalt elk uur het bord van Ambon (AMQ) op bij AeroDataBox (via API.market).
   Bezoekers lezen alleen de bewaarde versie, dus zij verbruiken geen tegoed.
   Nodig: geheim AERODATABOX_KEY, KV-koppeling VLUCHTEN, cron "5 21-23,0-10 * * *" (14 keer per dag, 28 eenheden).
   /bord     laatste stand per vlucht
   /rapport  per dag: hoeveel vluchten kregen echt een live status (voor de proef) */
const API = 'https://prod.api.market/api/v1/aedbx/aerodatabox/flights/airports/iata/AMQ' +
  '?offsetMinutes=-240&durationMinutes=720&direction=Both&withCancelled=true&withCodeshared=false&withCargo=false&withPrivate=false';
const LEEG = ['', 'unknown'];
const WEG = ['canceled', 'cancelled', 'canceleduncertain'];

const ms = t => { const s = t && t.utc; if (!s) return null; const n = Date.parse(s.trim().replace(' ', 'T')); return isNaN(n) ? null : n; };

export function vlucht(x, soort) {
  const m = x.movement || x[soort === 'V' ? 'departure' : 'arrival'] || {};
  const plan = ms(m.scheduledTime), nieuw = ms(m.runwayTime) || ms(m.revisedTime) || ms(m.predictedTime);
  const status = String(x.status || ''), k = status.toLowerCase();
  if (!x.number || !plan) return null;
  return {
    k: soort, nr: String(x.number).toUpperCase(), al: (x.airline && x.airline.name) || '', p: (m.airport && m.airport.iata) || '',
    plan: new Date(plan).toISOString(), dag: new Date(plan + 9 * 36e5).toISOString().slice(0, 10), status,
    later: nieuw === null ? null : Math.round((nieuw - plan) / 6e4), weg: WEG.includes(k),
    /* echt live: een nieuwe tijd, live kwaliteit of een status die verder gaat dan het rooster */
    live: nieuw !== null || (m.quality || []).includes('Live') || !(LEEG.includes(k) || k === 'expected' || k === 'scheduled')
  };
}
export const lees = j => [...(j.departures || []).map(x => vlucht(x, 'V')), ...(j.arrivals || []).map(x => vlucht(x, 'A'))].filter(Boolean);

export async function ophalen(env, nu = new Date()) {
  const fout = async t => env.VLUCHTEN.put('fout', JSON.stringify({ t: nu.toISOString(), fout: t }));
  if (!env.AERODATABOX_KEY) return fout('geen sleutel ingesteld');
  let r;
  try { r = await fetch(API, { headers: { 'x-api-market-key': env.AERODATABOX_KEY, accept: 'application/json' } }); }
  catch (e) { return fout('netwerk'); }
  if (r.status !== 200 && r.status !== 204) return fout('antwoord ' + r.status);
  const lijst = r.status === 204 ? [] : lees(await r.json());
  await env.VLUCHTEN.put('bord', JSON.stringify({ t: nu.toISOString(), vluchten: lijst }));
  for (const dag of new Set(lijst.map(v => v.dag))) {
    const oud = JSON.parse(await env.VLUCHTEN.get('dag:' + dag) || '{}');
    for (const v of lijst.filter(v => v.dag === dag)) {
      const id = v.k + ' ' + v.nr, o = oud[id];
      oud[id] = v.live || !o || !o.live ? v : o;   // een live status raakt niet kwijt
    }
    await env.VLUCHTEN.put('dag:' + dag, JSON.stringify(oud), { expirationTtl: 60 * 864e2 });
  }
}

export async function rapport(env) {
  const uit = {};
  for (const { name } of (await env.VLUCHTEN.list({ prefix: 'dag:' })).keys) {
    const vs = Object.values(JSON.parse(await env.VLUCHTEN.get(name) || '{}')), per = {};
    for (const v of vs) { const a = per[v.al || '?'] = per[v.al || '?'] || { vluchten: 0, live: 0 }; a.vluchten++; if (v.live) a.live++; }
    uit[name.slice(4)] = { vluchten: vs.length, live: vs.filter(v => v.live).length, geannuleerd: vs.filter(v => v.weg).length,
      later15: vs.filter(v => v.later >= 15).length, permaatschappij: per };
  }
  return { sleutel: !!env.AERODATABOX_KEY, laatst: (JSON.parse(await env.VLUCHTEN.get('bord') || 'null') || {}).t || null,
    fout: JSON.parse(await env.VLUCHTEN.get('fout') || 'null'), dagen: uit };
}

export default {
  async scheduled(e, env, ctx) { ctx.waitUntil(ophalen(env)); },
  async fetch(req, env) {
    const h = { 'content-type': 'application/json; charset=utf-8', 'access-control-allow-origin': '*', 'cache-control': 'public, max-age=300' };
    const p = new URL(req.url).pathname;
    if (p === '/start') {   // eerste keer ophalen; werkt alleen zolang er nog geen bord is, met een minuut tussen pogingen
      const f = JSON.parse(await env.VLUCHTEN.get('fout') || 'null');
      if (!await env.VLUCHTEN.get('bord') && !(f && Date.now() - Date.parse(f.t) < 6e4)) await ophalen(env);
      return new Response(JSON.stringify(await rapport(env), null, 1), { headers: { ...h, 'cache-control': 'no-store' } });
    }
    if (p === '/rapport') return new Response(JSON.stringify(await rapport(env), null, 1), { headers: h });
    if (p === '/bord') return new Response(await env.VLUCHTEN.get('bord') || '{"t":null,"vluchten":[]}', { headers: h });
    return new Response('{"moza":"vluchten"}', { headers: h });
  }
};
