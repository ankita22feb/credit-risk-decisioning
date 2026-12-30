# Credit Risk Decisioning System

An end-to-end lending system: from predicting who will default, to deciding what loan to offer, to checking that the decisions are profitable, affordable, fair and safe.

Built on the [Home Credit Default Risk](https://www.kaggle.com/c/home-credit-default-risk) dataset (307,511 applicants, 7 linked tables).

> **Live demo:** [try it here](https://credit-risk-decisioning-w7n5bwizad5xmlwtmlimga.streamlit.app/) · **Model card:** [docs/model_card.md](docs/model_card.md) · **Results log:** [docs/results_log.md](docs/results_log.md)

**Input: loan application**

![Loan application form](docs/figures/demo_input.png)

**Output: decision, risk and reasons**

![Decision result](docs/figures/demo.png)

---

## The problem

A lender has to answer three questions for every applicant:

1. **How likely is this person to default?**
2. **How much should we lend, if anything?**
3. **Can we explain and defend that decision?**

A model with a high AUC answers only the first question. This project builds the full decision: a calibrated risk model, an offer engine that balances profit against expected loss and affordability, safeguards for unusual applicants, and a bank-style validation audit.

## How it works

| Step | What happens |
|---|---|
| 1. Check the application | Inputs far outside the range of past customers are referred to a credit officer. |
| 2. Predict default risk | A calibrated, monotonic LightGBM model (116 features) estimates the probability of default (PD). |
| 3. Test three offers | 50%, 75% and 100% of the requested amount are tested; only affordable (EMI ≤ 50% of income) and profitable offers are kept. |
| 4. Recommend and explain | The offer with the best profit after expected loss is chosen, and SHAP values show the main reasons. |

```mermaid
flowchart LR
    A[Loan application] --> B{Unusual input?}
    B -- yes --> R[Manual review]
    B -- no --> C[Calibrated PD model]
    C --> D[Test 50 / 75 / 100% offers]
    D --> E{Affordable and profitable?}
    E -- none --> X[Decline]
    E -- yes --> F[Best profit after expected loss]
    F --> G[Offer + top reasons]
```

## Results (held-out test set, 61,503 applicants)

| Metric | Champion (monotonic LightGBM) | WoE scorecard (baseline) |
|---|---|---|
| AUC | **0.783** (95% CI 0.777–0.789) | 0.764 |
| Gini / KS | 0.566 / 0.427 | — |
| Calibration error (ECE) | 0.0025 | — |
| Profit vs approving everyone | **+160 M** | +96 M |
| Default rate among approved | **6.41%** (vs 8.07% if all approved) | — |

### Models compared (validation AUC)

| Model | AUC | Note |
|---|---|---|
| WoE scorecard (logistic regression) | 0.759 | Bank-standard baseline |
| Random Forest | 0.763 | Small gain |
| XGBoost | 0.784 | Tied for best |
| LightGBM | 0.784 | Tied for best |
| **Monotonic LightGBM** | 0.781 | **Selected** |

The top three models were statistically tied (DeLong test and bootstrap on profit). The monotonic model was chosen because it always follows business logic (for example, more late payments can never lower risk), while the unconstrained models broke this logic for 41–96% of customers on key features, at a cost of only about 0.003 AUC.

## Key findings

- **Accuracy is misleading.** With 8.07% defaults, approving everyone is 91.9% "accurate" and catches no defaulters. Models were judged on AUC, calibration and profit instead.
- **AUC picks the model, profit sets the decision.** A default costs far more than a missed good customer, so the approval cut-off (24.5% PD) and offer size were chosen by profit after expected loss.
- **A profit-only engine cheats.** Without limits it upsold 73.5% of customers to larger loans. Capping offers at the requested amount and requiring EMI ≤ 50% of income removed upselling and unaffordable loans, and cut expected loss by 4.4%.
- **Counting only revenue overstates profit by 43%.** Expected losses must be part of the objective.
- **Unusual applicants need a human.** 2.6% of applicants fall outside the range of past customers; they default at 15.7% vs 7.9% for the rest, so they are referred to manual review.
- **Some features add risk without value.** Social-circle default features raised fairness concerns and removing them cost no accuracy.

### What the data taught (EDA)

- `DAYS_EMPLOYED = 365243` was a placeholder for 18% of applicants (mostly pensioners), not a real value.
- Missing values carry information: applicants with missing bureau or housing data default more often, so missing flags were kept.
- **Recent behaviour matters most:** the worst payment delay in the last 6 months moves the default rate from 6.9% to 26.1%, much more than older history.
- Some columns in past applications would leak the outcome and were excluded from the acceptance analysis.

## Validation audit

23 bank-style checks on data, model, segmentation, decision logic and fairness: **17 passed, 3 flagged for monitoring, 0 failed**.

| Area | Result |
|---|---|
| Leakage, missing data, calibration, stability (PSI) | Pass |
| Gender fairness | Pass: approval ratio 0.97 (four-fifths rule needs ≥ 0.80) |
| Age fairness | Monitor: younger applicants with short credit histories are approved less often (gap 7.0 points after the offer engine) |
| Selection bias | Monitor: outcomes exist only for previously approved applicants |

Full details are in the [model card](docs/model_card.md) and [docs/audit_report.csv](docs/audit_report.csv).

## How this project was built

1. **Data exploration (EDA):** 307,511 applications across 7 linked tables: missing values, data errors, leakage traps and default patterns.
2. **Feature engineering:** features from credit bureau, past loans and instalment history, using 6-month, 12-month and all-time windows.
3. **Model comparison:** WoE scorecard, Random Forest, XGBoost and LightGBM compared on AUC, tuned with Optuna and tested with DeLong tests; monotonic LightGBM with isotonic calibration selected.
4. **Customer segmentation:** customers grouped by life stage and needs with K-Prototypes; groups checked for stability.
5. **Offer engine:** approval cut-off and offer size chosen by profit after expected loss, with a 50% EMI-to-income limit and a portfolio loss limit.
6. **Validation audit:** 23 checks on data quality, model accuracy, decision logic and fairness.
7. **Deployment:** the model and decision logic packaged as a tested Python module, with a live Streamlit demo.

## Project structure

```
credit-risk-decisioning/
├── notebooks/
│   ├── 01_eda_application.ipynb      # EDA: main application table
│   ├── 02_eda_history_tables.ipynb   # EDA: bureau, past loans, instalments
│   ├── 03_preprocessing.ipynb        # Feature engineering and data split
│   ├── 04_models.ipynb               # Model comparison, tuning, calibration, profit
│   ├── 05_segmentation.ipynb         # Customer segments (K-Prototypes)
│   ├── 06_offer_engine_v1.ipynb      # Offer engine and policy comparison
│   ├── 07_bandit_v2.ipynb            # Side study (simulation)
│   ├── 08_audits.ipynb               # Validation audit and fairness
│   ├── 09_deploy_artifacts.ipynb     # Files used by the demo
│   └── 10_results_figures.ipynb      # Result charts
├── src/predict.py                    # Decision logic used by the demo
├── tests/                            # pytest tests for the decision rules
├── models/                           # Champion model + settings (JSON)
├── docs/                             # Model card, results log, audit report, figures
├── streamlit_app.py                  # Live demo
├── requirements.txt                  # Demo packages
└── requirements-dev.txt              # Full analysis packages
```

## How to run

```bash
git clone https://github.com/ankita22feb/credit-risk-decisioning.git
cd credit-risk-decisioning
python -m venv .venv
.venv\Scripts\activate          # Windows  (macOS/Linux: source .venv/bin/activate)
pip install -r requirements-dev.txt
```

- **Demo only:** `streamlit run streamlit_app.py` (the champion model is included).
- **Tests:** `pytest`
- **Full analysis:** download the Kaggle data into `data/` and run the notebooks in order. Notebook 04 re-runs Optuna tuning and takes over an hour; saved results are already in `models/`.

The raw data is not included, in line with Kaggle's rules.

## Assumptions

| Assumption | Value | Effect |
|---|---|---|
| Loss if a borrower defaults (LGD) | 60% (tested 20–100%) | Changes profit size, not the model choice |
| Share of interest kept by the lender | 50% (tested 30–50%) | Changes profit size only |
| Offer acceptance rate | 85% | No effect on decisions (scales all options equally) |
| Affordability limit | EMI ≤ 50% of income | Based on the FOIR rule used by Indian lenders |

## Limitations

- **Selection bias:** the model learned only from previously approved applicants.
- **No out-of-time test:** the data has no application dates, so the split is random.
- **Age effect:** at equal other factors, an older applicant can occasionally get a slightly higher score; an age-constrained alternative costs 0.0019 AUC and is documented in the model card.
- **Data context:** the data is not from India and its currency is unspecified.

## Skills and tools

- **Programming and tools:** Python, pandas, NumPy, scikit-learn, LightGBM, XGBoost, Optuna, optbinning, SHAP, Matplotlib, Seaborn, pytest, Streamlit, Git/GitHub, Jupyter
- **Machine learning:** EDA, feature engineering, gradient boosting, hyperparameter tuning, monotonic constraints, probability calibration, K-Prototypes clustering, model validation, SHAP explainability
- **Credit risk:** probability of default, expected loss, WoE scorecard, FOIR affordability, risk-based offers, fairness testing, PSI monitoring

## References

- Niculescu-Mizil & Caruana. *Obtaining Calibrated Probabilities from Boosting.* [arXiv:1207.1403](https://arxiv.org/abs/1207.1403)
- *A Machine Learning Workflow to Address Credit Default Prediction* (2024). [arXiv:2403.03785](https://arxiv.org/abs/2403.03785)
- Kozodoi et al. *Fairness in Credit Scoring: Assessment, Implementation and Profit Implications.* [arXiv:2103.01907](https://arxiv.org/abs/2103.01907)
- *A critical review of the Population Stability Index.* [arXiv:2303.01227](https://arxiv.org/abs/2303.01227)

---

*Educational project. Not for real lending decisions or financial advice.*

**Author:** Ankita Rochlani
