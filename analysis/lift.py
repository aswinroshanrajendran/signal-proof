"""Matched comparison: opening rate after a signal vs similar companies without it."""
import math

MAIN = ["month", "sector", "size_code", "sites_band", "region", "opened_prior_12m"]
MIN_COMPARISON = 5

def p_value(z):
    return math.erfc(abs(z) / math.sqrt(2))

def lift(con, signal_rows, comparison_rows, outcome, keys):
    """signal_rows / comparison_rows: SQL that returns siren, the keys and the outcome.
    95% interval: influence function of the log ratio, summed per company (clustered)."""
    k = ", ".join(keys)
    con.execute(f"create or replace temp table t as select siren, {k}, ({outcome})::int y from ({signal_rows})")
    con.execute(f"""create or replace temp table cells as
        with a as (select {k}, count(*) nt from t group by all),
             b as (select {k}, count(*) nc, avg(({outcome})::int) r from ({comparison_rows}) group by all)
        select a.*, nc, r from a join b using ({k}) where nc >= {MIN_COMPARISON}""")
    total = con.execute("select count(*) from t").fetchall()[0][0]
    m, p1 = con.execute(f"select count(*), avg(y) from t join cells using ({k})").fetchall()[0]
    p0, nc = con.execute("select sum(nt * r) / sum(nt), sum(nc) from cells").fetchall()[0]
    P1, P0, M = (f"({float(v)!r}::double)" for v in (p1, p0, m))   # doubles, or DuckDB overflows on decimals
    var = con.execute(f"""with i as (
          select siren, (y - {P1}) / ({M} * {P1}) - (r - {P0}) / ({M} * {P0}) v from t join cells using ({k})
          union all
          select siren, - nt * (({outcome})::int - r) / (nc * {M} * {P0}) from ({comparison_rows}) join cells using ({k}))
        select sum(s * s) from (select sum(v) s from i group by siren)""").fetchall()[0][0]
    ratio, se = p1 / p0, math.sqrt(var)
    return dict(companies=total, matched=m, comparison_rows=nc, rate_signal=100 * p1, rate_similar=100 * p0,
                ratio=ratio, low=ratio * math.exp(-1.96 * se), high=ratio * math.exp(1.96 * se), p=p_value(math.log(ratio) / se))

def holm(ps):
    order, out, worst = sorted(range(len(ps)), key=lambda i: ps[i]), [0] * len(ps), 0
    for rank, i in enumerate(order):
        worst = max(worst, min(1, ps[i] * (len(ps) - rank))); out[i] = worst
    return out
