from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.metrics import mean_absolute_error, mean_squared_error

INPUT_FILE = Path("data/processed/ml_splits/validation_ml_predictions.csv")
OUTPUT_DIR = Path("reports/outputs")

MODEL_COLUMNS = {
    "Zero Return Baseline": None,
    "Linear Regression": "Linear Regression_Prediction",
    "Random Forest": "Random Forest_Prediction",
    "Gradient Boosting": "Gradient Boosting_Prediction"
}


def calculate_metrics(group):
    actual = group["Target_Return"].to_numpy()

    results = []

    for model_name, prediction_column in MODEL_COLUMNS.items():
        if prediction_column is None:
            predicted = np.zeros(len(group))
        else:
            predicted = group[prediction_column].to_numpy()

        results.append({
            "Model": model_name,
            "MAE": mean_absolute_error(actual, predicted),
            "RMSE": np.sqrt(mean_squared_error(actual, predicted)),
            "Directional_Accuracy": (
                np.mean(np.sign(actual) == np.sign(predicted)) * 100
            )
        })

    return results


def run_diagnostics():
    print("=" * 60)
    print("FINSIGHT - VALIDATION ERROR ANALYSIS")
    print("=" * 60)

    df = pd.read_csv(INPUT_FILE)
    df["Month"] = pd.to_datetime(df["Month"])

    # Overall validation comparison
    overall = pd.DataFrame(calculate_metrics(df))
    overall = overall.sort_values("MAE")

    # Performance for each individual stock
    ticker_results = []

    for ticker, group in df.groupby("Ticker"):
        for result in calculate_metrics(group):
            result["Ticker"] = ticker
            ticker_results.append(result)

    by_ticker = pd.DataFrame(ticker_results)

    # Performance for each individual month
    month_results = []

    for month, group in df.groupby("Month"):
        for result in calculate_metrics(group):
            result["Month"] = month.strftime("%Y-%m")
            month_results.append(result)

    by_month = pd.DataFrame(month_results)

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    overall.to_csv(OUTPUT_DIR / "ml_validation_diagnostic_summary.csv", index=False)
    by_ticker.to_csv(OUTPUT_DIR / "ml_validation_by_ticker.csv", index=False)
    by_month.to_csv(OUTPUT_DIR / "ml_validation_by_month.csv", index=False)

    print("\nOVERALL MODEL PERFORMANCE")
    print(overall.to_string(index=False))

    print("\nSTOCKS WHERE GRADIENT BOOSTING BEATS BASELINE")
    stock_comparison = by_ticker.pivot(
        index="Ticker", columns="Model", values="MAE"
    )
    stock_comparison["Improvement"] = (
        stock_comparison["Zero Return Baseline"]
        - stock_comparison["Gradient Boosting"]
    )
    print(stock_comparison.sort_values("Improvement", ascending=False).to_string())

    print("\nMONTHS WHERE GRADIENT BOOSTING BEATS BASELINE")
    month_comparison = by_month.pivot(
        index="Month", columns="Model", values="MAE"
    )
    month_comparison["Improvement"] = (
        month_comparison["Zero Return Baseline"]
        - month_comparison["Gradient Boosting"]
    )
    print(month_comparison.sort_values("Improvement", ascending=False).to_string())

    print("\nSaved diagnostic reports:")
    print("reports/outputs/ml_validation_diagnostic_summary.csv")
    print("reports/outputs/ml_validation_by_ticker.csv")
    print("reports/outputs/ml_validation_by_month.csv")

    print("\n" + "=" * 60)
    print("VALIDATION DIAGNOSTICS COMPLETED")
    print("=" * 60)


if __name__ == "__main__":
    run_diagnostics()
