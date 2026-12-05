
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns

# ============================================================
# FINSIGHT - MONTHLY RETURN DISTRIBUTION ANALYSIS
# ============================================================

PROJECT_ROOT = Path(__file__).resolve().parents[2]

INPUT_FILE = PROJECT_ROOT / "reports/outputs/monthly_returns.csv"
SUMMARY_FILE = PROJECT_ROOT / "reports/outputs/return_distribution_summary.csv"
PLOT_FILE = PROJECT_ROOT / "reports/outputs/monthly_return_distributions.png"

# ------------------------------------------------------------
# 1. LOAD DATA
# ------------------------------------------------------------

df = pd.read_csv(INPUT_FILE)

required_columns = [
    "ticker",
    "monthly_return_pct",
    "month_end_date"
]

if not all(column in df.columns for column in required_columns):
    raise ValueError("Required columns are missing.")

df["month_end_date"] = pd.to_datetime(df["month_end_date"])

print("\nFINSIGHT - MONTHLY RETURN DISTRIBUTION ANALYSIS")
print("=" * 65)

print("\nOriginal observations:", len(df))

# ------------------------------------------------------------
# 2. EXCLUDE INCOMPLETE DECEMBER 2026
# ------------------------------------------------------------

df = df[
    df["month_end_date"] < "2026-12-01"
].copy()

df = df.dropna(subset=["monthly_return_pct"])

# Validate observation period
if df["month_end_date"].nunique() != 59:
    raise ValueError("Expected exactly 59 complete months.")

if df["ticker"].nunique() != 16:
    raise ValueError("Expected exactly 16 instruments.")

print("Filtered observations:", len(df))
print("Monthly periods:", df["month_end_date"].nunique())
print("Instruments:", df["ticker"].nunique())

# ------------------------------------------------------------
# 3. DISTRIBUTION STATISTICS
# ------------------------------------------------------------

summary = df.groupby("ticker")["monthly_return_pct"].agg(
    Mean_Return="mean",
    Median_Return="median",
    Std_Dev="std",
    Minimum_Return="min",
    Maximum_Return="max"
)

# ------------------------------------------------------------
# 4. SKEWNESS AND KURTOSIS
# ------------------------------------------------------------

shape_metrics = df.groupby("ticker")["monthly_return_pct"].agg(
    Skewness="skew",
    Kurtosis="kurt"
)

summary = summary.join(shape_metrics)

# ------------------------------------------------------------
# 5. IQR-BASED OUTLIER DETECTION
# ------------------------------------------------------------

def count_iqr_outliers(series):

    q1 = series.quantile(0.25)
    q3 = series.quantile(0.75)

    iqr = q3 - q1

    lower_bound = q1 - 1.5 * iqr
    upper_bound = q3 + 1.5 * iqr

    return (
        (series < lower_bound) |
        (series > upper_bound)
    ).sum()


outlier_counts = (
    df.groupby("ticker")["monthly_return_pct"]
    .apply(count_iqr_outliers)
    .rename("IQR_Outlier_Count")
)

summary = summary.join(outlier_counts)

# ------------------------------------------------------------
# 6. SORT AND SAVE SUMMARY
# ------------------------------------------------------------

summary = summary.sort_values(
    "Std_Dev",
    ascending=False
)

summary.to_csv(SUMMARY_FILE)

# ------------------------------------------------------------
# 7. GENERATE BOX PLOT
# ------------------------------------------------------------

plt.figure(figsize=(16, 8))

sns.boxplot(
    data=df,
    x="ticker",
    y="monthly_return_pct"
)

plt.title(
    "FinSight - Monthly Return Distribution by Instrument",
    fontsize=16,
    fontweight="bold",
    pad=20
)

plt.xlabel("Ticker")
plt.ylabel("Monthly Return (%)")

plt.xticks(rotation=45, ha="right")

plt.axhline(
    y=0,
    linestyle="--",
    linewidth=1
)

plt.tight_layout()

plt.savefig(
    PLOT_FILE,
    dpi=300,
    bbox_inches="tight"
)

plt.close()

# ------------------------------------------------------------
# 8. DISPLAY RESULTS
# ------------------------------------------------------------

print("\nMONTHLY RETURN DISTRIBUTION RESULTS")
print("=" * 65)

print(summary.round(3).to_string())

print("\nOUTPUT FILES")
print("-" * 65)

print("Summary:", SUMMARY_FILE)
print("Boxplot:", PLOT_FILE)

print("\nFINAL VALIDATION")
print("-" * 65)

print("Total observations:", len(df))
print("Monthly periods:", df["month_end_date"].nunique())
print("Instruments:", df["ticker"].nunique())

print("\nReturn distribution analysis completed!")
print("=" * 65)
