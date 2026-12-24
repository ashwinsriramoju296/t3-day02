# Data manifest: t3-day02

All files in this folder are real data from the named public datasets. No simulated rows.

| File | Source dataset | Real rows | Rows in full file | How it was made |
|---|---|---|---|---|
| `telco_slice.csv` | Kaggle Telco Customer Churn (IBM sample), 7,043 rows, 21 columns | 30 | 7,043 | First 30 data rows of `WA_Fn-UseC_-Telco-Customer-Churn.csv` from the public zip `https://www.kaggle.com/api/v1/datasets/download/blastchar/telco-customer-churn`, read 2026-12-24 |
| `hotel_slice.csv` | Kaggle Hotel Booking Demand, Antonio, Almeida, Nunes, Data in Brief 2019, 119,390 rows, 32 columns | 30 | 119,390 | First 30 data rows of `hotel_bookings.csv` from the public zip `https://www.kaggle.com/api/v1/datasets/download/jessemostipak/hotel-booking-demand`, read 2026-12-24. All 30 rows are Resort Hotel. |
| `cxr_slice_features.csv` | Kaggle Chest X-Ray Images (Pneumonia), Paul Mooney, 5,856 images | 24 images (12 NORMAL, 12 PNEUMONIA by folder) | 5,856 images | Header fields only from 24 real test-split JPEGs range-fetched from the public zip `https://www.kaggle.com/api/v1/datasets/download/paultimothymooney/chest-xray-pneumonia`, read 2026-12-24. No image bytes are stored. |

## Notes
- `cxr_slice_features.csv` has no pixel data. `split_label` exists only because the source dataset is organised by folder; TUBECHECK never reads it and outputs no diagnosis.
- Full-file checks run during build: Telco 7,043 rows, 1,869 churned (26.5%); Hotel 119,390 rows, 44,224 cancelled (37.0%), Resort 27.8% cancel.
- Rebuild with `python3 scripts/fetch_datasets.py --out data/full`.
