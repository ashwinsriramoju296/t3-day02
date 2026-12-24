# Piece 1 PRD: CHURNGRID

- **Name:** CHURNGRID
- **Track / Piece:** Track 3 (AI-First Product Manager), Day 2 (2026-12-21), Piece 1
- **Industry (primary):** Telecommunication
- **Country buyer:** EU
- **Buyer archetype:** EU telecom operator (consumer fixed and mobile retention team)
- **Product type (rotation):** telecom tool
- **Dataset used:** Kaggle Telco Customer Churn (IBM sample), 7,043 rows, 21 columns. Repo slice: first 30 real rows (`data/telco_slice.csv`). Full file read during build: 7,043 rows, 1,869 churned, base rate 26.5%.

## Problem
Retention teams at EU telecom operators see a monthly list of subscribers who already left. They do not see the monthly margin that walks out with the next at-risk cohort, and they have no ranked queue that tells an agent which subscriber to call first. Calling every subscriber is too expensive. Calling only the loudest complainers misses quiet high-value subscribers on month-to-month contracts with fiber lines and electronic-check payment.

## Buyer
The buyer is the head of consumer retention at an EU telecom operator. The user is a retention agent or campaign manager. The economic buyer controls call-centre hours and save-offer budget. EU was chosen because operators there face high subscriber acquisition cost and strict consent rules that favour a self-hosted scorecard with explainable reasons over a black-box cloud model.

## Dataset
Kaggle Telco Customer Churn (IBM sample), 7,043 rows, 21 columns. The dataset is a public sample of a subscription telecom base; it is not EU operator data. The scorecard is therefore a method proof and must be retrained on the operator's own records during the pilot. Full-file checks: Month-to-month churn 42.7%, One year 11.3%, Two year 2.8%; Fiber optic 41.9% versus DSL 19.0%; Electronic check 45.3%.

## AI feature
A smoothed naive-Bayes additive log-odds scorecard over six categorical fields and a tenure band. For each subscriber it returns a churn band (HIGH at 0.35 or above, WATCH from 0.15, LOW below 0.15), the monthly value at risk in EUR (`probability x MonthlyCharges`), the top three drivers, and one action: contract offer for HIGH month-to-month subscribers, a 48-hour save call for other HIGH profiles, a support check-in for WATCH, and no outreach for LOW.

## Prototype
`t3d2/churn_grid.py` holds validation, training and prediction. `python3 -m t3d2.cli churngrid --data data/telco_slice.csv --customer '{...}'` prints JSON. Bad input (unknown contract value, negative tenure, missing field) returns a clear error. Tests are in `tests/test_churngrid.py`.

## PRD text
CHURNGRID is a retention triage product for EU telecom operators. It reads one subscriber record from the operator's billing or CRM export and returns four things on one screen: a churn risk band, the three fields that pushed the score, the monthly EUR value at risk, and one action the agent can take today. It does not replace the CRM. It runs beside it as a small scoring service with a JSON interface and a CLI for pilot use.

The core flow has four steps. First, the operator exports or streams subscriber fields into the service. Second, the scorecard scores each record and assigns HIGH, WATCH, or LOW. Third, the service computes monthly value at risk as score times monthly charge, so two HIGH subscribers are ordered by the margin that would leave. Fourth, the action map converts band and profile into one instruction: for a HIGH month-to-month subscriber, offer a contract upgrade; for another HIGH profile, call within 48 hours; for WATCH, send a support check-in; for LOW, do nothing.

The first release is deliberately narrow. It uses six categorical fields, a tenure band, and the monthly charge. It does not price offers and it does not predict lifetime value. The band thresholds are product defaults (0.35 and 0.15) and must be re-tuned against the operator's own save-rate data during the pilot. The naive-Bayes output is a ranking signal, not a calibrated probability, so the agent UI shows the band, drivers, and value at risk, not a raw certainty number. The PRD requires a calibration table from pilot data before any save budget is tied to the score.

A 90-day pilot succeeds when agents work HIGH records first, the operator confirms that the top three drivers match agent intuition on a sample of records, and the operator signs a monthly extension. No performance claim is made now.

## Pricing (EUR)
Proposed list prices for this product proof, not observed market prices: **EUR 5,500** one-time setup and CRM field mapping; **EUR 1,200 per month** per operator node for up to 100,000 subscribers; **EUR 0.008 per scored subscriber per month** above 100,000. Self-hosted deployment is included.

## GTM channel and first buyer archetype
Channel: founder-led direct sales to the retention or customer-care lead at an EU telecom operator, plus one regional CRM integrator for write-back. First buyer archetype: EU telecom operator.

## FDC creative asset idea
One-page brief text: title "CALL THE MARGIN, NOT THE LIST". Top line: "Your churn report shows who left. CHURNGRID shows what is about to leave." Three boxes: "Order by monthly value at risk", "Show the three reasons", "Give the agent one action". Footer: "Runs on your data. No black box."

## Thinking skills (5)
Economic, Probabilistic, Systems, Constraint, Decision.

## Key insight
Retention agents cannot act on a risk band alone; they act when the band is multiplied by the monthly margin at stake, so the product should sell a ranked value-at-risk queue, not a churn score.

## Decision
Rank subscribers by monthly value at risk and route one plain action per subscriber, while hiding the raw probability until pilot calibration exists.

## Risk killed
The risk of an unexplainable churn score being ignored by agents is killed by returning the top three drivers and one action with every score.

## Status
PASS. Prototype and tests run on the real 30-row Telco Customer Churn slice.
