
from pathlib import Path

import numpy as np
import pandas as pd

# --------------------------------------------------
# FINSIGHT - MACHINE LEARNING FEATURE ENGINEERING
# --------------------------------------------------

INPUT_FILE = Path("data/processed/market_data_cleaned.csv")
OUTPUT_FILE = Path("data/processed/ml_features.csv")

BENCHMARK = "^NSEI"


def build_ml_dataset():

    print("=" * 60)
    print("FINSIGHT - ML FEATURE ENGINEERING")
    print("=" * 60)

    # 1. Load daily market data
    df = pd.read_csv(INPUT_FILE)

    required_columns = ["Date", "Ticker", "Adj Close"]

    missing_columns = set(required_columns) - set(df.columns)

    if missing_columns:
        raise ValueError(
            f"Missing required columns: {missing_columns}"
        )

    df["Date"] = pd.to_datetime(df["Date"])
    df["Adj Close"] = pd.to_numeric(
        df["Adj Close"], errors="coerce"
    )

    df = df.dropna(subset=required_columns)

    df = df.sort_values(["Ticker", "Date"])

    # 2. Identify month for each observation
    df["Month"] = (
        df["Date"].dt.to_period("M").dt.to_timestamp()
    )

    # 3. Find the last available adjusted close each month
    monthly_prices = (
        df.sort_values("Date")
        .groupby(["Ticker", "Month"], as_index=False)
        .tail(1)
        .copy()
    )

    monthly_prices = monthly_prices[
        ["Ticker", "Month", "Adj Close"]
    ]

    monthly_prices = monthly_prices.sort_values(
        ["Ticker", "Month"]
    )

    # 4. Calculate precise monthly returns
    monthly_prices["Monthly_Return"] = (
        monthly_prices.groupby("Ticker")["Adj Close"]
        .pct_change() * 100
    )

    # 5. Remove incomplete December 2026
    monthly_prices = monthly_prices[
        monthly_prices["Month"] < "2026-12-01"
    ].copy()

    # Keep January 2022 onwards as return observations
    monthly_prices = monthly_prices[
        monthly_prices["Month"] >= "2022-01-01"
    ].copy()

    # 6. Separate NIFTY benchmark
    benchmark = monthly_prices[
        monthly_prices["Ticker"] == BENCHMARK
    ][["Month", "Monthly_Return"]].copy()

    if benchmark.empty:
        raise ValueError("NIFTY 50 benchmark not found.")

    benchmark = benchmark.sort_values("Month")

    # Benchmark return from the previous completed month
    benchmark["NIFTY_Return_Lag_1"] = (
        benchmark["Monthly_Return"].shift(1)
    )

    benchmark_features = benchmark[
        ["Month", "NIFTY_Return_Lag_1"]
    ]

    # 7. Select individual stocks
    stocks = monthly_prices[
        monthly_prices["Ticker"] != BENCHMARK
    ].copy()

    feature_frames = []

    # 8. Create historical features for each stock
    for ticker, group in stocks.groupby("Ticker"):

        group = group.sort_values("Month").copy()

        returns = group["Monthly_Return"]

        # Previous monthly returns
        for lag in range(1, 7):
            group[f"Return_Lag_{lag}"] = returns.shift(lag)

        # Previous 3-month compounded return
        previous_3m = returns.shift(1).rolling(3)

        group["Return_3M"] = (
            previous_3m.apply(
                lambda x: np.prod(1 + x / 100) - 1,
                raw=True
            ) * 100
        )

        # Previous 6-month compounded return
        previous_6m = returns.shift(1).rolling(6)

        group["Return_6M"] = (
            previous_6m.apply(
                lambda x: np.prod(1 + x / 100) - 1,
                raw=True
            ) * 100
        )

        # Previous 3-month volatility
        group["Volatility_3M"] = (
            returns.shift(1)
            .rolling(3)
            .std()
        )

        feature_frames.append(group)

    # 9. Combine all stock features
    ml_df = pd.concat(
        feature_frames,
        ignore_index=True
    )

    # 10. Add lagged NIFTY benchmark information
    ml_df = ml_df.merge(
        benchmark_features,
        on="Month",
        how="left",
        validate="many_to_one"
    )

    # 11. Rename target variable
    ml_df = ml_df.rename(
        columns={
            "Monthly_Return": "Target_Return"
        }
    )

    # 12. Select final ML columns
    feature_columns = [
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

    final_columns = [
        "Month",
        "Ticker"
    ] + feature_columns + ["Target_Return"]

    ml_df = ml_df[final_columns]

    # 13. Remove rows without sufficient history
    ml_df = ml_df.dropna().copy()

    ml_df = ml_df.sort_values(
        ["Month", "Ticker"]
    ).reset_index(drop=True)

    # 14. Data integrity checks
    assert not ml_df.duplicated(
        subset=["Month", "Ticker"]
    ).any(), "Duplicate stock-month records found."

    assert ml_df[final_columns].notnull().all().all(), (
        "Missing values found in final ML dataset."
    )

    assert ml_df["Ticker"].nunique() == 15, (
        "Expected 15 individual stocks."
    )

    # 15. Save dataset
    OUTPUT_FILE.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    ml_df.to_csv(OUTPUT_FILE, index=False)

    # 16. Display results
    print("\nML DATASET CREATED SUCCESSFULLY")

    print("\nShape:", ml_df.shape)

    print("\nUnique stocks:", ml_df["Ticker"].nunique())

    print("\nDate range:")
    print(
        ml_df["Month"].min(),
        "to",
        ml_df["Month"].max()
    )

    print("\nObservations per stock:")
    print(ml_df.groupby("Ticker").size())

    print("\nMissing values:")
    print(ml_df.isnull().sum())

    print("\nSample records:")
    print(ml_df.head(10).to_string(index=False))

    print("\nSaved to:", OUTPUT_FILE)

    print("\n" + "=" * 60)


if __name__ == "__main__":
    build_ml_dataset()
