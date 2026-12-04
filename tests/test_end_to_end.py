import json, hashlib
from pathlib import Path
from bondpricer.__main__ import load, price_sample, ROOT

def test_sample_run_deterministic_and_roundtrips():
    doc, cal, bonds = load(ROOT / "data" / "sample_bonds.json")
    a, b = price_sample(doc, cal, bonds), price_sample(doc, cal, bonds)
    assert json.dumps(a) == json.dumps(b)
    for row, (rec, _) in zip(a, bonds):
        assert abs(row["clean"] - rec["clean_price"]) < 1e-5     # input price reproduced from solved yield
        assert abs(row["dirty"] - row["clean"] - row["accrued"]) < 1e-5
        assert row["mod_dur"] > 0 and row["convexity"] > 0 and row["dv01"] > 0


def test_demand_orders_in_data_file_are_elastic():
    from bondpricer.__main__ import data_elasticity
    doc, _, _ = load(ROOT / "data" / "sample_bonds.json")
    el = data_elasticity(doc)
    assert el["est_e"] < 0 and el["r2"] > 0.9
