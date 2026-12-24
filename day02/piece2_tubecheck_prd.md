# Piece 2 PRD: TUBECHECK

- **Name:** TUBECHECK
- **Track / Piece:** Track 3 (AI-First Product Manager), Day 2 (2026-12-21), Piece 2
- **Industry (primary):** Bio Instrumentation
- **Country buyer:** Kuwait
- **Buyer archetype:** Kuwait hospital imaging department (bio instrumentation quality lead)
- **Product type (rotation):** Bio instrumentation tool
- **Dataset used:** Kaggle Chest X-Ray Images (Pneumonia), Paul Mooney, 5,856 images. Repo slice: header features of 24 real test-split JPEGs (`data/cxr_slice_features.csv`). Full slice read during build: 24 images (12 NORMAL, 12 PNEUMONIA folder label, not used at runtime).

## Problem
Imaging departments run quality checks on X-ray detector output, but the checks are manual and inconsistent. A technologist must notice that an export switched from 8-bit grayscale to RGB, that a detector dropped to a smaller capture size, or that image compression moved far away from the reference band. These faults reach the archive and the reading queue, and are found days later. The department needs a fast gate that checks acquisition consistency before an image enters the archive. It must not diagnose disease.

## Buyer
The buyer is the bio instrumentation or imaging quality lead at a Kuwait hospital. The user is a radiographer or archive technician. The economic buyer controls detector service contracts and PACS interface work. Kuwait was chosen because its hospital imaging departments run modern detectors and face a short list of equipment vendors, so an instrument-side QC gate can be piloted in one department.

## Dataset
Kaggle Chest X-Ray Images (Pneumonia), Paul Mooney, 5,856 images. The repo slice holds only header fields of 24 real test-split JPEGs: width, height, components, precision, file bytes, and bytes per pixel. The folder label in the source data is dropped before use. The reference median and MAD for bytes per pixel are built from these 24 real rows. This is a small calibration slice, not an accuracy benchmark.

## AI feature
A reference-band consistency gate. TUBECHECK computes a reference median and median absolute deviation for bytes per pixel from a real image slice, then checks each incoming image for hard faults (precision not 8-bit, components not grayscale, dimension below 300 px) and soft faults (bytes per pixel outside six MADs, dimension not seen in the reference). It returns PASS, REVIEW, or FLAG with one action: accept for archive, send to QC review, or reject and resend acquisition. Every response carries a fixed statement that the output is not a diagnosis.

## Prototype
`t3d2/tubecheck.py` holds validation, reference fitting and prediction. `python3 -m t3d2.cli tubecheck --reference data/cxr_slice_features.csv --image '{...}'` prints JSON. The module rejects missing fields, bad dimensions, non-grayscale or non-8-bit input, and non-numeric values. It never reads `split_label`. Tests are in `tests/test_tubecheck.py`.

## PRD text
TUBECHECK is a bio instrumentation quality gate for Kuwait hospital imaging departments. It inspects the acquisition metadata of each X-ray image before the image enters the archive. It answers one question: does this file look like a valid output from the configured detector? It does not look at lung tissue and it does not output a diagnosis.

The flow has four steps. First, the department exports the header fields of its own image set to build a reference: median bytes per pixel, median absolute deviation, and the set of dimensions in normal use. Second, each new image passes through the gate at the archive ingest point or as a daily batch. Third, the gate runs hard checks first: 8-bit precision, single grayscale component, and minimum dimension. Any hard fault returns FLAG with the action to reject the file and resend the acquisition. Fourth, if no hard fault exists, the gate compares bytes per pixel against the reference band and checks whether the capture size was seen before. A soft fault returns REVIEW for a human QC check; otherwise the image returns PASS and continues to the archive.

The first release is narrow on purpose. It uses six header fields and no pixel model. It does not grade image sharpness, exposure, or anatomy. Thresholds (six MADs and a 0.015 minimum margin) are product defaults set from the 24-image slice and must be recalibrated on the department's own normal images during the pilot. The 24-image reference is small, so the UI shows REVIEW for unfamiliar capture sizes instead of guessing. The output always carries the fixed line that TUBECHECK is not a medical device and does not diagnose disease. This line is part of the API contract, not a footnote.

A 60-day pilot succeeds when the department sees the gate on every ingest, technologists agree with a sample of FLAG and REVIEW decisions, and the quality lead signs a monthly extension. No accuracy number is claimed now.

## Pricing (KWD)
Proposed list prices for this product proof, not observed market prices: **KWD 1,900** one-time setup and reference calibration; **KWD 420 per month** per detector room or ingest node; **KWD 0.02 per image** above 20,000 images per month. On-premise deployment is included.

## GTM channel and first buyer archetype
Channel: direct pilot with the imaging quality lead, through one Kuwait medical-equipment service partner for PACS ingest work. First buyer archetype: Kuwait hospital imaging department.

## FDC creative asset idea
One-page brief text: title "CHECK THE DETECTOR, NOT THE PATIENT". Top line: "Bad detector output should never reach the archive." Three boxes: "Check bit depth and format", "Compare against your own reference", "Route exceptions to QC". Footer: "This tool does not diagnose disease."

## Thinking skills (5)
Safety, Constraint, Systems, Decision, Probabilistic.

## Key insight
Imaging quality leads will adopt an instrument-side gate only when its scope is visibly limited to acquisition consistency, so the product must sell a non-diagnostic QC check, not an AI reading tool.

## Decision
Limit TUBECHECK to header-field consistency checks and ship the non-diagnosis statement inside every API response and screen.

## Risk killed
The risk of a QC tool being mistaken for a diagnostic AI is killed by dropping disease labels, rejecting pixel-level claims, and returning the refusal band on every response.

## Status
PASS. Prototype and tests run on the real 24-image CXR feature slice.
