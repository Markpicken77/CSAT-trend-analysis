# CSAT Trend Analysis

Exploratory data analysis of customer support ticket data for a synthetic
online manufacturing marketplace, investigating why CSAT moves the way it
does over time and what's actually driving it.

**The business question:** Is customer satisfaction declining, holding
steady, or improving — and if it's changing, why?

This project is modeled on the type of support operation I worked in for
three years at a 3D-printing marketplace (email/chat support, manufacturing
partner onboarding, process improvement, and CSAT tracking). The dataset
here is **synthetic** — generated in this repo, not real customer data — but
built with deliberate, realistic patterns so the analysis surfaces genuine
signal rather than noise.

## Key findings

| Finding | Evidence |
|---|---|
| CSAT dips every Nov-Dec | Holiday-season average CSAT (3.94) sits well below the rest-of-year average (4.26), coinciding with a ~50% ticket volume spike |
| A self-serve feature measurably improved CSAT | Simulating the launch of a direct customer-manufacturer messaging feature, CSAT for the targeted ticket category rose from 4.19 to 4.52 and response time fell ~40% |
| Response time is a real CSAT driver | Correlation of roughly -0.25 between response time and CSAT, with a steady decline across the full range rather than a single threshold effect |
| Chat outperforms other channels | Fastest-responding channel also scores highest on CSAT |

## Charts

**Monthly CSAT trend vs. ticket volume**, with the process-change launch marked:

![Monthly CSAT trend](charts/01_monthly_csat_trend.png)

**Before/after impact of the direct messaging feature** on the ticket category it targeted:

![Before and after process change](charts/02_before_after_process_change.png)

**CSAT by category and channel:**

![CSAT by category and channel](charts/03_csat_by_category_channel.png)

**Response time vs. CSAT relationship:**

![Response time vs CSAT](charts/04_response_time_vs_csat.png)

## Repo structure

```
├── generate_data.py                       # builds the synthetic ticket dataset
├── analysis.py                            # standalone script that generates all charts
├── data/
│   └── support_tickets.csv                # generated dataset (~11k tickets, 18 months)
├── notebooks/
│   └── csat_trend_analysis.ipynb          # full analysis notebook with narrative
├── charts/                                # exported PNG charts
└── requirements.txt
```

## Running it yourself

```bash
pip install -r requirements.txt
python generate_data.py       # regenerates data/support_tickets.csv
python analysis.py            # regenerates charts/
jupyter notebook notebooks/csat_trend_analysis.ipynb
```

## Methodology notes

The dataset is generated with `numpy`'s random number generator using a fixed
seed for reproducibility. It deliberately encodes:

- **Seasonal volume/CSAT effects** — a Nov-Dec order surge that strains
  response times and lowers satisfaction.
- **A simulated process change** — a direct customer-manufacturer messaging
  feature launched 2025-07-01 that reduces response time and raises CSAT
  specifically for "Shipping / Production Status" tickets, mirroring a real
  improvement I helped identify and scope at my previous role.
- **A response-time -> CSAT relationship** baked into the CSAT model itself,
  so the correlation found in analysis reflects the generating assumptions
  (a useful sanity check that the analysis correctly recovers a known signal).

Full generation logic is in `generate_data.py`.

## About this project

This is the first piece of a data/analytics portfolio I'm building ahead of
an MSc in Business Analytics, drawing on my background in customer
experience and support operations. Feedback welcome.
