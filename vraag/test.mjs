/* node vraag/test.mjs /tmp/proef.db : test de Worker met de echte index en een nagemaakte AI (kost niets). */
import { DatabaseSync } from 'node:sqlite';
import { copyFileSync } from 'node:fs';
import assert from 'node:assert/strict';
import W, { zoek } from './worker.js';
copyFileSync(process.argv[2], '/tmp/vraagtest.db');
const db = new DatabaseSync('/tmp/vraagtest.db');
const DB = {
  prepare: (s) => { const maak = (p) => ({ bind: (...q) => maak(q), first: async () => db.prepare(s).get(...p) ?? null,
    all: async () => ({ results: db.prepare(s).all(...p) }), run: async () => db.prepare(s).run(...p) }); return maak([]); },
  batch: async (L) => { const o = []; for (const x of L) o.push(await x.all()); return o; },
};
const env = { DB, ZOUT: 'zout', ANTHROPIC_KEY: 'x', REDACTIE_KEY: 'geheim' };
const wacht = []; const ctx = { waitUntil: (p) => wacht.push(p) };
let plan, antw, calls = [], stop = 'end_turn';
globalThis.fetch = async (u, o) => { const b = JSON.parse(o.body); calls.push(b); const eerste = calls.length % 2 === 1;
  return new Response(JSON.stringify({ stop_reason: stop, content: [{ type: 'text', text: JSON.stringify(eerste ? plan : antw) }], usage: { input_tokens: eerste ? 500 : 6000, output_tokens: 200 } })); };
const post = async (pad, d, ip = '1.1.1.1', origin = 'https://www.moza.nu') => { calls = []; const r = await W.fetch(new Request('https://w.dev' + pad, { method: 'POST', body: JSON.stringify(d), headers: { Origin: origin, 'CF-Connecting-IP': ip } }), env, ctx); await Promise.all(wacht); return [r.status, await r.json(), r]; };
const kosten = () => db.prepare("SELECT n FROM teller WHERE k LIKE 'k:%'").get()?.n;

// zoeken op de echte index
for (const [t, s, moet] of [
  [['aankomst 1951', 'dienstbevel', 'KNIL', 'schepen', 'Kota Inten'], 'uitleg', /1951|knil|aankomst|schepen|kota/i],
  [['pela', 'pela-relatie', 'bondgenootschap', 'panas pela'], 'uitleg', /pela/i],
  [['RMS', 'Republik Maluku Selatan', 'Soumokil', '1950'], 'uitleg', /rms|republik/i],
  [['treinkaping', 'De Punt', 'Bovensmilde', '1977'], 'uitleg', /punt|kaping|1977|bovensmilde/i],
  [['excuses', 'kabinet', 'erkenning', 'KITLV'], 'nieuws', /excuses|kabinet|erkenning/i],
  [['papeda', 'sago', 'recept'], 'uitleg', /papeda|sago/i],
  [['visum', 'Ambon', 'reizen'], 'uitleg', /visum/i]]) {
  const r = await zoek(env, t, s); console.log('\n' + t[0], '\n  ' + r.slice(0, 6).map((x) => `[${x.soort}] ${x.titel}`).join('\n  '), '\n  tekens:', r.reduce((n, x) => n + x.tekst.length, 0));
  assert.ok(r.some((x) => moet.test(x.titel)), t[0]);
}
plan = { soort: 'uitleg', termen: ['pela', 'bondgenootschap'] };
antw = { gevonden: true, alineas: [{ tekst: 'Pela is een band.', bronnen: [1, 2] }, { tekst: 'Zonder bron.', bronnen: [] }, { tekst: 'Verzonnen bron.', bronnen: [99] }] };
let [s, d] = await post('/vraag', { vraag: 'Wat is pela?' });
assert.equal(s, 200); assert.equal(d.alineas.length, 1); assert.ok(d.bronnen.length && d.bronnen[0].u.startsWith('/'));
assert.equal(kosten(), 6500 * .1 + 400 * .5);                       // reserve is verrekend met de echte kosten
[s, d] = await post('/vraag', { vraag: ' wat is PELA ' }); assert.equal(calls.length, 0, 'uit het geheugen');
await post('/oordeel', { id: d.id, goed: false });
antw = { gevonden: false, alineas: [] };
[s, d] = await post('/vraag', { vraag: 'Bel mij op 0612345678 of a@b.nl over pela' }); assert.equal(d.soort, 'geen'); assert.ok(d.bronnen.length);
const g = db.prepare('SELECT * FROM gemist').all(); assert.equal(g.length, 2); assert.ok(!/0612|a@b/.test(JSON.stringify(g)));
plan = { soort: 'nood', termen: [] }; [s, d] = await post('/vraag', { vraag: 'ik wil niet meer' }); assert.equal(d.soort, 'nood'); assert.equal(calls.length, 1);
plan = { soort: 'agenda', termen: ['weekend'] }; antw = { gevonden: true, alineas: [{ tekst: 'X', bronnen: [1] }] };
[s, d] = await post('/vraag', { vraag: 'Wat is er dit weekend te doen?' }, '2.2.2.2'); assert.equal(d.bronnen[0].s, 'Agenda'); console.log('\nagendavraag tekens:', calls[1].messages[0].content.length);
assert.equal((await post('/vraag', { vraag: 'hallo daar' }, '3', 'https://kwaad.nl'))[0], 403);
assert.equal((await post('/vraag', { vraag: 'x'.repeat(301) }))[1].fout, 'lang');
stop = 'refusal'; plan = { soort: 'uitleg', termen: ['pela'] }; [s, d] = await post('/vraag', { vraag: 'iets over pela dat geweigerd wordt' }, '4'); assert.equal(d.soort, 'geen'); stop = 'end_turn';
for (let i = 0; i < 6; i++) [s, d] = await post('/vraag', { vraag: 'vraag nummer ' + i }, '5'); assert.equal(d.fout, 'rustig');
db.exec("UPDATE teller SET n=3999000 WHERE k LIKE 'k:%'");
[s, d] = await post('/vraag', { vraag: 'nog een vraag' }, '6'); assert.equal(d.fout, 'maand'); assert.equal(calls.length, 0);
const R = (h) => W.fetch(new Request('https://w.dev/redactie', { headers: h }), env, ctx);
assert.equal((await R({})).status, 401); assert.equal((await R({ Authorization: 'Basic ' + btoa('moza:fout') })).status, 401);
assert.match(await (await R({ Authorization: 'Basic ' + btoa('moza:geheim') })).text(), /Wat is pela/);
await W.scheduled({}, env); console.log('\nalles goed');
