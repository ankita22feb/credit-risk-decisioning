# Credit Risk Decisioning System

An end-to-end machine learning system that decides **how risky** a loan applicant is,
**what type of customer** they are, and **what credit offer** to make —
while auditing whether the system is fooling itself.

## What it does
1. **Risk model (PD):** predicts each customer's probability of default
2. **Segmentation:** groups customers by needs and behaviour
3. **Offer engine:** chooses the most profitable safe offer (rules + contextual bandit)
4. **Audits:** checks leakage, calibration, reward hacking, affordability and fairness
5. **Deployment:** FastAPI service with monitoring

## Data
Home Credit Default Risk (Kaggle).
The data is **not included** in this repository.
Download it from Kaggle and place the CSV files in the `data/` folder.

## Project structure
- `notebooks/` — exploration and experiments, numbered in order
- `src/` — reusable code (shared by training and the API)
- `api/` — FastAPI service
- `tests/` — automated tests
- `models/` — saved models
- `docs/` — results log, validation report, model card

## How to run
```
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```
## Status

* [x] Project setup
* [x] Exploratory data analysis (all 7 tables)
* [x] Data preparation (119 features, stratified 60/20/20 split)
* [x] Risk model (PD): monotonic LightGBM champion, test AUC 0.783
  * [x] Scorecard (WoE + logistic regression, points)
  * [x] Random Forest, XGBoost, LightGBM, monotonic LightGBM
  * [x] Hyperparameter tuning (Optuna)
  * [x] Calibration, profit-based evaluation (DeLong + bootstrap tests), champion choice, final test
* [x] Life-stage and behavioural segmentation (6 segments, K-Prototypes)
* [x] Offer engine v1 (responsible: never more than asked, EMI ≤ 50% of income, loss budget)
* [x] Offer engine v2 (contextual bandit, simulation)
* [x] Audits (validation report: accuracy, fairness, proxies, stability, selection bias)
* [ ] Deployment

## Results (test set, 61,503 customers, never used for any decision)

| Model | AUC [95% CI] | Gini | KS | Profit vs approve-all* |
|---|---|---|---|---|
| WoE scorecard (40 features) | 0.764 [0.757, 0.770] | 0.527 | 0.393 | +96 M |
| **Monotonic LightGBM (champion, 116 features)** | **0.783 [0.777, 0.789]** | **0.566** | **0.427** | **+160 M** |

*Money units of the dataset; margin r = 20%, LGD = 60% (assumed; other values tested in notebook 04).
The model was chosen by profit, not accuracy. The top models tied on profit, so the safest one (monotonic) was picked.
## Key findings so far

* **Recent behaviour beats history:** a late EMI in the last 6 months raises default risk from 6.9% to 26%; older delays matter far less.
* **Leakage trap found:** "declined offer" records contain information written after the customer's decision, so they are not used to model acceptance.
* **Missing data carries meaning:** EXT_SOURCE_3 is missing mainly for customers with no credit-bureau history (70% vs 0.5%).
* **Feature strength depends on coverage:** a feature with AUC 0.741 was dropped in favour of one with 0.717 because it covered only 36% of customers.
* **Native categorical splits overfit:** LightGBM over-used a 58-level feature; smoothing improved validation AUC.
* **Monotonic constraints:** an unconstrained model moved risk the wrong way for 41–96% of customers on key features; constraints fixed this at a cost of ~0.003 AUC.
