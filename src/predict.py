"""
predict.py - the whole credit decision for ONE customer.
Used by the tests, the API and the demo app, so all of them give the same answers as the notebooks.

Input : dict with a customer's details (any of the model's clues + the loan request).
Output: risk %, standard decision, responsible offer (offer engine v1), policy checks, final decision, reasons.
Clues that are not given are filled with typical values from the training data.
"""
import json
import math
import os

import joblib
import numpy as np
import pandas as pd

MODEL_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "models")
MIN_BEST_SCORE = 0.10                    # every given outside score below this -> manual review
SKIP_RANGE = {"ANNUITY_TO_INCOME"}       # affordability already decided by the EMI <= 50% rule


def _has(x):
    """True if x is a real number (not None / NaN)."""
    return x is not None and not (isinstance(x, float) and np.isnan(x))


def _clean(x):
    """Make numbers JSON-friendly (numpy -> plain Python, NaN -> None)."""
    if isinstance(x, (np.floating, float)):
        return None if np.isnan(x) else round(float(x), 6)
    if isinstance(x, np.integer):
        return int(x)
    return x


class CreditDecider:
    # ---------- 1) load everything once ----------
    def __init__(self, model_dir=MODEL_DIR):
        ch = joblib.load(os.path.join(model_dir, "champion.pkl"))
        self.model, self.calibrator = ch["model"], ch["calibrator"]
        self.features, self.cat_cols = ch["features"], ch["cat_cols"]
        self.categories = ch["train_categories"]
        load = lambda name: json.load(open(os.path.join(model_dir, name)))
        self.defaults = load("feature_defaults.json")
        self.margin = load("margin_table.json")
        self.cfg = load("deploy_config.json")
        rng_path = os.path.join(model_dir, "input_ranges.json")
        self.ranges = json.load(open(rng_path)) if os.path.exists(rng_path) else {}

    # ---------- 2) customer details -> one complete row ----------
    def build_row(self, customer):
        row = {c: self.defaults.get(c) for c in self.features}
        row.update(customer)
        inc, cred = row.get("AMT_INCOME_TOTAL"), row.get("AMT_CREDIT")
        ann, goods = row.get("AMT_ANNUITY"), row.get("AMT_GOODS_PRICE")
        if _has(inc) and inc > 0 and _has(ann):
            row["ANNUITY_TO_INCOME"] = ann / inc
        if _has(inc) and inc > 0 and _has(cred):
            row["CREDIT_TO_INCOME"] = cred / inc
        if _has(goods) and goods > 0 and _has(cred):
            row["CREDIT_TO_GOODS"] = cred / goods
        if _has(ann) and ann > 0 and _has(cred):
            row["CREDIT_TERM_MONTHS"] = cred / ann
        # outside-score combos, always recalculated from the three scores (formulas checked: diff 0)
        ext = pd.Series([row.get("EXT_SOURCE_1"), row.get("EXT_SOURCE_2"), row.get("EXT_SOURCE_3")], dtype=float)
        row["EXT_MEAN"], row["EXT_MIN"], row["EXT_MAX"] = ext.mean(), ext.min(), ext.max()
        row["EXT_STD"], row["EXT_N_MISSING"] = ext.std(), float(ext.isna().sum())
        return row

    def _frame(self, rows):
        X = pd.DataFrame(rows).reindex(columns=self.features)
        for c in self.features:
            if c in self.cat_cols:
                s = X[c].astype(object).where(X[c].notna(), np.nan).astype(str)
                s = s.where(s.isin(self.categories[c]))          # unknown category -> missing
                X[c] = pd.Categorical(s, categories=self.categories[c])
            else:
                X[c] = pd.to_numeric(X[c], errors="coerce")
        return X

    # ---------- 3) calibrated risk % ----------
    def score(self, rows):
        X = self._frame(rows)
        return self.calibrator.predict(self.model.predict_proba(X)[:, 1])

    def margin_for(self, term):
        gross = np.interp(term, self.margin["ratio"], self.margin["interest"]) if _has(term) else np.nan
        if not _has(gross):
            gross = self.cfg["gross_fill"]
        return self.cfg["keep_share"] * gross

    @staticmethod
    def risk_band(p):
        return "Low" if p < 0.05 else "Medium" if p < 0.12 else "High" if p < 0.245 else "Very high"

    # ---------- 4) policy: unusual profiles go to a human ----------
    def policy_checks(self, customer):
        """Uses only what the customer actually gave (never typical values)."""
        reasons = []
        scores = [customer.get(k) for k in ("EXT_SOURCE_1", "EXT_SOURCE_2", "EXT_SOURCE_3")
                  if _has(customer.get(k))]
        if scores and max(scores) < MIN_BEST_SCORE:
            reasons.append({"clue": "EXT_SCORES", "value": max(scores), "low": MIN_BEST_SCORE, "high": None,
                            "text": f"all given outside credit scores are below {MIN_BEST_SCORE}"})
        vals = {k: v for k, v in customer.items() if _has(v) and not isinstance(v, str)}
        cred, inc, ann, goods = (customer.get(k) for k in
                                 ["AMT_CREDIT", "AMT_INCOME_TOTAL", "AMT_ANNUITY", "AMT_GOODS_PRICE"])
        if _has(cred) and _has(ann) and ann > 0:
            vals["CREDIT_TERM_MONTHS"] = cred / ann
        if _has(cred) and _has(goods) and goods > 0:
            vals["CREDIT_TO_GOODS"] = cred / goods
        if _has(cred) and _has(inc) and inc > 0:
            vals["CREDIT_TO_INCOME"] = cred / inc
        for k, (lo, hi) in self.ranges.items():
            if k in SKIP_RANGE:
                continue
            v = vals.get(k)
            if _has(v) and (v < lo or v > hi):
                reasons.append({"clue": k, "value": _clean(float(v)), "low": lo, "high": hi,
                                "text": f"{k} = {v:,.2f} is outside the range of 99.8% of past customers "
                                        f"({lo:,.2f} to {hi:,.2f})"})
        return reasons

    # ---------- 5) offer engine v1 + final decision ----------
    def decide(self, customer):
        cfg = self.cfg
        base = self.build_row(customer)
        rows = []
        for f in cfg["factors"]:                       # same customer at 50% / 75% / 100% of the loan
            r = dict(base)
            for c in cfg["scale_cols"]:
                if _has(r.get(c)):
                    r[c] = r[c] * f
            rows.append(r)
        P = self.score(rows)

        amt = float(base["AMT_CREDIT"])
        r_i = self.margin_for(base.get("CREDIT_TERM_MONTHS"))
        emi_share = base.get("ANNUITY_TO_INCOME")
        options, best = [], None
        for f, p in zip(cfg["factors"], P):
            ep = cfg["acceptance"] * f * amt * ((1 - p) * r_i - p * cfg["lgd"])     # expected profit
            el = cfg["acceptance"] * f * amt * p * cfg["lgd"]                       # expected loss
            emi_ok = _has(emi_share) and emi_share * f <= cfg["emi_max"]
            value = ep - cfg["price_of_risk"] * el
            opt = {"factor": f, "amount": math.floor(f * amt * 100) / 100,          # round DOWN: never more than asked
                   "pd": _clean(p),
                   "expected_profit": _clean(ep), "expected_loss": _clean(el),
                   "emi_to_income": _clean(emi_share * f) if _has(emi_share) else None,
                   "emi_ok": bool(emi_ok), "profitable": bool(ep > 0)}
            options.append(opt)
            if emi_ok and ep > 0 and value > 0 and (best is None or value > best[1]):
                best = (opt, value)

        offer = ({"factor": best[0]["factor"], "amount": best[0]["amount"],
                  "expected_profit": best[0]["expected_profit"]} if best else
                 {"factor": 0, "amount": 0, "expected_profit": 0})
        refer = self.policy_checks(customer)
        final = "refer" if refer else ("offer" if offer["factor"] > 0 else "no offer")

        pd_full = float(P[-1])
        return {
            "model_version": cfg["model_version"],
            "engine_version": cfg["engine_version"],
            "final_decision": final,
            "policy": {"refer_to_manual_review": bool(refer), "reasons": refer},
            "pd": _clean(pd_full),
            "risk_band": self.risk_band(pd_full),
            "standard_rule": "approve" if pd_full < cfg["standard_cutoff"] else "decline",
            "offer": offer,
            "margin_r_i": _clean(r_i),
            "options": options,
            "reasons": self.reasons(rows[-1]),
        }

    # ---------- 6) top reasons (SHAP values from LightGBM) ----------
    def reasons(self, row, n=3):
        X = self._frame([row])
        contrib = self.model.predict(X, pred_contrib=True)[0][:-1]   # last value = baseline
        s = pd.Series(contrib, index=self.features)
        up = s[s > 0].sort_values(ascending=False).head(n)
        down = s[s < 0].sort_values().head(n)
        fmt = lambda part: [{"clue": k, "value": _clean(row.get(k)), "effect": _clean(v)} for k, v in part.items()]
        return {"raises_risk": fmt(up), "lowers_risk": fmt(down)}