import numpy as np
import pandas as pd
from pathlib import Path

from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import StandardScaler, OneHotEncoder
from sklearn.pipeline import Pipeline
from sklearn.linear_model import LinearRegression
from sklearn.ensemble import RandomForestRegressor, GradientBoostingRegressor
from sklearn.metrics import mean_absolute_error, mean_squared_error


INPUT_FILE = Path("data/processed/ml_splits/train.csv")
OUTPUT_FILE = Path("reports/outputs/walk_forward_results.csv")

NUMERIC_FEATURES = [
    "Return_Lag_1", "Return_Lag_2", "Return_Lag_3",
    "Return_Lag_4", "Return_Lag_5", "Return_Lag_6",
    "Return_3M", "Return_6M", "Volatility_3M",
    "NIFTY_Return_Lag_1"
]

CATEGORICAL_FEATURES = ["Ticker"]
FEATURES = NUMERIC_FEATURES + CATEGORICAL_FEATURES
TARGET = "Target_Return"


def create_model(model_name):
    if model_name == "Linear Regression":
        estimator = LinearRegression()
        scaler = StandardScaler()

    elif model_name == "Random Forest":
        estimator = RandomForestRegressor(
            n_estimators=300,
            max_features=0.8,
            min_samples_leaf=3,
            random_state=42,
            n_jobs=-1
        )
        scaler = "passthrough"

    else:
        estimator = GradientBoostingRegressor(
            n_estimators=100,
            learning_rate=0.03,
            max_depth=2,
            min_samples_leaf=5,
            random_state=42
        )
        scaler = "passthrough"

    preprocessor = ColumnTransformer(
        transformers=[
            ("numeric", scaler, NUMERIC_FEATURES),
            (
                "categorical",
                OneHotEncoder(handle_unknown="ignore"),
                CATEGORICAL_FEATURES
            )
        ],
        sparse_threshold=0
    )

    return Pipeline([
        ("preprocessor", preprocessor),
        ("model", estimator)
    ])


def main():
    print("=" * 65)
    print("FINSIGHT - EXPANDING WINDOW WALK-FORWARD VALIDATION")
    print("=" * 65)

    df = pd.read_csv(INPUT_FILE)
    df["Month"] = pd.to_datetime(df["Month"])
    df = df.sort_values(["Month", "Ticker"]).reset_index(drop=True)

    months = sorted(df["Month"].unique())
    initial_training_months = 24

    model_names = [
        "Linear Regression",
        "Random Forest",
        "Gradient Boosting"
    ]

    records = []

    for i in range(initial_training_months, len(months)):
        prediction_month = months[i]

        train = df[df["Month"] < prediction_month].copy()
        current = df[df["Month"] == prediction_month].copy()

        X_train = train[FEATURES]
        y_train = train[TARGET]
        X_current = current[FEATURES]

        # Zero-return baseline.
        zero_predictions = np.zeros(len(current))

        for j, prediction in enumerate(zero_predictions):
            records.append({
                "Month": prediction_month,
                "Ticker": current.iloc[j]["Ticker"],
                "Model": "Zero Return Baseline",
                "Actual": current.iloc[j][TARGET],
                "Predicted": prediction
            })

        # Historical mean baseline, using past data only.
        historical_means = train.groupby("Ticker")[TARGET].mean()
        mean_predictions = current["Ticker"].map(historical_means).to_numpy()

        for j, prediction in enumerate(mean_predictions):
            records.append({
                "Month": prediction_month,
                "Ticker": current.iloc[j]["Ticker"],
                "Model": "Historical Mean Baseline",
                "Actual": current.iloc[j][TARGET],
                "Predicted": prediction
            })

        # Train and predict with each ML model.
        for model_name in model_names:
            model = create_model(model_name)
            model.fit(X_train, y_train)

            predictions = model.predict(X_current)

            for j, prediction in enumerate(predictions):
                records.append({
                    "Month": prediction_month,
                    "Ticker": current.iloc[j]["Ticker"],
                    "Model": model_name,
                    "Actual": current.iloc[j][TARGET],
                    "Predicted": prediction
                })

        print(
            prediction_month.strftime("%Y-%m"),
            "| Training months:", train["Month"].nunique(),
            "| Predictions:", len(current)
        )

    results = pd.DataFrame(records)

    summary = results.groupby("Model").apply(
        lambda group: pd.Series({
            "MAE": mean_absolute_error(
                group["Actual"], group["Predicted"]
            ),
            "RMSE": np.sqrt(mean_squared_error(
                group["Actual"], group["Predicted"]
            )),
            "Directional_Accuracy": (
                np.mean(
                    np.sign(group["Actual"])
                    == np.sign(group["Predicted"])
                ) * 100
            ),
            "Evaluation_Months": group["Month"].nunique(),
            "Observations": len(group)
        }),
        include_groups=False
    ).reset_index()

    summary = summary.sort_values("MAE")

    OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)
    results.to_csv(OUTPUT_FILE, index=False)

    summary_file = Path("reports/outputs/walk_forward_summary.csv")
    summary.to_csv(summary_file, index=False)

    print("\nWALK-FORWARD MODEL COMPARISON")
    print(summary.to_string(index=False))

    print("\nDetailed results saved to:", OUTPUT_FILE)
    print("Summary saved to:", summary_file)

    print("\n" + "=" * 65)
    print("WALK-FORWARD VALIDATION COMPLETED")
    print("=" * 65)


if __name__ == "__main__":
    main()
