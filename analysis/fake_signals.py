"""Same calculation with random fake signals, given to companies that look like contract winners. Must give about 1."""
import duckdb, sys, os
sys.path.insert(0, os.path.dirname(__file__))
from lift import lift, MAIN
c = duckdb.connect("signal_proof.duckdb"); c.execute("set memory_limit='5GB'"); c.execute("attach ':memory:' as x")
C = "select * from mart_comparison_companies where not had_contract"
k = ", ".join(MAIN)
for s in range(6):
    c.execute(f"""create or replace temp table fake as with q as (select {k}, count(*) w from mart_signal_companies where signal='contract' group by all),
      r as (select m.*, w, row_number() over (partition by {', '.join('m.'+x for x in MAIN)} order by hash(m.siren || '{s}')) rn from ({C}) m join q using ({k}))
      select * from r where rn <= w""")
    for y in ["opened_after", "more_sites_after"]:
        r = lift(c, "select * from fake", C, y, MAIN)
        print(s, y, {a: round(b, 3) for a, b in r.items()})
