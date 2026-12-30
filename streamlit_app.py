"""
streamlit_app.py - demo page for the Credit Risk Decisioning System.
Run from the project folder:   streamlit run streamlit_app.py
"""
import html
import os
import sys

import streamlit as st

ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(ROOT, "src"))
from predict import CreditDecider, MIN_BEST_SCORE  # noqa: E402

st.set_page_config(page_title="Credit Risk Decisioning", page_icon=":material/account_balance:",
                   layout="wide", initial_sidebar_state="collapsed")


@st.cache_resource
def load_decider():
    return CreditDecider()          # load the model once


dec = load_decider()

# ---------------------------------------------------------------- styling
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');
html, body, .stApp, button, input, textarea, select, label, p, li, div {
  font-family: 'Inter', system-ui, -apple-system, 'Segoe UI', sans-serif; }
#MainMenu, footer, [data-testid="stToolbar"] {visibility: hidden;}
header[data-testid="stHeader"] {background: transparent;}
.block-container {padding-top: 2.2rem; padding-bottom: 3rem; max-width: 1080px;}
[data-testid="collapsedControl"], section[data-testid="stSidebar"] {display: none;}
.hint {font-size: 0.74rem; color: #64748b; margin-top: -10px; margin-bottom: 8px;}
.ex-t {font-size: 0.9rem; font-weight: 600; color: #0f172a;}
.ex-d {font-size: 0.78rem; color: #64748b; line-height: 1.45; min-height: 4.4em; margin: 2px 0 8px 0;}
.stepnum {display:inline-block; width:22px; height:22px; border-radius:50%; background:#1d4ed8; color:#fff; font-size:0.75rem; font-weight:700; text-align:center; line-height:22px; margin-right:8px;}
div[data-testid="stForm"] {background:#fff; border:1px solid #e5e7eb; border-radius:10px; padding:18px 20px;}
section[data-testid="stSidebar"] {background: #ffffff; border-right: 1px solid #e5e7eb;}
section[data-testid="stSidebar"] .block-container {padding-top: 1.2rem;}
section[data-testid="stSidebar"] label p {font-size: 0.82rem; color: #334155; font-weight: 500;}
.side-title {font-size: 1.02rem; font-weight: 700; color: #0f172a; margin: 0 0 2px 0;}
.side-sub {font-size: 0.8rem !important; color: #64748b; margin: 0 0 6px 0; line-height:1.4;}
.side-sec {font-size: 0.7rem; letter-spacing: .09em; text-transform: uppercase; color: #64748b;
  font-weight: 700; margin: 18px 0 2px 0; padding-top: 12px; border-top: 1px solid #eef0f3;}
.top {display: flex; justify-content: space-between; align-items: flex-end; gap: 16px;
  padding-bottom: 14px; border-bottom: 1px solid #e5e7eb; margin-bottom: 18px;}
.top h1 {font-size: 1.55rem; font-weight: 700; color: #0f172a; margin: 0; padding: 0; letter-spacing: -0.015em;}
.top .sub {color: #475569; font-size: 0.9rem; margin-top: 4px;}
.chips span {display: inline-block; border: 1px solid #e2e8f0; background: #fff; border-radius: 6px;
  padding: 3px 9px; font-size: 0.74rem; color: #334155; margin-right: 6px; white-space: nowrap;}
.lbl {font-size: 0.72rem; letter-spacing: .08em; text-transform: uppercase; color: #64748b; font-weight: 700;}
.card {overflow-x: auto; background: #fff; border: 1px solid #e5e7eb; border-radius: 10px; padding: 16px 18px;}
.decision {border-left: 5px solid var(--c); padding: 16px 20px;}
.decision .title {font-size: 1.4rem; font-weight: 700; color: var(--c); margin-top: 3px;}
.decision .desc {color: #334155; font-size: 0.9rem; margin-top: 5px; line-height: 1.5;}
.kpis {display: grid; grid-template-columns: repeat(4, 1fr); gap: 12px; margin-top: 14px;}
.kpi, .card.gaugecard {overflow: visible;}
.kpi .v {font-size: 1.45rem; font-weight: 700; color: #0f172a; margin-top: 6px; letter-spacing: -0.01em;}
.kpi .s {font-size: 0.78rem; color: #64748b; margin-top: 2px;}
.sec {font-size: 0.74rem; letter-spacing: .09em; text-transform: uppercase; color: #475569;
  font-weight: 700; margin: 26px 0 10px 0;}
.gauge {position: relative; height: 10px; border-radius: 5px; margin: 10px 0 6px 0;
  background: linear-gradient(90deg, #16a34a 0 12.5%, #ca8a04 12.5% 30%, #ea580c 30% 61.25%, #b91c1c 61.25% 100%);}
.gauge .mk {position: absolute; top: -6px; width: 4px; height: 22px; background: #0f172a; border-radius: 2px;}
.gticks {position: relative; height: 16px; font-size: 0.72rem; color: #64748b;}
.gticks span {position: absolute; transform: translateX(-50%);}
.drv {display: grid; grid-template-columns: 1.2fr 0.8fr 1.4fr; align-items: center; gap: 10px;
  padding: 7px 0; border-bottom: 1px solid #f1f5f9; font-size: 0.86rem; color: #0f172a;}
.drv:last-child {border-bottom: none;}
.drv .val {color: #475569; text-align: right; font-variant-numeric: tabular-nums;}
.bar {height: 8px; border-radius: 4px;}
.up {background: #ea580c;} .down {background: #16a34a;}
.tip {display:inline-block; position:relative; width:15px; height:15px; border-radius:50%;
  border:1px solid #cbd5e1; color:#64748b; font-size:0.62rem; line-height:13px; text-align:center;
  margin-left:5px; cursor:help; text-transform:none; letter-spacing:0; font-weight:600; vertical-align:1px;}
.tip:hover::after {content:attr(data-tip); position:absolute; left:-10px; bottom:22px;
  width:230px; background:#0f172a; color:#f8fafc; font-size:0.75rem; font-weight:400; line-height:1.45;
  padding:8px 10px; border-radius:6px; z-index:50; text-align:left; white-space:normal;}
.how {display:grid; grid-template-columns:repeat(4,1fr); gap:0; background:#fff; border:1px solid #e5e7eb;
  border-radius:10px; margin:0 0 6px 0;}
.how div {padding:12px 16px; border-right:1px solid #eef0f3;}
.how div:last-child {border-right:none;}
.how b {display:block; font-size:0.84rem; color:#0f172a; margin-bottom:2px;}
.how span {font-size:0.76rem; color:#64748b; line-height:1.45;}
.how i {font-style:normal; color:#1d4ed8; font-weight:700; font-size:0.7rem; letter-spacing:.06em;}
.gloss {display:grid; grid-template-columns:1fr 1fr; gap:0 28px;}
.gloss div {padding:10px 0; border-bottom:1px solid #f1f5f9; font-size:0.84rem; color:#334155; line-height:1.5;}
.gloss b {color:#0f172a; font-weight:600;}
.links {margin-top:10px; font-size:0.84rem;}
.links a {color:#1d4ed8; text-decoration:none; font-weight:600; margin-right:18px;}
.links a:hover {text-decoration:underline;}
.tl {position:relative; padding-left:4px;}
.tl .row {display:grid; grid-template-columns:34px 1fr; gap:10px; padding:10px 0; border-bottom:1px solid #f1f5f9;}
.tl .row:last-child {border-bottom:none;}
.tl .n {width:26px; height:26px; border-radius:50%; background:#eff6ff; color:#1d4ed8; font-weight:700;
  font-size:0.78rem; text-align:center; line-height:26px; border:1px solid #bfdbfe;}
.tl b {display:block; font-size:0.9rem; color:#0f172a; margin-bottom:2px;}
.tl span {font-size:0.84rem; color:#475569; line-height:1.55;}
.skills {display:grid; grid-template-columns:200px 1fr; gap:12px 16px; align-items:start;}
.skills .g {font-size:0.82rem; font-weight:600; color:#0f172a; padding-top:4px;}
.skills .t span {display:inline-block; background:#f1f5f9; border:1px solid #e2e8f0; color:#334155;
  border-radius:6px; padding:3px 10px; font-size:0.78rem; margin:0 6px 6px 0;}
.drvhead {font-size: 0.82rem; font-weight: 600; color: #0f172a; margin-bottom: 6px;}
table.opt {width: 100%; border-collapse: collapse; font-size: 0.86rem; font-variant-numeric: tabular-nums;}
table.opt th {white-space: nowrap; text-align: left; font-size: 0.7rem; letter-spacing: .07em; text-transform: uppercase;
  color: #64748b; font-weight: 700; padding: 8px 8px; border-bottom: 1px solid #e5e7eb;}
table.opt td:first-child {white-space: nowrap;}
table.opt td {padding: 9px 8px; border-bottom: 1px solid #f1f5f9; color: #0f172a;}
table.opt tr.sel td {background: #f0f6ff;}
table.opt td.ok {color: #15803d; font-weight: 600;} table.opt td.no {color: #b91c1c; font-weight: 600;}
.tag {display: inline-block; font-size: 0.7rem; font-weight: 700; color: #1d4ed8; background: #e0ecff;
  border-radius: 4px; padding: 2px 7px; margin-left: 6px;}
.note {font-size: 0.8rem; color: #64748b; margin-top: 8px; line-height: 1.5;}
div[data-testid="stButton"] button {border-radius: 8px; font-size: 0.82rem; font-weight: 500;
  border: 1px solid #d0d7de; color: #0f172a; background: #fff;}
div[data-testid="stButton"] button:hover {border-color: #1d4ed8; color: #1d4ed8;}

/* ===== v3 theme: navy header, larger type, soft shadows ===== */
.stApp {background:#f4f6fa;}
.block-container {padding-top: 1.6rem; max-width: 1120px;}
.top {display:block; background: linear-gradient(135deg,#0b1f3a 0%,#13315c 100%); border:none; border-radius:14px;
  padding: 28px 32px; margin-bottom: 22px; box-shadow: 0 8px 24px rgba(11,31,58,.18);}
.top h1 {font-size: 2rem; color:#fff; letter-spacing:-0.02em;}
.top .sub {color:#cbd5e1; font-size:1.02rem; margin-top:8px; line-height:1.55; max-width:760px;}
.chips span {background:rgba(255,255,255,.08); border:1px solid rgba(255,255,255,.22); color:#e2e8f0;
  font-size:0.8rem; padding:4px 11px; border-radius:20px;}
.links a {color:#93c5fd; font-size:0.92rem;}
.card, .how, div[data-testid="stForm"] {border:1px solid #e6eaf0; border-radius:12px;
  box-shadow: 0 1px 2px rgba(16,24,40,.04), 0 4px 14px rgba(16,24,40,.05);}
div[data-testid="stVerticalBlockBorderWrapper"] {border-radius:12px !important; background:#fff;
  box-shadow: 0 1px 2px rgba(16,24,40,.04), 0 4px 14px rgba(16,24,40,.05);}
div[data-testid="stForm"] {padding: 22px 24px;}
.sec {font-size:0.86rem; color:#0b1f3a; letter-spacing:.08em; margin:32px 0 12px 0;}
.stepnum {width:26px; height:26px; line-height:26px; font-size:0.82rem; background:#0b1f3a;}
[data-testid="stWidgetLabel"] p {font-size:0.98rem !important; font-weight:500; color:#1e293b;}
.hint {font-size:0.82rem;}
.how div {padding:16px 18px;}
.how i {font-size:0.76rem; color:#1d4ed8;}
.how b {font-size:1rem; margin:3px 0 4px 0;}
.how span {font-size:0.88rem; line-height:1.55; color:#475569;}
.ex-t {font-size:1rem;}
.ex-d {font-size:0.86rem; line-height:1.5;}
div[data-testid="stButton"] button {font-size:0.9rem;}
div[data-testid="stFormSubmitButton"] button {background:#1d4ed8; border:none; font-size:0.98rem;
  font-weight:600; padding:8px 22px; border-radius:8px;}
div[data-testid="stFormSubmitButton"] button:hover {background:#1e40af;}
.lbl {font-size:0.78rem;}
.decision .title {font-size:1.6rem;}
.decision .desc {font-size:1rem;}
.kpi .v {font-size:1.75rem;}
.kpi .s {font-size:0.86rem;}
.drv {font-size:0.95rem; padding:9px 0;}
.drvhead {font-size:0.92rem;}
table.opt {font-size:0.95rem;}
table.opt th {font-size:0.76rem;}
.note {font-size:0.86rem;}
.gticks {font-size:0.8rem;}
.tl b {font-size:1rem;}
.tl span {font-size:0.92rem;}
.tl .n {background:#0b1f3a; color:#fff; border:none;}
.skills .g {font-size:0.92rem;}
.skills .t span {font-size:0.85rem; background:#eef2ff; border-color:#dbe3f4; color:#1e3a8a; border-radius:20px; padding:4px 12px;}
.gloss div {font-size:0.92rem;}
.tip:hover::after {font-size:0.82rem;}
.card.decision {border-left:6px solid var(--c);}
.how {margin-bottom: 30px;}
.how div {padding:18px 20px;}
[class*="st-key-excard_"] {background:#fff; border:1px solid #e6eaf0 !important; border-radius:12px !important;
  box-shadow: 0 1px 2px rgba(16,24,40,.04), 0 4px 14px rgba(16,24,40,.05); padding:16px 16px 14px 16px !important;}
[class*="st-key-excard_"]:hover {border-color:#93c5fd !important; box-shadow:0 6px 18px rgba(29,78,216,.10);}
.ex-t {min-height:auto; font-size:1rem; white-space:nowrap;}
.ex-d {min-height:4.6em; font-size:0.86rem;}
[data-testid="stNumberInputContainer"] input, div[data-baseweb="select"] div {font-size:0.98rem !important;}
[data-testid="stSliderThumbValue"] {font-size:0.85rem;}
.drvgrid {display:grid; grid-template-columns:1fr 1fr; gap:0 36px;}
.drvgrid .drv {grid-template-columns: minmax(0,2fr) 118px minmax(0,1fr); gap:8px; white-space:nowrap;}
.drvgrid .drv .val {font-size:0.88rem;}
.drv .val {white-space:nowrap;}
table.opt, table.opt th, table.opt td {border-left:none !important; border-right:none !important; border-top:none;}
table.opt {border:none !important;}
.ex-d {margin-top:4px;}
.drvhead {padding-bottom:8px; margin-bottom:4px; border-bottom:2px solid #e6eaf0;}
.drvhead.up-t {border-bottom-color:#fdba74; color:#9a3412;}
.drvhead.down-t {border-bottom-color:#86efac; color:#166534;}
.sec .tip {vertical-align:2px;}

.ex-t {min-height:2.6em; line-height:1.3;}
.ex-d {min-height:5.2em;}
</style>
""", unsafe_allow_html=True)

# ---------------------------------------------------------------- names and sample applicants
NAMES = {
    "EXT_SOURCE_1": "Third credit score", "EXT_SOURCE_2": "Credit score", "EXT_SOURCE_3": "Second credit score",
    "EXT_MEAN": "Average credit score", "EXT_MIN": "Lowest credit score", "EXT_MAX": "Highest credit score",
    "EXT_STD": "Spread of credit scores", "EXT_N_MISSING": "Missing credit scores",
    "EXT_SCORES": "Credit scores", "AGE_YEARS": "Age", "EMPLOYED_YEARS": "Years employed",
    "ANNUITY_TO_INCOME": "EMI to income", "CREDIT_TO_INCOME": "Loan to income", "CREDIT_TO_GOODS": "Loan to goods price",
    "CREDIT_TERM_MONTHS": "Number of instalments", "AMT_CREDIT": "Loan amount", "AMT_ANNUITY": "Instalment (EMI)",
    "AMT_INCOME_TOTAL": "Income", "AMT_GOODS_PRICE": "Goods price", "INST_MAX_DAYS_LATE_6M": "Max days past due (6m)",
    "BUR_N_OPENED_12M": "New credit lines (12m)", "PREV_N_REFUSED_12M": "Rejected applications (12m)",
    "CC_UTIL_MAX_6M": "Card utilisation (6m)", "ORGANIZATION_TYPE": "Employer type", "OCCUPATION_TYPE": "Occupation",
    "NAME_EDUCATION_TYPE": "Education", "NAME_CONTRACT_TYPE": "Product type", "NAME_INCOME_TYPE": "Income type",
    "OWN_CAR_AGE": "Car age (years)", "FLAG_OWN_CAR": "Owns a car", "FLAG_OWN_REALTY": "Owns property",
    "PREV_MEAN_GOT_VS_ASKED": "Past loans: amount received vs asked", "PREV_MEAN_CREDIT": "Average past loan size",
    "BUR_DEBT_TO_INCOME": "Outside debt to income", "NAME_FAMILY_STATUS": "Family status", "CNT_CHILDREN": "Children",
    "REGION_RATING_CLIENT": "Region rating", "REGION_RATING_CLIENT_W_CITY": "Region and city rating",
    "REGION_POPULATION_RELATIVE": "Region population density", "DAYS_LAST_PHONE_CHANGE": "Days since phone change",
    "DAYS_ID_PUBLISH": "Days since ID issued", "DAYS_REGISTRATION": "Days since registration",
    "is_not_employed": "Not employed / pensioner", "has_bureau": "Has bureau record", "HAS_CC": "Has a credit card",
    "has_housing_info": "Housing details given", "CODE_GENDER": "Gender",
}
_PREFIX = {"BUR": "Outside loans", "PREV": "Past applications", "INST": "Instalments", "CC": "Card",
           "POS": "Store loans", "AMT_REQ_CREDIT_BUREAU": "Bureau enquiries"}
_WORDS = {"N": "number", "MEAN": "average", "MAX": "max", "MIN": "min", "SUM": "total", "STD": "spread",
          "DAYS": "days", "LATE": "late", "DPD": "days past due", "UTIL": "utilisation", "ACTIVE": "active",
          "OPENED": "opened", "REFUSED": "refused", "APPS": "applications", "LOANS": "loans", "DEBT": "debt",
          "OVERDUE": "overdue", "SHORT": "underpaid", "RATIO": "ratio", "CNT": "count", "AMT": "amount",
          "YEAR": "year", "MON": "month", "QRT": "quarter", "WEEK": "week", "DAY": "day", "HOUR": "hour"}


def _pretty(clue):
    """Readable label for model clues that have no hand-written name."""
    for pre, label in sorted(_PREFIX.items(), key=lambda x: -len(x[0])):
        if clue.startswith(pre + "_"):
            rest = clue[len(pre) + 1:]
            break
    else:
        pre, label, rest = "", "", clue
    window = ""
    parts = []
    for w in rest.split("_"):
        if w in ("6M", "12M", "3M", "24M"):
            window = f" ({w.lower()})"
        elif w == "ALL":
            window = " (all time)"
        else:
            parts.append(_WORDS.get(w, w.lower()))
    text = " ".join(parts).strip()
    out = f"{label}: {text}" if label else text
    return (out[:1].upper() + out[1:] + window) if out else clue
DERIVED = {"ANNUITY_TO_INCOME", "CREDIT_TO_INCOME", "CREDIT_TO_GOODS", "CREDIT_TERM_MONTHS",
           "EXT_MEAN", "EXT_MIN", "EXT_MAX", "EXT_STD", "EXT_N_MISSING"}
DEFAULTS = {"credit": 500_000, "n_inst": 20, "income": 180_000, "goods": 0, "product": "Cash loans",
            "age": 35, "employed": 6.0, "ext_a": 0.60, "ext_b": 0.50, "c_known": False, "ext_c": 0.50,
            "late": 0, "opened": 0, "refused": 0}
PRESETS = {
    "Good customer": ({}, "Steady income, good credit score, reasonable request."),
    "Asks too much": ({"n_inst": 15, "income": 60_000}, "Full EMI would be just over half of income."),
    "Can't afford": ({"n_inst": 9, "income": 50_000}, "EMI would be higher than income."),
    "Unusual case": ({"credit": 1_320_000, "n_inst": 53, "income": 110_000, "goods": 450_000, "age": 23,
                      "employed": 0.0, "ext_a": 0.0, "ext_b": 0.0}, "Very unlike past customers the model learned from."),
    "Weak history": ({"age": 24, "employed": 1.0, "ext_a": 0.12, "ext_b": 0.12, "late": 35,
                             "opened": 4, "refused": 3}, "Low scores, recent late payments, past rejections."),
}
for k, v in DEFAULTS.items():
    st.session_state.setdefault(k, v)


def apply_example(changes):
    """Fill the form with an example customer (runs before the form is drawn)."""
    for k, v in {**DEFAULTS, **changes}.items():
        st.session_state[k] = v
    st.session_state["run"] = True


def fmt(v):
    if v is None:
        return "Missing"
    if isinstance(v, (int, float)):
        if float(v).is_integer():
            return f"{v:,.0f}"
        if abs(v) < 1:
            return f"{v:.3f}"
        return f"{v:,.2f}" if abs(v) < 10 else f"{v:,.0f}"
    return html.escape(str(v))


def name(clue):
    return html.escape(NAMES.get(clue) or _pretty(clue))


# ---------------------------------------------------------------- header
st.markdown("""
<div class="top">
  <div>
    <h1>Credit Risk Decisioning</h1>
    <div class="sub">Fill in a loan application, or try an example customer, to see how the system decides: the risk of default, the loan it would offer and why.</div>
    <div class="chips" style="margin-top:10px"><span>Monotonic LightGBM</span><span>Test AUC 0.783</span><span>Calibrated probabilities</span><span>Fairness audited</span></div>
    <div class="links"><a href="https://github.com/ankita22feb/credit-risk-decisioning" target="_blank">GitHub repository ↗</a><a href="https://github.com/ankita22feb/credit-risk-decisioning/blob/main/docs/model_card.md" target="_blank">Model card ↗</a></div>
  </div>
</div>
""", unsafe_allow_html=True)

st.markdown("""
<div class="how">
  <div><i>STEP 1</i><b>Check the application</b><span>Inputs far outside past customers' range are flagged for a credit officer.</span></div>
  <div><i>STEP 2</i><b>Predict default risk</b><span>A calibrated LightGBM model, built on 116 features, estimates the probability of default.</span></div>
  <div><i>STEP 3</i><b>Test three offers</b><span>Tests 50%, 75% and 100% of the amount and keeps only affordable, profitable offers.</span></div>
  <div><i>STEP 4</i><b>Recommend and explain</b><span>Picks the offer with the best profit after expected loss, and shows the main reasons using SHAP.</span></div>
</div>""", unsafe_allow_html=True)

st.markdown('<div class="sec" style="margin-top:4px"><span class="stepnum">1</span>Loan application</div>',
            unsafe_allow_html=True)
with st.form("application", border=False):
    c1, c2, c3 = st.columns(3)
    with c1:
        credit = st.number_input("Requested amount", 10_000, 5_000_000, step=10_000, key="credit",
                                 help="The loan amount the customer applies for.")
        st.markdown('<div class="hint">Typical: about 5 lakh</div>', unsafe_allow_html=True)
    with c2:
        n_inst = st.slider("Number of instalments", 6, 60, key="n_inst",
                           help="How many payments the loan is repaid in. EMI = amount ÷ instalments.")
        st.markdown('<div class="hint">Most loans: 10 to 36</div>', unsafe_allow_html=True)
    with c3:
        income = st.number_input("Income (per instalment period)", 10_000, 10_000_000, step=10_000, key="income",
                                 help="Income in the same period as one instalment, used for the affordability check.")
        st.markdown('<div class="hint">Typical: about 1.5 lakh</div>', unsafe_allow_html=True)
    c4, c5, c6 = st.columns(3)
    with c4:
        age = st.slider("Age", 18, 70, key="age")
        st.markdown('<div class="hint">Past customers: 21 to 68</div>', unsafe_allow_html=True)
    with c5:
        ext_a = st.slider("Credit score", 0.0, 1.0, step=0.01, key="ext_a",
                          help="A score from an external credit bureau (EXT_SOURCE_2 in the data). Higher means safer.")
        st.markdown('<div class="hint">0 = poor, 1 = excellent; most are 0.3 to 0.75</div>', unsafe_allow_html=True)
    with c6:
        late = st.number_input("Max days past due (last 6 months)", 0, 365, key="late",
                               help="The most days any recent instalment was paid late. A strong warning sign.")
        st.markdown('<div class="hint">0 = always paid on time</div>', unsafe_allow_html=True)

    with st.expander("More details (optional)"):
        d1, d2, d3 = st.columns(3)
        with d1:
            goods = st.number_input("Goods price", 0, 5_000_000, step=10_000, key="goods",
                                    help="Price of the item the loan pays for. 0 = cash loan (no item).")
            product = st.selectbox("Product type", ["Cash loans", "Revolving loans"], key="product",
                                   help="Cash loan = fixed instalments; revolving = credit line like a card.")
        with d2:
            employed = st.slider("Years employed", 0.0, 40.0, step=0.5, key="employed", format="%.1f",
                                 help="Years in the current job.")
            ext_b = st.slider("Second credit score", 0.0, 1.0, step=0.01, key="ext_b",
                              help="A second external bureau score (EXT_SOURCE_3). Higher means safer.")
        with d3:
            opened = st.number_input("New credit lines (12m)", 0, 30, key="opened",
                                     help="New loans or cards opened elsewhere in the last 12 months.")
            refused = st.number_input("Rejected applications (12m)", 0, 30, key="refused",
                                      help="Applications to this lender refused in the last 12 months.")
        st.markdown('<div class="hint" style="margin-top:4px">Fields left unchanged use typical values from past '
                    'customers.</div>', unsafe_allow_html=True)

    submitted = st.form_submit_button("Assess application", type="primary")

st.markdown('<div class="sec"><span class="stepnum">2</span>Or try an example customer</div>', unsafe_allow_html=True)
bcols = st.columns(len(PRESETS))
for col, (label, (changes, desc)) in zip(bcols, PRESETS.items()):
    with col:
        with st.container(border=True, key=f"excard_{list(PRESETS).index(label)}"):
            st.markdown(f'<div class="ex-t">{label}</div><div class="ex-d">{desc}</div>', unsafe_allow_html=True)
            st.button("Load example", key=f"ex_{label}", width="stretch",
                      on_click=apply_example, args=(changes,))

run = submitted or st.session_state.pop("run", False)

# ---------------------------------------------------------------- results
st.markdown('<div class="sec"><span class="stepnum">3</span>Decision</div>', unsafe_allow_html=True)
if not run:
    st.markdown("""
<div class="card">
  <div class="lbl">Getting started</div>
  <div style="font-size:0.95rem;color:#0f172a;margin-top:6px;line-height:1.6">
    Complete the application above and choose <b>Assess application</b>, or pick an example customer. The system estimates the probability of default, tests 50%, 75% and 100% of the
    requested amount, and recommends the option with the best risk-adjusted profit that the applicant can afford.
  </div>
</div>""", unsafe_allow_html=True)
else:
    emi = credit / n_inst
    cust = {"AMT_CREDIT": float(credit), "AMT_ANNUITY": float(emi), "AMT_INCOME_TOTAL": float(income),
            "NAME_CONTRACT_TYPE": product, "AGE_YEARS": float(age), "EMPLOYED_YEARS": float(employed),
            "EXT_SOURCE_2": ext_a, "EXT_SOURCE_3": ext_b,
            "EXT_SOURCE_1": None,          # third score not asked: treated as unknown, like ~half of past applicants
            "INST_MAX_DAYS_LATE_6M": float(late),
            "BUR_N_OPENED_12M": float(opened), "PREV_N_REFUSED_12M": float(refused)}
    if goods > 0:
        cust["AMT_GOODS_PRICE"] = float(goods)
    out = dec.decide(cust)
    given = set(cust) | DERIVED
    f, amt = out["offer"]["factor"], out["offer"]["amount"]
    final = out["final_decision"]

    # --- decision card
    if final == "refer":
        color, title = "#1d4ed8", "Referred for manual review"
        desc = ("This application lies outside the range of applicants the model was trained on, so the model's "
                "estimate may not be reliable. A credit officer should review it before any decision.")
    elif f == 1:
        color, title = "#15803d", f"Approved: {amt:,.0f}"
        desc = "The full requested amount is affordable and profitable at this level of risk."
    elif f > 0:
        color, title = "#b45309", f"Approved at reduced amount: {amt:,.0f}"
        desc = (f"{int(f * 100)}% of the requested amount is offered. The full amount would exceed the "
                "affordability limit or add too much expected loss.")
    else:
        color, title = "#b91c1c", "Declined"
        why = []
        if not any(o["emi_ok"] for o in out["options"]):
            why.append("the instalment would exceed 50% of income even at half the requested amount")
        if not any(o["profitable"] for o in out["options"]):
            why.append("expected loss exceeds expected interest at every amount")
        if not why:
            why.append("the expected loss is too high for the portfolio loss limit")
        desc = "No offer can be made: " + "; ".join(why) + "."
    st.markdown(f"""
<div class="card decision" style="--c:{color}">
  <div class="lbl">Recommendation</div>
  <div class="title">{html.escape(title)}</div>
  <div class="desc">{html.escape(desc)}</div>
</div>""", unsafe_allow_html=True)

    if final == "refer":
        rows = ""
        for r in out["policy"]["reasons"]:
            if r["clue"] == "EXT_SCORES":
                rng = f"at least one score ≥ {r['low']}"
            else:
                rng = f"{fmt(r['low'])} to {fmt(r['high'])}"
            rows += f"<tr><td>{name(r['clue'])}</td><td>{fmt(r['value'])}</td><td>{rng}</td></tr>"
        st.markdown(f"""
<div class="sec">Reasons for referral</div>
<div class="card" style="padding:6px 8px">
<table class="opt"><tr><th>Input</th><th>Value</th><th>Range seen in 99.8% of past applicants</th></tr>{rows}</table>
</div>""", unsafe_allow_html=True)

    # --- key figures
    full = out["options"][-1]
    e = full["emi_to_income"]
    chosen = next((o for o in out["options"] if o["factor"] == f), None)
    profit_txt = f"{chosen['expected_profit']:,.0f}" if chosen and final != "refer" else "—"
    pos = min(out["pd"] / 0.40, 1.0) * 100
    st.markdown(f"""
<div class="sec">Risk assessment{' (model estimate, for the reviewer)' if final == 'refer' else ''}</div>
<div class="kpis">
  <div class="card kpi"><div class="lbl">Default risk (PD)<span class="tip" data-tip="PD: the estimated chance the customer stops repaying. 12% means about 12 in 100 similar customers default.">i</span></div><div class="v">{out['pd']:.1%}</div>
    <div class="s">{out['risk_band']} risk</div></div>
  <div class="card kpi"><div class="lbl">EMI to income<span class="tip" data-tip="Instalment (EMI) divided by income. Above 50% the loan is treated as unaffordable.">i</span></div>
    <div class="v">{'—' if e is None else f'{e:.1%}'}</div><div class="s">Limit 50%</div></div>
  <div class="card kpi"><div class="lbl">Lender margin<span class="tip" data-tip="The interest the lender earns over the loan, as a share of the amount. Longer loans earn more.">i</span></div><div class="v">{out['margin_r_i']:.1%}</div>
    <div class="s">Based on loan length</div></div>
  <div class="card kpi"><div class="lbl">Expected profit<span class="tip" data-tip="Interest earned minus expected loss (PD x loss if default x amount) for the recommended offer.">i</span></div><div class="v">{profit_txt}</div>
    <div class="s">Of the recommended offer</div></div>
</div>
<div class="card gaugecard" style="margin-top:12px">
  <div class="lbl">Risk scale<span class="tip" data-tip="Where this PD sits: Low below 5%, Medium 5 to 12%, High 12 to 24.5%, Very high above 24.5%.">i</span></div>
  <div class="gauge"><div class="mk" style="left:calc({pos:.1f}% - 2px)"></div></div>
  <div class="gticks"><span style="left:6%">Low</span><span style="left:21%">Medium</span>
    <span style="left:45.6%">High</span><span style="left:80.6%">Very high</span></div>
  <div class="note">EMI = requested amount ÷ instalments = {emi:,.0f}. A simple cut-off rule (approve below 24.5%
    risk) would <b>{html.escape(out['standard_rule'])}</b>; the offer engine also tests smaller amounts,
    affordability and a portfolio loss limit.</div>
</div>""", unsafe_allow_html=True)

    # --- drivers + options
    left = right = st.container()
    allr = out["reasons"]["raises_risk"] + out["reasons"]["lowers_risk"]
    mx = max([abs(r["effect"]) for r in allr] + [1e-9])

    def drivers(items, cls):
        if not items:
            return '<div class="note">None</div>'
        rows = ""
        for r in items:
            tag = "" if r["clue"] in given else ' <span style="color:#94a3b8">(typical)</span>'
            w = 100 * abs(r["effect"]) / mx
            rows += (f'<div class="drv"><div>{name(r["clue"])}{tag}</div><div class="val">{fmt(r["value"])}</div>'
                     f'<div><div class="bar {cls}" style="width:{w:.0f}%"></div></div></div>')
        return rows

    with left:
        st.markdown(f"""
<div class="sec">Key drivers<span class="tip" data-tip="SHAP values: how much each input pushed the risk of this customer up or down compared with an average applicant.">i</span></div>
<div class="card">
  <div class="drvgrid">
    <div><div class="drvhead up-t">Increasing risk</div>{drivers(out['reasons']['raises_risk'], 'up')}</div>
    <div><div class="drvhead down-t">Reducing risk</div>{drivers(out['reasons']['lowers_risk'], 'down')}</div>
  </div>
  <div class="note">Contributions from SHAP values. "Typical" marks inputs not on the form, filled with typical
    values from the training data.</div>
</div>""", unsafe_allow_html=True)

    with right:
        rows = ""
        for o in out["options"]:
            sel = o["factor"] == f and final != "refer"
            ei = "—" if o["emi_to_income"] is None else f"{o['emi_to_income']:.1%}"
            rows += (f'<tr class="{"sel" if sel else ""}"><td>{int(o["factor"] * 100)}%'
                     f'{"<span class=tag>Selected</span>" if sel else ""}</td><td>{o["amount"]:,.0f}</td>'
                     f'<td>{o["pd"]:.1%}</td><td>{ei}</td>'
                     f'<td class="{"ok" if o["emi_ok"] else "no"}">{"Yes" if o["emi_ok"] else "No"}</td>'
                     f'<td class="{"ok" if o["profitable"] else "no"}">{"Yes" if o["profitable"] else "No"}</td></tr>')
        st.markdown(f"""
<div class="sec">Offer options evaluated<span class="tip" data-tip="The engine never offers more than asked. It tests three amounts and keeps only affordable, profitable ones.">i</span></div>
<div class="card" style="padding:6px 8px">
<table class="opt"><tr><th>Share</th><th>Amount</th><th>PD</th><th>EMI / Inc.</th><th>Affordable</th>
<th>Profitable</th></tr>{rows}</table>
<div class="note" style="padding:0 10px 6px">A larger loan earns more interest but raises risk and expected loss.
  The engine selects the affordable option with the best profit after accounting for expected loss.</div>
</div>""", unsafe_allow_html=True)

st.markdown('<div style="height:18px"></div>', unsafe_allow_html=True)
BUILD = [
    ("Data exploration (EDA)", "Studied 307,511 applications across 7 linked tables: missing values, data errors, "
     "leakage traps and default patterns."),
    ("Feature engineering", "Built features from credit bureau, past loans and instalment history, using 6-month, "
     "12-month and all-time windows."),
    ("Model comparison", "Compared a WoE scorecard, Random Forest, XGBoost and LightGBM on AUC (how well each ranks "
     "risky customers), tuned with Optuna and tested with DeLong tests. Chose a monotonic LightGBM with isotonic "
     "calibration (test AUC 0.783 vs 0.764 for the scorecard)."),
    ("Customer segmentation", "Grouped customers by life stage and needs with K-Prototypes, and checked that the "
     "groups were stable."),
    ("Offer engine", "AUC picks the model but ignores money, so the approval cut-off and offer size were chosen by "
     "profit after expected loss, since a default costs far more than a missed good customer. Added a 50% "
     "EMI-to-income limit and a portfolio loss limit. Result: +160M profit vs approving everyone, against +96M for "
     "the scorecard."),
    ("Validation audit", "23 bank-style checks on data quality, model accuracy, decision logic and fairness (gender "
     "and age). 17 passed, 3 are flagged for monitoring, 0 failed."),
    ("Deployment", "Packaged the model and decision logic as a tested Python module and deployed this "
     "Streamlit demo on Streamlit Community Cloud."),
]
st.markdown('<div class="sec">How this project was built</div><div class="card"><div class="tl">'
            + "".join(f'<div class="row"><div class="n">{i}</div><div><b>{html.escape(t)}</b>'
                      f'<span>{html.escape(d)}</span></div></div>' for i, (t, d) in enumerate(BUILD, 1))
            + "</div></div>", unsafe_allow_html=True)

SKILLS = {
    "Programming and tools": ["Python", "pandas", "NumPy", "scikit-learn", "LightGBM", "XGBoost", "Optuna",
                              "optbinning", "SHAP", "Matplotlib", "Seaborn", "pytest",
                              "Streamlit", "Git/GitHub", "Jupyter"],
    "Machine learning": ["EDA", "Feature engineering", "Gradient boosting", "Hyperparameter tuning",
                         "Monotonic constraints", "Probability calibration", "K-Prototypes clustering",
                         "Model validation", "SHAP explainability"],
    "Credit risk and finance": ["Probability of default", "Expected loss", "WoE scorecard", "FOIR affordability",
                                "Risk-based offers", "Fairness testing", "PSI monitoring"],
}
st.markdown('<div class="sec">Skills used</div><div class="card"><div class="skills">'
            + "".join(f'<div class="g">{html.escape(g)}</div><div class="t">'
                      + "".join(f"<span>{html.escape(x)}</span>" for x in items) + "</div>"
                      for g, items in SKILLS.items())
            + "</div></div>", unsafe_allow_html=True)

GLOSSARY = [
    ("Probability of default (PD)", "The estimated chance that a customer will stop repaying the loan."),
    ("EMI", "Equated monthly instalment: the fixed payment per period. Here, requested amount ÷ number of instalments."),
    ("EMI to income", "EMI as a share of income. Lenders cap it (here at 50%) so that customers can afford the loan."),
    ("Credit score", "A bureau score between 0 and 1 summarising past credit behaviour. Higher means lower risk."),
    ("Days past due (DPD)", "How many days late a payment was. Any recent DPD raises risk sharply."),
    ("Expected loss", "PD × loss if the customer defaults × loan amount: the average amount the lender expects to lose."),
    ("Expected profit", "Interest earned minus expected loss. The offer engine picks the option where this is best."),
    ("Risk band", "PD grouped into Low, Medium, High and Very high, so the result is easy to read."),
    ("Manual review (referral)", "Unusual applications are sent to a credit officer instead of being decided by the model."),
    ("SHAP", "A method that splits a prediction into the contribution of each input; used for the key drivers."),
    ("AUC", "How well the model ranks risky customers above safe ones: 0.5 is guessing, 1.0 is perfect. This model: 0.783."),
    ("Calibrated", "A predicted PD of 10% really means about 10 in 100 such customers default."),
    ("Monotonic model", "The model is forced to follow common sense, e.g. a higher credit score can never increase risk."),
    ("Fairness audit", "Checks that approval rates are similar across groups such as gender and age."),
]
st.markdown('<div class="sec">Key terms</div><div class="card"><div class="gloss">'
            + "".join(f"<div><b>{html.escape(t)}</b> — {html.escape(d)}</div>" for t, d in GLOSSARY)
            + "</div></div>", unsafe_allow_html=True)
st.markdown('<div style="height:14px"></div>', unsafe_allow_html=True)
with st.expander("Methodology and limitations"):
    st.markdown(
        "- **Risk model:** monotonic LightGBM with isotonic calibration (test AUC 0.783; predicted default rates "
        "match observed rates).\n"
        "- **Offer engine:** evaluates 50%, 75% and 100% of the requested amount, never more; keeps options with "
        "EMI at most 50% of income that are profitable; weighs expected loss against a portfolio loss limit.\n"
        "- **Manual review:** applications with any input outside the range of 99.8% of past applicants, or with all "
        f"external scores below {MIN_BEST_SCORE}, are referred to a person (2.6% of validation applicants, who "
        "default about twice as often).\n"
        "- **Typical values:** model inputs not on the form use typical values from the training data.\n"
        "- **Limitations:** Home Credit (Kaggle) data, currency unspecified; trained only on previously approved "
        "applicants; margin and loss-given-default are assumptions. Demonstration only, not financial advice.")
st.markdown('<div class="note" style="text-align:center;margin-top:18px">Credit Risk Decisioning System · '
            'Ankita Rochlani · Demonstration only, not financial advice</div>', unsafe_allow_html=True)
