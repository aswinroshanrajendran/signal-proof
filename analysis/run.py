import duckdb, json, os, sys
sys.path.insert(0, os.path.dirname(__file__))
from lift import lift, holm, MAIN
c = duckdb.connect("signal_proof.duckdb"); c.execute("set memory_limit='5GB'")
FLAG = {"contract": "had_contract", "contract_published": "had_contract", "capital_change": "had_capital_change"}
NOPRIOR = [k for k in MAIN if k != "opened_prior_12m"]
PLACEBO = [k if k != "sites_band" else "sites_band_before" for k in NOPRIOR]
DEP = [k if k != "region" else "department" for k in MAIN]
runs = []
def go(name, sig, outcome, keys, extra="true"):
    r = lift(c, f"select * from mart_signal_companies where signal='{sig}' and {extra}", f"select * from mart_comparison_companies where not {FLAG[sig]} and {extra}", outcome, keys)
    r.update(test=name, signal=sig); runs.append(r)
    print(f"{sig:19}{name:34} n={r['matched']:6}/{r['companies']:6} {r['rate_signal']:.2f}% vs {r['rate_similar']:.2f}%  x{r['ratio']:.2f} [{r['low']:.2f}, {r['high']:.2f}] p={r['p']:.2g}", flush=True)
for s in ["contract", "capital_change"]:
    go("MAIN opened a site", s, "opened_after", MAIN)
    go("more sites after 6 months", s, "more_sites_after", MAIN)
    go("no match on earlier openings", s, "opened_after", NOPRIOR)
    go("PLACEBO 6 months before", s, "opened_before", PLACEBO)
    go("no opening in 12 months before", s, "opened_after", MAIN, "not opened_prior_12m")
    go("match on department", s, "opened_after", DEP)
    go("known size only", s, "opened_after", MAIN, "size_code <> 'NN'")
    for n, codes in [("0 to 9 staff", "('00','01','02','03')"), ("10 to 49 staff", "('11','12')"), ("50+ staff", "('21','22','31','32','41','42','51','52','53')")]:
        go(n, s, "opened_after", MAIN, f"size_code in {codes}")
go("dated on publication", "contract_published", "opened_after", MAIN)
main = [r for r in runs if r["test"].startswith("MAIN")]
for r, p in zip(main, holm([r["p"] for r in main])): r["p_holm"] = p; print(r["signal"], "Holm p", p)
json.dump(runs, open("analysis/results.json", "w"), indent=1)
