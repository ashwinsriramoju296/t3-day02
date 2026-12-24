# t3-day02: Track 3, Day 2 (2026-12-21) (AI-First Product Manager)

Day 2 catch-up. Three product proofs for three industries and three countries: Telecommunication (EU), Bio Instrumentation (Kuwait), Travel / Tourism (Monaco). No industry+country combination repeats an earlier piece.

| Piece | Product | Industry | Country | Dataset | Prototype |
|---|---|---|---|---|---|
| 1 | CHURNGRID | Telecommunication | EU | Kaggle Telco Customer Churn (IBM sample), 7,043 rows, 21 columns | `t3d2/churn_grid.py` |
| 2 | TUBECHECK | Bio Instrumentation | Kuwait | Kaggle Chest X-Ray Images (Pneumonia), Paul Mooney, 5,856 images | `t3d2/tubecheck.py` |
| 3 | VOYAGEFLOW | Travel / Tourism | Monaco | Kaggle Hotel Booking Demand, Antonio, Almeida, Nunes, Data in Brief 2019, 119,390 rows, 32 columns | `t3d2/voyageflow.py` |

PRDs with Problem, Buyer, Dataset, AI feature, Prototype, Pricing, GTM, Key insight, Decision, Risk killed, Status: `day02/piece1_churngrid_prd.md`, `day02/piece2_tubecheck_prd.md`, `day02/piece3_voyageflow_prd.md`.

## What is real and what is not
- All files in `data/` are real rows from the named public datasets (see `data/MANIFEST.md` for row counts and full-file checks). No simulated rows are committed.
- TUBECHECK reads header fields only. It does not diagnose disease. The folder label in the source dataset is dropped and never used at runtime. Every response carries the non-diagnosis statement.
- CHURNGRID and VOYAGEFLOW models are smoothed naive-Bayes scorecards. Their probabilities are ranking signals, not calibrated production probabilities.
- All prices are proposed list prices for these product proofs, not observed market prices.
- No client names, no client data, no invented links.

## Layout
```
t3d2/__init__.py
t3d2/churn_grid.py    CHURNGRID (EU telecom, real Telco slice)
t3d2/tubecheck.py     TUBECHECK (Kuwait bio instrumentation, real CXR header slice, no diagnosis)
t3d2/voyageflow.py    VOYAGEFLOW (Monaco travel, real Hotel Booking Demand slice)
t3d2/cli.py           CLI: churngrid, tubecheck, voyageflow
tests/                unittest suite (17 tests)
data/                 real dataset slices + MANIFEST.md
scripts/fetch_datasets.py  rebuild slices from public sources
day02/                one PRD per piece
```

## Run
```
cd t3-day02
python3 -m unittest discover -s tests -t . -v
python3 -m t3d2.cli churngrid --data data/telco_slice.csv --customer '{"Contract":"Month-to-month","InternetService":"Fiber optic","PaymentMethod":"Electronic check","TechSupport":"No","OnlineSecurity":"No","PaperlessBilling":"Yes","tenure":2,"MonthlyCharges":79.85}'
python3 -m t3d2.cli tubecheck --reference data/cxr_slice_features.csv --image '{"file_name":"SYN-0001.jpeg","width":1500,"height":1200,"components":1,"precision":8,"file_bytes":200000,"bytes_per_pixel":0.10}'
python3 -m t3d2.cli voyageflow --data data/hotel_slice.csv --booking '{"booking_ref":"SYN-1","market_segment":"Online TA","deposit_type":"No Deposit","customer_type":"Transient","lead_time":200,"total_of_special_requests":0,"previous_cancellations":0,"adr":120.0,"stays_in_weekend_nights":2,"stays_in_week_nights":3}'
```
Python 3.12, standard library only. No install step.

## Test result (real output, run 2026-12-24)
```
$ python3 -m unittest discover -s tests -t . 
Ran 17 tests in 0.013s

OK
```

## Full-data checks run during build (not committed)
- Telco Customer Churn: 7,043 rows, 1,869 churned, base rate 26.5%. Month-to-month 42.7% churn, One year 11.3%, Two year 2.8%. Fiber optic 41.9%, DSL 19.0%. Electronic check 45.3%.
- Hotel Booking Demand: 119,390 rows, 44,224 cancelled, base rate 37.0%. Resort Hotel 40,060 rows, 27.8% cancel. City Hotel 79,330 rows, 41.7% cancel. Deposit type "Non Refund" cancels 14,494 of 14,587 rows (99.4%, source-file quirk; not used to force policy).
- Chest X-Ray slice: 24 real test-split JPEG header rows read (12 NORMAL, 12 PNEUMONIA by folder). TUBECHECK found 0 hard faults; the slice is used as its own reference, so this is not an accuracy claim.

## BLOCKED-TOOL
- None for t3-day02. All allowed datasets were fetched from public sources and the tests ran.
