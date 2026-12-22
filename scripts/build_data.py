"""Builds the data files for "How much does a pensioner cost?" from Eurostat downloads
(JSON-stat converted to CSV by jsonstat_to_csv.py). Run: python3 scripts/build_data.py <raw_dir> <out_dir>"""
import csv, json, os, sys
RAW, OUT = sys.argv[1], sys.argv[2]
CODE = open(__file__).read()
def rd(f): return list(csv.DictReader(open(os.path.join(RAW, f))))
def num(v, d=2): return round(float(v), d)
def save(name, rows, inputs, note=""):
    meta = [{"label": "build_data.py", "value": CODE, "type": "code", "lang": "python"}, {"label": "Input", "value": inputs}, {"label": "Note", "value": note}]
    json.dump({"rows": rows, "meta": meta}, open(os.path.join(OUT, name + ".json"), "w"), ensure_ascii=False); print(name, len(rows))
EU = {"EU27_2020":"EU average","AT":"Austria","BE":"Belgium","BG":"Bulgaria","CY":"Cyprus","CZ":"Czechia","DE":"Germany","DK":"Denmark","EE":"Estonia","EL":"Greece","ES":"Spain","FI":"Finland","FR":"France","HR":"Croatia","HU":"Hungary","IE":"Ireland","IT":"Italy","LT":"Lithuania","LU":"Luxembourg","LV":"Latvia","MT":"Malta","NL":"Netherlands","PL":"Poland","PT":"Portugal","RO":"Romania","SE":"Sweden","SI":"Slovenia","SK":"Slovakia"}
exp = [r for r in rd("spr_exp_pens.csv") if r["spdepb"] == "TOTAL" and r["spdepm"] == "TOTAL"]
ben = [r for r in rd("spr_pns_ben.csv") if r["spdepb"] == "TOTAL" and r["spdepm"] == "TOTAL" and r["sex"] == "T"]
E = {(r["geo"], r["time"], r["unit"]): r for r in exp}; Bn = {(r["geo"], r["time"]): r for r in ben}

# 1) EU countries, latest year with both spending and recipients
rows = []
for geo, name in EU.items():
    years = sorted({t for (g, t, u) in E if g == geo and u == "PC_GDP"} & {t for (g, t) in Bn if g == geo})
    if not years: continue
    y = years[-1]; pps = E.get((geo, y, "MIO_PPS"))
    rows.append({"geo": geo, "country": name, "year": int(y), "pct_gdp": num(E[(geo, y, "PC_GDP")]["value"]),
                 "spend_mio_pps": num(pps["value"], 1) if pps else None, "recipients": int(float(Bn[(geo, y)]["value"])),
                 "flag": (E[(geo, y, "PC_GDP")]["flag"] + Bn[(geo, y)]["flag"]).strip()})
save("eu_spend", rows, "Eurostat spr_exp_pens (pension expenditure, all types, % of GDP and million PPS), spr_pns_ben (pension beneficiaries, all types)",
     "Latest year with both figures. PPS = purchasing power standard, removes price-level differences between countries. Recipients include old-age, survivors', disability and other pensions; one person can receive more than one pension.")

# 2) Hungary and EU over time
emp = {(r["geo"], r["time"]): r for r in rd("lfsi_emp_a.csv") if r["sex"] == "T"}
rows = []
for geo in ("HU", "EU27_2020"):
    for y in sorted({t for (g, t, u) in E if g == geo and u == "PC_GDP"}):
        if int(y) < 2008: continue
        g = lambda u: E.get((geo, y, u))
        rows.append({"geo": geo, "year": int(y), "pct_gdp": num(g("PC_GDP")["value"]),
                     "spend_mio_huf": num(g("MIO_NAC")["value"], 0) if geo == "HU" and g("MIO_NAC") else None,
                     "spend_mio_huf_2015prices": num(g("MNAC_KP15")["value"], 0) if geo == "HU" and g("MNAC_KP15") else None,
                     "recipients": int(float(Bn[(geo, y)]["value"])) if (geo, y) in Bn else None,
                     "employed_20_64_thousand": num(emp[(geo, y)]["value"], 0) if (geo, y) in emp else None})
save("trend", rows, "Eurostat spr_exp_pens (% of GDP; HUF million, current and constant 2015 prices), spr_pns_ben (recipients), lfsi_emp_a (employed people aged 20-64, thousands)", "From 2008.")

# 3) Hungary: spending by type of pension, latest year
T = {"OLD": "Old-age pension", "AOLD": "Early old-age pension", "PART": "Partial pension", "DIS": "Disability pension", "SRV": "Survivors' pension", "EARLY": "Early retirement benefit (labour market)"}
allx = [r for r in rd("spr_exp_pens.csv") if r["geo"] == "HU" and r["spdepm"] == "TOTAL" and r["unit"] == "MIO_NAC"]
y = max(r["time"] for r in allx if r["spdepb"] == "TOTAL")
rows = [{"type": r["spdepb"], "label": T.get(r["spdepb"], r["spdepb_label"]), "year": int(y), "spend_mio_huf": num(r["value"], 0)}
        for r in allx if r["time"] == y and r["spdepb"] != "TOTAL" and float(r["value"]) > 0]
rows.sort(key=lambda r: -r["spend_mio_huf"])
save("hu_types", rows, "Eurostat spr_exp_pens, Hungary, million HUF", "Categories as defined by ESSPROS.")

# 4) Life expectancy at 65, by sex
rows = [{"geo": r["geo"], "sex": r["sex"], "year": int(r["time"]), "years": num(r["value"], 1)}
        for r in rd("demo_mlexpec.csv") if r["age"] == "Y65" and r["geo"] in ("HU", "EU27_2020")]
rows.sort(key=lambda r: (r["geo"], r["sex"], r["year"]))
save("life_exp", rows, "Eurostat demo_mlexpec, remaining life expectancy at age 65", "")

# 5) Old-age dependency: observed and projected (EUROPOP2023 baseline)
rows = [{"geo": r["geo"], "year": int(r["time"]), "ratio": num(r["value"], 1), "kind": "observed"} for r in rd("tps00198.csv") if r["geo"] in ("HU", "EU27_2020")]
last = {g: max(r["year"] for r in rows if r["geo"] == g) for g in ("HU", "EU27_2020")}
rows += [{"geo": r["geo"], "year": int(r["time"]), "ratio": num(r["value"], 1), "kind": "projected"} for r in rd("proj_23ndbi.csv")
         if r["indic_de"] == "OLDDEP1" and r["geo"] in ("HU", "EU27_2020") and int(r["time"]) > last[r["geo"]]]
rows.sort(key=lambda r: (r["geo"], r["year"]))
save("dependency", rows, "Eurostat tps00198 (observed), proj_23ndbi (EUROPOP2023 baseline projection), old-age dependency ratio: people 65+ per 100 aged 15-64", "")

# 6) Adequacy: aggregate replacement ratio and pensioners' poverty rate
rows = [{"id": f"rr_{r['geo']}_{r['sex']}_{r['time']}", "metric": "replacement", "geo": r["geo"], "sex": r["sex"], "year": int(r["time"]), "value": num(r["value"])}
        for r in rd("ilc_pnp3.csv") if r["geo"] in ("HU", "EU27_2020")]
rows += [{"id": f"pov_{r['geo']}_{r['sex']}_{r['time']}", "metric": "poverty", "geo": r["geo"], "sex": r["sex"], "year": int(r["time"]), "value": num(r["value"], 1)}
         for r in rd("tespn100.csv") if r["geo"] in ("HU", "EU27_2020")]
rows.sort(key=lambda r: (r["metric"], r["geo"], r["sex"], r["year"]))
save("adequacy", rows, "Eurostat ilc_pnp3 (aggregate replacement ratio: median pension of 65-74 ÷ median earnings of 50-59), tespn100 (at-risk-of-poverty rate, retired people)", "")
