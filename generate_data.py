"""
Generate synthetic customer support ticket data for a 3D-printing marketplace,
modeled loosely on the kind of support operation described in this project's README.

The data is entirely synthetic (no real customers, agents, or tickets), but it is
built with realistic, deliberate patterns so the analysis notebook has genuine
signal to uncover:

  1. A seasonal CSAT dip during the Nov-Dec order surge (more volume, longer
     response times, lower satisfaction).
  2. A process change (launch of direct customer <-> manufacturer messaging)
     on 2025-07-01 that reduces "production status" tickets and improves
     response time and CSAT for the "Shipping / Production Status" category
     from that point onward.
  3. A consistent negative relationship between response time and CSAT.
  4. Channel effects: chat tends to resolve faster and score higher than email.
"""

import numpy as np
import pandas as pd

rng = np.random.default_rng(42)

START_DATE = pd.Timestamp("2025-01-01")
END_DATE = pd.Timestamp("2026-06-30")
PROCESS_CHANGE_DATE = pd.Timestamp("2025-07-01")

CHANNELS = ["Email", "Chat", "Social"]
CHANNEL_WEIGHTS = [0.55, 0.35, 0.10]

CATEGORIES = [
    "Shipping / Production Status",
    "Product Quality",
    "Account / Billing",
    "Technical / File Upload",
    "Manufacturer Onboarding",
]
CATEGORY_WEIGHTS = [0.38, 0.22, 0.16, 0.14, 0.10]

AGENTS = [f"agent_{i:02d}" for i in range(1, 13)]

all_days = pd.date_range(START_DATE, END_DATE, freq="D")

rows = []
ticket_id = 100000

for day in all_days:
    month = day.month
    is_holiday_surge = month in (11, 12)

    # Base daily ticket volume, with a holiday surge and mild weekly seasonality
    base_volume = 22
    if is_holiday_surge:
        base_volume = 34
    weekday_factor = 0.7 if day.dayofweek >= 5 else 1.0  # quieter on weekends
    daily_volume = max(3, int(rng.normal(base_volume * weekday_factor, 4)))

    for _ in range(daily_volume):
        ticket_id += 1
        channel = rng.choice(CHANNELS, p=CHANNEL_WEIGHTS)
        category = rng.choice(CATEGORIES, p=CATEGORY_WEIGHTS)
        agent = rng.choice(AGENTS)

        # --- Response time model (hours) ---
        base_response = {"Email": 9.0, "Chat": 1.2, "Social": 5.0}[channel]

        if is_holiday_surge:
            base_response *= 1.6  # surge slows everyone down

        # Process-change effect: direct messaging feature cuts response time
        # for production-status queries after the launch date, because many
        # of them now get resolved without ever reaching a human agent.
        if category == "Shipping / Production Status" and day >= PROCESS_CHANGE_DATE:
            base_response *= 0.55

        response_time = max(0.1, rng.gamma(shape=2.0, scale=base_response / 2.0))

        # --- CSAT model (1-5), driven by response time + category + channel + noise ---
        csat_base = 4.3
        csat_base -= 0.35 if is_holiday_surge else 0
        csat_base -= 0.08 * np.log1p(response_time)  # slower replies hurt CSAT
        csat_base += {"Email": -0.05, "Chat": 0.25, "Social": -0.1}[channel]

        if category == "Shipping / Production Status" and day >= PROCESS_CHANGE_DATE:
            csat_base += 0.45  # customers happy to self-serve / faster resolution
        if category == "Product Quality":
            csat_base -= 0.15  # inherently a harder conversation

        csat_raw = rng.normal(csat_base, 0.65)
        csat_score = int(np.clip(round(csat_raw), 1, 5))

        resolution_time = response_time + max(0.1, rng.gamma(2.0, 3.0))

        rows.append(
            {
                "ticket_id": ticket_id,
                "date": day.date().isoformat(),
                "channel": channel,
                "category": category,
                "agent_id": agent,
                "response_time_hours": round(response_time, 2),
                "resolution_time_hours": round(resolution_time, 2),
                "csat_score": csat_score,
            }
        )

df = pd.DataFrame(rows)
df = df.sample(frac=1.0, random_state=42).reset_index(drop=True)  # shuffle row order
df.to_csv("data/support_tickets.csv", index=False)

print(f"Generated {len(df):,} synthetic tickets spanning {START_DATE.date()} to {END_DATE.date()}")
print(df.head())
