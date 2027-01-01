#!/usr/bin/env python3
"""Nujabes: slimme prognose 2027 voor moza.nu (weergaven en bezoekers).

Alleen standaardbibliotheek. Leest prognose/invoer/*.json en schrijft
prognose/uit/<tabblad>.json: per tabblad een lijst rijen (eerste rij = kolomnamen),
klaar om met Google Sheets update_values in de sheet
"MOZA contentplanning 2026-2027" te zetten.

Alle Plausible-cijfers zijn ZONDER eigen bezoek (visit:city is_not 2749290) en
alleen voor hostname moza.nu (Kabar Maluku Live telt niet mee).

Blokken per maand (weergaven), zo gekozen dat niets dubbel telt:
  (a) bestaande kennisbank   weergaven op /kennisbank/ van artikelen die al online staan,
                             per reeks (maand van plaatsing) met de gemeten groeicurve,
                             MIN het deel dat al in (d) en (e) zit (overlap gemeten)
  (b) nieuwe kennisbank      artikelen uit het kennisbankplan die in 2027 online komen,
                             zelfde curve als de jongste reeksen, zelfde overlapcorrectie
  (c) rest van de site       alles wat niet (a), (b), (d) of (e) is: /lezen, agenda,
                             voorpagina via Google/sociale media, winkel enz.
  (d) nieuwsbrief            alle weergaven in bezoeken met bron "nieuwsbrief" (ook kennisbank)
  (e) vaste lezers           alle weergaven in bezoeken uit zichzelf (Direct / None of
                             beginscherm, niet binnengekomen op /kennisbank/ of /peiling)
  (f) momenten               extra weergaven bovenop (a)-(e) rond voorspelbare momenten
  (g) onvoorspelbaar nieuws  kleine vaste post
De seizoensfactor van (a) is gedempt (50%), omdat de grote pieken van vorige jaren
(25 april, festivals, schepen) nu als moment in (f) staan.
"""
import calendar
import datetime as dt
import json
import os
import statistics

HIER = os.path.dirname(os.path.abspath(__file__))
INV = os.path.join(HIER, "invoer")
UIT = os.path.join(HIER, "uit")
JAAR = 2027
MAANDEN = [f"{JAAR}-{m:02d}" for m in range(1, 13)]
NU = dt.datetime.now(dt.timezone(dt.timedelta(hours=1))).strftime("%Y-%m-%d %H:%M")

# ---- aannames (ook zichtbaar in het tabblad Prognose 2027, kolom 'uitleg') ----
A = {
    "nieuw_rate": {"laag": 0.30, "midden": 0.40, "hoog": 0.60},      # weergaven/artikel/dag nieuw artikel
    "nieuwsbrief_per_editie": {"laag": 450, "midden": 600, "hoog": 750},
    "vaste_lezers_per_maand": {"laag": 1800, "midden": 2450, "hoog": 3400},
    "rest_per_maand": {"laag": 2800, "midden": 3700, "hoog": 5150},
    "nieuws_per_maand": {"laag": 150, "midden": 400, "hoog": 1000},
    "seizoen_demping": 0.5,
}


def lees(naam, standaard=None):
    pad = os.path.join(INV, naam)
    if not os.path.exists(pad):
        return standaard
    with open(pad, encoding="utf-8") as f:
        return json.load(f)


def leeg(x):
    return "" if x is None else x


def dagen(maand):
    j, m = map(int, maand.split("-"))
    return calendar.monthrange(j, m)[1]


def donderdagen(maand):
    j, m = map(int, maand.split("-"))
    return sum(1 for d in range(1, dagen(maand) + 1) if dt.date(j, m, d).weekday() == 3)


def seizoen(maanden_rijen):
    """Seizoensindex kennisbank per kalendermaand uit 2025 (heel jaar) en 2026 jan-sep,
    gedempt, en zo geschaald dat okt-dec (waar de curves gemeten zijn) gemiddeld 1 is."""
    per = {}
    for jaar, tot in (("2025", 12), ("2026", 9)):
        rij = {r[0][5:]: r[3] for r in maanden_rijen if r[0].startswith(jaar) and int(r[0][5:]) <= tot}
        gem = statistics.mean(rij.values())
        for mm, v in rij.items():
            per.setdefault(mm, []).append(v / gem)
    idx = {mm: 1 + A["seizoen_demping"] * (statistics.mean(v) - 1) for mm, v in per.items()}
    ref = statistics.mean(idx[m] for m in ("10", "11", "12"))
    return {mm: idx[mm] / ref for mm in idx}


def main():
    pl = lees("plausible.json")
    plan = lees("plan.json")
    momenten = lees("momenten.json", [])
    sig_in = lees("signalen.json", [])
    os.makedirs(UIT, exist_ok=True)

    rijen = pl["maanden"]
    S = seizoen(rijen)

    # overlap: deel van de kennisbankweergaven dat al in nieuwsbrief of vaste lezers zit
    laatste = sorted(pl["overlap_kennisbank"].keys() - {"uitleg"})[-1]
    kb_laatste = {r[0]: r[3] for r in rijen}[laatste]
    ov = pl["overlap_kennisbank"][laatste]
    overlap = (ov["nb"] + ov["vl"]) / kb_laatste

    # ---- (a) bestaande reeksen ----
    R = pl["reeksen"]
    reeks_rate = {}
    for naam, r in R.items():
        if naam == "uitleg":
            continue
        gemeten = [x for x in (r.get("m1"), r.get("m2"), r.get("m3")) if x is not None]
        l28 = r.get("l28")
        # midden: gemiddelde van de gemeten maanden en de laatste 28 dagen (recent telt dubbel)
        basis = statistics.mean(gemeten + [l28, l28]) if gemeten else l28
        volwassen = max(R.get("voor 2026", {}).get("l28") or 0.78, basis)
        reeks_rate[naam] = {
            "laag": min(basis, l28) * 0.85,
            "midden": basis,
            # hoog: jonge reeksen groeien in 6 maanden half naar het niveau van oudere artikelen
            "hoog": basis + 0.5 * (volwassen - basis) if basis < volwassen else basis * 1.15,
            "n": r["artikelen"],
        }

    def blok_a(sc, maand, i):
        tot = 0.0
        for naam, r in reeks_rate.items():
            rate = r[sc]
            if sc == "hoog" and r["midden"] < r["hoog"]:
                rate = r["midden"] + (r["hoog"] - r["midden"]) * min(1, (i + 1) / 6)
            tot += r["n"] * rate * dagen(maand)
        return tot * S[maand[5:]] * (1 - overlap)

    # ---- (b) nieuwe artikelen uit het plan ----
    def blok_b(sc, maand):
        tempo = plan["tempo"][sc]
        tot = 0.0
        for m in MAANDEN:
            if m > maand:
                break
            n = tempo.get(m, 0)
            actief = dagen(maand) / 2 if m == maand else dagen(maand)  # half in de eerste maand
            tot += n * A["nieuw_rate"][sc] * actief
        return tot * S[maand[5:]] * (1 - overlap)

    # ---- (f) momenten: extra per maand, naar rato van de dagen in die maand ----
    def verdeel(mo, sc):
        van = dt.date.fromisoformat(mo["van"])
        tot = dt.date.fromisoformat(mo["tot"])
        n = (tot - van).days + 1
        uit = {}
        for k in range(n):
            d = van + dt.timedelta(days=k)
            uit[d.strftime("%Y-%m")] = uit.get(d.strftime("%Y-%m"), 0) + mo[sc] / n
        return uit

    f_maand = {sc: {m: 0.0 for m in MAANDEN} for sc in ("laag", "midden", "hoog")}
    for mo in momenten:
        for sc in f_maand:
            for m, v in verdeel(mo, sc).items():
                if m in f_maand[sc]:
                    f_maand[sc][m] += v

    # ---- prognose per maand ----
    werkelijk = pl.get("werkelijk_2027", {})
    bz_ratio = rijen[-1][1] / rijen[-1][2]  # bezoekers per weergave in de laatste maand
    prog = [["maand", "laag", "midden", "hoog", "a_bestaande_kennisbank", "b_nieuwe_kennisbank",
             "c_rest_site", "d_nieuwsbrief", "e_vaste_lezers", "f_momenten", "g_nieuws",
             "bezoekers_laag", "bezoekers_midden", "bezoekers_hoog", "werkelijk", "werkelijk_bezoekers",
             "bijgewerkt"]]
    totaal = {"laag": 0, "midden": 0, "hoog": 0}
    for i, m in enumerate(MAANDEN):
        waarden = {}
        for sc in ("laag", "midden", "hoog"):
            a = blok_a(sc, m, i)
            b = blok_b(sc, m)
            c = A["rest_per_maand"][sc] * dagen(m) / 31
            d = A["nieuwsbrief_per_editie"][sc] * donderdagen(m)
            e = A["vaste_lezers_per_maand"][sc] * dagen(m) / 31
            f = f_maand[sc][m]
            g = A["nieuws_per_maand"][sc]
            waarden[sc] = dict(a=a, b=b, c=c, d=d, e=e, f=f, g=g, som=a + b + c + d + e + f + g)
            totaal[sc] += waarden[sc]["som"]
        w = waarden["midden"]
        wk = werkelijk.get(m, {})
        prog.append([m, round(waarden["laag"]["som"]), round(w["som"]), round(waarden["hoog"]["som"]),
                     round(w["a"]), round(w["b"]), round(w["c"]), round(w["d"]), round(w["e"]),
                     round(w["f"]), round(w["g"]),
                     round(waarden["laag"]["som"] * bz_ratio), round(w["som"] * bz_ratio),
                     round(waarden["hoog"]["som"] * bz_ratio),
                     wk.get("weergaven", ""), wk.get("bezoekers", ""), NU])
    prog.append(["2027 totaal", round(totaal["laag"]), round(totaal["midden"]), round(totaal["hoog"]),
                 *[sum(r[k] for r in prog[1:13]) for k in range(4, 11)],
                 round(totaal["laag"] * bz_ratio), round(totaal["midden"] * bz_ratio),
                 round(totaal["hoog"] * bz_ratio),
                 sum(r[14] for r in prog[1:13] if r[14] != "") or "",
                 sum(r[15] for r in prog[1:13] if r[15] != "") or "", NU])

    # ---- tabblad Reeksen ----
    reeksen = [["reeks", "artikelen", "nog zonder weergaven", "per artikel per dag maand 1",
                "maand 2", "maand 3", "laatste 28 dagen", "verwacht per dag 2027 (midden)", "trend",
                "bijgewerkt"]]
    for naam, r in R.items():
        if naam == "uitleg":
            continue
        rr = reeks_rate[naam]
        gem = [x for x in (r.get("m1"), r.get("m2"), r.get("m3")) if x is not None]
        if len(gem) >= 2:
            delta = (r["l28"] - gem[0]) / gem[0]
            trend = "stijgt" if delta > 0.1 else ("daalt" if delta < -0.1 else "vlak")
        elif naam == "voor 2026":
            trend = "oud, stabiel"
        else:
            trend = "te kort gemeten"
        reeksen.append([naam, r["artikelen"], r.get("zonder", ""), leeg(r.get("m1")), leeg(r.get("m2")),
                        leeg(r.get("m3")), leeg(r.get("l28")), round(rr["midden"], 2), trend, NU])

    # ---- tabblad Momenten 2027 ----
    mom = [["van", "tot", "moment", "soort", "artikelen", "extra weergaven laag", "midden", "hoog",
            "waarop gebaseerd", "2024", "2025", "2026", "gepost", "gemeten achteraf"]]
    for mo in sorted(momenten, key=lambda x: x["van"]):
        mom.append([mo["van"], mo["tot"], mo["moment"], mo["soort"], " ".join(mo["artikelen"]),
                    mo["laag"], mo["midden"], mo["hoog"], mo["basis"], mo.get("vorig_2024", ""),
                    mo.get("vorig_2025", ""), mo.get("vorig_2026", ""), mo.get("gepost", ""),
                    mo.get("gemeten", "")])

    # ---- tabblad Vaste lezers ----
    vx = pl["vaste_lezers_extra"]
    vaste = [["maand", "uit zichzelf (bezoekers)", "begonnen op voorpagina", "beginscherm", "weergaven"]]
    for r in rijen:
        if r[6] is None:
            continue
        vaste.append([r[0], r[6], vx["voorpagina"].get(r[0], ""), vx["beginscherm"].get(r[0], 0), r[7]])
    for m, v in sorted(pl.get("vaste_lezers_2027", {}).items()):
        vaste.append([m, v.get("bezoekers", ""), v.get("voorpagina", ""), v.get("beginscherm", ""),
                      v.get("weergaven", "")])

    # ---- tabblad Signalen ----
    sig = [["datum", "pagina of reeks", "verwacht", "gemeten (7-daags gemiddelde)", "afwijking",
            "mogelijke verklaring", "actie voor Kaja", "status"]]
    for s in sig_in:
        sig.append([s.get("datum", NU[:10]), s["wat"], s.get("verwacht", ""), s.get("gemeten", ""),
                    s.get("afwijking", ""), s.get("verklaring", ""), s.get("actie", ""),
                    s.get("status", "checken")])

    uit = {"Prognose 2027": prog, "Reeksen": reeksen, "Momenten 2027": mom, "Vaste lezers": vaste,
           "Signalen": sig,
           "_samenvatting": {"laag": round(totaal["laag"]), "midden": round(totaal["midden"]),
                             "hoog": round(totaal["hoog"]), "januari_midden": prog[1][2],
                             "januari_laag": prog[1][1], "januari_hoog": prog[1][3],
                             "bezoekers_midden": round(totaal["midden"] * bz_ratio),
                             "bezoekers_laag": round(totaal["laag"] * bz_ratio),
                             "bezoekers_hoog": round(totaal["hoog"] * bz_ratio),
                             "overlap_kennisbank": round(overlap, 3),
                             "seizoen": {k: round(v, 2) for k, v in sorted(S.items())},
                             "bijgewerkt": NU}}
    for naam, rows in uit.items():
        with open(os.path.join(UIT, naam.replace(" ", "_") + ".json"), "w", encoding="utf-8") as f:
            json.dump(rows, f, ensure_ascii=False, indent=0)
    print(json.dumps(uit["_samenvatting"], ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
