from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.metrics import mean_absolute_error, mean_squared_error

TRAIN_FILE = Path("data/processed/ml_splits/train.csv")
VALIDATION_FILE = Path("data/processed/ml_splits/validation.csv")
PREDICTION_FILE = Path("data/processed/ml_splits/validation_ml_predictions.csv")
OUTPUT_FILE = Path("reports/outputs/baseline_comparison.csv")


def main():
    train = pd.read_csv(TRAIN_FILE)
    validation = pd.read_csv(VALIDATION_FILE)
    ml_predictions = pd.read_csv(PREDICTION_FILE)

    # Calculate each stock's average return using training data only.
    historical_means = train.groupby("Ticker")["Target_Return"].mean()

    validation["Zero_Baseline"] = 0.0
    validation["Historical_Mean_Baseline"] = (
        validation["Ticker"].map(historical_means)
    )

    results = []

    benchmarks = {
        "Zero Return Baseline": "Zero_Baseline",
        "Historical Mean Baseline": "Historical_Mean_Baseline",
    }

    for name, column in benchmarks.items():
        actual = validation["Target_Return"]
        predicted = validation[column]

        results.append({
            "Model": name,
            "MAE": mean_absolute_error(actual, predicted),
            "RMSE": np.sqrt(mean_squared_error(actual, predicted))
        })

    # Include our existing ML model results.
    for model in [
        "Linear Regression",
        "Random Forest",
        "Gradient Boosting"
    ]:
        actual = ml_predictions["Target_Return"]
        predicted = ml_predictions[f"{model}_Prediction"]

        results.append({
            "Model": model,
            "MAE": mean_absolute_error(actual, predicted),
            "RMSE": np.sqrt(mean_squared_error(actual, predicted))
        })

    results_df = pd.DataFrame(results).sort_values("MAE")

    OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)
    results_df.to_csv(OUTPUT_FILE, index=False)

    print("=" * 60)
    print("FINSIGHT - BASELINE AND ML MODEL COMPARISON")
    print("=" * 60)
    print(results_df.to_string(index=False))
    print("\nSaved to:", OUTPUT_FILE)
    print("=" * 60)


if __name__ == "__main__":
    main()
