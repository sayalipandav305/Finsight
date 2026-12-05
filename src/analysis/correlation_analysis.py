
from pathlib import Path

import numpy as np
import pandas as pd

# ============================================================
# FINSIGHT - MONTHLY RETURN CORRELATION ANALYSIS
# ============================================================

PROJECT_ROOT = Path(__file__).resolve().parents[2]

INPUT_FILE = PROJECT_ROOT / "reports/outputs/monthly_returns.csv"
OUTPUT_DIR = PROJECT_ROOT / "reports/outputs"

# ------------------------------------------------------------
# 1. LOAD DATA
# ------------------------------------------------------------

df = pd.read_csv(INPUT_FILE)

df["month_end_date"] = pd.to_datetime(df["month_end_date"])

print("\nFINSIGHT - MONTHLY RETURN CORRELATION ANALYSIS")
print("=" * 65)

print("\nOriginal observations:", len(df))

# ------------------------------------------------------------
# 2. EXCLUDE INCOMPLETE DECEMBER 2026
# ------------------------------------------------------------

df = df[
    df["month_end_date"] < "2026-12-01"
].copy()

print("Observations after filtering:", len(df))

# ------------------------------------------------------------
# 3. CREATE TICKER-BASED RETURN MATRIX
# ------------------------------------------------------------

returns_matrix = df.pivot(
    index="month",
    columns="ticker",
    values="monthly_return_pct"
)

# Validate data
if returns_matrix.isnull().any().any():
    raise ValueError(
        "Missing observations found in monthly return matrix."
    )

if len(returns_matrix) != 59:
    raise ValueError(
        f"Expected 59 complete months, found {len(returns_matrix)}."
    )

# ------------------------------------------------------------
# 4. PEARSON CORRELATION
# ------------------------------------------------------------

correlation_matrix = returns_matrix.corr(
    method="pearson"
)

correlation_matrix.to_csv(
    OUTPUT_DIR / "monthly_return_correlation.csv"
)

# ------------------------------------------------------------
# 5. CORRELATION WITH NIFTY 50
# ------------------------------------------------------------

print("\nCORRELATION WITH NIFTY 50")
print("-" * 65)

nifty_correlation = (
    correlation_matrix["^NSEI"]
    .drop("^NSEI")
    .sort_values(ascending=False)
)

print(nifty_correlation.round(4).to_string())

# ------------------------------------------------------------
# 6. STOCK-TO-STOCK CORRELATIONS
# ------------------------------------------------------------

stock_columns = [
    ticker for ticker in returns_matrix.columns
    if ticker != "^NSEI"
]

stock_corr = correlation_matrix.loc[
    stock_columns, stock_columns
]

upper_triangle = np.triu_indices_from(
    stock_corr,
    k=1
)

pairs = pd.DataFrame({
    "Stock_1": stock_corr.index[upper_triangle[0]],
    "Stock_2": stock_corr.columns[upper_triangle[1]],
    "Correlation": stock_corr.to_numpy()[upper_triangle]
})

pairs["Absolute_Correlation"] = (
    pairs["Correlation"].abs()
)

pairs = pairs.sort_values(
    "Absolute_Correlation",
    ascending=False
)

print("\nTOP 10 STRONGEST STOCK-TO-STOCK RELATIONSHIPS")
print("-" * 65)

print(
    pairs.head(10)[
        ["Stock_1", "Stock_2", "Correlation"]
    ].round(4).to_string(index=False)
)

# ------------------------------------------------------------
# 7. FINAL VALIDATION
# ------------------------------------------------------------

print("\nDATA VALIDATION")
print("-" * 65)

print("Monthly observations:", len(returns_matrix))
print("Instruments:", len(returns_matrix.columns))
print("Stocks:", len(stock_columns))
print("Benchmark included:", "^NSEI" in returns_matrix.columns)

print("\nDate range:")
print(
    returns_matrix.index.min(),
    "to",
    returns_matrix.index.max()
)

print("\nCorrelation matrix dimensions:",
      correlation_matrix.shape)

print("\nCorrelation matrix saved successfully!")

print("=" * 65)
print("CORRELATION ANALYSIS COMPLETED")
print("=" * 65)
