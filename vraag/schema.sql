-- Database "moza-vraag" (Cloudflare D1, gratis abonnement: over de grens volgt een fout, geen rekening)
CREATE VIRTUAL TABLE IF NOT EXISTS stuk USING fts5(titel, kop, tekst, trefw, u UNINDEXED, soort UNINDEXED, datum UNINDEXED, auteur UNINDEXED, tokenize='unicode61 remove_diacritics 2', prefix='4 6');
CREATE TABLE IF NOT EXISTS doc(u TEXT PRIMARY KEY, h TEXT NOT NULL, van INTEGER NOT NULL, tot INTEGER NOT NULL);
CREATE TABLE IF NOT EXISTS agenda(u TEXT PRIMARY KEY, titel TEXT, begin INTEGER, eind INTEGER, plaats TEXT, tekst TEXT);
CREATE TABLE IF NOT EXISTS teller(k TEXT PRIMARY KEY, n INTEGER NOT NULL, dag TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS antwoord(k TEXT PRIMARY KEY, vraag TEXT, json TEXT, dag TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS gemist(vraag TEXT NOT NULL, reden TEXT NOT NULL, dag TEXT NOT NULL, n INTEGER NOT NULL DEFAULT 1, PRIMARY KEY(vraag, reden));
