"""Exploratory patterns. Found in the first half (Jan to Jul 2025), kept only if they hold in the second half (Aug 2025 to Feb 2026)."""
import duckdb, json, os, sys
sys.path.insert(0, os.path.dirname(__file__))
from lift import lift, MAIN
c = duckdb.connect("signal_proof.duckdb"); c.execute("set memory_limit='5GB'")
S, C = "mart_signal_companies", "mart_comparison_companies"
PRE = ["month", "sector", "size_code", "sites_band_before", "region"]
H = [("all", "true"), ("half 1", "month < date '2025-08-01'"), ("half 2", "month >= date '2025-08-01'")]
out = []
def go(name, t, k, y, keys, halves=H):
    for h, w in halves:
        try: r = lift(c, f"select * from ({t}) where {w}", f"select * from ({k}) where {w}", y, keys)
        except (ZeroDivisionError, ValueError, TypeError): print(f"{name:52}{h:7} too few"); continue
        r.update(test=name, half=h); out.append(r)
        print(f"{name:52}{h:7} n={r['matched']:7} {r['rate_signal']:.2f}% vs {r['rate_similar']:.2f}% x{r['ratio']:.2f} [{r['low']:.2f}, {r['high']:.2f}]", flush=True)
A = H[:1]
print("## 1 management change as a check")
m = f"select * from {S} where signal='management_change'"; k = f"select * from {C} where not had_management_change"
go("management change, after", m, k, "opened_after", MAIN); go("management change, 6 months before", m, k, "opened_before", PRE, A)
cap = f"select * from {S} where signal='capital_change'"
go("capital change vs companies with management change", cap, m, "opened_after", ["sector", "size_code", "sites_band", "opened_prior_12m"])
print("## 2 simple signal: opened a site in the last 12 months")
KEYS = [x for x in MAIN if x != "opened_prior_12m"]
go("opened a site in the last 12 months", f"select * from {C} where opened_prior_12m", f"select * from {C} where not opened_prior_12m", "opened_after", KEYS)
go("same, known size", f"select * from {C} where opened_prior_12m and size_code<>'NN'", f"select * from {C} where not opened_prior_12m and size_code<>'NN'", "opened_after", KEYS, A)
go("same, 0 to 49 staff, 10 sites or fewer", f"select * from {C} where opened_prior_12m and size_code in ('00','01','02','03','11','12') and sites_band<>'11+'", f"select * from {C} where not opened_prior_12m and size_code in ('00','01','02','03','11','12') and sites_band<>'11+'", "opened_after", KEYS, A)
go("capital change + opened in last 12 months, vs neither", cap + " and opened_prior_12m", f"select * from {C} where not opened_prior_12m and not had_capital_change", "opened_after", KEYS)
print("## 3 kind of contract")
c.execute("""create or replace temp table k as select left(titulaire_id,9) siren, dateNotification d, max(titulaire_distance) dist, max(dureeMois) dur, count(*) n
  from 'data/decp.parquet' where modification_id=0 and titulaire_typeIdentifiant='SIRET' and dateNotification>='2025-01-01' group by all""")
con = f"select s.*, k.dist, k.dur, k.n from {S} s left join k on k.siren=s.siren and k.d=s.at_date where signal='contract'"; nk = f"select * from {C} where not had_contract"
for n, w in [("contract less than 30 km away", "dist<30"), ("contract 30 to 200 km away", "dist between 30 and 200"), ("contract more than 200 km away", "dist>200"), ("contract under 12 months", "dur<12"), ("contract 12 to 35 months", "dur between 12 and 35"), ("contract 36 months or more", "dur>=36")]:
    go(n, f"select * from ({con}) where {w}", nk, "opened_after", MAIN)
go("contract more than 200 km away, 6 months before", f"select * from ({con}) where dist>200", nk, "opened_before", PRE, A)
print("## 4 sectors")
SEC = {"Industry": (5, 39), "Construction": (41, 43), "Trade": (45, 47), "Transport": (49, 53), "Hotels, restaurants": (55, 56), "Information, IT": (58, 63), "Finance, holdings": (64, 66), "Real estate": (68, 68), "Professional services": (69, 75), "Business support": (77, 82), "Education, health, social": (85, 88), "Leisure, other services": (90, 96)}
for sg, f in [("capital_change", "had_capital_change"), ("contract", "had_contract")]:
    for n, (a, b) in SEC.items():
        w = f"try_cast(sector as int) between {a} and {b}"
        go(f"{sg}: {n}", f"select * from {S} where signal='{sg}' and {w}", f"select * from {C} where not {f} and {w}", "opened_after", MAIN)
json.dump(out, open("analysis/patterns.json", "w"), indent=1)
