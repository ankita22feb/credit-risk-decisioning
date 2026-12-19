# Credit Risk Decisioning System

**An end-to-end lending system: from predicting who will default, to deciding what loan to offer, to checking that the decisions are profitable, affordable, fair and safe.**

Built on the [Home Credit Default Risk](https://www.kaggle.com/c/home-credit-default-risk) dataset (307,511 applicants, 7 linked tables).

> **Live demo:** [try it here](https://credit-risk-decisioning-w7n5bwizad5xmlwtmlimga.streamlit.app/)  ·  **Validation report:** [`docs/audit_report.csv`](docs/audit_report.csv)  ·  **Results log:** [`docs/results_log.md`](docs/results_log.md)

![Demo](docs/figures/demo.png)

---

## The problem

Most credit-risk projects stop at *"the model predicts default with AUC 0.78"*. A bank needs more than a prediction. It needs to decide:

1. **Who** to lend to, chosen by **profit**, not accuracy
2. **How much** to offer: never more than the customer asked, and only what they can afford
3. Whether the decisions are **fair**, **stable** on new customers, and **safe** for unusual cases

This project builds and tests all of it.

## How the system works

```mermaid
flowchart LR
    A[Loan application] --> B[Risk model<br/>monotonic LightGBM<br/>calibrated PD]
    B --> C[Offer engine<br/>50 / 75 / 100% of asked amount]
    C --> D{Checks}
    D -->|EMI ≤ 50% of income<br/>profitable<br/>loss budget| E[Offer / smaller offer / no offer]
    D -->|unusual profile| F[Refer to manual review]
    E --> G[Decision + top reasons]
    F --> G
```

## Key results (test set: 61,503 customers, used once)

| Model | AUC [95% CI] | Gini | KS | Profit vs approve-all* |
|---|---|---|---|---|
| WoE scorecard (40 features) | 0.764 [0.757, 0.770] | 0.527 | 0.393 | +96 M |
| **Monotonic LightGBM (champion, 116 features)** | **0.783 [0.777, 0.789]** | **0.566** | **0.427** | **+160 M** |

Champion calibration error (ECE) **0.0025** (predicted % ≈ actual %); default rate among approved **6.41%** vs 8.07% if everyone were approved.

\*Money units of the dataset; margin r = 20%, LGD = 60% (assumed; other values tested, see *Assumptions*). The top models tied on profit, so the safest one (monotonic) was picked.

![Model comparison](docs/figures/01_model_comparison.png)

**Headline findings**

- **Accuracy is the wrong goal.** The profit-optimal cutoff (24.5% risk) has *lower* accuracy than approving everyone, yet earns +160 M more.
- **The model's percentages are honest.** Predicted and actual default rates match in all 10 risk groups (0.94–1.09).
- **Caught "reward hacking" in my own offer engine.** A profit-greedy engine upsold 73.5% of customers to bigger loans at +29% expected loss. The final engine never offers more than asked, enforces EMI ≤ 50% of income (removing 1,300 unaffordable loans) and keeps a portfolio loss budget.
- **Unusual customers go to a human.** The model learned only from previously approved customers, so it underestimates risk for extreme profiles. Applications outside the range of 99.8% of past customers are referred to manual review: **2.6%** of customers, who default **twice as often** (15.7% vs 7.9%).

![Calibration](docs/figures/02_calibration.png)
![Profit vs cutoff](docs/figures/03_profit_vs_cutoff.png)

---

## What the data taught me

- **Recent behaviour beats history:** a late EMI in the last 6 months raises default risk from 6.9% to 26%; older delays matter far less.
- **Leakage trap found:** "declined offer" records contain information written after the customer's decision, so they are not used to model acceptance.
- **Missing data carries meaning:** EXT_SOURCE_3 is missing mainly for customers with no credit-bureau history (70% vs 0.5%), so missing values are kept with flags, not filled blindly.
- **Feature strength depends on coverage:** a feature with AUC 0.741 was dropped in favour of one with 0.717 because it covered only 36% of customers.
- **Native categorical splits overfit:** LightGBM over-used a 58-level feature; smoothing improved validation AUC.
- **Monotonic constraints:** an unconstrained model moved risk the wrong way for 41–96% of customers on key features; constraints fixed this at a cost of about 0.003 AUC.

## What was built

| # | Part | What it does | Key result |
|---|---|---|---|
| 01–03 | **Data & features** | EDA of 7 tables; 119 time-windowed features (6 m / 12 m / all-time); leakage checks | Recent behaviour is the strongest signal (12 m late EMIs: 6.7% → 24.8% default) |
| 04 | **Risk model** | Scorecard, Random Forest, XGBoost, LightGBM, monotonic LightGBM; Optuna tuning; DeLong + bootstrap tests; isotonic calibration; profit-based cutoff; SHAP; ablations | Monotonic LightGBM chosen: as accurate as the best (tie by DeLong), always moves risk in the logical direction |
| 05 | **Segmentation** | K-Prototypes on life-stage and behavioural clues; stability and fairness checks | 6 stable segments (bootstrap ARI 0.91); they differ in product use, not just risk |
| 06 | **Offer engine v1** | Re-scores risk at 50 / 75 / 100% of the asked amount; profit with per-customer margin; EMI rule; loss budget | Same or better profit than "give what was asked" in 6/6 scenarios, with 0 unaffordable loans |
| 07 | **Offer engine v2** (side study) | Contextual bandit simulation, greedy vs Thompson sampling (Kiatsupaibul et al.) on real outcomes | Learning from scratch reaches 90–95% of a trained model; no universal winner |
| 08 | **Validation report** | 23 audits: accuracy, calibration, fairness, gender proxies, stability (PSI), selection bias | **17 pass, 3 investigate, 0 fail** |
| 09 + `src/` | **Deployment** | One shared decision module, automated tests, FastAPI service, Streamlit demo | App = notebooks for 500 customers (100% identical offers) |

![Offer engine](docs/figures/04_offer_engine.png)

## Fairness and responsibility

| Check | Result | Status |
|---|---|---|
| Gender: approval ratio (4/5ths rule ≥ 0.80) | 0.972 | ✅ Pass |
| Gender: good-payer gap (≤ 5 pts) | 1.8 pts | ✅ Pass |
| Gender proxies | Clues can guess gender (AUC 0.897) but the risk score barely can (0.571) | ✅ Pass |
| Age: good-payer gap | 7.8 pts → **7.0 pts** with smaller-loan offers | ⚠️ Investigate |
| Model honest for every group | Calibration 0.93–1.10 by gender, age, product and past refusals | ✅ Pass |

- Removing the biggest gender proxy (occupation) cost only 0.0006 AUC but narrowed the gap mainly by approving fewer women ("levelling down"), so it was **not** adopted.
- Young applicants with good repayment behaviour are approved less often because thin credit histories make them look like risky applicants. The model is calibrated for every age, so this is a known trade-off: calibration and equal opportunity cannot both hold when groups differ in risk.

![Fairness](docs/figures/06_fairness.png)

## Side study: learning to lend from scratch (bandit)

How well can a bank with **no data** learn whom to lend to? A simulation following Kiatsupaibul et al. compared greedy and Thompson-sampling learners in three worlds (simple truth, complex truth, and **real repayment outcomes**).

- Learners reached **91–94%** of a fully trained model's profit (random lending: ~41%).
- Thompson sampling clearly beat greedy only when the world was more complex than the learner's model (+58 M, 17/20 runs), and lost under per-rupee ranking (−49 M). **No universal winner.**
- Ranking by profit in rupees almost shut out older and younger applicants (loan-size bias); **per-rupee ranking** gave every segment a fair share.

![Bandit regret](docs/figures/05_bandit_regret.png)

---

## Engineering

- **One decision module** ([`src/predict.py`](src/predict.py)) used by the tests, API and demo, so there is no training-serving mismatch (verified: identical risk for 500 customers).
- **Automated tests** ([`tests/test_predict.py`](tests/test_predict.py)): never offer more than asked; EMI ≤ 50%; monotonic constraints never violated; unusual inputs don't crash; same results as the notebooks. Running them found and fixed a rounding bug.
- **API** ([`api/main.py`](api/main.py)): FastAPI with input validation (`GET /health`, `POST /decide`).
- **Demo** ([`streamlit_app.py`](streamlit_app.py)): a form that returns the decision, risk, reasons and the options checked.

## Status

- [x] Exploratory data analysis (all 7 tables) and data preparation (119 features, stratified 60/20/20 split)
- [x] Risk model: scorecard, Random Forest, XGBoost, LightGBM, monotonic LightGBM; Optuna; calibration; profit-based champion choice; final test
- [x] Life-stage and behavioural segmentation (6 segments, K-Prototypes)
- [x] Offer engine v1 (never more than asked, EMI ≤ 50% of income, loss budget)
- [x] Offer engine v2 (contextual bandit, simulation)
- [x] Audits (validation report: accuracy, fairness, proxies, stability, selection bias)
- [x] Shared decision module, automated tests, FastAPI service, Streamlit demo with manual-review rules
- [x] Online demo link and model card

## How to run

```bash
# 1. Setup
python -m venv .venv
.venv\Scripts\activate            # Windows  (macOS/Linux: source .venv/bin/activate)
pip install -r requirements-dev.txt

# 2. Data: download from Kaggle into data/ (not included; Kaggle rules forbid re-sharing)
#    https://www.kaggle.com/c/home-credit-default-risk/data

# 3. Notebooks: run 01 → 10 in order (notebook 04 tuning takes > 1 hour)

# 4. Tests, API and demo
pytest -v
uvicorn api.main:app --reload          # http://127.0.0.1:8000/docs
streamlit run streamlit_app.py         # http://localhost:8501
```

```
├── notebooks/          01 EDA → 10 result charts
├── src/predict.py      the decision system (risk, offer, policy rules, reasons)
├── api/main.py         FastAPI service
├── streamlit_app.py    demo page
├── tests/              automated checks
├── models/             settings, ranges and metadata (model .pkl files are not committed)
└── docs/               results log, validation report, figures
```

## Assumptions (and how they were tested)

| Assumption | Value | Source | Tested | Affects |
|---|---|---|---|---|
| Bank's interest margin | per customer, from loan length | 312,534 past loans | Kept share 30% / 50% | Size of profit numbers |
| Share of interest the bank keeps | 50% | Assumption (costs unknown) | 30% vs 50% | Size of profit numbers |
| Loss if default (LGD) | 60% | Assumption (no recovery data) | 20% → 100% | Size of profit numbers; model ranking unchanged |
| Offer acceptance | 85% | Assumption | Not needed | Nothing: it scales every option equally |

**The assumptions change the size of the profit figures, not the conclusions.** The model ranking, calibration, fairness results and the responsible engine's advantage held in every scenario.

## Limitations

- **Selection bias:** outcomes exist only for applicants Home Credit approved, so the 94.6% approval rate applies to a pre-screened group. Recently refused customers are still predicted well (AUC 0.782), but never-approved applicants are unseen.
- **No application dates**, so no out-of-time test (random split only).
- **Known issue:** age has no monotone rule, so with all else equal an older applicant can score slightly riskier. A fixed version (age rule) costs 0.0019 AUC; it is documented and not required by RBI's Fair Practices Code, but US Regulation B would require it.
- The bandit results come from a **simulation**.
- Non-Indian data (currency unspecified) with India-style rules (EMI ÷ income).

## References

- Kiatsupaibul et al., *Reinforcement Learning in Credit Scoring and Underwriting*, arXiv 2212.07632
- Verbraken et al. (2014), *Development and application of consumer credit scoring models using profit-based classification measures*, EJOR
- Bijak & Thomas (2012), *Does segmentation always improve model performance in credit scoring?*, Expert Systems with Applications
- DeLong, DeLong & Clarke-Pearson (1988), *Comparing the areas under two or more correlated ROC curves*, Biometrics
- Kozodoi et al. (2022), *Fairness in credit scoring: assessment, implementation and profit implications*, EJOR
- Kleinberg, Mullainathan & Raghavan (2016), *Inherent trade-offs in the fair determination of risk scores*
- Chouldechova (2017), *Fair prediction with disparate impact*
- Herasymovych, Märka & Lukason (2019), *Using reinforcement learning to optimize the acceptance threshold of a credit scoring model*, Applied Soft Computing
- RBI Fair Practices Code for Lenders; US Regulation B (12 CFR 1002.6)

---

**Author:** Ankita Rochlani · Data: Home Credit Default Risk (Kaggle), not redistributed · Demo only, not financial advice