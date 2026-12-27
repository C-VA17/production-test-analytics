# Production Test Analytics (SQL + Python)

**Yield has dropped on a test line. Is it the product, or the tester?** This project answers that with SQL on a simulated factory database of 18,000 units.

![Yield charts](images/yield.svg)

## Findings
| Question | Answer |
|---|---|
| Overall yield | 97.25% first-pass, 98.31% after one retest |
| Biggest failure | Airflow, 76.6% of first-pass test failures |
| Days 31-40 | Motor lot **M07** fails airflow 14.1% of the time; the lots before it fail 0.1-0.3% |
| Days 41-60 | Tester **T3** fails 8-10% of units; the other testers fail under 0.3% |
| Tester fault or real defect? | Retested on another tester, **93.4%** of T3 failures pass but only **13.7%** of M07 failures do |

**Action:** recalibrate T3 and retest the units it rejected. Quarantine lot M07 and raise it with the supplier. The two problems look the same on a yield chart but need opposite responses.

Chi-square tests support both findings (p < 0.001). Before the problems start, the testers show no significant difference (p = 0.21, though failures are few in that period).

## SQL used
CTEs, joins, window functions (running total, moving average, RANK), conditional aggregation and a self-join for retests. See [`sql/`](sql).

## Run it
```bash
pip install -r requirements.txt
python generate_data.py
python analyse.py
python -m pytest
```
The tests recalculate the yields in pandas to confirm that the SQL is right.

## Limits
- **The data is simulated and I put the two faults in on purpose**, so the aim is to show the method, not to discover something new. No employer data is used.
- The last query already knows which groups to compare. On a real line, queries 4 and 5 would find them first.

*Built with AI assistance (Claude).*
