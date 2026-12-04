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
TARGET = "Target_Return"


def evaluate_model(name, model, X_train, y_train, X_validation, y_validation):
    model.fit(X_train, y_train)

    predictions = model.predict(X_validation)

    mae = mean_absolute_error(y_validation, predictions)
    rmse = np.sqrt(mean_squared_error(y_validation, predictions))

    direction_accuracy = np.mean(
        np.sign(y_validation) == np.sign(predictions)
    ) * 100

    print(f"\n{name}")
    print("-" * 50)
    print("MAE:", round(mae, 4))
    print("RMSE:", round(rmse, 4))
    print("Directional Accuracy:", round(direction_accuracy, 2), "%")

    return {
        "Model": name,
        "MAE": mae,
        "RMSE": rmse,
        "Directional_Accuracy": direction_accuracy
    }, predictions


def train_models():
    print("=" * 60)
    print("FINSIGHT - MACHINE LEARNING MODEL TRAINING")
    print("=" * 60)

    train = pd.read_csv(TRAIN_FILE)
    validation = pd.read_csv(VALIDATION_FILE)

    X_train = train[NUMERIC_FEATURES + CATEGORICAL_FEATURES]
    y_train = train[TARGET]

    X_validation = validation[NUMERIC_FEATURES + CATEGORICAL_FEATURES]
    y_validation = validation[TARGET]

    # Preprocessing for Linear Regression.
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

    # Preprocessing for tree-based models.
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

    models = {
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

    results = []
    prediction_data = validation[["Month", "Ticker", TARGET]].copy()

    for name, model in models.items():
        metrics, predictions = evaluate_model(
            name,
            model,
            X_train,
            y_train,
            X_validation,
            y_validation
        )

        results.append(metrics)
        prediction_data[f"{name}_Prediction"] = predictions

    results_df = pd.DataFrame(results)
    results_df = results_df.sort_values("MAE")

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    REPORT_DIR.mkdir(parents=True, exist_ok=True)

    results_df.to_csv(
        REPORT_DIR / "ml_validation_metrics.csv",
        index=False
    )

    prediction_data.to_csv(
        OUTPUT_DIR / "validation_ml_predictions.csv",
        index=False
    )

    print("\n" + "=" * 60)
    print("MODEL COMPARISON")
    print("=" * 60)
    print(results_df.to_string(index=False))

    print("\nSaved metrics to: reports/outputs/ml_validation_metrics.csv")
    print("Saved predictions to: data/processed/ml_splits/validation_ml_predictions.csv")

    print("\n" + "=" * 60)
    print("MODEL TRAINING COMPLETED")
    print("=" * 60)


if __name__ == "__main__":
    train_models()
