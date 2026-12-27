"""Run every SQL query, test the findings statistically and draw the charts."""
import sqlite3
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
plt.rcParams.update({"svg.fonttype": "none", "svg.hashsalt": "x", "font.family": "sans-serif", "font.sans-serif": ["Arial", "DejaVu Sans"]})
import pandas as pd
from scipy.stats import chi2_contingency

con = sqlite3.connect("factory.db")
out = {p.stem: pd.read_sql(p.read_text(), con) for p in sorted(Path("sql").glob("*.sql"))}
for name, df in out.items():
    print(f"\n== {name}\n{df.head(24).to_string(index=False)}")

first = pd.read_sql("""SELECT u.*, r.station, r.passed FROM test_results r JOIN units u USING (unit_id)
                       WHERE attempt = 1 AND test_name = 'airflow'""", con)
print("\n== Chi-square tests")
for label, data, col in [
    ("Tester vs result, days 41-60", first[first.build_day > 40], "station"),
    ("Tester vs result, days 1-30", first[first.build_day <= 30], "station"),
    ("Motor lot vs result, days 31-39", first[first.build_day.between(31, 39)], "motor_lot")]:
    chi2, p, dof, _ = chi2_contingency(pd.crosstab(data[col], data.passed))
    print(f"{label}: chi2 = {chi2:.1f}, dof = {dof}, p = {p:.2g}")

d = out["03_daily_yield"]
fig, ax = plt.subplots(1, 2, figsize=(12, 4.5))
ax[0].plot(d.build_day, d.fpy, color="#b9c9d6", lw=1, label="Daily")
ax[0].plot(d.build_day, d.fpy_7day, color="#2a5d84", lw=2.2, label="7-day average")
ax[0].set_title("First-pass yield", loc="left"); ax[0].set(xlabel="Build day", ylabel="%"); ax[0].legend(frameon=False)
s = out["04_station_by_period"].pivot(index="period", columns="station", values="fail_pct")
for c in s:
    ax[1].plot(s.index, s[c], "-o", ms=4, label=c, color="#c8432b" if c == "T3" else "#9aa7b1")
ax[1].set_title("Airflow failures by tester (T3 in red)", loc="left"); ax[1].set(xlabel="10-day period", ylabel="% failed")
for a in ax: a.spines[["top", "right"]].set_visible(False)
fig.tight_layout(); fig.savefig("images/yield.svg")
