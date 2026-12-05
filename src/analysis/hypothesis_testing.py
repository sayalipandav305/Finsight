
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats

# Project paths
PROJECT_ROOT = Path(__file__).resolve().parents[2]

INPUT_FILE = PROJECT_ROOT / "reports/outputs/monthly_returns.csv"
OUTPUT_FILE = PROJECT_ROOT / "reports/outputs/hypothesis_testing_results.csv"

# Load monthly returns
df = pd.read_csv(INPUT_FILE)

df["month"] = pd.to_datetime(df["month"])

# Exclude incomplete December 2026
df = df[df["month"] < "2026-12-01"].copy()

# Pivot into one column per instrument
returns = df.pivot(
    index="month",
    columns="ticker",
    values="monthly_return_pct"
).sort_index()

benchmark = "^NSEI"

if benchmark not in returns.columns:
    raise ValueError("NIFTY 50 benchmark is missing.")

# Compare each stock with NIFTY 50
results = []

for ticker in returns.columns:

    if ticker == benchmark:
        continue

    # Keep only months available for both instruments
    paired = returns[[ticker, benchmark]].dropna()

    stock_returns = paired[ticker]
    market_returns = paired[benchmark]

    # Monthly paired differences
    differences = stock_returns - market_returns

    # Paired t-test
    t_stat, t_p_value = stats.ttest_rel(
        stock_returns,
        market_returns
    )

    # Wilcoxon signed-rank test
    w_stat, w_p_value = stats.wilcoxon(
        differences,
        alternative="two-sided"
    )

    # Mean difference and 95% confidence interval
    mean_difference = differences.mean()
    standard_error = stats.sem(differences)

    critical_value = stats.t.ppf(
        0.975,
        df=len(differences) - 1
    )

    ci_lower = mean_difference - critical_value * standard_error
    ci_upper = mean_difference + critical_value * standard_error

    results.append({
        "Ticker": ticker,
        "Observations": len(differences),
        "Mean_Stock_Return": stock_returns.mean(),
        "Mean_NIFTY_Return": market_returns.mean(),
        "Mean_Return_Difference": mean_difference,
        "CI_95_Lower": ci_lower,
        "CI_95_Upper": ci_upper,
        "T_Statistic": t_stat,
        "T_Test_P_Value": t_p_value,
        "Wilcoxon_Statistic": w_stat,
        "Wilcoxon_P_Value": w_p_value
    })

results_df = pd.DataFrame(results)

# Holm-Bonferroni multiple-testing correction
def holm_adjust(p_values):
    p_values = np.asarray(p_values, dtype=float)

    order = np.argsort(p_values)
    adjusted = np.empty(len(p_values))

    sorted_p = p_values[order]
    multipliers = len(p_values) - np.arange(len(p_values))

    sorted_adjusted = np.maximum.accumulate(
        multipliers * sorted_p
    )

    sorted_adjusted = np.minimum(sorted_adjusted, 1.0)

    adjusted[order] = sorted_adjusted

    return adjusted

results_df["T_Adjusted_P_Value"] = holm_adjust(
    results_df["T_Test_P_Value"]
)

results_df["Wilcoxon_Adjusted_P_Value"] = holm_adjust(
    results_df["Wilcoxon_P_Value"]
)

# Significance after correction
results_df["T_Test_Significant"] = (
    results_df["T_Adjusted_P_Value"] < 0.05
)

results_df["Wilcoxon_Significant"] = (
    results_df["Wilcoxon_Adjusted_P_Value"] < 0.05
)

# Sort by adjusted t-test p-value
results_df = results_df.sort_values(
    "T_Adjusted_P_Value"
)

# Save results
results_df.to_csv(OUTPUT_FILE, index=False)

# Display results
print("\nHYPOTHESIS TESTING: STOCKS VS NIFTY 50")
print("=" * 75)

display_columns = [
    "Ticker",
    "Observations",
    "Mean_Return_Difference",
    "T_Adjusted_P_Value",
    "Wilcoxon_Adjusted_P_Value",
    "T_Test_Significant",
    "Wilcoxon_Significant"
]

print(
    results_df[display_columns]
    .round(4)
    .to_string(index=False)
)

print("\nINTERPRETATION")
print("=" * 75)

print(
    "\nNull hypothesis (H0): "
    "The paired monthly return differences are centred around zero."
)

print(
    "Alternative hypothesis (H1): "
    "The paired monthly return differences are not centred around zero."
)

print("\nSignificant results after Holm correction:")

significant = results_df[
    results_df["T_Test_Significant"]
]

if significant.empty:
    print("No stocks showed a significant paired t-test result.")
else:
    print(significant["Ticker"].to_string(index=False))

print("\nData validation:")
print("Stocks tested:", len(results_df))
print("Benchmark:", benchmark)
print("Months available:", returns.shape[0])
print("Output:", OUTPUT_FILE)
