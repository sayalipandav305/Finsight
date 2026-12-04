
import json
import logging
import re
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd
import yfinance as yf

from config.settings import (
    DEFAULT_TICKERS,
    BENCHMARK_TICKER,
    HISTORY_PERIOD,
    RAW_DATA_DIR,
    LOG_DIR,
)

# --------------------------------------------------
# 1. LOGGING CONFIGURATION
# --------------------------------------------------

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s",
    handlers=[
        logging.FileHandler(
            LOG_DIR / "data_collection.log",
            encoding="utf-8"
        ),
        logging.StreamHandler()
    ]
)

logger = logging.getLogger(__name__)

# --------------------------------------------------
# 2. STOCK UNIVERSE
# --------------------------------------------------

TICKERS = DEFAULT_TICKERS + [BENCHMARK_TICKER]

REQUIRED_COLUMNS = [
    "Open",
    "High",
    "Low",
    "Close",
]

# --------------------------------------------------
# 3. HELPER FUNCTIONS
# --------------------------------------------------

def safe_filename(ticker: str) -> str:
    """Convert a ticker into a safe filename."""
    return re.sub(r"[^A-Za-z0-9_-]", "_", ticker)


def validate_data(
    df: pd.DataFrame,
    ticker: str
) -> pd.DataFrame:
    """Validate and clean basic historical market data."""

    if df.empty:
        raise ValueError(f"No data received for {ticker}")

    df = df.copy()

    if isinstance(df.columns, pd.MultiIndex):
        df.columns = df.columns.get_level_values(0)

    missing = [
        col for col in REQUIRED_COLUMNS
        if col not in df.columns
    ]

    if missing:
        raise ValueError(
            f"{ticker}: Missing required columns: {missing}"
        )

    if "Volume" not in df.columns:
        df["Volume"] = pd.NA

    df.index = pd.to_datetime(df.index)

    # Remove timezone while retaining exchange-local date.
    if df.index.tz is not None:
        df.index = df.index.tz_localize(None)

    df.index.name = "Date"

    for column in REQUIRED_COLUMNS + ["Volume"]:
        df[column] = pd.to_numeric(
            df[column],
            errors="coerce"
        )

    # Remove duplicate trading dates.
    df = df[
        ~df.index.duplicated(keep="last")
    ]

    # Remove rows without essential closing prices.
    df = df.dropna(subset=["Close"])

    if df.empty:
        raise ValueError(
            f"{ticker}: No valid closing prices found"
        )

    # Check for impossible negative prices.
    price_columns = [
        "Open", "High", "Low", "Close"
    ]

    if (df[price_columns] < 0).any().any():
        raise ValueError(
            f"{ticker}: Negative price values detected"
        )

    df["Ticker"] = ticker

    return df.sort_index()


# --------------------------------------------------
# 4. DOWNLOAD DATA
# --------------------------------------------------

def download_stock_data(
    ticker: str,
    period: str = HISTORY_PERIOD
) -> dict:
    """Download and save historical data for one ticker."""

    logger.info("Downloading data for %s", ticker)

    stock = yf.Ticker(ticker)

    df = stock.history(
        period=period,
        interval="1d",
        auto_adjust=False,
        actions=False,
    )

    df = validate_data(df, ticker)

    # Store retrieval metadata.
    retrieved_at = datetime.now(
        timezone.utc
    ).isoformat()

    df["Source"] = "Yahoo Finance"
    df["Retrieved_At_UTC"] = retrieved_at

    filename = safe_filename(ticker) + ".csv"

    output_path = RAW_DATA_DIR / filename

    df.to_csv(output_path)

    logger.info(
        "Saved %s records for %s",
        len(df),
        ticker
    )

    return {
        "ticker": ticker,
        "status": "success",
        "records": len(df),
        "start_date": str(df.index.min().date()),
        "end_date": str(df.index.max().date()),
        "file": str(output_path),
        "retrieved_at_utc": retrieved_at,
    }


# --------------------------------------------------
# 5. PIPELINE EXECUTION
# --------------------------------------------------

def run_data_collection():
    """Collect historical data for all configured tickers."""

    logger.info("Starting FinSight data collection")

    results = []

    for ticker in TICKERS:

        try:
            result = download_stock_data(ticker)
            results.append(result)

        except Exception as error:

            logger.exception(
                "Failed to collect %s",
                ticker
            )

            results.append({
                "ticker": ticker,
                "status": "failed",
                "error": str(error),
            })

    successful = sum(
        item["status"] == "success"
        for item in results
    )

    failed = len(results) - successful

    summary = {
        "project": "FinSight",
        "source": "Yahoo Finance",
        "generated_at_utc": datetime.now(
            timezone.utc
        ).isoformat(),
        "total_tickers": len(TICKERS),
        "successful": successful,
        "failed": failed,
        "results": results,
    }

    summary_path = (
        RAW_DATA_DIR / "collection_summary.json"
    )

    with open(
        summary_path,
        "w",
        encoding="utf-8"
    ) as file:
        json.dump(
            summary,
            file,
            indent=4
        )

    logger.info(
        "Collection completed: %s successful, %s failed",
        successful,
        failed
    )

    return summary


# --------------------------------------------------
# 6. MAIN
# --------------------------------------------------

if __name__ == "__main__":

    summary = run_data_collection()

    print("\n========== FINSIGHT COLLECTION SUMMARY ==========")

    print(
        f"Total tickers: {summary['total_tickers']}"
    )

    print(
        f"Successful: {summary['successful']}"
    )

    print(
        f"Failed: {summary['failed']}"
    )

    print("=================================================")
