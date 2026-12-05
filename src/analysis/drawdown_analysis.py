
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

# ============================================================
# FINSIGHT - DRAWDOWN AND RECOVERY ANALYSIS
# Corrected initial wealth baseline
# ============================================================

BASE_DIR = Path(__file__).resolve().parents[2]

INPUT_FILE = BASE_DIR / "reports/outputs/monthly_returns.csv"
OUTPUT_DIR = BASE_DIR / "reports/outputs"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

print("=" * 65)
print("FINSIGHT - DRAWDOWN AND RECOVERY ANALYSIS")
print("=" * 65)

# ------------------------------------------------------------
# 1. LOAD DATA
# ------------------------------------------------------------

df = pd.read_csv(INPUT_FILE)

df["month_end_date"] = pd.to_datetime(df["month_end_date"])
df["month"] = pd.to_datetime(df["month"])

print("\nOriginal dataset:", df.shape)

# ------------------------------------------------------------
# 2. EXCLUDE INCOMPLETE DECEMBER 2026
# ------------------------------------------------------------

df = df[
    df["month_end_date"] < "2026-12-01"
].copy()

df = df.sort_values(
    ["ticker", "month_end_date"]
).reset_index(drop=True)

if len(df) != 944:
    raise ValueError("Expected 944 monthly observations.")

print("Cleaned dataset:", df.shape)
print("Instruments:", df["ticker"].nunique())

# ------------------------------------------------------------
# 3. CALCULATE WEALTH INDEX WITH INITIAL BASELINE
# ------------------------------------------------------------

results = []

for ticker, group in df.groupby("ticker"):

    group = group.copy().reset_index(drop=True)

    # Convert percentage returns into decimal returns
    returns = group["monthly_return_pct"] / 100

    # Compound monthly returns from initial wealth of 100
    group["wealth_index"] = (
        100 * (1 + returns).cumprod()
    )

    # Create synthetic initial baseline observation
    baseline = group.iloc[[0]].copy()

    baseline_date = (
        group["month_end_date"].iloc[0]
        - pd.offsets.MonthEnd(1)
    )

    baseline["month_end_date"] = baseline_date
    baseline["month"] = baseline_date.to_period("M").to_timestamp()

    baseline["monthly_return_pct"] = np.nan
    baseline["month_end_price"] = np.nan
    baseline["previous_month_price"] = np.nan

    baseline["wealth_index"] = 100.0

    # Add baseline before the first monthly return
    group = pd.concat(
        [baseline, group],
        ignore_index=True
    )

    # Calculate running peak including initial wealth
    group["running_peak"] = (
        group["wealth_index"].cummax()
    )

    # Calculate percentage drawdown
    group["drawdown_pct"] = (
        group["wealth_index"] /
        group["running_peak"] - 1
    ) * 100

    results.append(group)

drawdown_df = pd.concat(
    results,
    ignore_index=True
)

# ------------------------------------------------------------
# 4. SAVE DRAWDOWN TIME SERIES
# ------------------------------------------------------------

timeseries_file = (
    OUTPUT_DIR / "drawdown_timeseries.csv"
)

drawdown_df.to_csv(
    timeseries_file,
    index=False
)

print("\nTime series saved:", timeseries_file)

# ------------------------------------------------------------
# 5. MAXIMUM DRAWDOWN AND RECOVERY ANALYSIS
# ------------------------------------------------------------

summary = []

for ticker, group in drawdown_df.groupby("ticker"):

    group = group.sort_values(
        "month_end_date"
    ).reset_index(drop=True)

    # Identify maximum drawdown trough
    trough_idx = group["drawdown_pct"].idxmin()

    trough = group.loc[trough_idx]

    trough_date = trough["month_end_date"]

    # Identify the historical peak preceding the trough
    before_trough = group.iloc[:trough_idx + 1]

    peak_idx = before_trough["wealth_index"].idxmax()

    peak = group.loc[peak_idx]

    peak_date = peak["month_end_date"]

    # Find first recovery after the trough
    after_trough = group.iloc[trough_idx + 1:]

    recovered = after_trough[
        after_trough["wealth_index"] >=
        peak["wealth_index"]
    ]

    if not recovered.empty:

        recovery_date = recovered.iloc[0]["month_end_date"]

        recovery_months = (
            (recovery_date.year - trough_date.year) * 12
            + recovery_date.month - trough_date.month
        )

        recovery_status = "Recovered"

    else:

        recovery_date = pd.NaT
        recovery_months = np.nan

        recovery_status = "Not Recovered"

    # Peak-to-trough duration
    drawdown_duration = (
        (trough_date.year - peak_date.year) * 12
        + trough_date.month - peak_date.month
    )

    summary.append({

        "Ticker": ticker,

        "Maximum_Drawdown_Pct":
            trough["drawdown_pct"],

        "Peak_Date":
            peak_date,

        "Peak_Wealth_Index":
            peak["wealth_index"],

        "Trough_Date":
            trough_date,

        "Trough_Wealth_Index":
            trough["wealth_index"],

        "Drawdown_Duration_Months":
            drawdown_duration,

        "Recovery_Date":
            recovery_date,

        "Recovery_Duration_Months":
            recovery_months,

        "Recovery_Status":
            recovery_status

    })

summary_df = pd.DataFrame(summary)

summary_df = summary_df.sort_values(
    "Maximum_Drawdown_Pct"
).reset_index(drop=True)

# ------------------------------------------------------------
# 6. SAVE SUMMARY
# ------------------------------------------------------------

summary_file = (
    OUTPUT_DIR / "drawdown_analysis.csv"
)

summary_df.to_csv(
    summary_file,
    index=False
)

print("\nSummary saved:", summary_file)

# ------------------------------------------------------------
# 7. DISPLAY RESULTS
# ------------------------------------------------------------

print("\nMAXIMUM DRAWDOWN RESULTS")
print("=" * 65)

print(
    summary_df.to_string(index=False)
)

# ------------------------------------------------------------
# 8. VISUALIZATION
# ------------------------------------------------------------

plt.figure(figsize=(16, 8))

for ticker, group in drawdown_df.groupby("ticker"):

    if ticker == "^NSEI":
        continue

    plt.plot(
        group["month_end_date"],
        group["drawdown_pct"],
        label=ticker,
        alpha=0.7
    )

benchmark = drawdown_df[
    drawdown_df["ticker"] == "^NSEI"
]

if not benchmark.empty:

    plt.plot(
        benchmark["month_end_date"],
        benchmark["drawdown_pct"],
        label="NIFTY 50",
        linewidth=2.5,
        linestyle="--"
    )

plt.axhline(
    0,
    linewidth=0.8,
    linestyle="-"
)

plt.title(
    "Historical Drawdown Comparison - Indian Stocks",
    fontsize=16
)

plt.xlabel("Date")
plt.ylabel("Drawdown (%)")

plt.legend(
    bbox_to_anchor=(1.02, 1),
    loc="upper left",
    fontsize=8
)

plt.grid(alpha=0.3)

plt.tight_layout()

plot_file = (
    OUTPUT_DIR / "drawdown_comparison.png"
)

plt.savefig(
    plot_file,
    dpi=300,
    bbox_inches="tight"
)

plt.close()

print("\nVisualization saved:", plot_file)

# ------------------------------------------------------------
# 9. FINAL VALIDATION
# ------------------------------------------------------------

print("\nFINAL VALIDATION")
print("=" * 65)

print("Time series observations:", len(drawdown_df))
print("Expected observations:", 960)

print("Unique instruments:", drawdown_df["ticker"].nunique())

print(
    "Baseline observations:",
    drawdown_df.groupby("ticker").size().eq(60).all()
)

print(
    "All initial wealth indices equal 100:",
    drawdown_df.groupby("ticker")["wealth_index"].first().eq(100).all()
)

print(
    "Running peaks valid:",
    (
        drawdown_df["wealth_index"] <=
        drawdown_df["running_peak"] + 1e-9
    ).all()
)

print(
    "Maximum drawdown:",
    drawdown_df["drawdown_pct"].min()
)

print(
    "Recovered instruments:",
    (summary_df["Recovery_Status"] == "Recovered").sum()
)

print(
    "Unrecovered instruments:",
    (summary_df["Recovery_Status"] == "Not Recovered").sum()
)

print("\n" + "=" * 65)
print("DRAWDOWN ANALYSIS COMPLETED")
print("=" * 65)
