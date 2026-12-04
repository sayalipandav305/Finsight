import numpy as np
import pandas as pd
from pathlib import Path

from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import StandardScaler, OneHotEncoder
from sklearn.pipeline import Pipeline
from sklearn.linear_model import LinearRegression
from sklearn.ensemble import RandomForestRegressor, GradientBoostingRegressor
from sklearn.metrics import mean_absolute_error, mean_squared_error


TRAIN_FILE = Path("data/processed/ml_splits/train.csv")
VALIDATION_FILE = Path("data/processed/ml_splits/validation.csv")
TEST_FILE = Path("data/processed/ml_splits/test.csv")

OUTPUT_DIR = Path("data/processed/ml_splits")
REPORT_DIR = Path("reports/outputs")

NUMERIC_FEATURES = [
    "Return_Lag_1",
    "Return_Lag_2",
    "Return_Lag_3",
    "Return_Lag_4",
    "Return_Lag_5",
    "Return_Lag_6",
    "Return_3M",
    "Return_6M",
    "Volatility_3M",
    "NIFTY_Return_Lag_1"
]

CATEGORICAL_FEATURES = ["Ticker"]
FEATURES = NUMERIC_FEATURES + CATEGORICAL_FEATURES
TARGET = "Target_Return"


def create_models():
    linear_preprocessor = ColumnTransformer(
        transformers=[
            ("numeric", StandardScaler(), NUMERIC_FEATURES),
            (
                "categorical",
                OneHotEncoder(handle_unknown="ignore"),
                CATEGORICAL_FEATURES
            )
        ],
        sparse_threshold=0
    )

    tree_preprocessor = ColumnTransformer(
        transformers=[
            ("numeric", "passthrough", NUMERIC_FEATURES),
            (
                "categorical",
                OneHotEncoder(handle_unknown="ignore"),
                CATEGORICAL_FEATURES
            )
        ],
        sparse_threshold=0
    )

    return {
        "Linear Regression": Pipeline([
            ("preprocessor", linear_preprocessor),
            ("model", LinearRegression())
        ]),

        "Random Forest": Pipeline([
            ("preprocessor", tree_preprocessor),
            ("model", RandomForestRegressor(
                n_estimators=300,
                max_features=0.8,
                min_samples_leaf=3,
                random_state=42,
                n_jobs=-1
            ))
        ]),

        "Gradient Boosting": Pipeline([
            ("preprocessor", tree_preprocessor),
            ("model", GradientBoostingRegressor(
                n_estimators=100,
                learning_rate=0.03,
                max_depth=2,
                min_samples_leaf=5,
                random_state=42
            ))
        ])
    }


def main():
    print("=" * 65)
    print("FINSIGHT - FINAL HOLDOUT TEST EVALUATION")
    print("=" * 65)

    train = pd.read_csv(TRAIN_FILE)
    validation = pd.read_csv(VALIDATION_FILE)
    test = pd.read_csv(TEST_FILE)

    # Combine training and validation data.
    development_data = pd.concat(
        [train, validation],
        ignore_index=True
    )

    print("\nDATASET SUMMARY")
    print("Training observations:", len(train))
    print("Validation observations:", len(validation))
    print("Combined development observations:", len(development_data))
    print("Final test observations:", len(test))

    print(
        "Test period:",
        test["Month"].min(),
        "to",
        test["Month"].max()
    )

    X_train = development_data[FEATURES]
    y_train = development_data[TARGET]

    X_test = test[FEATURES]
    y_test = test[TARGET]

    predictions_data = test[
        ["Month", "Ticker", TARGET]
    ].copy()

    results = []

    # Baseline 1: Predict zero return.
    zero_predictions = np.zeros(len(test))

    results.append({
        "Model": "Zero Return Baseline",
        "MAE": mean_absolute_error(y_test, zero_predictions),
        "RMSE": np.sqrt(
            mean_squared_error(y_test, zero_predictions)
        ),
        "Directional_Accuracy": np.nan
    })

    predictions_data["Zero_Return_Prediction"] = zero_predictions

    # Baseline 2: Predict each stock's historical average return.
    historical_means = development_data.groupby("Ticker")[TARGET].mean()

    mean_predictions = test["Ticker"].map(
        historical_means
    ).to_numpy()

    results.append({
        "Model": "Historical Mean Baseline",
        "MAE": mean_absolute_error(y_test, mean_predictions),
        "RMSE": np.sqrt(
            mean_squared_error(y_test, mean_predictions)
        ),
        "Directional_Accuracy": (
            np.mean(np.sign(y_test) == np.sign(mean_predictions)) * 100
        )
    })

    predictions_data["Historical_Mean_Prediction"] = mean_predictions

    # Train and evaluate the three ML models.
    models = create_models()

    for name, model in models.items():
        print(f"\nTraining {name}...")

        model.fit(X_train, y_train)
        predictions = model.predict(X_test)

        mae = mean_absolute_error(y_test, predictions)
        rmse = np.sqrt(mean_squared_error(y_test, predictions))

        direction_accuracy = (
            np.mean(np.sign(y_test) == np.sign(predictions)) * 100
        )

        results.append({
            "Model": name,
            "MAE": mae,
            "RMSE": rmse,
            "Directional_Accuracy": direction_accuracy
        })

        predictions_data[f"{name}_Prediction"] = predictions

        print("MAE:", round(mae, 4))
        print("RMSE:", round(rmse, 4))
        print("Directional Accuracy:", round(direction_accuracy, 2), "%")

    results_df = pd.DataFrame(results).sort_values("MAE")

    # Save results.
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    REPORT_DIR.mkdir(parents=True, exist_ok=True)

    results_df.to_csv(
        REPORT_DIR / "final_test_metrics.csv",
        index=False
    )

    predictions_data.to_csv(
        OUTPUT_DIR / "final_test_predictions.csv",
        index=False
    )

    print("\n" + "=" * 65)
    print("FINAL TEST MODEL COMPARISON")
    print("=" * 65)
    print(results_df.to_string(index=False))

    print("\nSaved metrics:")
    print("reports/outputs/final_test_metrics.csv")

    print("\nSaved predictions:")
    print("data/processed/ml_splits/final_test_predictions.csv")

    print("\n" + "=" * 65)
    print("FINAL HOLDOUT EVALUATION COMPLETED")
    print("=" * 65)


if __name__ == "__main__":
    main()
