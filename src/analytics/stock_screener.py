
from pathlib import Path

import numpy as np
import pandas as pd


# ============================================================
# FINSIGHT - STOCK SCREENING ENGINE
# ============================================================

BASE_DIR = Path(__file__).resolve().parents[2]

PERFORMANCE_FILE = (
    BASE_DIR / "reports" / "outputs"
    / "stock_performance_summary.csv"
)

RISK_FILE = (
    BASE_DIR / "reports" / "outputs"
    / "risk_metrics_summary.csv"
)

OUTPUT_DIR = BASE_DIR / "reports" / "outputs"

BENCHMARK = "^NSEI"

# Screening thresholds
MIN_SHARPE_RATIO = 0.7
MIN_ANNUALIZED_RETURN = 0.15
MAX_LOW_VOLATILITY = 0.22
HIGH_VOLATILITY = 0.30
HIGH_DRAWDOWN_THRESHOLD = -0.40


def load_data():
    """Load and combine performance and risk metrics."""

    if not PERFORMANCE_FILE.exists():
        raise FileNotFoundError(PERFORMANCE_FILE)

    if not RISK_FILE.exists():
        raise FileNotFoundError(RISK_FILE)

    performance = pd.read_csv(PERFORMANCE_FILE)
    risk = pd.read_csv(RISK_FILE)

    required_performance = [
        "Ticker",
        "Annualized_Return_Pct",
        "Total_Return_Pct",
    ]

    required_risk = [
        "Ticker",
        "Annualized_Volatility",
        "Sharpe_Ratio",
        "Maximum_Drawdown",
        "Historical_VaR_95",
        "Beta",
    ]

    for column in required_performance:
        if column not in performance.columns:
            raise ValueError(
                f"Missing performance column: {column}"
            )

    for column in required_risk:
        if column not in risk.columns:
            raise ValueError(
                f"Missing risk column: {column}"
            )

    df = performance.merge(
        risk,
        on="Ticker",
        how="inner"
    )

    if df.empty:
        raise ValueError("No matching ticker records found.")

    print("Performance and risk data merged successfully.")
    print(f"Total instruments: {len(df)}")

    return df


def classify_stocks(df):
    """Assign analytical classifications to stocks."""

    df = df.copy()

    df["Strong_Risk_Adjusted_Performer"] = (
        df["Sharpe_Ratio"] >= MIN_SHARPE_RATIO
    )

    df["High_Growth"] = (
        df["Annualized_Return_Pct"] / 100
        >= MIN_ANNUALIZED_RETURN
    )

    df["Low_Volatility"] = (
        df["Annualized_Volatility"] <= MAX_LOW_VOLATILITY
    )

    df["High_Risk"] = (
        (df["Annualized_Volatility"] >= HIGH_VOLATILITY)
        |
        (df["Maximum_Drawdown"] <= HIGH_DRAWDOWN_THRESHOLD)
    )

    df["Underperformer"] = (
        df["Annualized_Return_Pct"] < 0
    )

    benchmark = df.loc[
        df["Ticker"] == BENCHMARK,
        "Annualized_Return_Pct"
    ]

    if benchmark.empty:
        raise ValueError("NIFTY 50 benchmark missing.")

    benchmark_return = benchmark.iloc[0]

    df["Market_Outperformer"] = (
        (df["Ticker"] != BENCHMARK)
        &
        (df["Annualized_Return_Pct"] > benchmark_return)
    )

    return df


def generate_screening_labels(df):
    """Generate readable screening labels."""

    categories = {
        "Strong Risk-Adjusted Performer":
            "Strong_Risk_Adjusted_Performer",
        "High Growth": "High_Growth",
        "Low Volatility": "Low_Volatility",
        "High Risk": "High_Risk",
        "Market Outperformer": "Market_Outperformer",
        "Underperformer": "Underperformer",
    }

    labels = []

    for _, row in df.iterrows():

        stock_labels = [
            label
            for label, column in categories.items()
            if row[column]
        ]

        if not stock_labels:
            stock_labels = ["Other"]

        labels.append(", ".join(stock_labels))

    df = df.copy()
    df["Screening_Category"] = labels

    return df


def generate_insights(df):
    """Generate descriptive insights from the dataset."""

    stocks = df[df["Ticker"] != BENCHMARK].copy()

    insights = []

    best_sharpe = stocks.loc[
        stocks["Sharpe_Ratio"].idxmax()
    ]

    insights.append(
        f"{best_sharpe['Ticker']} has the highest "
        f"Sharpe ratio of {best_sharpe['Sharpe_Ratio']:.4f}."
    )

    lowest_volatility = stocks.loc[
        stocks["Annualized_Volatility"].idxmin()
    ]

    insights.append(
        f"{lowest_volatility['Ticker']} has the lowest "
        f"annualized volatility of "
        f"{lowest_volatility['Annualized_Volatility']:.2%}."
    )

    highest_return = stocks.loc[
        stocks["Annualized_Return_Pct"].idxmax()
    ]

    insights.append(
        f"{highest_return['Ticker']} has the highest "
        f"annualized return of "
        f"{highest_return['Annualized_Return_Pct']:.2f}%."
    )

    highest_drawdown = stocks.loc[
        stocks["Maximum_Drawdown"].idxmin()
    ]

    insights.append(
        f"{highest_drawdown['Ticker']} has the largest "
        f"historical maximum drawdown of "
        f"{highest_drawdown['Maximum_Drawdown']:.2%}."
    )

    return insights


def save_outputs(df, insights):
    """Save screening results and generated insights."""

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    output_columns = [
        "Ticker",
        "Total_Return_Pct",
        "Annualized_Return_Pct",
        "Annualized_Volatility",
        "Sharpe_Ratio",
        "Maximum_Drawdown",
        "Historical_VaR_95",
        "Beta",
        "Strong_Risk_Adjusted_Performer",
        "High_Growth",
        "Low_Volatility",
        "High_Risk",
        "Market_Outperformer",
        "Underperformer",
        "Screening_Category",
    ]

    screening_results = df[output_columns].copy()

    screening_results = screening_results.round(4)

    screening_results.to_csv(
        OUTPUT_DIR / "stock_screening_results.csv",
        index=False
    )

    with open(
        OUTPUT_DIR / "financial_insights.txt",
        "w",
        encoding="utf-8"
    ) as file:

        file.write("FINSIGHT - FINANCIAL INSIGHTS\n")
        file.write("=" * 50 + "\n\n")

        for index, insight in enumerate(insights, start=1):
            file.write(f"{index}. {insight}\n")

    print("\nCreated: stock_screening_results.csv")
    print("Created: financial_insights.txt")


def main():

    print("=" * 60)
    print("FINSIGHT - STOCK SCREENING ENGINE")
    print("=" * 60)

    df = load_data()

    print("\nClassifying stocks...")

    df = classify_stocks(df)

    df = generate_screening_labels(df)

    insights = generate_insights(df)

    save_outputs(df, insights)

    print("\nSTOCK SCREENING RESULTS")
    print("=" * 60)

    print(
        df[
            [
                "Ticker",
                "Screening_Category",
                "Sharpe_Ratio",
                "Annualized_Return_Pct",
            ]
        ]
        .sort_values(
            "Sharpe_Ratio",
            ascending=False
        )
        .to_string(index=False)
    )

    print("\nFINANCIAL INSIGHTS")
    print("=" * 60)

    for insight in insights:
        print("-", insight)

    print("\n" + "=" * 60)
    print("STOCK SCREENING COMPLETED SUCCESSFULLY.")
    print("=" * 60)


if __name__ == "__main__":
    main()
