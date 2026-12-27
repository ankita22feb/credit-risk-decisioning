# Model Card: Credit Risk Decisioning System

**Author:** Ankita Rochlani · **Date:** December 2026
**Live demo:** https://credit-risk-decisioning-w7n5bwizad5xmlwtmlimga.streamlit.app/
**Code:** https://github.com/ankita22feb/credit-risk-decisioning

---

## 1. Overview

This system supports a lending decision in three steps:

1. **Risk estimation:** it predicts the probability that an applicant will default (fail to repay).
2. **Offer decision:** it recommends the full loan, a reduced loan (50% or 75%), no loan, or referral to a human reviewer.
3. **Explanation:** it reports the factors that most increased or decreased the applicant's risk.

The design goal is a system that is **accurate, profitable, affordable for the customer, fair, and safe on unusual cases**, not a model that only maximises a single score.

## 2. Intended use

| | |
|---|---|
| **Intended for** | Demonstrating how a credit decision system is built, evaluated and audited end to end |
| **Not intended for** | Real lending decisions, financial advice, or commercial use of the Kaggle data |
| **Users** | Recruiters, reviewers and students interested in applied machine learning for finance |

## 3. Data

- **Source:** Home Credit Default Risk (Kaggle): **307,511 applicants** across 7 linked tables (application details, credit bureau records, past applications and repayment histories).
- **Target:** whether the applicant had payment difficulties. The default rate is **8.07%**, so the classes are imbalanced.
- **Split:** 60% training, 20% validation (for model selection and tuning), 20% test (used **once**, for the final result). The split is stratified, so each part keeps the same 8.07% default rate.
- **Features:** 116 inputs, including external credit scores, income and loan ratios, age, employment length, and repayment behaviour summarised over the last 6 months, 12 months and all time.
- **Excluded on purpose:** gender (a protected attribute) and information about the defaults of an applicant's social circle (a fairness concern; removing it caused no loss in accuracy).
- **Privacy:** the raw data is not redistributed, in line with Kaggle's rules.

## 4. Model selection

Five models were trained and compared on the validation set:

| Model | Validation AUC | Observation |
|---|---|---|
| Weight-of-Evidence scorecard (logistic regression) | 0.759 | Industry-standard baseline; transparent but least accurate |
| Random Forest | 0.763 | Marginal gain over the scorecard |
| XGBoost | 0.784 | Among the strongest |
| LightGBM | 0.784 | Among the strongest |
| **Monotonic LightGBM** | **0.781** | **Selected** |

*AUC measures ranking quality: the probability that a randomly chosen defaulter receives a higher risk score than a randomly chosen good payer (0.5 = random, 1.0 = perfect).*

**Selection rationale**

- **Statistical tie at the top.** A DeLong test (a standard test for comparing two AUCs) showed no significant difference among the three strongest models, and a bootstrap comparison showed their profits were also tied.
- **Logical behaviour.** The selected model enforces **28 monotonic constraints**: for example, more late payments can never lower predicted risk. Unconstrained models violated this logic for 41–96% of customers on key features; the constrained model never does.
- **Small cost.** The constraints cost about **0.003 AUC**.
- **Pre-defined rule.** The selection rule was fixed in advance: shortlist by AUC, then compare calibration, then profit, and break ties in favour of the safer model.

**Final test result:** AUC **0.783** for the selected model vs **0.764** for the scorecard, on 61,503 unseen applicants.

## 5. Development process

Each improvement was driven by a specific problem found during evaluation:

| Problem identified | Action taken | Outcome |
|---|---|---|
| LightGBM overfitted a 58-category feature (employer type) | Applied category smoothing | Better validation AUC |
| Predictions sometimes moved in an illogical direction | Added monotonic constraints | 0% wrong-direction moves |
| Raw probabilities were slightly miscalibrated | Applied isotonic calibration (maps scores to observed default rates) | Calibration error of 0.0025 |
| Accuracy favoured the wrong approval cutoff | Chose the cutoff that maximises expected profit (24.5% risk) | +160 M profit vs approving everyone |
| Social-circle features raised fairness concerns | Removed them | No loss in accuracy |
| A profit-only offer engine upsold 73.5% of customers (reward hacking) | Capped offers at the requested amount and required affordable payments | No upselling; no unaffordable loans |
| Extreme applicants were approved with unrealistically low risk | Referred out-of-range applications to manual review | 2.6% referred; their default rate is twice the average |

## 6. Performance

Measured on the held-out test set (61,503 applicants):

| Metric | Result | Interpretation |
|---|---|---|
| AUC | **0.783** (95% CI 0.777–0.789) | Ranks a defaulter above a good payer 78% of the time; the scorecard reaches 0.764 |
| Calibration error (ECE) | **0.0025** | Predicted default rates match observed rates; in all 10 risk groups, observed ÷ predicted lies between 0.94 and 1.09 |
| Profit vs approving everyone | **+160 M** | Under the main business assumptions; the scorecard gives +96 M |
| Default rate among approved | **6.41%** | vs 8.07% if every applicant were approved |

The model performs equally well on cash loans (AUC 0.783) and on applicants who were refused credit in the previous year (AUC 0.782).

## 7. Decision policy and safeguards

- **Profit with risk control:** for each applicant, the engine evaluates 50%, 75% and 100% of the requested amount and chooses the option with the best expected profit after accounting for expected loss, within a portfolio loss budget.
- **Responsible lending:** the offer never exceeds the requested amount, and the monthly instalment must not exceed 50% of income.
- **Human review:** if any input falls outside the range covered by 99.8% of past customers, or all external credit scores are very low, the application is referred to a person rather than decided automatically.
- **Automated testing:** 11 tests verify these rules, the monotonic behaviour, robustness to unusual inputs, and that the deployed code reproduces the notebook results exactly.

## 8. Validation (audit)

The system was reviewed with **23 checks**, in the style of an independent model-validation review.

**Summary:** 17 passed · 3 require monitoring · 0 failed · 3 side-study checks with no pass/fail outcome.

| Area | Check | Result |
|---|---|---|
| **Data** | No feature uses information from after the decision (leakage) | ✅ Pass |
| | Missing values carry information and are handled explicitly | ✅ Pass |
| | Outcomes exist only for previously approved applicants (selection bias) | ⚠️ Monitor; mitigated by human review |
| **Model** | Ranking quality (AUC 0.783) | ✅ Pass |
| | Calibration in every risk group | ✅ Pass |
| | Logical (monotonic) behaviour | ✅ Pass |
| | Stability on new applicants (population stability index) | ✅ Pass, with ongoing monitoring |
| | Robustness of the model choice to the business assumptions | ✅ Pass |
| **Segmentation** | The six customer segments are stable, distinct from risk, and useful | ✅ Pass |
| **Decision integrity** | Profit formula includes losses (otherwise profit is overstated by 43%) | ✅ Fixed |
| | No upselling beyond the requested amount | ✅ Fixed |
| | No unaffordable loans (1,300 removed) | ✅ Fixed |
| **Fairness** | Equal treatment of women and men (approval ratio 0.97) | ✅ Pass |
| | Gender is not inferred through other features (proxy check) | ✅ Pass |
| | Equal treatment across age groups | ⚠️ Monitor; gap of 7.0 points |
| | Offer size across age groups | ⚠️ Monitor; reduced loans for 16% of under-25s vs 6% of over-55s |

All three monitored items have identified causes: the data contains only approved applicants, and young applicants have short credit histories.

## 9. Fairness analysis

| Group | Finding |
|---|---|
| **Gender** | ✅ Approval rates are nearly equal (ratio 0.97; the common "four-fifths" rule requires at least 0.80). Other features can predict gender, but the risk score barely reflects it (AUC 0.571, close to random). |
| **Age** | ⚠️ Applicants under 25 who would repay are approved less often than those over 55 (gap of 7.8 points). |

**Explanation of the age gap:** young applicants have short credit histories, so good and risky young applicants look similar in the data. The model is equally well calibrated for every age group; when two groups genuinely differ in risk, a model cannot be perfectly calibrated and give equal approval rates to good payers at the same time. Offering reduced loans instead of rejections narrows the gap to **7.0 points**.

**Mitigation considered:** removing occupation, the strongest gender-related feature, narrowed the gender gap only by lowering approvals for women ("levelling down"), so it was not adopted.

## 10. Assumptions

Some business inputs are not available in the data, so they were set as assumptions and stress-tested:

| Assumption | Value | Basis | Sensitivity test | Effect |
|---|---|---|---|---|
| Interest margin | Per customer, by loan length | Derived from 312,534 past loans | Tested | Size of profit only |
| Share of interest retained by the lender | 50% | Assumption | 30% and 50% | Size of profit only |
| Loss if a borrower defaults (LGD) | 60% | Assumption (no recovery data) | 20% to 100% | Size of profit only; the selected model remains best |
| Offer acceptance rate | 85% | Assumption | Not required | None; it scales all options equally |

**Conclusion:** the assumptions affect the size of the profit estimates, but not the model choice, calibration, fairness results or decision rules.

## 11. Limitations

- **Selection bias:** the model learned only from applicants who were approved in the past, so it is less reliable for very unusual applicants. Human review handles these cases, but unusual *combinations* of normal values are not detected.
- **No out-of-time validation:** the data has no application dates, so the split is random rather than past-versus-future.
- **Age effect:** with all other factors equal, an older applicant can occasionally receive a slightly higher risk score. An alternative model with an age constraint was tested and costs only 0.0019 AUC. It is not legally required in India (the RBI Fair Practices Code covers sex, caste and religion), but rules such as US Regulation B would require it.
- **Data context:** the data is not from India and its currency is unspecified; the affordability rule follows Indian practice.

## 12. Monitoring recommendations

If deployed in practice, the following should be reviewed monthly:

- **Population stability:** whether new applicants resemble the training population, including changes in missing values.
- **Calibration:** whether predicted default rates still match observed defaults as outcomes arrive.
- **Fairness:** approval rates and good-payer approval rates by gender and age.
- **Policy compliance:** the share of applications referred to human review, and zero breaches of the affordability rule.

A review or retraining should be triggered if the population shifts significantly or if observed ÷ predicted default rates move outside the range 0.8 to 1.2.
