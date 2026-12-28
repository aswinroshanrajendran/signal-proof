import os, sys, duckdb, pytest
sys.path.insert(0, os.path.dirname(__file__))
from lift import lift, holm

def world(seed, effect):
    c = duckdb.connect(); c.execute("set threads=1"); c.execute(f"select setseed({seed})")
    # signal companies are mostly in group 1, which opens 3 times more often: a naive comparison is wrong
    c.execute(f"""create table w as select i::varchar siren, g, s, random() < (case g when 1 then .06 else .02 end) * (case when s then {effect} else 1 end) y
        from (select i, g, random() < (case g when 1 then .2 else .02 end) s from (select i, (random() < .3)::int g from range(300000) x(i)))""")
    return c

@pytest.mark.parametrize("effect", [1.0, 1.5])
def test_finds_the_planted_effect_and_nothing_else(effect):
    inside = 0
    for n in range(20):
        r = lift(world(n / 20, effect), "select * from w where s", "select * from w where not s", "y", ["g"])
        inside += r["low"] <= effect <= r["high"]
    assert inside >= 17          # a 95% interval should contain the truth about 19 times in 20

def test_naive_comparison_would_be_wrong():
    c = world(.3, 1.0)
    a, b = c.execute("select avg(y::int) filter(s), avg(y::int) filter(not s) from w").fetchall()[0]
    assert a / b > 1.3

def test_holm():
    assert holm([.01, .04]) == [.02, .04]
