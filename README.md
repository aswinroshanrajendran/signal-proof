# Signal Proof

Do two popular "buying signals" really come before a company grows? Tested on real French public data.

**Question:** after a company wins a public contract, or publishes a change of capital, is it more likely to open a new site in the next 6 months than similar companies without that signal?

Live page: https://aswinroshanrajendran.github.io/signal-proof/

## Result
| Signal | Opened a site within 6 months | Similar companies | Times more likely (95% interval) |
|---|---|---|---|
| Won a public contract | 1.0% | 0.8% | 1.2 (1.10 to 1.39) |
| Changed its capital | 1.2% | 0.6% | 1.9 (1.74 to 2.10) |
| Opened a site in the last 12 months | 6.3% | 1.7% | 3.6 (3.42 to 3.78) |

Contract winners were already opening slightly more sites before the contract. Openings around a capital change peak before the notice. Compared with companies that changed their management, the capital change result falls to 1.3. The third signal was found in a later, exploratory search.

This shows association, not cause, and says nothing about buying intent.

## Run it
    pip install -r requirements.txt
    bash get_data.sh
    dbt build --profiles-dir .
    python -m pytest analysis
    python analysis/fake_signals.py   # must find nothing
    python analysis/run.py            # method fixed before the result was seen
    python analysis/timing.py         # exploratory, written after the main result
    python analysis/patterns.py          # exploratory, found in one half and checked in the other
    python analysis/build_page.py         # writes docs/index.html

Data: DECP (decp.info), Sirene (Insee), BODACC (DILA), Licence Ouverte 2.0. Company data only, no names of people, no company list published. Built with Claude.
