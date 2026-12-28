"""Builds docs/index.html. Every figure comes from the result files, none is typed by hand in the charts."""
import json
R = json.load(open("analysis/results.json")); P = json.load(open("analysis/patterns.json")); T = json.load(open("analysis/timing.json"))
def res(sig, test): return next(r for r in R if r["signal"] == sig and r["test"] == test)
def pat(test, half="all"): return next(r for r in P if r["test"] == test and r["half"] == half)
def d(r): return {k: round(r[k], 4) for k in ("rate_signal", "rate_similar", "ratio", "low", "high")} | {"n": r["matched"]}
opened = "opened a site in the last 12 months"
data = {"contract": d(res("contract", "MAIN opened a site")), "capital": d(res("capital_change", "MAIN opened a site")), "opened": d(pat(opened)),
        "active": d(pat("capital change vs companies with management change")),
        "t_contract": [r[5] for r in T["contract"]], "t_capital": [r[5] for r in T["capital_change"]]}
html = open("analysis/page_template.html").read().replace("/*DATA*/null", json.dumps(data))
open("docs/index.html", "w").write(html); print(json.dumps(data, indent=1))
