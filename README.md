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
- [x] Project setup
- [ ] Exploratory data analysis
- [ ] Data preparation
- [ ] Risk model (PD)
- [ ] Segmentation
- [ ] Offer engine
- [ ] Audits
- [ ] Deployment