from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.metrics import mean_absolute_error, mean_squared_error

TRAIN_FILE = Path("data/processed/ml_splits/train.csv")
VALIDATION_FILE = Path("data/processed/ml_splits/validation.csv")
OUTPUT_DIR = Path("data/processed/ml_splits")
REPORT_DIR = Path("reports/outputs")


def evaluate_baseline():
    print("=" * 60)
    print("FINSIGHT - ZERO RETURN BASELINE MODEL")
    print("=" * 60)

    train = pd.read_csv(TRAIN_FILE)
    validation = pd.read_csv(VALIDATION_FILE)

    # The baseline always predicts a 0% monthly return.
    validation["Predicted_Return"] = 0.0

    actual = validation["Target_Return"]
    predicted = validation["Predicted_Return"]

    mae = mean_absolute_error(actual, predicted)
    rmse = np.sqrt(mean_squared_error(actual, predicted))

    print("\nBASELINE VALIDATION RESULTS")
    print("-" * 60)
    print("Training observations:", len(train))
    print("Validation observations:", len(validation))
    print("Actual average return:", round(actual.mean(), 4), "%")
    print("Predicted average return:", round(predicted.mean(), 4), "%")
    print("MAE:", round(mae, 4))
    print("RMSE:", round(rmse, 4))

    # Save individual predictions for later model comparisons.
    prediction_file = OUTPUT_DIR / "validation_baseline_predictions.csv"
    validation.to_csv(prediction_file, index=False)

    # Save evaluation metrics.
    REPORT_DIR.mkdir(parents=True, exist_ok=True)

    metrics = pd.DataFrame([{
        "Model": "Zero Return Baseline",
        "Dataset": "Validation",
        "MAE": mae,
        "RMSE": rmse
    }])

    metrics_file = REPORT_DIR / "baseline_validation_metrics.csv"
    metrics.to_csv(metrics_file, index=False)

    print("\nSaved predictions to:", prediction_file)
    print("Saved metrics to:", metrics_file)

    print("\n" + "=" * 60)
    print("BASELINE EVALUATION COMPLETED")
    print("=" * 60)


if __name__ == "__main__":
    evaluate_baseline()
