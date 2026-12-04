
"""
FinSight - Market Performance Analysis

Phase 4: Exploratory Data Analysis
Module: Stock performance calculations

Calculates:
1. Total returns
2. Annualized returns (CAGR)
3. Cumulative returns
4. Stock-wise performance summary
"""

from pathlib import Path

import numpy as np
import pandas as pd


# --------------------------------------------------
# PROJECT PATHS
# --------------------------------------------------

PROJECT_ROOT = Path(__file__).resolve().parents[2]

INPUT_FILE = (
    PROJECT_ROOT
    / "data"
    / "processed"
    / "market_data_cleaned.csv"
)

OUTPUT_DIR = PROJECT_ROOT / "reports" / "outputs"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)


# --------------------------------------------------
# DATA LOADING AND VALIDATION
# --------------------------------------------------

def load_market_data():
    """Load and validate the cleaned market dataset."""

    if not INPUT_FILE.exists():
        raise FileNotFoundError(
            f"Dataset not found: {INPUT_FILE}"
        )

    df = pd.read_csv(INPUT_FILE)

    required_columns = [
        "Date",
        "Adj Close",
        "Ticker"
    ]

    missing_columns = [
        col for col in required_columns
        if col not in df.columns
    ]

    if missing_columns:
        raise ValueError(
            f"Missing required columns: {missing_columns}"
        )

    df["Date"] = pd.to_datetime(
        df["Date"],
        errors="coerce"
    )

    df["Adj Close"] = pd.to_numeric(
        df["Adj Close"],
        errors="coerce"
    )

    df["Ticker"] = df["Ticker"].astype(str)

    # Remove records that cannot be used
    df = df.dropna(
        subset=["Date", "Adj Close", "Ticker"]
    )

    # Adjusted prices must be positive
    df = df[df["Adj Close"] > 0]

    # Sort chronologically within each ticker
    df = df.sort_values(
        ["Ticker", "Date"]
    ).reset_index(drop=True)

    # Prevent duplicate ticker-date observations
    duplicates = df.duplicated(
        subset=["Ticker", "Date"]
    )

    if duplicates.any():
        raise ValueError(
            f"Found {duplicates.sum()} duplicate "
            "ticker-date records."
        )

    print("Dataset loaded successfully.")
    print(f"Records: {len(df):,}")
    print(f"Tickers: {df['Ticker'].nunique()}")

    return df


# --------------------------------------------------
# TOTAL AND ANNUALIZED RETURNS
# --------------------------------------------------

def calculate_performance_summary(df):
    """
    Calculate total return and annualized return
    for every stock and the NIFTY 50 benchmark.
    """

    results = []

    for ticker, group in df.groupby("Ticker"):

        group = group.sort_values("Date")

        first_row = group.iloc[0]
        last_row = group.iloc[-1]

        initial_price = first_row["Adj Close"]
        final_price = last_row["Adj Close"]

        total_return = (
            (final_price / initial_price) - 1
        )

        # Calculate elapsed calendar years
        days = (
            last_row["Date"] - first_row["Date"]
        ).days

        years = days / 365.25

        if years > 0:
            annualized_return = (
                (final_price / initial_price)
                ** (1 / years)
            ) - 1
        else:
            annualized_return = np.nan

        results.append({
            "Ticker": ticker,
            "Start_Date": first_row["Date"],
            "End_Date": last_row["Date"],
            "Observations": len(group),
            "Initial_Adj_Close": initial_price,
            "Final_Adj_Close": final_price,
            "Total_Return_Pct": total_return * 100,
            "Annualized_Return_Pct": (
                annualized_return * 100
            )
        })

    summary = pd.DataFrame(results)

    # Identify benchmark separately
    summary["Instrument_Type"] = np.where(
        summary["Ticker"] == "^NSEI",
        "Benchmark",
        "Stock"
    )

    summary = summary.sort_values(
        "Annualized_Return_Pct",
        ascending=False
    ).reset_index(drop=True)

    return summary


# --------------------------------------------------
# CUMULATIVE RETURN CALCULATION
# --------------------------------------------------

def calculate_cumulative_returns(df):
    """
    Calculate cumulative performance using
    adjusted closing prices.

    Every instrument starts at an index value of 100
    on its first available observation.
    """

    result = df[
        ["Date", "Ticker", "Adj Close"]
    ].copy()

    result = result.sort_values(
        ["Ticker", "Date"]
    )

    first_price = (
        result.groupby("Ticker")["Adj Close"]
        .transform("first")
    )

    result["Cumulative_Return"] = (
        result["Adj Close"] / first_price
    ) - 1

    result["Cumulative_Return_Pct"] = (
        result["Cumulative_Return"] * 100
    )

    result["Performance_Index"] = (
        result["Adj Close"] / first_price
    ) * 100

    return result


# --------------------------------------------------
# SAVE ANALYTICAL OUTPUTS
# --------------------------------------------------

def save_outputs(summary, cumulative_returns):

    summary_path = (
        OUTPUT_DIR / "stock_performance_summary.csv"
    )

    cumulative_path = (
        OUTPUT_DIR / "cumulative_returns.csv"
    )

    summary.to_csv(
        summary_path,
        index=False
    )

    cumulative_returns.to_csv(
        cumulative_path,
        index=False
    )

    print("\nOUTPUT FILES CREATED:")
    print(f"1. {summary_path}")
    print(f"2. {cumulative_path}")


# --------------------------------------------------
# MAIN EXECUTION
# --------------------------------------------------

def main():

    print("=" * 55)
    print("FINSIGHT - MARKET PERFORMANCE ANALYSIS")
    print("=" * 55)

    # Load dataset
    df = load_market_data()

    # Calculate performance metrics
    summary = calculate_performance_summary(df)

    # Calculate cumulative returns
    cumulative = calculate_cumulative_returns(df)

    # Save outputs
    save_outputs(summary, cumulative)

    # Display summary
    print("\nSTOCK PERFORMANCE SUMMARY")
    print("=" * 55)

    display_summary = summary.copy()
    numeric_columns = display_summary.select_dtypes(
      include="number"
    ).columns

    display_summary[numeric_columns] = (
    display_summary[numeric_columns].round(2)
   )

    print(display_summary.to_string(index=False))
    print("\nANALYSIS COMPLETED SUCCESSFULLY.")


if __name__ == "__main__":
    main()
