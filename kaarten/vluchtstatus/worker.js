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

/* Proef met Flightradar24 (geheim FR24_KEY): wat zagen zij de afgelopen 29 dagen van Ambon? Elke dag wordt een keer
   opgehaald en daarna bewaard, dus /fr24 kan nooit veel tegoed kosten (ongeveer 80 credits per dag, 2.300 in totaal). */
const FR = 'https://fr24api.flightradar24.com/api/flight-summary/light';
const wit = t => t ? new Date(Date.parse(/[zZ+]/.test(t.slice(10)) ? t : t + 'Z') + 9 * 36e5).toISOString().slice(11, 16) : null;
export async function fr24(env, nu = new Date()) {
  const uit = { sleutel: !!env.FR24_KEY, fout: null, dagen: {} };
  let over = 4;   // 4 dagen = 8 verzoeken, binnen de grens van 10 per minuut
  const op = JSON.parse(await env.VLUCHTEN.get('fr24laatst') || '0'), mag = nu - op > 65e3;
  for (let i = 1; i <= 29; i++) {
    const dag = new Date(+nu + 9 * 36e5 - i * 864e5).toISOString().slice(0, 10);
    const oud = await env.VLUCHTEN.get('fr24:' + dag);
    if (oud) { uit.dagen[dag] = JSON.parse(oud); continue; }
    if (!env.FR24_KEY || !mag || over <= 0 || uit.fout) { uit.dagen[dag] = null; continue; }
    if (over-- === 4) await env.VLUCHTEN.put('fr24laatst', String(+nu));
    const van = Date.parse(dag + 'T00:00:00+09:00'), iso = n => new Date(n).toISOString().slice(0, 19) + 'Z', d = {};
    for (const [k, richting] of [['V', 'outbound'], ['A', 'inbound']]) {
      const r = await fetch(FR + '?' + new URLSearchParams({ flight_datetime_from: iso(van), flight_datetime_to: iso(van + 864e5 - 1e3), airports: richting + ':AMQ', limit: '20' }),
        { headers: { authorization: 'Bearer ' + env.FR24_KEY, 'accept-version': 'v1', accept: 'application/json' } });
      if (r.status !== 200) { uit.fout = 'antwoord ' + r.status + ' ' + (await r.text()).slice(0, 160); break; }
      d[k] = ((await r.json()).data || []).map(f => [f.flight || f.callsign || '?', wit(f.datetime_takeoff), wit(f.datetime_landed)]);
    }
    if (uit.fout) { uit.dagen[dag] = null; continue; }
    await env.VLUCHTEN.put('fr24:' + dag, JSON.stringify(d), { expirationTtl: 45 * 864e2 });
    uit.dagen[dag] = d;
  }
  return uit;
}

/* Live status voor het vluchtenbord. Cron elke 15 minuten van 17 tot 13 uur UTC (kost ongeveer 9 credits per keer, dus zo'n 22.000 per maand). Bewaart per vlucht alleen vertrek en landing,
   afgerond op 5 minuten, hooguit 20 uur. MAX is een rem: Explorer geeft 30.000 credits per maand. */
const MAX = 27000;
const rond = t => { if (!t) return null; const n = Date.parse(/[zZ+]/.test(t.slice(10)) ? t : t + 'Z'); return isNaN(n) ? null : Math.round(n / 3e5) * 3e5; };
export async function live(env, nu = new Date()) {
  if (!env.FR24_KEY) return 'geen sleutel';
  /* Zuinig met opslaan: gratis mag het account 1.000 keer per dag schrijven en het voorlezen gebruikt daar 's nachts veel van.
     Daarom alleen schrijven als er iets verandert, of anders eens per 40 minuten. De tegoedteller staat bij de status. */
  const mnd = 'credits:' + nu.toISOString().slice(0, 7), so = JSON.parse(await env.VLUCHTEN.get('status') || '{"v":{}}');
  const op = so.mnd === mnd ? so.cr : +(await env.VLUCHTEN.get(mnd) || 0);
  if (op > MAX) return 'tegoed op';
  const oud = so.v, v = {};
  for (const [id, x] of Object.entries(oud)) if (+nu - (x.l || x.t) < 20 * 36e5) v[id] = x;
  const iso = n => new Date(n).toISOString().slice(0, 19) + 'Z'; let cr = 0, fout = null;
  /* twee keer per dag de hele dag in een keer (ongeveer 70 credits), zodat er niets tussen de rondes door valt */
  const vd = witdag(+nu), avond = new Date(+nu + 9 * 36e5).getUTCHours() >= 20, wk = 'wijd' + (avond ? 2 : 1) + ':' + vd, wijd = !await env.VLUCHTEN.get(wk);
  const begin = Date.parse(vd + 'T00:00:00+09:00') - 36e5;
  for (const [k, richting, uren] of [['V', 'outbound', 2], ['A', 'inbound', 5]]) {   // Jakarta - Ambon duurt 3,5 uur
    const r = await fetch(FR + '?' + new URLSearchParams({ flight_datetime_from: iso(wijd ? begin : +nu - uren * 36e5), flight_datetime_to: iso(+nu), airports: richting + ':AMQ', limit: '20' }),
      { headers: { authorization: 'Bearer ' + env.FR24_KEY, 'accept-version': 'v1', accept: 'application/json' } });
    if (r.status !== 200) { fout = 'antwoord ' + r.status; continue; }
    for (const f of (await r.json()).data || []) {
      cr += f.flight_ended ? 2 : 1;
      const t = rond(f.datetime_takeoff), l = rond(f.datetime_landed);
      if (f.flight && (t || l)) v[k + ' ' + f.flight + ' ' + f.fr24_id] = { t, l };
    }
  }
  const rondes = Math.min(3, Math.max(1, Math.round((+nu - (so.t || 0)) / 9e5)));   // overgeslagen rondes tellen mee voor het tegoed
  if (wijd || fout !== (so.fout || null) || !so.t || so.mnd !== mnd || +nu - so.t > 39 * 6e4 || JSON.stringify(v) !== JSON.stringify(oud))
    await env.VLUCHTEN.put('status', JSON.stringify({ t: +nu, fout, v, mnd, cr: op + cr * rondes }));
  if (wijd && !fout) await env.VLUCHTEN.put(wk, '1', { expirationTtl: 3 * 864e2 });
  await tel(env, nu, v, wijd, op + cr);
  return fout || 'ok ' + cr;
}

/* ---------- Dagtelling: wat ging op tijd, wat later en wat viel waarschijnlijk uit ---------- */
export const witdag = n => new Date(n + 9 * 36e5).toISOString().slice(0, 10);
const DAG = ['zo', 'ma', 'di', 'wo', 'do', 'vr', 'za'], UUR = { CGK: 7, SUB: 7, UPG: 8 }, WEEK = ['zondag', 'maandag', 'dinsdag', 'woensdag', 'donderdag', 'vrijdag', 'zaterdag'];
/* Van deze maatschappijen ziet Flightradar24 vrijwel elke vlucht. Alleen daar durven we iets over uitval te zeggen. */
const ZEKER = ['JT', 'ID', 'QG', 'GA'];
/* Rond kerst 2026 wijken de niet-dagelijkse vluchten af van het rooster. Tot die datum tellen alleen dagelijkse vluchten mee voor uitval. */
const VAST = '2026-12-28';
/* Dagen waarop vluchten volgens FlightsFrom niet in het rooster staan (feestdagen, bekeken op 25-12-2026). Die tellen niet mee en het bord laat ze weg. */
const JT880 = ['2026-12-25', '2026-12-31', '2027-01-01', '2027-01-05', '2027-01-12'], NBX = ['2026-12-29', '2026-12-31', '2027-01-02', '2027-01-04', '2027-01-06', '2027-01-08', '2027-01-09', '2027-01-11', '2027-01-13', '2027-01-15'];
export const niet = dag => [...(JT880.includes(dag) ? ['VJT880', 'AJT881'] : []), ...(NBX.includes(dag) ? ['VID6170', 'AID6171'] : []), ...(dag === '2026-12-25' ? ['VIW1514', 'VIW1530', 'AIW1515', 'AIW1531', 'VJT889', 'AJT890'] : [])];
const LOS = dag => dag < VAST || JT880.includes(dag) ? ['AJT888', 'AJT881'] : [];   // hangen aan het toestel van JT 880
/* Het rooster staat op een plek: var S in de code van de vluchtenpagina. */
const PAGINA = 'https://raw.githubusercontent.com/kajasariwating/moza-site/main/stijl-klaar/kaarten/vluchten.html';
export function leesrooster(h) {
  const uit = [];
  for (const m of h.matchAll(/^\['([VA])','([A-Z0-9]{2}) (\d+)','([^']+)','([A-Z]{3})','(\d\d:\d\d)','([^']+)','([^']*)'(?:,'(\d\d:\d\d)')?\]/gm))
    uit.push({ k: m[1], nr: m[2] + m[3], al: m[4], p: m[5], v: m[1] === 'V' ? m[6] : m[9], a: m[1] === 'A' ? m[6] : null, d: m[7], los: /minder vaak/.test(m[8]) });
  return uit.filter(x => x.v);
}
async function rooster(env, nu) {
  const o = JSON.parse(await env.VLUCHTEN.get('rooster2') || 'null');
  if (o && +nu - o.t < 12 * 36e5) return o.r;
  try { const r = leesrooster(await (await fetch(PAGINA)).text()); if (r.length > 20) { await env.VLUCHTEN.put('rooster2', JSON.stringify({ t: +nu, r })); return r; } } catch (e) { /* oude versie houden */ }
  return o ? o.r : [];
}
const plan = (x, dag) => Date.parse(dag + 'T' + x.v + ':00Z') - (x.k === 'V' ? 9 : UUR[x.p] || 9) * 36e5;
const vliegt = (x, dag) => x.d === 'dagelijks' || x.d.split(' ').includes(DAG[new Date(dag + 'T00:00Z').getUTCDay()]);
/* Hoeveel minuten later? Uit Ambon: opstijgen, min 10 minuten taxien. Naar Ambon: landing plus 5 minuten taxien, want daar gaat het de reiziger om.
   Is er nog geen landing, dan het vertrek (in Jakarta staat een vliegtuig ongeveer 20 minuten te taxien). */
const later = (x, p, t, l) => {
  if (x.k === 'A' && l && x.a) { let a = Date.parse(new Date(p + 9 * 36e5).toISOString().slice(0, 10) + 'T' + x.a + ':00+09:00'); if (a < p) a += 864e5; return Math.max(0, Math.round((l - a) / 6e4) + 5); }
  return t ? Math.max(0, Math.round((t - p) / 6e4) - (x.k === 'A' && x.p === 'CGK' ? 20 : 10)) : null;
};
/* Ziet Flightradar24 Ambon zelf nog? Op 27 en 28-12-2026 viel de ontvangst daar weg: vluchten waren alleen elders te zien en leken dan uitgevallen.
   Zien we van de vluchten van vandaag minder dan de helft in Ambon opstijgen of landen, dan zeggen we niets over uitval. */
export function zichtweg(v, dag, nu) {
  const b = Date.parse(dag + 'T00:00:00+09:00'); let hoort = 0, gezien = 0;
  for (const [id, x] of Object.entries(v)) {
    if ((x.t || x.l) < b - 5 * 36e5 || (x.t || x.l) > b + 30 * 36e5) continue;
    if (id[0] === 'V') { hoort++; if (x.t) gezien++; } else if (x.l || nu - x.t > 5 * 36e5) { hoort++; if (x.l) gezien++; }
  }
  return hoort >= 3 && gezien / hoort < .5;
}
/* stand per vlucht: weg (vertrokken of geland), komt, wacht (nog geen vertrek gezien), uit (3 uur later nog niets), blind (kunnen we niet zien) */
export function dagstand(ro, v, dag, nu) {
  const recs = Object.entries(v).map(([id, x]) => ({ k: id[0], nr: id.split(' ')[1], t: x.t, l: x.l }));
  const weg = niet(dag), los = LOS(dag), slecht = zichtweg(v, dag, nu);
  return ro.filter(x => vliegt(x, dag) && !weg.includes(x.k + x.nr)).map(x => {
    const p = plan(x, dag), r = recs.find(r => r.k === x.k && r.nr === x.nr && (r.t || r.l) > p - 36e5 && (r.t || r.l) < p + (r.t ? 12 : 16) * 36e5);
    let s, m = null;
    if (r) { s = 'weg'; m = later(x, p, r.t, r.l); }
    else if (nu < p + 25 * 6e4) s = 'komt';
    else if (!ZEKER.includes(x.nr.slice(0, 2)) || x.los || los.includes(x.k + x.nr) || (x.d !== 'dagelijks' && x.nr !== 'GA647' && x.nr !== 'GA646' && dag < VAST)) s = 'blind';
    else s = slecht ? 'blind' : nu < p + 3 * 36e5 ? 'wacht' : 'uit';
    return [x.k, x.nr, x.p, p, s, m];
  });
}
export function som(l) {
  const n = s => l.filter(x => x[4] === s).length, laat = l.filter(x => x[4] === 'weg' && x[5] >= 15);
  return { gepland: l.length, weg: n('weg'), later: laat.length, uit: n('uit'), wacht: n('wacht'), komt: n('komt'), blind: n('blind'),
    ergst: laat.sort((a, b) => b[5] - a[5]).slice(0, 1).map(x => [x[0], x[1], x[2], x[5]])[0] || null };
}
const vl = n => n + (n === 1 ? ' vlucht' : ' vluchten');
export function zinnen(dag, s, af) {   // af = dag is voorbij
  if (s.slecht) return null;   // geen goede ontvangst: geen zin over uitval, en ook niet 'geen uitval gezien'
  const w = WEEK[new Date(dag + 'T00:00Z').getUTCDay()], W = w[0].toUpperCase() + w.slice(1);
  const uit = s.uit ? s.uit + ' waarschijnlijk uitgevallen' : 'geen uitval gezien';
  if (af) return { kort: W + ': ' + vl(s.weg) + ', ' + uit, dag: w };
  if (s.weg + s.uit < 4) return null;
  return { kort: 'Vandaag al ' + vl(s.weg) + ', ' + uit, dag: w };
}
async function tel(env, nu, v, wijd, credits) {
  const ro = await rooster(env, nu); if (!ro.length) return;
  const vd = witdag(+nu), gd = witdag(+nu - 864e5), oud = JSON.parse(await env.VLUCHTEN.get('dag') || '{}');
  const lijst = dagstand(ro, v, vd, +nu), uit = { t: +nu, bron: 'Flightradar24', dag: vd, vandaag: som(lijst), lijst, credits };
  if (zichtweg(v, vd, +nu)) oud.gisteren = null, uit.vandaag.slecht = 1;   // dan ook geen zin over gisteren
  if (oud.dag === vd) { uit.gisteren = oud.gisteren; uit.maand = oud.maand; }
  else if (oud.dag === gd) uit.gisteren = { dag: gd, ...oud.vandaag, ...zinnen(gd, oud.vandaag, true), zeker: !oud.vandaag.slecht && oud.compleet === 1 };
  uit.compleet = wijd || oud.dag === vd && oud.compleet ? 1 : 0;
  uit.zin = uit.compleet ? zinnen(vd, uit.vandaag, false) : null;
  if (oud.dag && oud.dag !== vd && oud.lijst) await env.VLUCHTEN.put('d:' + oud.dag, JSON.stringify(oud.lijst), { expirationTtl: 400 * 864e2 });   // dag voorbij: bewaren voor de maandcijfers
  if (wijd || !uit.maand || uit.maand.dagen < 29 || uit.maand.ver !== 3) uit.maand = await maand(env, ro, nu);
  if (wijd || oud.dag !== vd || +nu - (oud.t || 0) > 39 * 6e4 || !oud.maand || oud.maand.ver !== uit.maand.ver || JSON.stringify(oud.lijst) !== JSON.stringify(lijst)) await env.VLUCHTEN.put('dag', JSON.stringify(uit));
}
/* Laatste 30 dagen: hoe vaak vertrok een vlucht op tijd? Uit d:<dag> (eigen telling) of fr24:<dag> (nagehaald). */
export async function maand(env, ro, nu) {
  const al = {}, nrs = {}; let dagen = 0, eerste = null, tot = 0, op = 0;
  const min = h => +h.slice(0, 2) * 60 + +h.slice(3);
  for (let i = 1; i <= 30; i++) {
    const dag = witdag(+nu - i * 864e5), a = JSON.parse(await env.VLUCHTEN.get('d:' + dag) || 'null'), b = a ? null : JSON.parse(await env.VLUCHTEN.get('fr24:' + dag) || 'null'), rij = [];
    if (a) for (const x of a) { if (x[4] === 'weg') rij.push([x[0], x[1], x[5]]); }
    else if (b) for (const k of ['V', 'A']) for (const f of b[k]) {
      const x = ro.find(x => x.k === k && x.nr === f[0] && vliegt(x, dag)) || ro.find(x => x.k === k && x.nr === f[0]); if (!x) continue;
      let m = null;
      const p = plan(x, dag), abs = h => { if (!h) return null; let n = Date.parse(dag + 'T' + h + ':00+09:00'); if (n < p - 6 * 36e5) n += 864e5; return n; }, t = abs(f[1]), l = abs(f[2]);
      if ((k === 'A' && l) || t) { m = later(x, p, t, l); const ruw = ((k === 'A' && l ? l : t) - p) / 6e4; if (ruw < -45 || m > 720) m = null; }
      rij.push([k, f[0], m]);
    }
    // Garuda op zondag vóór VAST: de geplande tijd in die weken is onzeker, dus wel tellen als gezien maar niet meten
    if (dag < VAST && new Date(dag + 'T12:00Z').getUTCDay() === 0) for (const r of rij) if (r[1].startsWith('GA')) r[2] = null;
    if (!rij.length) continue;
    dagen++; eerste = dag;
    for (const [k, nr, m] of rij) {
      const c = nr.slice(0, 2), A = al[c] = al[c] || { gezien: 0, gemeten: 0, optijd: 0 }, N = nrs[k + ' ' + nr] = nrs[k + ' ' + nr] || [0, 0, 0, 0];
      A.gezien++; N[0]++; if (m === null) continue;
      A.gemeten++; tot++; N[1]++; N[3] += m; if (m < 15) { A.optijd++; op++; N[2]++; }
    }
  }
  for (const n of Object.values(nrs)) n[3] = n[1] ? Math.round(n[3] / n[1]) : null;   // [gezien, gemeten, op tijd, gemiddeld later]
  return { ver: 3, dagen, van: eerste, gemeten: tot, optijd: op, al, nrs };
}

export default {
  async scheduled(e, env, ctx) { ctx.waitUntil(e.cron.startsWith('*/') ? live(env) : ophalen(env)); },
  async fetch(req, env) {
    const h = { 'content-type': 'application/json; charset=utf-8', 'access-control-allow-origin': '*', 'cache-control': 'public, max-age=300' };
    const p = new URL(req.url).pathname;
    if (p === '/start') {   // eerste keer ophalen; werkt alleen zolang er nog geen bord is, met een minuut tussen pogingen
      const f = JSON.parse(await env.VLUCHTEN.get('fout') || 'null');
      if (!await env.VLUCHTEN.get('bord') && !(f && Date.now() - Date.parse(f.t) < 6e4)) await ophalen(env);
      return new Response(JSON.stringify(await rapport(env), null, 1), { headers: { ...h, 'cache-control': 'no-store' } });
    }
    if (p === '/dag') return new Response(await env.VLUCHTEN.get('dag') || '{}', { headers: { ...h, 'cache-control': 'public, max-age=120' } });
    if (p === '/status') {   // voor het vluchtenbord op moza.nu: [soort, vluchtnummer, vertrek, landing]
      const s = JSON.parse(await env.VLUCHTEN.get('status') || '{"t":0,"v":{}}');
      return new Response(JSON.stringify({ t: s.t, niet: niet(witdag(Date.now())), bron: 'Flightradar24', v: Object.entries(s.v).map(([id, x]) => [id[0], id.split(' ')[1], x.t, x.l]) }),
        { headers: { ...h, 'access-control-allow-origin': 'https://www.moza.nu', 'cache-control': 'public, max-age=120' } });
    }
    if (p === '/fr24') return new Response(JSON.stringify(await fr24(env)), { headers: { ...h, 'cache-control': 'no-store' } });
    if (p === '/rapport') return new Response(JSON.stringify(await rapport(env), null, 1), { headers: h });
    if (p === '/bord') return new Response(await env.VLUCHTEN.get('bord') || '{"t":null,"vluchten":[]}', { headers: h });
    return new Response('{"moza":"vluchten"}', { headers: h });
  }
};
