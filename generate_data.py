"""Create a simulated end-of-line test database with two hidden problems.

1. Tester T3 reads airflow low from day 40 (good units fail: a tester fault).
2. Motor lot M07 really has weak airflow (bad units fail: a material fault).
"""
import sqlite3
from pathlib import Path

import numpy as np
import pandas as pd

SPEC = {"airflow": (95, 125), "noise": (40, 62), "power": (36, 44)}
TRUE = {"airflow": (110, 5), "noise": (52, 3.6), "power": (40, 1.35)}   # mean, sd
READ_SD = {"airflow": 1.0, "noise": 0.6, "power": 0.2}                  # tester repeatability
DAYS, UNITS_PER_DAY = 60, 300
DRIFT_DAY, DRIFT = 40, -8.0
BAD_LOT, BAD_LOT_EFFECT = "M07", -9.0


def generate(path="factory.db", seed=11):
    rng = np.random.default_rng(seed)
    n = DAYS * UNITS_PER_DAY
    day = np.repeat(np.arange(1, DAYS + 1), UNITS_PER_DAY)
    # Two motor lots are in use at any time; lots change every 10 days
    lot = np.array([f"M{2 * ((d - 1) // 10) + 1 + k:02d}" for d, k in zip(day, rng.integers(0, 2, n))])
    units = pd.DataFrame({"unit_id": np.arange(1, n + 1), "build_day": day, "motor_lot": lot})
    true = {t: rng.normal(m, s, n) for t, (m, s) in TRUE.items()}
    true["airflow"] += np.where(lot == BAD_LOT, BAD_LOT_EFFECT, 0)

    rows, todo = [], np.arange(n)
    for attempt in (1, 2):                          # failed units get one retest
        station = rng.integers(1, 5, len(todo))
        failed = np.zeros(len(todo), dtype=bool)
        for t, (lsl, usl) in SPEC.items():
            value = true[t][todo] + rng.normal(0, READ_SD[t], len(todo))
            if t == "airflow":
                value += np.where((station == 3) & (day[todo] >= DRIFT_DAY), DRIFT, 0)
            value = value.round(2)
            ok = (value >= lsl) & (value <= usl)
            failed |= ~ok
            rows.append(pd.DataFrame({"unit_id": todo + 1, "attempt": attempt,
                                      "station": [f"T{s}" for s in station], "test_name": t,
                                      "value": value, "passed": ok.astype(int)}))
        todo = todo[failed]
    Path(path).unlink(missing_ok=True)
    con = sqlite3.connect(path)
    units.to_sql("units", con, index=False)
    pd.concat(rows).to_sql("test_results", con, index=False)
    pd.DataFrame([(t, *v) for t, v in SPEC.items()], columns=["test_name", "lsl", "usl"]).to_sql("specs", con, index=False)
    con.execute("CREATE INDEX idx_results ON test_results(unit_id, attempt)")
    con.commit(); con.close()


if __name__ == "__main__":
    generate(); print("Created factory.db")
