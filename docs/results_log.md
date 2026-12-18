# Results Log

Write one entry every time you run something that matters.
Only write numbers you actually got from running the code.

| Date | Notebook / step | What I tried | Settings | Result | Notes / next step |
|---|---|---|---|---|---|
| 13-12-2026 | Setup | Project structure, venv, packages | Python 3.13.7 | All packages OK | — |
| 13-12-2026 | 01 EDA application | Shape, target, missing, placeholders | 307,511 × 122 | Default 8.07%; DAYS_EMPLOYED 365243 for 55,374 (5.40% vs 8.66%); EXT_SOURCE strongest (AUC 0.66–0.68) | Keep NaN + flags; no leakage found |
| 13-12-2026 | 02 EDA history tables | All 6 history tables | — | Recent late EMI (12m) 6.7% → 24.8% default; card use 5.6% → 19.0%; new loans 12m 5.9% → 18.1% | Recency matters most |
| 13-12-2026 | 02 Leakage check | "Unused offer" rows | Consumer loans | Offered = asked 100% and post-loan dates empty → leak | No acceptance model from these rows |
| 14-12-2026 | 03 Preprocessing | Features from 7 tables, 6m/12m windows | — | 307,511 × 135; 119 model clues | Split 60/20/20, test locked |
| 15-12-2026 | 03 Feature checks | AUC + Mann-Whitney, correlation > 0.9 | Train only | EXT_MEAN 0.717; EXT_PRODUCT 0.741 but only 36% coverage → dropped | Coverage-first rule |
| 15-12-2026 | 04 Scorecard | WoE + logistic regression | IV ≥ 0.02, VIF < 5, no wrong signs | 40 clues, VAL AUC 0.759; 600 pts ≈ 2% default | Baseline |
| 15-12-2026 | 04 Tree models | RF, XGBoost, LightGBM, monotonic LightGBM | Optuna on 30% sample | VAL AUC: RF 0.763, XGB 0.784, LGBM 0.784, monotonic 0.781 | Top 3 tied (DeLong) |
| 15-12-2026 | 04 Monotonic check | Wrong-way risk moves | 1,000 VAL customers | Normal 41–96% → monotonic 0% | Cost ~0.003 AUC |
| 15-12-2026 | 04 Calibration | Isotonic, cross-fit on VAL | — | ECE ≤ 0.004 before calibration | No SMOTE → already honest |
| 15-12-2026 | 04 Profit | Best cutoff by profit | r 20%, LGD 60% | Cutoff ≈ 25% (= theory); champion +153 M vs approve-all; accuracy lower than approve-all | Accuracy is the wrong metric |
| 15-12-2026 | 04 Bootstrap + champion | 1,000 resamples | — | Top 3 tied on profit; all beat scorecard (+70 M) | Champion = monotonic LightGBM (safer) |
| 15-12-2026 | 04 Profit-formula audit | Revenue-only formula | — | Would overstate profit by 43% and approve 99.7% | Losses must be in the formula |
| 15-12-2026 | 04 Robustness | 9 scenarios, EMP-style, LGD stress | LGD 20–100% | Model ranking unchanged everywhere; robust cutoff 16% | Exact ₹ depends on assumptions |
| 15-12-2026 | 04 Ablations | Without EXT / without social circle | — | No EXT: AUC −0.027; no social circle: no change → removed | Champion v1.1, 116 clues |
| 15-12-2026 | 04 FINAL TEST | Champion vs scorecard, run once | Test 61,503 | AUC 0.783 vs 0.764; KS 0.427; ECE 0.0025; +160 M vs approve-all | No overfitting to VAL |
| 15-12-2026 | 05 Segmentation | K-Prototypes on 17 clues | k = 3–8, 15k sample | k = 6 (elbow + ARI 0.91) | 6 named segments |
| 15-12-2026 | 05 Audits | Risk, product use, fairness, PD gain | VAL | Risk V 0.119; product V 0.148; women/men approval ratio 0.970; no PD gain (p 0.26) | Segments ≠ risk |
| 18-12-2026 | 05 Independent check | Re-cluster on life-stage clues only | 12 clues | Product V 0.107 vs 0.148 (~70% kept) | Not just circular |
| 18-12-2026 | 06 Re-score by amount | PD at 50/75/100/125% of asked | VAL | Mean PD 6.3 / 6.9 / 8.1 / 10.1% | Bigger loan = higher risk |
| 18-12-2026 | 06 Greedy engine | Max profit, up to 125% | r 20%, LGD 60% | 73.5% upsold; loss +29% | Reward hacking |
| 18-12-2026 | 06 Policy comparison | Asked / greedy / responsible / no EMI rule / volume | VAL | Responsible: −4.4% loss, +2.8 pts served, 0 unaffordable; no EMI rule: 1,300 unaffordable | Never more than asked |
| 18-12-2026 | 06 Own rates + loss budget | Margin from loan length; budget 1,034 M | Bank keeps 50% | +20 M profit at same loss; wins or ties 6/6 scenarios | Final offer engine v1 |
| 18-12-2026 | 07 Simulator | 3 worlds: Easy (simple formula), Hard (champion), Real (actual outcomes) | TEST 61,503; 10 agent clues | Easy AUC 0.740, Hard 0.783, corr 0.811; r_i median 33.7% | Simulator realistic |
| 18-12-2026 | 07 Bandit games | Random / Greedy / Thompson / Reference | 100 apply, top 20, 300 rounds × 20 games | Learners 91–94% of Reference profit; Random ~41% | Learning from scratch works |
| 18-12-2026 | 07 Thompson vs Greedy | Paired difference, 95% range | Rupee ranking | Easy +14 (not sure); Hard +58 [+25, +91], 17/20; Real +15 (not sure) | Thompson clearly better only in Hard |
| 18-12-2026 | 07 Segment check | Approval rate per segment | Rupee ranking | Retirees ~6%, Young starters <1%, high earners ~48% (even Reference) | Loan-size bias |
| 18-12-2026 | 07 Per-rupee ranking | Rank by profit per rupee lent | Real world, 20 games | All segments 16–25%; Thompson − Greedy −49 [−82, −16], 5/20 | No universal winner |
| 18-12-2026 | 08 Accuracy + calibration | AUC, deciles, decisions at cutoff | TEST | AUC 0.7827; 10/10 deciles 0.94–1.09; approve 94.6%, recall 25%, approved default 6.41% | PASS |
| 18-12-2026 | 08 Fairness | 4/5ths, difference, good-payer gap | TEST + VAL | Gender PASS (0.972 / 0.027 / 0.018); age gap 0.078; v1 offers cut it to 0.070 | Age = INVESTIGATE |
| 18-12-2026 | 08 Proxies | Guess gender from clues; drop occupation | TEST + VAL | Clues 0.897 vs score 0.571; no occupation −0.0006 AUC, levelling down | Champion kept |
| 18-12-2026 | 08 Stability (PSI) | Train vs application_test | 48,744 new | All < 0.10 except contract type 0.212; cash AUC 0.783 | PASS (monitor) |
| 18-12-2026 | 08 Selection bias | Customers by past refusals | TEST | Refused last year: default 11.8%, AUC 0.782, ratio 1.016 | Model holds; never-approved unseen |
| 18-12-2026 | 08 Validation report | 23 audits | — | 17 PASS, 3 INVESTIGATE, 0 FAIL | docs/audit_report.csv |
| 18-12-2026 | 08 Accuracy + calibration | AUC, deciles, decisions at cutoff | TEST | AUC 0.7827; 10/10 deciles 0.94–1.09; approve 94.6%, recall 25%, approved default 6.41% | PASS |
| 18-12-2026 | 08 Fairness | 4/5ths, difference, good-payer gap | TEST + VAL | Gender PASS (0.972 / 0.027 / 0.018); age gap 0.078; v1 offers cut it to 0.070 | Age = INVESTIGATE |
| 18-12-2026 | 08 Proxies | Guess gender from clues; drop occupation | TEST + VAL | Clues 0.897 vs score 0.571; no occupation −0.0006 AUC, levelling down | Champion kept |
| 18-12-2026 | 08 Stability (PSI) | Train vs application_test | 48,744 new | All < 0.10 except contract type 0.212; cash AUC 0.783 | PASS (monitor) |
| 18-12-2026 | 08 Selection bias | Customers by past refusals | TEST | Refused last year: default 11.8%, AUC 0.782, ratio 1.016 | Model holds; never-approved unseen |
| 18-12-2026 | 08 Validation report | 23 audits | — | 17 PASS, 3 INVESTIGATE, 0 FAIL | docs/audit_report.csv |

## Decisions
Record important choices and why you made them.

- 13-12-2026: Using Home Credit Default Risk dataset (7 linked tables, past applications).
- 13-12-2026: No SMOTE: it distorts probabilities, which the profit calculations depend on.
- 13-12-2026: "Unused offer" rows can't train an acceptance model (leakage) → acceptance uses scenarios.
- 15-12-2026: Keep AMT_CREDIT in the data (needed for profit) even though it isn't a model clue.
- 15-12-2026: LightGBM text clues with smoothing (native categories overfit ORGANIZATION_TYPE).
- 15-12-2026: Champion chosen by a fixed rule: AUC shortlist → calibration → profit → tie goes to the safer model.
- 15-12-2026: Removed social-circle clues for fairness (no measurable loss).
- 18-12-2026: Renamed to "life-stage and behavioural segmentation" (no survey data on actual needs).
- 18-12-2026: Offer engine never offers more than the customer asked (responsible lending); EMI ≤ 50% of income; portfolio loss budget.
- 18-12-2026: Bandit kept as a side study (not deployed). Stopped after the planned tests, with no tuning until Thompson wins. Per-rupee ranking is fairer when the budget is money.
- 18-12-2026: Kept occupation in the champion (removing it mainly lowers women's approvals = levelling down). No age-based cutoffs; offer engine v1's smaller loans used to narrow the age gap. Monitoring PSI must include missing values.
- 18-12-2026: Kept occupation in the champion (removing it mainly lowers women's approvals = levelling down). No age-based cutoffs; offer engine v1's smaller loans narrow the age gap. Monitoring PSI must include missing values.

## Questions / things to check later
- LGD and EAD are assumptions (no recovery data); r partly checked from past loans (~48% a year).
- Per-customer interest rate (by product and loan length) in the offer engine.
- Today's applications are only cash and revolving loans, so product switching can't be tested directly.
- Age-related approval gap (Young starters 90% vs Retirees 98%) → check in the audits.
- Bandit: simulation only; Real world replays customers Home Credit already approved (selection bias) → reject inference in audits.