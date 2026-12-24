# Piece 3 PRD: VOYAGEFLOW

- **Name:** VOYAGEFLOW
- **Track / Piece:** Track 3 (AI-First Product Manager), Day 2 (2026-12-21), Piece 3
- **Industry (primary):** Travel / Tourism
- **Country buyer:** Monaco
- **Buyer archetype:** Monaco inbound travel operator (agency booking desk)
- **Product type (rotation):** observation dashboard
- **Dataset used:** Kaggle Hotel Booking Demand, Antonio, Almeida, Nunes, Data in Brief 2019, 119,390 rows, 32 columns. Repo slice: first 30 real rows, all Resort Hotel (`data/hotel_slice.csv`). Full file read during build: 119,390 rows, 44,224 cancelled, base rate 37.0%.

## Problem
A Monaco inbound travel operator holds hotel inventory on behalf of agency and direct clients. Long-lead agency bookings cancel late and leave paid room nights unsold at peak events. The booking desk confirms every reservation the same way, and it sees cancellation patterns only after the arrival date. It needs a way to rank incoming bookings by cancellation risk and by EUR value at risk, so the desk can reconfirm or hold a flexible option on the right bookings first.

## Buyer
The buyer is the head of reservations at a Monaco inbound travel operator or destination management company. The user is a booking-desk agent. The economic buyer controls room-night commitments and agency credit. Monaco was chosen because the market is small, event-driven, and high-value per room night, so even a modest reduction in late cancellations matters to a compact buyer list.

## Dataset
Kaggle Hotel Booking Demand, Antonio, Almeida, Nunes, Data in Brief 2019, 119,390 rows, 32 columns. The repo slice is the first 30 real rows (all Resort Hotel) for offline tests. The full file was read during build: 37.0% cancel rate; Resort Hotel rows cancel at 27.8%; City Hotel at 41.7%. The source file has a quirk: Non Refund bookings are 99.4% cancelled. The product does not use deposit type to force any policy and reports the quirk in its notes.

## AI feature
A smoothed naive-Bayes cancellation scorecard over market segment, deposit type, customer type, lead-time band, special-request band, and previous-cancellation band. Output per booking: cancellation band (HIGH at 0.35 or above, WATCH from 0.20, LOW below 0.20), booking value in EUR (`adr x nights`), value at risk in EUR (`probability x booking value`), the top three drivers, and one action: reconfirm with the agency and hold a flexible option, send a travel advisory, or confirm as booked. The score is a ranking signal, not a calibrated probability.

## Prototype
`t3d2/voyageflow.py` holds validation, training and prediction. `python3 -m t3d2.cli voyageflow --data data/hotel_slice.csv --booking '{...}'` prints JSON. Input validation rejects bad deposit types, negative lead time, negative nights, missing fields, and empty booking references. Tests are in `tests/test_voyageflow.py`.

## PRD text
VOYAGEFLOW is a booking-risk dashboard for a Monaco inbound travel operator. It reads one booking record and returns a cancellation band, the booking value, the EUR value at risk, the three fields that pushed the score, and one desk action. It does not block a booking and it does not change the price of a room. It sits beside the booking system as a scoring service with a JSON interface and a CLI for pilot use.

The flow has four steps. First, the operator sends new and changed bookings from its booking desk export, with only descriptive fields and no client personal data. Second, the scorecard scores each booking and assigns HIGH, WATCH, or LOW. Third, the service computes booking value as daily rate times nights, then value at risk as score times booking value. Fourth, the desk sorts by value at risk and applies the action map: for HIGH, reconfirm with the agency and hold a flexible option; for WATCH, send a short travel advisory; for LOW, confirm as booked.

The first release is narrow. It uses three categorical fields, three numeric bands, and the daily rate. It does not forecast destination demand and it does not automate refunds. The band thresholds (0.35 and 0.20) are product defaults and must be re-tuned on the operator's own season data. The PRD records the source-file quirk that Non Refund rows cancel at 99.4% and forbids the service from using deposit type to force a non-refundable policy. A pilot also checks that the "hold option" action fits each hotel partner's contract before an agent uses it.

A 90-day pilot succeeds when the desk works HIGH bookings first, the operator confirms the top drivers match desk experience on a sample, and the head of reservations asks to keep the dashboard for the next season.

## Pricing (EUR)
Proposed list prices for this product proof, not observed market prices: **EUR 3,800** one-time setup and booking export mapping; **EUR 750 per month** for one desk of up to 25 agents; **EUR 0.15 per scored booking** above 10,000 bookings per month.

## GTM channel and first buyer archetype
Channel: founder-led direct sales to the head of reservations at a Monaco travel operator, plus one local hospitality consultant for hotel-partner introductions. First buyer archetype: Monaco inbound travel operator.

## FDC creative asset idea
One-page brief text: title "KNOW WHICH ROOM NIGHT IS AT RISK". Top line: "Late agency cancellations should not surprise the desk." Three boxes: "Rank by value at risk", "See the reasons in plain words", "Reconfirm or hold the right option". Footer: "Advisory only. The desk decides."

## Thinking skills (5)
Economic, Sequential, Empathy, Probabilistic, Decision.

## Key insight
A travel desk cannot act on cancellation probability alone; it acts when risk is weighted by the EUR room-night value at stake, so the product should rank bookings by value at risk and give one desk action.

## Decision
Ship an advisory dashboard ranked by value at risk and never let the service refuse, reprice, or auto-cancel a booking.

## Risk killed
The risk of a source-data quirk driving unsafe deposit policy is killed by keeping deposit rules as a human choice and flagging the 99.4% Non Refund quirk in the product notes.

## Status
PASS. Prototype and tests run on the real 30-row Hotel Booking Demand slice.
