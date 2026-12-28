"""Exploratory, written AFTER the main result: when do the openings happen around the signal?"""
import duckdb, json, os, sys
sys.path.insert(0, os.path.dirname(__file__))
from lift import lift, MAIN
c = duckdb.connect("signal_proof.duckdb"); c.execute("set memory_limit='5GB'")
NOPRIOR = [k if k != "sites_band" else "sites_band_before" for k in MAIN if k != "opened_prior_12m"]
c.execute("create or replace temp table ro as select siren, opened_on from int_openings where opening_type='real_opening'")
out = {}
for s, f in [("contract", "had_contract"), ("capital_change", "had_capital_change")]:
    S = f"select * from mart_signal_companies where signal='{s}'"; C = f"select * from mart_comparison_companies where not {f}"
    k = ", ".join(NOPRIOR)
    c.execute(f"""create or replace temp table cells as with a as (select {k}, count(*) nt from ({S}) group by all), b as (select {k}, count(*) nc from ({C}) group by all)
        select * from a join b using ({k}) where nc >= 5""")
    curve = c.execute(f"""with off as (select unnest(range(-6, 6)) k),
      t as (select o.k, count(distinct x.siren) n from ({S}) x join cells using ({k}) join ro on ro.siren=x.siren join off o on ro.opened_on > x.at_date + to_months(o.k::int) and ro.opened_on <= x.at_date + to_months(o.k::int + 1) group by 1),
      w as (select o.k, sum(nt / nc) n from (select distinct x.siren, x.at_date, o.k, nt, nc from ({C}) x join cells using ({k}) join ro on ro.siren=x.siren join off o on ro.opened_on > x.at_date + to_months(o.k::int) and ro.opened_on <= x.at_date + to_months(o.k::int + 1)) join off o using (k) group by 1),
      m as (select sum(nt) m from cells) select k, t.n, round(w.n,1), round(100*t.n/m,3), round(100*w.n/m,3), round(t.n/w.n,2) from t join w using(k), m order by k""").fetchall()
    print(s); [print("  month", *r) for r in curve]; out[s] = curve
    def add(q): return f"select q.*, exists(select 1 from ro where ro.siren=q.siren and ro.opened_on > q.at_date + interval 1 month and ro.opened_on <= q.at_date + interval 6 month) late from ({q}) q"
    for name, extra in [("months 2 to 6", "true"), ("months 2 to 6, no opening in 12 months before", "not opened_prior_12m"), ("same, known size", "not opened_prior_12m and size_code <> 'NN'")]:
        r = lift(c, add(S) + f" where {extra}", add(C) + f" where {extra}", "late", MAIN); r["name"] = name
        print(f"  {name}: {r['rate_signal']:.2f}% vs {r['rate_similar']:.2f}% x{r['ratio']:.2f} [{r['low']:.2f}, {r['high']:.2f}]"); out[s + " " + name] = r
json.dump(out, open("analysis/timing.json", "w"), indent=1, default=str)
