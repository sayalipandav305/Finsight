
from pathlib import Path

import numpy as np
import pandas as pd
import statsmodels.api as sm

# Project paths
PROJECT_ROOT = Path(__file__).resolve().parents[2]

INPUT_FILE = PROJECT_ROOT / "reports/outputs/monthly_returns.csv"
OUTPUT_FILE = PROJECT_ROOT / "reports/outputs/hac_hypothesis_testing_results.csv"

# Configuration
BENCHMARK = "^NSEI"
HAC_MAX_LAGS = 3
SIGNIFICANCE_LEVEL = 0.05

# Load data
df = pd.read_csv(INPUT_FILE)
df["month"] = pd.to_datetime(df["month"])

# Exclude incomplete December 2026
df = df[df["month"] < "2026-12-01"].copy()

# Pivot returns
returns = df.pivot(
    index="month",
    columns="ticker",
    values="monthly_return_pct"
).sort_index()

if BENCHMARK not in returns.columns:
    raise ValueError("NIFTY 50 benchmark not found.")

results = []

# Compare every stock against NIFTY 50
for ticker in returns.columns:

    if ticker == BENCHMARK:
        continue

    paired = returns[[ticker, BENCHMARK]].dropna()

    differences = paired[ticker] - paired[BENCHMARK]

    if len(differences) <= HAC_MAX_LAGS + 1:
        raise ValueError(f"Insufficient observations for {ticker}")

    # Regression with intercept only
    X = pd.DataFrame(
        {"intercept": np.ones(len(differences))},
        index=differences.index
    )

    model = sm.OLS(differences, X)

    # Newey-West HAC covariance estimation
    hac_result = model.fit(
        cov_type="HAC",
        cov_kwds={
            "maxlags": HAC_MAX_LAGS,
            "use_correction": True
        }
    )

    # Extract HAC statistics
    mean_difference = hac_result.params.iloc[0]
    hac_standard_error = hac_result.bse.iloc[0]
    hac_t_statistic = hac_result.tvalues.iloc[0]
    hac_p_value = hac_result.pvalues.iloc[0]

    # 95% confidence interval
    confidence_interval = hac_result.conf_int(alpha=0.05)

    ci_lower = confidence_interval.iloc[0, 0]
    ci_upper = confidence_interval.iloc[0, 1]

    results.append({
        "Ticker": ticker,
        "Observations": len(differences),
        "Mean_Return_Difference": mean_difference,
        "HAC_Standard_Error": hac_standard_error,
        "HAC_T_Statistic": hac_t_statistic,
        "HAC_P_Value": hac_p_value,
        "HAC_CI_95_Lower": ci_lower,
        "HAC_CI_95_Upper": ci_upper
    })

results_df = pd.DataFrame(results)


# Holm-Bonferroni correction
def holm_adjust(p_values):

    p_values = np.asarray(p_values, dtype=float)

    order = np.argsort(p_values)
    sorted_p = p_values[order]

    multipliers = len(p_values) - np.arange(len(p_values))

    adjusted_sorted = np.maximum.accumulate(
        multipliers * sorted_p
    )

    adjusted_sorted = np.minimum(adjusted_sorted, 1.0)

    adjusted = np.empty(len(p_values))
    adjusted[order] = adjusted_sorted

    return adjusted


results_df["HAC_Adjusted_P_Value"] = holm_adjust(
    results_df["HAC_P_Value"]
)

results_df["HAC_Significant"] = (
    results_df["HAC_Adjusted_P_Value"] < SIGNIFICANCE_LEVEL
)

results_df = results_df.sort_values("HAC_Adjusted_P_Value")

# Save results
results_df.to_csv(OUTPUT_FILE, index=False)

# Display results
print("\nNEWEY-WEST HAC HYPOTHESIS TESTING")
print("=" * 85)

display_columns = [
    "Ticker",
    "Observations",
    "Mean_Return_Difference",
    "HAC_Standard_Error",
    "HAC_T_Statistic",
    "HAC_Adjusted_P_Value",
    "HAC_Significant"
]

print(results_df[display_columns].round(4).to_string(index=False))

print("\nINTERPRETATION")
print("=" * 85)

print("Null hypothesis: Mean monthly return difference = 0.")
print("Alternative hypothesis: Mean monthly return difference != 0.")
print(f"\nHAC maximum lag: {HAC_MAX_LAGS} months")
print(f"Significance level: {SIGNIFICANCE_LEVEL}")

significant = results_df[results_df["HAC_Significant"]]

print("\nSignificant stocks after Holm correction:")

if significant.empty:
    print("No statistically significant differences found.")
else:
    print(significant["Ticker"].to_string(index=False))

print("\nDATA VALIDATION")
print("=" * 85)

print("Stocks tested:", len(results_df))
print("Benchmark:", BENCHMARK)
print("Months:", returns.shape[0])
print("Observations per stock:", results_df["Observations"].unique())

print("\nOutput saved:")
print(OUTPUT_FILE)
