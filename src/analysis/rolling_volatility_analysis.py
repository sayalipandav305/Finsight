
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

# Project paths
PROJECT_ROOT = Path(__file__).resolve().parents[2]

INPUT_FILE = PROJECT_ROOT / "reports/outputs/monthly_returns.csv"
OUTPUT_FILE = PROJECT_ROOT / "reports/outputs/rolling_volatility.csv"
PLOT_FILE = PROJECT_ROOT / "reports/outputs/rolling_volatility.png"

# Load monthly returns
df = pd.read_csv(INPUT_FILE)

# Convert dates
df["month"] = pd.to_datetime(df["month"])

# Exclude incomplete December 2026 data
df = df[df["month"] < "2026-12-01"].copy()

# Sort observations
df = df.sort_values(["ticker", "month"])

# Calculate 12-month rolling annualized volatility
df["rolling_volatility_pct"] = (
    df.groupby("ticker")["monthly_return_pct"]
    .transform(
        lambda returns: returns.rolling(
            window=12,
            min_periods=12
        ).std() * np.sqrt(12)
    )
)

# Remove initial 11 months with insufficient history
rolling_df = df.dropna(
    subset=["rolling_volatility_pct"]
).copy()

# Save results
rolling_df.to_csv(OUTPUT_FILE, index=False)

# Pivot data for visualization
pivot_df = rolling_df.pivot(
    index="month",
    columns="ticker",
    values="rolling_volatility_pct"
)

# Plot rolling volatility
plt.figure(figsize=(16, 9))

for ticker in pivot_df.columns:
    if ticker == "^NSEI":
        plt.plot(
            pivot_df.index,
            pivot_df[ticker],
            label="NIFTY 50",
            linewidth=3,
            linestyle="--"
        )
    else:
        plt.plot(
            pivot_df.index,
            pivot_df[ticker],
            label=ticker,
            linewidth=1.3,
            alpha=0.8
        )

plt.title(
    "FinSight - 12-Month Rolling Annualized Volatility",
    fontsize=16,
    fontweight="bold",
    pad=20
)

plt.xlabel("Month")
plt.ylabel("Annualized Volatility (%)")
plt.legend(
    bbox_to_anchor=(1.02, 1),
    loc="upper left",
    fontsize=8
)

plt.grid(alpha=0.25)
plt.tight_layout()

plt.savefig(PLOT_FILE, dpi=300, bbox_inches="tight")
plt.show()

# Summary statistics
print("\nROLLING VOLATILITY ANALYSIS")
print("=" * 60)

latest = (
    rolling_df.sort_values("month")
    .groupby("ticker")
    .tail(1)
    [["ticker", "month", "rolling_volatility_pct"]]
    .sort_values("rolling_volatility_pct", ascending=False)
)

print("\nLatest available rolling volatility:")
print(latest.round(2).to_string(index=False))

print("\nData validation:")
print("Instruments:", rolling_df["ticker"].nunique())
print("Total rolling observations:", len(rolling_df))
print("Months:", rolling_df["month"].nunique())

print("\nFiles saved:")
print(OUTPUT_FILE)
print(PLOT_FILE)
