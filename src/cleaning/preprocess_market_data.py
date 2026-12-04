
import json
import logging
from datetime import datetime, timezone

import numpy as np
import pandas as pd

from config.settings import RAW_DATA_DIR, PROCESSED_DATA_DIR


# ==================================================
# 1. LOGGING CONFIGURATION
# ==================================================

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s"
)

logger = logging.getLogger(__name__)


# ==================================================
# 2. CONFIGURATION
# ==================================================

REQUIRED_COLUMNS = [
    "Date",
    "Open",
    "High",
    "Low",
    "Close",
    "Adj Close",
    "Volume",
    "Ticker"
]

PRICE_COLUMNS = [
    "Open",
    "High",
    "Low",
    "Close",
    "Adj Close"
]

TRADING_DAYS = 252


# ==================================================
# 3. DATA CLEANING AND VALIDATION
# ==================================================

def clean_stock_data(df: pd.DataFrame, ticker: str):

    original_rows = len(df)

    # Check required columns
    missing_columns = [
        col for col in REQUIRED_COLUMNS
        if col not in df.columns
    ]

    if missing_columns:
        raise ValueError(
            f"{ticker}: Missing columns {missing_columns}"
        )

    df = df.copy()

    # Convert dates
    df["Date"] = pd.to_datetime(
        df["Date"],
        errors="coerce"
    )

    invalid_dates = int(df["Date"].isna().sum())

    df = df.dropna(subset=["Date"]).copy()

    # Convert numerical columns
    for col in PRICE_COLUMNS + ["Volume"]:
        df[col] = pd.to_numeric(
            df[col],
            errors="coerce"
        )

    # Remove duplicate trading dates
    duplicates = int(
        df.duplicated(subset=["Date"]).sum()
    )

    df = df.drop_duplicates(
        subset=["Date"],
        keep="last"
    ).copy()

    # Identify missing price values
    missing_price_rows = int(
        df[PRICE_COLUMNS].isna().any(axis=1).sum()
    )

    # Identify invalid prices and volumes
    invalid_price_mask = (
        (df[PRICE_COLUMNS] <= 0).any(axis=1)
        | (df["Volume"] < 0)
    )

    invalid_prices = int(
        invalid_price_mask.sum()
    )

    # Validate OHLC relationships
    invalid_ohlc_mask = (
        (
            df["High"]
            < df[["Open", "Close", "Low"]].max(axis=1)
        )
        |
        (
            df["Low"]
            > df[["Open", "Close", "High"]].min(axis=1)
        )
    )

    invalid_ohlc = int(
        invalid_ohlc_mask.sum()
    )

    # Identify invalid records
    invalid_mask = (
        df[PRICE_COLUMNS].isna().any(axis=1)
        | df["Volume"].isna()
        | invalid_price_mask
        | invalid_ohlc_mask
    )

    removed_rows = int(
        invalid_mask.sum()
    )

    # Remove invalid records
    df = df.loc[~invalid_mask].copy()

    # Sort chronologically
    df = df.sort_values(
        "Date"
    ).reset_index(drop=True)

    # Assign the correct ticker
    df["Ticker"] = ticker

    if df.empty:
        raise ValueError(
            f"{ticker}: No valid records remaining"
        )

    # ==================================================
    # 4. FINANCIAL FEATURE ENGINEERING
    # ==================================================

    # Adjusted closing price
    price = df["Adj Close"]

    # Simple daily returns
    df["Daily_Return"] = price.pct_change()

    # Logarithmic returns
    df["Log_Return"] = np.log(
        price / price.shift(1)
    )

    # 20-day Simple Moving Average
    df["SMA_20"] = price.rolling(
        window=20,
        min_periods=20
    ).mean()

    # 50-day Simple Moving Average
    df["SMA_50"] = price.rolling(
        window=50,
        min_periods=50
    ).mean()

    # 20-day rolling volatility
    df["Volatility_20D"] = (
        df["Daily_Return"]
        .rolling(
            window=20,
            min_periods=20
        )
        .std()
    )

    # Annualized volatility
    df["Annualized_Volatility_20D"] = (
        df["Volatility_20D"]
        * np.sqrt(TRADING_DAYS)
    )

    # Daily price range
    df["Daily_Range"] = (
        df["High"] - df["Low"]
    )

    # Daily price range percentage
    df["Daily_Range_Pct"] = (
        df["Daily_Range"] / df["Close"]
    )

    # ==================================================
    # 5. DATA QUALITY REPORT
    # ==================================================

    quality = {
        "ticker": ticker,
        "original_rows": original_rows,
        "cleaned_rows": len(df),
        "invalid_dates": invalid_dates,
        "duplicate_dates": duplicates,
        "rows_with_missing_prices": missing_price_rows,
        "invalid_price_rows": invalid_prices,
        "invalid_ohlc_rows": invalid_ohlc,
        "removed_rows": removed_rows,
        "start_date": str(
            df["Date"].min().date()
        ),
        "end_date": str(
            df["Date"].max().date()
        ),
        "remaining_missing_values": {
            col: int(count)
            for col, count in df.isna().sum().items()
        }
    }

    return df, quality


# ==================================================
# 6. PROCESS ALL MARKET DATA
# ==================================================

def run_preprocessing():

    PROCESSED_DATA_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    all_data = []
    quality_reports = []
    failed_files = []

    # Find all raw CSV files
    files = sorted(
        RAW_DATA_DIR.glob("*.csv")
    )

    if not files:
        raise FileNotFoundError(
            "No raw CSV files found."
        )

    logger.info(
        "Starting preprocessing for %s files",
        len(files)
    )

    # Process each ticker
    for file in files:

        try:

            raw_df = pd.read_csv(file)

            # Read the actual ticker from CSV
            if "Ticker" not in raw_df.columns:
                raise ValueError(
                    f"Ticker column missing in {file.name}"
                )

            ticker_values = (
                raw_df["Ticker"]
                .dropna()
                .astype(str)
                .str.strip()
            )

            if ticker_values.empty:
                raise ValueError(
                    f"No ticker value found in {file.name}"
                )

            unique_tickers = ticker_values.unique()

            if len(unique_tickers) != 1:
                raise ValueError(
                    f"Expected one ticker in {file.name}, "
                    f"found {list(unique_tickers)}"
                )

            ticker = unique_tickers[0]

            logger.info(
                "Processing %s",
                ticker
            )

            # Clean and engineer features
            cleaned_df, quality = clean_stock_data(
                raw_df,
                ticker
            )

            all_data.append(cleaned_df)
            quality_reports.append(quality)

            logger.info(
                "%s: %s rows retained",
                ticker,
                len(cleaned_df)
            )

        except Exception as error:

            logger.exception(
                "Failed to process %s: %s",
                file.name,
                error
            )

            failed_files.append({
                "file": file.name,
                "error": str(error)
            })

    # Stop if no files were processed
    if not all_data:
        raise RuntimeError(
            "No datasets were successfully processed."
        )

    # ==================================================
    # 7. COMBINE ALL TICKERS
    # ==================================================

    combined_df = pd.concat(
        all_data,
        ignore_index=True
    )

    combined_df = combined_df.sort_values(
        ["Ticker", "Date"]
    ).reset_index(drop=True)

    # ==================================================
    # 8. SAVE PROCESSED DATA
    # ==================================================

    output_file = (
        PROCESSED_DATA_DIR
        / "market_data_cleaned.csv"
    )

    combined_df.to_csv(
        output_file,
        index=False
    )

    logger.info(
        "Saved cleaned dataset to %s",
        output_file
    )

    # ==================================================
    # 9. GENERATE DATA QUALITY REPORT
    # ==================================================

    report = {
        "project": "FinSight",

        "generated_at_utc": datetime.now(
            timezone.utc
        ).isoformat(),

        "total_files": len(files),

        "successfully_processed": len(all_data),

        "failed_files": len(failed_files),

        "total_cleaned_records": len(combined_df),

        "tickers_processed": sorted(
            combined_df["Ticker"].unique().tolist()
        ),

        "ticker_reports": quality_reports,

        "failed_file_details": failed_files
    }

    report_file = (
        PROCESSED_DATA_DIR
        / "data_quality_report.json"
    )

    with open(
        report_file,
        "w",
        encoding="utf-8"
    ) as file:

        json.dump(
            report,
            file,
            indent=4
        )

    # ==================================================
    # 10. FINAL SUMMARY
    # ==================================================

    print(
        "\n========== FINSIGHT PREPROCESSING SUMMARY =========="
    )

    print(f"Files discovered: {len(files)}")

    print(
        f"Successfully processed: {len(all_data)}"
    )

    print(
        f"Failed: {len(failed_files)}"
    )

    print(
        f"Cleaned records: {len(combined_df):,}"
    )

    print(
        f"Unique tickers: {combined_df['Ticker'].nunique()}"
    )

    print(
        f"NIFTY 50 records: "
        f"{(combined_df['Ticker'] == '^NSEI').sum()}"
    )

    print(
        f"Output: {output_file}"
    )

    print(
        f"Quality report: {report_file}"
    )

    print(
        "===================================================="
    )


# ==================================================
# 11. MAIN EXECUTION
# ==================================================

if __name__ == "__main__":

    run_preprocessing()
