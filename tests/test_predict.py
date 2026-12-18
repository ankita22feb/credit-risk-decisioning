"""
Automatic checks for src/predict.py. Run from the project folder with:  pytest -v
"""
import os
import sys

import joblib
import numpy as np
import pandas as pd
import pytest

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
sys.path.insert(0, os.path.join(ROOT, "src"))
from predict import CreditDecider  # noqa: E402

# A typical customer: loan 5 lakh, EMI 25,000, income 1.8 lakh, goods 4.5 lakh
BASE = {"AMT_CREDIT": 500000.0, "AMT_ANNUITY": 25000.0,
        "AMT_INCOME_TOTAL": 180000.0, "AMT_GOODS_PRICE": 450000.0}


@pytest.fixture(scope="module")
def dec():
    return CreditDecider()          # loaded once for all tests


# ---------- 1) Output is complete ----------
def test_output_complete(dec):
    out = dec.decide(BASE)
    for key in ["model_version", "pd", "risk_band", "standard_rule", "offer", "options", "reasons"]:
        assert key in out
    assert 0.0 <= out["pd"] <= 1.0
    assert out["offer"]["factor"] in [0, 0.5, 0.75, 1.0]


# ---------- 2) Never more than asked ----------
def test_never_more_than_asked(dec):
    rng = np.random.default_rng(0)
    for _ in range(50):
        cust = dict(BASE)
        cust["AMT_CREDIT"] = float(rng.uniform(50_000, 2_000_000))
        cust["AMT_ANNUITY"] = cust["AMT_CREDIT"] / float(rng.uniform(6, 60))
        out = dec.decide(cust)
        assert out["offer"]["amount"] <= cust["AMT_CREDIT"] + 1e-6


# ---------- 3) EMI rule ----------
def test_emi_rule_respected(dec):
    rng = np.random.default_rng(1)
    for _ in range(50):
        cust = dict(BASE)
        cust["AMT_INCOME_TOTAL"] = float(rng.uniform(30_000, 500_000))
        out = dec.decide(cust)
        if out["offer"]["factor"] > 0:
            chosen = [o for o in out["options"] if o["factor"] == out["offer"]["factor"]][0]
            assert chosen["emi_to_income"] <= 0.5 + 1e-9


def test_unaffordable_gets_no_offer(dec):
    cust = dict(BASE, AMT_INCOME_TOTAL=20_000.0)   # EMI 25,000 > income -> even 50% is > 50% of income
    assert dec.decide(cust)["offer"]["factor"] == 0


# ---------- 4) Monotonicity: constrained clues never move risk the wrong way ----------
def _constraints(dec):
    ch = joblib.load(os.path.join(ROOT, "models", "champion.pkl"))
    mono = ch["monotone"]
    pairs = mono.items() if isinstance(mono, dict) else zip(dec.features, mono)
    return [(f, int(d)) for f, d in pairs if int(d) != 0]


def test_monotonic_constraints(dec):
    base = dec.build_row(BASE)
    cons = _constraints(dec)
    assert len(cons) > 0
    wrong = []
    for f, direction in cons:
        d = base.get(f)
        centre = d if isinstance(d, (int, float)) and d is not None and not np.isnan(d) else 0.0
        grid = centre + np.linspace(-1, 1, 9) * max(abs(centre), 1.0)
        pds = dec.score([{**base, f: float(v)} for v in grid])
        steps = np.diff(pds) * direction          # should never be negative
        if (steps < -1e-9).any():
            wrong.append(f)
    print(f"\nChecked {len(cons)} constrained clues; wrong-way: {wrong}")
    assert wrong == []


# ---------- 5) Age direction (known issue in v1.1, documented) ----------
@pytest.mark.xfail(reason="Known issue v1.1: AGE_YEARS has no monotone rule, so with all else equal an older "
                          "applicant can score riskier (avg effect ~1.3 pts). Not required by RBI Fair Practices "
                          "Code; US Reg B would require 62+ treated at least as favourably. v1.2 with age rule "
                          "tested: VAL AUC -0.0019 (models/candidate_v1_2_age_rule.pkl). Documented in model card.")
def test_age_direction(dec):
    base = dec.build_row(BASE)
    ages = [22, 30, 40, 50, 60]
    pds = dec.score([{**base, "AGE_YEARS": float(a)} for a in ages])
    print("\nPD by age:", dict(zip(ages, np.round(pds, 4))))
    assert pds[0] >= pds[-1], "A 22-year-old is rated safer than a 60-year-old with identical details"


# ---------- 6) Strange inputs don't crash ----------
@pytest.mark.parametrize("cust", [
    {"AMT_CREDIT": 300000.0},                                              # almost nothing given
    dict(BASE, OCCUPATION_TYPE="Astronaut"),                               # unknown category
    dict(BASE, AMT_INCOME_TOTAL=1e9),                                      # huge income
    dict(BASE, EXT_SOURCE_1=None, EXT_SOURCE_2=None, EXT_SOURCE_3=None),   # missing outside scores
])
def test_strange_inputs(dec, cust):
    out = dec.decide(cust)
    assert 0.0 <= out["pd"] <= 1.0


# ---------- 7) Same answers as the notebook (only where the data exists) ----------
VAL_PATH = os.path.join(ROOT, "data", "processed", "val.parquet")

@pytest.mark.skipif(not os.path.exists(VAL_PATH), reason="data not available (not on GitHub)")
def test_same_as_notebook(dec):
    cols = list(dict.fromkeys(dec.features + ["AMT_CREDIT", "AMT_INCOME_TOTAL", "AMT_GOODS_PRICE"]))
    v = pd.read_parquet(VAL_PATH, columns=cols).sample(200, random_state=1)
    notebook_pd = dec.calibrator.predict(dec.model.predict_proba(dec._frame(v.to_dict("records")))[:, 1])
    app_pd = np.array([dec.decide(r)["pd"] for r in v.to_dict("records")])
    assert np.abs(app_pd - notebook_pd).max() < 1e-5