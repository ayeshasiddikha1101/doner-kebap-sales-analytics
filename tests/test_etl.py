import sqlite3
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
import etl
import generate_data as gen

OUTLETS = pd.DataFrame({"outlet_id": [1], "outlet": ["Mitte"], "city": ["Stuttgart"]})
PRODUCTS = pd.DataFrame({"product_id": [1]})


def row(**changes):
    base = dict(order_id=1, order_time="2025-01-01 12:00", outlet="Mitte", product_id=1,
                quantity=1, unit_price=7.5, payment_type="Card")
    return {**base, **changes}


def test_names_and_missing_payment_are_fixed():
    raw = pd.DataFrame([row(outlet=" MITTE", payment_type=None)])
    clean, rejected = etl.clean_sales(raw, OUTLETS, PRODUCTS)
    assert clean.iloc[0]["outlet"] == "Mitte"
    assert clean.iloc[0]["payment_type"] == "Unknown"
    assert rejected.empty


@pytest.mark.parametrize("change,reason", [
    ({"quantity": -1}, "quantity not positive"), ({"outlet": "Berlin"}, "unknown outlet"),
    ({"product_id": 99}, "unknown product"), ({"order_time": "??"}, "invalid time")])
def test_bad_rows_are_rejected_with_reason(change, reason):
    clean, rejected = etl.clean_sales(pd.DataFrame([row(**change)]), OUTLETS, PRODUCTS)
    assert clean.empty and rejected.iloc[0]["reason"] == reason


def test_full_run_matches_source(tmp_path, monkeypatch):
    monkeypatch.setattr(gen, "RAW", tmp_path)
    make = gen.make_sales
    monkeypatch.setattr(gen, "make_sales", lambda rng: make(rng, "2025-01-01", "2025-01-31"))
    gen.main(seed=1)
    stats = etl.run(tmp_path, tmp_path / "t.db", tmp_path / "out")
    assert stats["raw"] == stats["loaded"] + stats["rejected"] + stats["duplicates"]
    assert stats["rejected"] > 0 and stats["duplicates"] > 0
    con = sqlite3.connect(tmp_path / "t.db")
    total = con.execute("SELECT SUM(revenue) FROM fact_sales").fetchone()[0]
    by_outlet = con.execute("SELECT SUM(revenue) FROM v_outlet_kpis").fetchone()[0]
    con.close()
    assert np.isclose(total, by_outlet)
