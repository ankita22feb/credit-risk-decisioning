"""
streamlit_app.py - friendly demo page for the credit decision system.
Run from the project folder:   streamlit run streamlit_app.py
"""
import os
import sys

import pandas as pd
import streamlit as st

ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(ROOT, "src"))
from predict import CreditDecider, MIN_BEST_SCORE  # noqa: E402

st.set_page_config(page_title="Credit Decision Demo", page_icon="🏦", layout="wide")


@st.cache_resource
def load_decider():
    return CreditDecider()          # load the model once


dec = load_decider()

# ---------------- Friendly names ----------------
NAMES = {
    "EXT_SOURCE_1": "Outside credit score C", "EXT_SOURCE_2": "Outside credit score A",
    "EXT_SOURCE_3": "Outside credit score B", "EXT_MEAN": "Average outside score",
    "EXT_MIN": "Lowest outside score", "EXT_MAX": "Highest outside score",
    "EXT_STD": "Spread of outside scores", "EXT_N_MISSING": "Missing outside scores",
    "EXT_SCORES": "Outside credit scores",
    "AGE_YEARS": "Age", "EMPLOYED_YEARS": "Years in current job",
    "ANNUITY_TO_INCOME": "EMI ÷ income", "CREDIT_TO_INCOME": "Loan ÷ income",
    "CREDIT_TO_GOODS": "Loan ÷ goods price", "CREDIT_TERM_MONTHS": "Number of instalments",
    "AMT_CREDIT": "Loan amount", "AMT_ANNUITY": "Instalment (EMI)", "AMT_INCOME_TOTAL": "Income",
    "AMT_GOODS_PRICE": "Goods price",
    "INST_MAX_DAYS_LATE_6M": "Worst EMI delay (6 months)", "BUR_N_OPENED_12M": "New outside loans (12 months)",
    "PREV_N_REFUSED_12M": "Refused applications (12 months)", "CC_UTIL_MAX_6M": "Credit card usage (6 months)",
    "ORGANIZATION_TYPE": "Employer type", "OCCUPATION_TYPE": "Occupation",
    "NAME_EDUCATION_TYPE": "Education", "NAME_CONTRACT_TYPE": "Product", "NAME_INCOME_TYPE": "Income type",
}
DERIVED = {"ANNUITY_TO_INCOME", "CREDIT_TO_INCOME", "CREDIT_TO_GOODS", "CREDIT_TERM_MONTHS",
           "EXT_MEAN", "EXT_MIN", "EXT_MAX", "EXT_STD", "EXT_N_MISSING"}

# ---------------- Example customers ----------------
DEFAULTS = {"credit": 500_000, "n_inst": 20, "income": 180_000, "goods": 450_000, "product": "Cash loans",
            "age": 35, "employed": 6.0, "ext_a": 0.60, "ext_b": 0.50, "c_known": False, "ext_c": 0.50,
            "late": 0, "opened": 0, "refused": 0}
PRESETS = {
    "✅ Good customer": {},
    "⚠️ Smaller loan": {"n_inst": 15, "income": 60_000},
    "❌ Can't afford": {"n_inst": 9, "income": 50_000},
    "🔍 Manual review": {"credit": 1_320_000, "n_inst": 53, "income": 110_000, "age": 23, "employed": 0.0,
                         "ext_a": 0.0, "ext_b": 0.0},
    "📉 Risky history": {"age": 24, "employed": 1.0, "ext_a": 0.12, "ext_b": 0.12, "late": 35,
                          "opened": 4, "refused": 3},
}
for k, v in DEFAULTS.items():
    st.session_state.setdefault(k, v)


def nice_value(v):
    if v is None:
        return "missing"
    if isinstance(v, (int, float)):
        if abs(v) < 1:
            return f"{v:.3f}"
        return f"{v:,.2f}" if abs(v) < 10 else f"{v:,.0f}"
    return str(v)


def refer_text(r):
    name = NAMES.get(r["clue"], r["clue"])
    if r["clue"] == "EXT_SCORES":
        return f"{name}: all below {r['low']}, and the model saw almost no such customers"
    return (f"{name} = {nice_value(r['value'])} is outside the normal range of past customers "
            f"({nice_value(r['low'])} to {nice_value(r['high'])})")


def risk_bar(p):
    """Coloured bar from 0% to 40% risk with a marker at p."""
    pos = min(p / 0.40, 1.0) * 100
    st.markdown(f"""
<div style="margin:6px 0 2px 0;position:relative;height:16px;border-radius:8px;
     background:linear-gradient(90deg,#2e9e5b 0%,#2e9e5b 12.5%,#e3b505 12.5%,#e3b505 30%,
     #e07b39 30%,#e07b39 61.25%,#c0392b 61.25%,#c0392b 100%);">
  <div style="position:absolute;left:calc({pos:.1f}% - 3px);top:-5px;width:6px;height:26px;
       background:#1f2937;border-radius:3px;"></div>
</div>
<div style="display:flex;justify-content:space-between;font-size:12px;color:#6b7280;">
  <span>Low &lt;5%</span><span>Medium 5–12%</span><span>High 12–24.5%</span><span>Very high &gt;24.5%</span>
</div>""", unsafe_allow_html=True)


# ---------------- Header + examples ----------------
st.title("🏦 Credit Decision Demo")
st.caption("Risk of default, a responsible loan offer, and the reasons. Model pd-lgbm-mono-v1.1 · offer engine v1 · "
           "Home Credit dataset (Kaggle), amounts in dataset currency units. Demo only, not financial advice.")

st.markdown("**Try an example customer** (or fill in the form on the left):")
bcols = st.columns(len(PRESETS))
for col, (label, changes) in zip(bcols, PRESETS.items()):
    if col.button(label):
        for k, v in {**DEFAULTS, **changes}.items():
            st.session_state[k] = v
        st.session_state["run"] = True

# ---------------- Sidebar form ----------------
with st.sidebar.form("application"):
    st.header("Loan application")
    st.subheader("1. Loan request")
    credit = st.number_input("Loan amount asked", 10_000, 5_000_000, step=10_000, key="credit")
    n_inst = st.slider("Number of instalments", 6, 60, key="n_inst")
    income = st.number_input("Income (same period as one instalment)", 10_000, 10_000_000, step=10_000, key="income")
    goods = st.number_input("Price of goods bought (0 if cash loan)", 0, 5_000_000, step=10_000, key="goods")
    product = st.selectbox("Product", ["Cash loans", "Revolving loans"], key="product")

    st.subheader("2. Applicant")
    age = st.slider("Age", 18, 70, key="age")
    employed = st.slider("Years in current job", 0.0, 40.0, step=0.5, key="employed")

    st.subheader("3. Credit history")
    ext_a = st.slider("Outside credit score A (0 bad → 1 good)", 0.0, 1.0, step=0.01, key="ext_a")
    ext_b = st.slider("Outside credit score B (0 bad → 1 good)", 0.0, 1.0, step=0.01, key="ext_b")
    c_known = st.checkbox("Outside credit score C is known", key="c_known",
                          help="Missing for about half of past customers. Leave unticked if unknown.")
    ext_c = st.slider("Outside credit score C (0 bad → 1 good)", 0.0, 1.0, step=0.01, key="ext_c")
    late = st.number_input("Worst EMI delay, last 6 months (days)", 0, 365, key="late")
    opened = st.number_input("New outside loans, last 12 months", 0, 30, key="opened")
    refused = st.number_input("Refused applications, last 12 months", 0, 30, key="refused")

    submitted = st.form_submit_button("Get decision", type="primary")

run = submitted or st.session_state.pop("run", False)

# ---------------- Results ----------------
if not run:
    st.info("👈 Fill in the application on the left and click **Get decision**, "
            "or click one of the example customers above.")
else:
    emi = credit / n_inst
    cust = {"AMT_CREDIT": float(credit), "AMT_ANNUITY": float(emi), "AMT_INCOME_TOTAL": float(income),
            "NAME_CONTRACT_TYPE": product, "AGE_YEARS": float(age), "EMPLOYED_YEARS": float(employed),
            "EXT_SOURCE_2": ext_a, "EXT_SOURCE_3": ext_b,
            "EXT_SOURCE_1": ext_c if c_known else None,          # None = truly unknown (not a typical value)
            "INST_MAX_DAYS_LATE_6M": float(late),
            "BUR_N_OPENED_12M": float(opened), "PREV_N_REFUSED_12M": float(refused)}
    if goods > 0:
        cust["AMT_GOODS_PRICE"] = float(goods)
    out = dec.decide(cust)
    given = set(cust) | DERIVED
    f, amt = out["offer"]["factor"], out["offer"]["amount"]

    # --- Decision banner ---
    if out["final_decision"] == "refer":
        st.warning("### 🔍 Refer to manual review\nThis profile is unusual compared with past customers, so the "
                   "model's answer may not be reliable. A person should check it.\n\n"
                   + "\n".join(f"- {refer_text(r)}" for r in out["policy"]["reasons"]))
    elif f == 1:
        st.success(f"### ✅ Approved: full amount {amt:,.0f}")
    elif f > 0:
        st.warning(f"### ⚠️ Smaller loan offered: {int(f * 100)}% of the amount asked = {amt:,.0f}")
    else:
        st.error("### ❌ No offer")

    # --- Key numbers + risk bar ---
    full = out["options"][-1]
    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Risk of default", f"{out['pd']:.1%}", help="Probability the customer has payment difficulties")
    m2.metric("Risk band", out["risk_band"])
    e = full["emi_to_income"]
    m3.metric("EMI ÷ income (limit 50%)", "unknown" if e is None else f"{e:.1%}")
    m4.metric("Bank's margin", f"{out['margin_r_i']:.1%}")
    risk_bar(out["pd"])
    st.caption(f"EMI = loan ÷ instalments = {emi:,.0f}. Simple rule (approve if risk < 24.5%): "
               f"**{out['standard_rule']}**. The offer engine also checks affordability, profit and a "
               "portfolio loss limit." + (" The model's suggestion is shown for the reviewer only."
                                         if out["final_decision"] == "refer" else ""))

    if out["final_decision"] == "no offer":
        why = []
        if not any(o["emi_ok"] for o in out["options"]):
            why.append("the EMI would be above 50% of income even at half the amount")
        if not any(o["profitable"] for o in out["options"]):
            why.append("the expected loss is bigger than the expected interest at every amount")
        if not why:
            why.append("the expected loss is too high for the bank's portfolio loss limit")
        st.info("**Why no offer:** " + "; ".join(why) + ".")

    # --- Reasons + options side by side ---
    left, right = st.columns([1, 1.3])
    with left:
        st.subheader("Why this risk?")
        st.markdown("**⬆️ Raises risk**")
        for r in out["reasons"]["raises_risk"]:
            tag = "" if r["clue"] in given else " *(typical value)*"
            st.markdown(f"- {NAMES.get(r['clue'], r['clue'])}: **{nice_value(r['value'])}**{tag}")
        st.markdown("**⬇️ Lowers risk**")
        for r in out["reasons"]["lowers_risk"]:
            tag = "" if r["clue"] in given else " *(typical value)*"
            st.markdown(f"- {NAMES.get(r['clue'], r['clue'])}: **{nice_value(r['value'])}**{tag}")
    with right:
        st.subheader("Options the engine checked")
        rows = [{"Option": f"{int(o['factor'] * 100)}%", "Amount": f"{o['amount']:,.0f}",
                 "Risk": f"{o['pd']:.1%}",
                 "EMI ÷ income": "unknown" if o["emi_to_income"] is None else f"{o['emi_to_income']:.1%}",
                 "Affordable": "✅" if o["emi_ok"] else "❌", "Profitable": "✅" if o["profitable"] else "❌",
                 "Chosen": "⭐" if (o["factor"] == f and out["final_decision"] != "refer") else ""}
                for o in out["options"]]
        st.dataframe(pd.DataFrame(rows), hide_index=True, width="stretch")
        st.caption("A bigger loan earns more interest but also raises risk and expected loss. The engine "
                   "picks the option with the best profit after counting the loss.")

st.divider()
with st.expander("How this works & limitations"):
    st.markdown(
        "- **Risk model:** monotonic LightGBM, calibrated (test AUC 0.783; predicted % match actual %).\n"
        "- **Offer engine:** tries 50%, 75% and 100% of the amount asked (never more), keeps only options "
        "with EMI ≤ 50% of income that are profitable, and weighs expected loss against a portfolio loss limit.\n"
        "- **Manual review:** if any input is outside the range of 99.8% of past customers, or all outside "
        f"scores are below {MIN_BEST_SCORE}, the application goes to a person (2.6% of validation customers; "
        "they default about twice as often). The model learned only from customers Home Credit had already "
        "approved, so it is unreliable for very unusual profiles. Unusual *combinations* of normal values "
        "are not caught.\n"
        "- **Typical values:** clues not on the form use typical values from the training data "
        "(marked *typical value* in the reasons).\n"
        "- **Limits:** Kaggle data (not Indian, currency unspecified); interest margin and loss-if-default "
        "are estimates; demo only, not financial advice.")