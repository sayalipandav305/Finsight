
from pathlib import Path

import numpy as np
import pandas as pd


# ============================================================
# FINSIGHT - RISK ANALYTICS ENGINE
# ============================================================

BASE_DIR = Path(__file__).resolve().parents[2]

INPUT_FILE = BASE_DIR / "data" / "processed" / "market_data_cleaned.csv"
OUTPUT_DIR = BASE_DIR / "reports" / "outputs"

TRADING_DAYS = 252
RISK_FREE_RATE = 0.06
VAR_CONFIDENCE_LEVEL = 0.95
BENCHMARK = "^NSEI"


def load_data():
    """Load cleaned market data and validate required columns."""

    if not INPUT_FILE.exists():
        raise FileNotFoundError(f"Input file not found: {INPUT_FILE}")

    df = pd.read_csv(INPUT_FILE, parse_dates=["Date"])

    required_columns = [
        "Date",
        "Ticker",
        "Adj Close",
        "Daily_Return",
    ]

    missing = [
        col for col in required_columns
        if col not in df.columns
    ]

    if missing:
        raise ValueError(f"Missing required columns: {missing}")

    df = df.sort_values(["Ticker", "Date"]).copy()

    print("Market data loaded successfully.")
    print(f"Records: {len(df):,}")
    print(f"Tickers: {df['Ticker'].nunique()}")

    return df



def calculate_volatility(df):
    """Calculate daily and annualized volatility."""

    volatility = (
        df.groupby("Ticker")["Daily_Return"]
        .agg(
            Daily_Volatility="std",
            Mean_Daily_Return="mean"
        )
        .reset_index()
    )

    volatility["Annualized_Volatility"] = (
        volatility["Daily_Volatility"] * np.sqrt(TRADING_DAYS)
    )

    return volatility


def calculate_sharpe_ratio(volatility):
    """Calculate conventional annualized Sharpe ratio."""

    daily_risk_free_rate = (
        (1 + RISK_FREE_RATE) ** (1 / TRADING_DAYS)
    ) - 1

    volatility = volatility.copy()

    volatility["Annualized_Excess_Return"] = (
        volatility["Mean_Daily_Return"] - daily_risk_free_rate
    ) * TRADING_DAYS

    volatility["Sharpe_Ratio"] = (
        volatility["Annualized_Excess_Return"]
        / volatility["Annualized_Volatility"]
    )

    return volatility

def calculate_annualized_returns(df):
    """Calculate CAGR for each instrument."""

    results = []

    for ticker, group in df.groupby("Ticker"):

        group = group.dropna(subset=["Adj Close"]).sort_values("Date")

        start_price = group["Adj Close"].iloc[0]
        end_price = group["Adj Close"].iloc[-1]

        days = (
            group["Date"].iloc[-1] - group["Date"].iloc[0]
        ).days

        years = days / 365.25

        if start_price <= 0 or years <= 0:
            annualized_return = np.nan
        else:
            annualized_return = (
                (end_price / start_price) ** (1 / years)
            ) - 1

        results.append({
            "Ticker": ticker,
            "Annualized_Return": annualized_return,
        })

    return pd.DataFrame(results)


def calculate_maximum_drawdown(df):
    """Calculate maximum drawdown for each instrument."""

    results = []

    for ticker, group in df.groupby("Ticker"):

        group = group.sort_values("Date").copy()

        running_peak = group["Adj Close"].cummax()

        drawdown = (
            group["Adj Close"] / running_peak
        ) - 1

        results.append({
            "Ticker": ticker,
            "Maximum_Drawdown": drawdown.min(),
        })

    return pd.DataFrame(results)


def calculate_value_at_risk(df):
    """Calculate historical daily VaR at the 95% confidence level."""

    results = []

    percentile = 1 - VAR_CONFIDENCE_LEVEL

    for ticker, group in df.groupby("Ticker"):

        returns = group["Daily_Return"].dropna()

        var = returns.quantile(percentile)

        results.append({
            "Ticker": ticker,
            "Historical_VaR_95": var,
            "VaR_Loss_Pct": abs(var) * 100,
        })

    return pd.DataFrame(results)


def calculate_beta(df):
    """Calculate each stock's beta against NIFTY 50."""

    benchmark_data = (
        df[df["Ticker"] == BENCHMARK][["Date", "Daily_Return"]]
        .rename(columns={"Daily_Return": "Benchmark_Return"})
    )

    if benchmark_data.empty:
        raise ValueError("NIFTY 50 benchmark data not found.")

    results = []

    for ticker, group in df.groupby("Ticker"):

        if ticker == BENCHMARK:
            continue

        stock_data = group[["Date", "Daily_Return"]]

        aligned = stock_data.merge(
            benchmark_data,
            on="Date",
            how="inner"
        ).dropna()

        if len(aligned) < 2:
            beta = np.nan
        else:
            benchmark_variance = (
                aligned["Benchmark_Return"].var()
            )

            if benchmark_variance == 0:
                beta = np.nan
            else:
                beta = (
                    aligned["Daily_Return"].cov(
                        aligned["Benchmark_Return"]
                    ) / benchmark_variance
                )

        results.append({
            "Ticker": ticker,
            "Beta": beta,
        })

    return pd.DataFrame(results)


def main():

    print("=" * 60)
    print("FINSIGHT - RISK ANALYTICS ENGINE")
    print("=" * 60)

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    df = load_data()

    print("\nCalculating risk metrics...")

    volatility = calculate_volatility(df)

    annualized_returns = calculate_annualized_returns(df)

    volatility = volatility.merge(
        annualized_returns,
        on="Ticker",
        how="left"
    )

    sharpe = calculate_sharpe_ratio(volatility)

    drawdown = calculate_maximum_drawdown(df)

    var = calculate_value_at_risk(df)

    beta = calculate_beta(df)

    risk_summary = (
        sharpe
        .merge(drawdown, on="Ticker", how="left")
        .merge(var, on="Ticker", how="left")
        .merge(beta, on="Ticker", how="left")
    )

    risk_summary = risk_summary.round(4)

    output_file = OUTPUT_DIR / "risk_metrics_summary.csv"

    risk_summary.to_csv(output_file, index=False)

    print("\nRISK METRICS SUMMARY")
    print("=" * 60)

    print(
        risk_summary.sort_values(
            "Sharpe_Ratio",
            ascending=False
        ).to_string(index=False)
    )

    print("\n" + "=" * 60)
    print("RISK ANALYTICS COMPLETED SUCCESSFULLY.")
    print(f"Saved: {output_file}")
    print("=" * 60)


if __name__ == "__main__":
    main()
