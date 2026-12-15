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
* [ ] Risk model (PD) — in progress
  * [x] Scorecard (WoE + logistic regression, points)
  * [x] Random Forest, XGBoost, LightGBM, monotonic LightGBM
  * [x] Hyperparameter tuning (Optuna)
  * [ ] Cross-validation, calibration, profit-based evaluation, champion choice
* [ ] Segmentation
* [ ] Offer engine
* [ ] Audits
* [ ] Deployment

## Results so far (validation set, 61,502 customers)

| Model | AUC | Gini | Note |
|---|---|---|---|
| Scorecard (40 features) | 0.759 | 0.519 | Fully explainable points (600 = 50:1 odds, PDO 20) |
| Random Forest | 0.763 | 0.525 | Untuned |
| XGBoost (tuned) | 0.784 | 0.567 | 2,941 trees, ~8 min to train |
| LightGBM (tuned) | 0.784 | 0.568 | ~1 min to train |
| Monotonic LightGBM (tuned) | 0.781 | 0.562 | 0% wrong-way risk moves vs 41–96% unconstrained |

## Key findings so far

* **Recent behaviour beats history:** a late EMI in the last 6 months raises default risk from 6.9% to 26%; older delays matter far less.
* **Leakage trap found:** "declined offer" records contain information written after the customer's decision, so they are not used to model acceptance.
* **Missing data carries meaning:** EXT_SOURCE_3 is missing mainly for customers with no credit-bureau history (70% vs 0.5%).
* **Feature strength depends on coverage:** a feature with AUC 0.741 was dropped in favour of one with 0.717 because it covered only 36% of customers.
* **Native categorical splits overfit:** LightGBM over-used a 58-level feature; smoothing improved validation AUC.
* **Monotonic constraints:** an unconstrained model moved risk the wrong way for 41–96% of customers on key features; constraints fixed this at a cost of ~0.003 AUC.