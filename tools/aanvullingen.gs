/**
 * MOZA: aanvullingen op familienamen per dorp.
 * Plak dit in de redactiesheet "Familienamen per dorp – redactie (niet openbaar)":
 * Extensies > Apps Script > alles vervangen > opslaan > Implementeren > Nieuwe implementatie >
 * type Web-app, uitvoeren als: ikzelf, toegang: iedereen. Kopieer de web-app-URL (eindigt op /exec)
 * naar dorp/aanvul_endpoint.txt in de repo.
 *
 * POST (vanaf moza.nu en live.moza.nu): zet een regel in tabblad "Aanvullingen".
 * GET ?a=tel: geeft alleen aantallen en datums per dorp terug, nooit namen of contactgegevens.
 * GET ?a=bevestigd: alleen [dorp, familienaam] van rijen met 'ja' in "Bevestigd door redactie",
 *   met als derde 'lezer' als de Herkomst een aanvulling van een lezer is.
 * Geen geheime sleutels nodig.
 */
var TAB = 'Aanvullingen';
var KOP = ['Tijd', 'Dorp', 'Slug', 'Familienamen', 'Bron', 'Hoe bekend', 'Contact', 'Soort', 'Plek', 'Verwerkt'];

function tab_() {
  var ss = SpreadsheetApp.getActiveSpreadsheet();
  var sh = ss.getSheetByName(TAB) || ss.insertSheet(TAB);
  if (sh.getLastRow() === 0) sh.appendRow(KOP);
  return sh;
}

function schoon_(s, max) {
  s = String(s == null ? '' : s).replace(/<[^>]*>/g, '').replace(/[\u0000-\u0008\u000B\u000C\u000E-\u001F]/g, '').trim();
  if (s.length > max) s = s.slice(0, max);
  if (/^[=+\-@]/.test(s)) s = "'" + s; // geen formules in de sheet
  return s;
}

function antwoord_(o) {
  return ContentService.createTextOutput(JSON.stringify(o)).setMimeType(ContentService.MimeType.JSON);
}

function doPost(e) {
  var p = {};
  try { p = JSON.parse(e.postData.contents); } catch (x) { p = e.parameter || {}; }
  if (p.website) return antwoord_({ok: true}); // honeypot: bots vullen dit in
  if (p.soort === 'dorpscore' || p.soort === 'dorpnaam') return dorpPost_(p);
  var namen = schoon_(p.namen, 2000);
  if (!namen) return antwoord_({ok: false});
  var lock = LockService.getScriptLock();
  lock.waitLock(10000);
  try {
    tab_().appendRow([new Date(), schoon_(p.dorp, 80), schoon_(p.slug, 80), namen, schoon_(p.bron, 300), schoon_(p.hoe, 300),
      schoon_(p.contact, 120), p.soort === 'correctie' ? 'correctie' : 'aanvulling', schoon_(p.plek, 20), '']);
  } finally { lock.releaseLock(); }
  return antwoord_({ok: true});
}

// Namen met 'ja' in kolom "Bevestigd door redactie" (beide familietabbladen). Geeft alleen [dorp, naam] terug.
var FAM_TABS = ['Wikipedia, gemeenschap en Zuidoost', 'Kumpulans en Nunusaku'];
function bevestigd_() {
  var c = CacheService.getScriptCache(), v = c.get('bev');
  if (v) return ContentService.createTextOutput(v).setMimeType(ContentService.MimeType.JSON);
  var ss = SpreadsheetApp.getActiveSpreadsheet(), uit = [];
  FAM_TABS.forEach(function (t) {
    var sh = ss.getSheetByName(t);
    if (!sh) return;
    var w = sh.getDataRange().getValues(), kop = w[0].map(String);
    var iD = kop.indexOf('Dorp'), iN = kop.indexOf('Familienaam'), iB = kop.indexOf('Bevestigd door redactie');
    var iS = kop.indexOf('Status (alleen redactie)');
    var iH = kop.indexOf('Herkomst');
    if (iD < 0 || iN < 0 || iB < 0) return;
    for (var r = 1; r < w.length; r++) {
      if (String(w[r][iB]).trim().toLowerCase() !== 'ja') continue;
      if (iS >= 0 && /lenyap|uitgestorv/i.test(String(w[r][iS]))) continue; // uitgestorven: nooit openbaar
      var d = String(w[r][iD]).trim(), n = String(w[r][iN]).trim();
      if (d && n) uit.push(iH >= 0 && /lezer/i.test(String(w[r][iH])) ? [d.slice(0, 80), n.slice(0, 60), 'lezer'] : [d.slice(0, 80), n.slice(0, 60)]);
    }
  });
  v = JSON.stringify(uit);
  c.put('bev', v, 300);
  return ContentService.createTextOutput(v).setMimeType(ContentService.MimeType.JSON);
}

function doGet(e) {
  var a = (e && e.parameter && e.parameter.a) || '';
  if (a === 'bevestigd') return bevestigd_();
  if (a === 'dorp') return dorpLijst_();
  if (a !== 'tel') return antwoord_({ok: true});
  var c = CacheService.getScriptCache(), v = c.get('tel');
  if (v) return ContentService.createTextOutput(v).setMimeType(ContentService.MimeType.JSON);
  var rijen = tab_().getDataRange().getValues().slice(1), uit = {};
  rijen.forEach(function (r) {
    var k = String(r[2] || r[1] || '').trim();
    if (!k) return;
    var o = uit[k] || (uit[k] = [0, '']);
    var verwerkt = r[9];
    if (verwerkt === '' || verwerkt === null || verwerkt === false) { o[0]++; return; }
    var d = verwerkt instanceof Date ? verwerkt : (verwerkt === true ? null : new Date(verwerkt));
    if (!d || isNaN(d)) d = r[0] instanceof Date ? r[0] : new Date();
    var iso = Utilities.formatDate(d, 'Europe/Amsterdam', 'yyyy-MM-dd');
    if (iso > o[1]) o[1] = iso;
  });
  v = JSON.stringify(uit);
  c.put('tel', v, 300);
  return ContentService.createTextOutput(v).setMimeType(ContentService.MimeType.JSON);
}


/* ---------- Raad het dorp: ranglijst ----------
 * Tabblad "Raad het dorp". Elke speler heeft een willekeurige id en een geheime sleutel die alleen
 * in zijn eigen browser staat. In de sheet staat alleen een hash van die sleutel.
 * POST {soort:'dorpscore', id, sleutel, naam, dag, g, p, km, k}  of  {soort:'dorpnaam', id, sleutel, naam}
 * GET ?a=dorp: [[id, naam, {dag:{g,p,km,k,t}}], ...] (geen sleutels, geen andere gegevens).
 */
var DORP_TAB = 'Raad het dorp';
var DORP_KOP = ['Tijd', 'Soort', 'Id', 'Sleutel (hash)', 'Naam', 'Dag', 'Goed', 'Pogingen', 'Km', 'Blokjes', 'Seconden'];
function dorpTab_() {
  var ss = SpreadsheetApp.getActiveSpreadsheet();
  var sh = ss.getSheetByName(DORP_TAB) || ss.insertSheet(DORP_TAB);
  if (sh.getLastRow() === 0) sh.appendRow(DORP_KOP);
  else if (sh.getRange(1, 11).getValue() === '') sh.getRange(1, 11).setValue('Seconden');
  return sh;
}
function hash_(s) {
  return Utilities.base64Encode(Utilities.computeDigest(Utilities.DigestAlgorithm.SHA_256, String(s))).slice(0, 24);
}
function dorpLees_() {
  var w = dorpTab_().getDataRange().getValues().slice(1), sp = {};
  w.forEach(function (r) {
    var id = String(r[2]); if (!id) return;
    var o = sp[id] || (sp[id] = {h: String(r[3]), naam: '', dagen: {}});
    if (String(r[3]) !== o.h) return; // andere sleutel: negeren
    if (r[4]) o.naam = String(r[4]);
    if (r[1] === 'score') {
      var d = String(r[5]);
      if (!o.dagen[d]) o.dagen[d] = {g: r[6] === true || r[6] === 'TRUE', p: Number(r[7]) || 0, km: Number(r[8]) || 0, k: String(r[9] || ''), s: Number(r[10]) || 0, t: r[0] instanceof Date ? r[0].getTime() : 0};
    }
  });
  return sp;
}
function dorpLijst_() {
  var c = CacheService.getScriptCache(), v = c.get('dorp');
  if (!v) {
    var sp = dorpLees_(), uit = [];
    for (var id in sp) uit.push([id, sp[id].naam || 'Speler', sp[id].dagen]);
    v = JSON.stringify(uit);
    c.put('dorp', v, 30);
  }
  return ContentService.createTextOutput(v).setMimeType(ContentService.MimeType.JSON);
}
function dorpPost_(p) {
  var id = String(p.id || ''), sl = String(p.sleutel || '');
  if (!/^[A-Za-z0-9_-]{8,40}$/.test(id) || sl.length < 16 || sl.length > 80) return antwoord_({ok: false});
  var naam = schoon_(p.naam, 20).replace(/^'/, '');
  var lock = LockService.getScriptLock();
  lock.waitLock(10000);
  try {
    var sp = dorpLees_(), h = hash_(sl), ik = sp[id];
    if (ik && ik.h !== h) return antwoord_({ok: false});
    if (p.soort === 'dorpnaam') {
      if (naam.length < 2) return antwoord_({ok: false});
      dorpTab_().appendRow([new Date(), 'naam', id, h, naam, '', '', '', '', '', '']);
    } else {
      var dag = Math.floor(Number(p.dag));
      if (!(dag >= 0 && dag < 100000)) return antwoord_({ok: false});
      if (ik && ik.dagen[String(dag)]) return antwoord_({ok: true, al: true});
      var pg = Math.max(1, Math.min(3, Math.floor(Number(p.p) || 0))), km = Math.max(0, Math.min(5000, Number(p.km) || 0));
      var k = String(p.k || '').split(',').filter(function (x) { return /^(ver|mid|dicht|goed)$/.test(x); }).slice(0, 3).join(',');
      var sec = Math.max(0, Math.min(3600, Math.round(Number(p.s) || 0)));
      dorpTab_().appendRow([new Date(), 'score', id, h, naam || (ik && ik.naam) || '', dag, p.g === true, pg, Math.round(km * 10) / 10, k, sec || '']);
    }
    CacheService.getScriptCache().remove('dorp');
  } finally { lock.releaseLock(); }
  return antwoord_({ok: true});
}
