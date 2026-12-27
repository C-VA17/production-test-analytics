"""Recalculate key SQL results independently in pandas."""
import sqlite3
from pathlib import Path

import pandas as pd
import pytest

from generate_data import generate

SQL = Path(__file__).parents[1] / "sql"


@pytest.fixture(scope="module")
def con(tmp_path_factory):
    path = tmp_path_factory.mktemp("db") / "t.db"
    generate(path)
    return sqlite3.connect(path)


def query(con, name):
    return pd.read_sql((SQL / name).read_text(), con)


def test_yields(con):
    r = pd.read_sql("SELECT * FROM test_results", con)
    ok = r.groupby(["unit_id", "attempt"]).passed.min().unstack()
    got = query(con, "01_yield_summary.sql").iloc[0]
    assert got.first_pass_yield == pytest.approx(100 * (ok[1] == 1).mean(), abs=0.01)
    assert got.final_yield == pytest.approx(100 * ((ok[1] == 1) | (ok[2] == 1)).mean(), abs=0.01)


def test_pareto_reaches_100(con):
    assert query(con, "02_failure_pareto.sql").cumulative_pct.iloc[-1] == 100


def test_finds_bad_lot(con):
    assert query(con, "05_motor_lots.sql").motor_lot.iloc[0] == "M07"
