"""
CSAT trend analysis over the synthetic support ticket dataset.
Produces the charts referenced in the notebook and README.
"""

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns

sns.set_theme(style="whitegrid", palette="deep")
plt.rcParams["figure.dpi"] = 110

PROCESS_CHANGE_DATE = pd.Timestamp("2025-07-01")

df = pd.read_csv("data/support_tickets.csv", parse_dates=["date"])
df["month"] = df["date"].dt.to_period("M").dt.to_timestamp()

# ---------------------------------------------------------------
# 1. Overall monthly CSAT trend
# ---------------------------------------------------------------
monthly = df.groupby("month").agg(
    avg_csat=("csat_score", "mean"),
    ticket_volume=("ticket_id", "count"),
).reset_index()

fig, ax1 = plt.subplots(figsize=(10, 5))
ax2 = ax1.twinx()

ax2.bar(monthly["month"], monthly["ticket_volume"], width=20, color="#c9d6e3", label="Ticket volume", zorder=1)
ax1.plot(monthly["month"], monthly["avg_csat"], color="#d0342c", marker="o", linewidth=2.5, zorder=3, label="Avg CSAT")
ax1.axvline(PROCESS_CHANGE_DATE, color="#2c6e49", linestyle="--", linewidth=1.5, zorder=2)
ax1.text(PROCESS_CHANGE_DATE, ax1.get_ylim()[1] if ax1.get_ylim()[1] else 4.6, "  Direct messaging\n  feature launched",
         color="#2c6e49", fontsize=9, va="top")

ax1.set_ylabel("Average CSAT (1-5)")
ax2.set_ylabel("Monthly ticket volume")
ax1.set_ylim(3.2, 4.8)
ax1.set_title("Monthly CSAT Trend vs. Ticket Volume")
ax1.set_xlabel("Month")
fig.tight_layout()
fig.savefig("charts/01_monthly_csat_trend.png")
plt.close(fig)

# ---------------------------------------------------------------
# 2. Before / after process change (Shipping / Production Status only)
# ---------------------------------------------------------------
shipping = df[df["category"] == "Shipping / Production Status"].copy()
shipping["period"] = np.where(shipping["date"] < PROCESS_CHANGE_DATE, "Before", "After")

summary = shipping.groupby("period").agg(
    avg_csat=("csat_score", "mean"),
    avg_response_hours=("response_time_hours", "mean"),
    ticket_count=("ticket_id", "count"),
).reindex(["Before", "After"])

fig, axes = plt.subplots(1, 2, figsize=(10, 4.5))
axes[0].bar(summary.index, summary["avg_csat"], color=["#c9d6e3", "#2c6e49"])
axes[0].set_title("Avg CSAT: Shipping/Production Tickets")
axes[0].set_ylim(0, 5)
for i, v in enumerate(summary["avg_csat"]):
    axes[0].text(i, v + 0.08, f"{v:.2f}", ha="center", fontweight="bold")

axes[1].bar(summary.index, summary["avg_response_hours"], color=["#c9d6e3", "#2c6e49"])
axes[1].set_title("Avg Response Time (hrs): Shipping/Production Tickets")
for i, v in enumerate(summary["avg_response_hours"]):
    axes[1].text(i, v + 0.15, f"{v:.1f}h", ha="center", fontweight="bold")

fig.suptitle("Impact of Direct Customer <-> Manufacturer Messaging Feature", fontweight="bold")
fig.tight_layout()
fig.savefig("charts/02_before_after_process_change.png")
plt.close(fig)

# ---------------------------------------------------------------
# 3. CSAT by category and channel
# ---------------------------------------------------------------
fig, axes = plt.subplots(1, 2, figsize=(12, 5))

cat_order = df.groupby("category")["csat_score"].mean().sort_values().index
sns.barplot(data=df, y="category", x="csat_score", order=cat_order, ax=axes[0], errorbar=None, color="#4c72b0")
axes[0].set_title("Avg CSAT by Ticket Category")
axes[0].set_xlabel("Average CSAT")
axes[0].set_ylabel("")
axes[0].set_xlim(0, 5)

chan_order = df.groupby("channel")["csat_score"].mean().sort_values().index
sns.barplot(data=df, x="channel", y="csat_score", order=chan_order, ax=axes[1], errorbar=None, color="#55a868")
axes[1].set_title("Avg CSAT by Channel")
axes[1].set_ylabel("Average CSAT")
axes[1].set_ylim(0, 5)

fig.tight_layout()
fig.savefig("charts/03_csat_by_category_channel.png")
plt.close(fig)

# ---------------------------------------------------------------
# 4. Response time vs CSAT relationship
# ---------------------------------------------------------------
fig, ax = plt.subplots(figsize=(8, 5))
bins = pd.qcut(df["response_time_hours"], q=10, duplicates="drop")
binned = df.groupby(bins, observed=True).agg(
    avg_csat=("csat_score", "mean"),
    avg_response=("response_time_hours", "mean"),
).reset_index(drop=True)

ax.plot(binned["avg_response"], binned["avg_csat"], marker="o", color="#d0342c", linewidth=2)
ax.set_xlabel("Average response time in bin (hours)")
ax.set_ylabel("Average CSAT")
ax.set_title("CSAT Declines as Response Time Increases\n(tickets grouped into 10 equal-sized response-time bins)")
fig.tight_layout()
fig.savefig("charts/04_response_time_vs_csat.png")
plt.close(fig)

corr = df["response_time_hours"].corr(df["csat_score"])

# ---------------------------------------------------------------
# Print key stats for use in README / notebook narrative
# ---------------------------------------------------------------
print("=== Key Stats ===")
print(f"Total tickets: {len(df):,}")
print(f"Overall avg CSAT: {df['csat_score'].mean():.2f}")
print(f"Correlation (response time vs CSAT): {corr:.3f}")
print("\nShipping/Production before vs after process change:")
print(summary)
print("\nHoliday season (Nov-Dec) avg CSAT vs rest of year:")
holiday_mask = df["date"].dt.month.isin([11, 12])
print(f"  Nov-Dec avg CSAT: {df.loc[holiday_mask, 'csat_score'].mean():.2f}")
print(f"  Rest of year avg CSAT: {df.loc[~holiday_mask, 'csat_score'].mean():.2f}")
