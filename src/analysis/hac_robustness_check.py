
from pathlib import Path

import numpy as np
import pandas as pd
import statsmodels.api as sm

PROJECT_ROOT = Path(__file__).resolve().parents[2]

INPUT_FILE = PROJECT_ROOT / "reports/outputs/monthly_returns.csv"
OUTPUT_FILE = PROJECT_ROOT / "reports/outputs/hac_robustness_results.csv"

BENCHMARK = "^NSEI"
LAG_VALUES = [1, 3, 6, 12]
ALPHA = 0.05

df = pd.read_csv(INPUT_FILE)
df["month"] = pd.to_datetime(df["month"])

# Exclude incomplete December 2026
df = df[df["month"] < "2026-12-01"]

returns = df.pivot(
    index="month",
    columns="ticker",
    values="monthly_return_pct"
).sort_index()


def holm_adjust(p_values):
    p_values = np.asarray(p_values)
    order = np.argsort(p_values)
    sorted_p = p_values[order]

    adjusted_sorted = np.maximum.accumulate(
        sorted_p * (len(p_values) - np.arange(len(p_values)))
    )

    adjusted = np.empty(len(p_values))
    adjusted[order] = np.minimum(adjusted_sorted, 1.0)

    return adjusted


all_results = []

for lag in LAG_VALUES:

    lag_results = []

    for ticker in returns.columns:

        if ticker == BENCHMARK:
            continue

        paired = returns[[ticker, BENCHMARK]].dropna()

        differences = paired[ticker] - paired[BENCHMARK]

        X = pd.DataFrame(
            {"intercept": np.ones(len(differences))},
            index=differences.index
        )

        model = sm.OLS(differences, X)

        result = model.fit(
            cov_type="HAC",
            cov_kwds={
                "maxlags": lag,
                "use_correction": True
            }
        )

        lag_results.append({
            "Ticker": ticker,
            "Mean_Difference": result.params.iloc[0],
            "HAC_SE": result.bse.iloc[0],
            "HAC_P_Value": result.pvalues.iloc[0]
        })

    lag_df = pd.DataFrame(lag_results)

    lag_df["Adjusted_P_Value"] = holm_adjust(
        lag_df["HAC_P_Value"]
    )

    lag_df["Significant"] = (
        lag_df["Adjusted_P_Value"] < ALPHA
    )

    lag_df["HAC_Max_Lag"] = lag

    all_results.append(lag_df)

final_df = pd.concat(all_results, ignore_index=True)

final_df.to_csv(OUTPUT_FILE, index=False)

print("\nHAC ROBUSTNESS ANALYSIS")
print("=" * 75)

bharti = final_df[
    final_df["Ticker"] == "BHARTIARTL.NS"
]

print("\nBHARTI AIRTEL RESULTS ACROSS DIFFERENT LAGS:")
print(
    bharti[
        [
            "HAC_Max_Lag",
            "Mean_Difference",
            "HAC_SE",
            "HAC_P_Value",
            "Adjusted_P_Value",
            "Significant"
        ]
    ].round(4).to_string(index=False)
)

print("\nALL STOCKS SIGNIFICANT AT EACH LAG:")
for lag in LAG_VALUES:
    significant = final_df[
        (final_df["HAC_Max_Lag"] == lag)
        & (final_df["Significant"])
    ]

    print(f"Lag {lag}: {significant['Ticker'].tolist()}")

print("\nOutput saved:")
print(OUTPUT_FILE)
