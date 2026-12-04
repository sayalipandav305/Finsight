
from pathlib import Path

import pandas as pd
from sqlalchemy import select

from src.database.connection import Base, engine
from src.database import models


# --------------------------------------------------
# 1. PROJECT PATHS
# --------------------------------------------------

PROJECT_ROOT = Path(__file__).resolve().parents[2]
OUTPUT_DIR = PROJECT_ROOT / "reports" / "outputs"
PROCESSED_DIR = PROJECT_ROOT / "data" / "processed"


# --------------------------------------------------
# 2. CSV FILE PATHS
# --------------------------------------------------

CSV_FILES = {
    "market_data": PROCESSED_DIR / "market_data_cleaned.csv",
    "performance_metrics": OUTPUT_DIR / "stock_performance_summary.csv",
    "risk_metrics": OUTPUT_DIR / "risk_metrics_summary.csv",
    "stock_screening": OUTPUT_DIR / "stock_screening_results.csv",
    "cumulative_returns": OUTPUT_DIR / "cumulative_returns.csv",
    "common_date_performance": OUTPUT_DIR / "common_date_performance.csv",
}


# --------------------------------------------------
# 3. COLUMN MAPPINGS
# --------------------------------------------------

COLUMN_MAPPINGS = {
    "market_data": {
        "Date": "date",
        "Open": "open",
        "High": "high",
        "Low": "low",
        "Close": "close",
        "Adj Close": "adj_close",
        "Volume": "volume",
        "Source": "source",
        "Retrieved_At_UTC": "retrieved_at_utc",
        "Daily_Return": "daily_return",
        "Log_Return": "log_return",
        "SMA_20": "sma_20",
        "SMA_50": "sma_50",
        "Volatility_20D": "volatility_20d",
        "Annualized_Volatility_20D": "annualized_volatility_20d",
        "Daily_Range": "daily_range",
        "Daily_Range_Pct": "daily_range_pct",
    },

    "performance_metrics": {
        "Start_Date": "start_date",
        "End_Date": "end_date",
        "Observations": "observations",
        "Initial_Adj_Close": "initial_adj_close",
        "Final_Adj_Close": "final_adj_close",
        "Total_Return_Pct": "total_return_pct",
        "Annualized_Return_Pct": "annualized_return_pct",
    },

    "risk_metrics": {
        "Daily_Volatility": "daily_volatility",
        "Mean_Daily_Return": "mean_daily_return",
        "Annualized_Volatility": "annualized_volatility",
        "Annualized_Return": "annualized_return",
        "Annualized_Excess_Return": "annualized_excess_return",
        "Sharpe_Ratio": "sharpe_ratio",
        "Maximum_Drawdown": "maximum_drawdown",
        "Historical_VaR_95": "historical_var_95",
        "VaR_Loss_Pct": "var_loss_pct",
        "Beta": "beta",
    },

    "stock_screening": {
        "Total_Return_Pct": "total_return_pct",
        "Annualized_Return_Pct": "annualized_return_pct",
        "Annualized_Volatility": "annualized_volatility",
        "Sharpe_Ratio": "sharpe_ratio",
        "Maximum_Drawdown": "maximum_drawdown",
        "Historical_VaR_95": "historical_var_95",
        "Beta": "beta",
        "Strong_Risk_Adjusted_Performer": "strong_risk_adjusted_performer",
        "High_Growth": "high_growth",
        "Low_Volatility": "low_volatility",
        "High_Risk": "high_risk",
        "Market_Outperformer": "market_outperformer",
        "Underperformer": "underperformer",
        "Screening_Category": "screening_category",
    },

    "cumulative_returns": {
        "Date": "date",
        "Adj Close": "adj_close",
        "Cumulative_Return": "cumulative_return",
        "Cumulative_Return_Pct": "cumulative_return_pct",
        "Performance_Index": "performance_index",
    },

    "common_date_performance": {
        "Date": "date",
        "Adj Close": "adj_close",
        "Cumulative_Return": "cumulative_return",
        "Cumulative_Return_Pct": "cumulative_return_pct",
        "Performance_Index": "performance_index",
        "Common_Performance_Index": "common_performance_index",
    },
}


# --------------------------------------------------
# 4. READ AND VALIDATE CSV FILES
# --------------------------------------------------

def read_csv_files():
    print("\nReading CSV files...")

    dataframes = {}

    for name, path in CSV_FILES.items():
        if not path.exists():
            raise FileNotFoundError(f"CSV file not found: {path}")

        df = pd.read_csv(path)

        if "Ticker" not in df.columns:
            raise ValueError(f"Ticker column missing from {path.name}")

        dataframes[name] = df

        print(f"{name}: {len(df):,} rows loaded")

    return dataframes


# --------------------------------------------------
# 5. PREPARE INSTRUMENT MASTER DATA
# --------------------------------------------------

def prepare_instruments(performance_df):
    instruments_df = performance_df[
        ["Ticker", "Instrument_Type"]
    ].drop_duplicates()

    if instruments_df["Ticker"].duplicated().any():
        raise ValueError("A ticker has conflicting instrument types.")

    instruments_df = instruments_df.rename(
        columns={
            "Ticker": "ticker",
            "Instrument_Type": "instrument_type",
        }
    )

    instruments_df["ticker"] = instruments_df["ticker"].astype(str)

    return instruments_df.to_dict(orient="records")


# --------------------------------------------------
# 6. CONVERT CSV VALUES FOR POSTGRESQL
# --------------------------------------------------

DATE_COLUMNS = {"date", "start_date", "end_date"}
DATETIME_COLUMNS = {"retrieved_at_utc"}


def clean_value(column, value):

    if pd.isna(value):
        return None

    if column in DATE_COLUMNS:
        return pd.to_datetime(value).date()

    if column in DATETIME_COLUMNS:
        return pd.to_datetime(value, utc=True).to_pydatetime()

    if hasattr(value, "item"):
        return value.item()

    return value


# --------------------------------------------------
# 7. TRANSFORM DATA INTO DATABASE RECORDS
# --------------------------------------------------

def prepare_records(name, df, instrument_ids):

    table = Base.metadata.tables[name]

    transformed = df.rename(
        columns=COLUMN_MAPPINGS[name]
    ).copy()

    transformed["instrument_id"] = transformed["Ticker"].map(
        instrument_ids
    )

    if transformed["instrument_id"].isna().any():
        missing = transformed.loc[
            transformed["instrument_id"].isna(), "Ticker"
        ].unique()

        raise ValueError(
            f"Unknown tickers in {name}: {missing.tolist()}"
        )

    transformed = transformed.drop(columns=["Ticker"])

    expected_columns = list(table.columns.keys())

    missing_columns = set(expected_columns) - set(transformed.columns)

    if missing_columns:
        raise ValueError(
            f"Missing columns in {name}: {sorted(missing_columns)}"
        )

    transformed = transformed[expected_columns]

    records = []

    for row in transformed.to_dict(orient="records"):
        cleaned = {
            column: clean_value(column, value)
            for column, value in row.items()
        }

        records.append(cleaned)

    return records


# --------------------------------------------------
# 8. INSERT RECORDS IN BATCHES
# --------------------------------------------------

def insert_records(connection, table_name, records):

    table = Base.metadata.tables[table_name]

    batch_size = 1000

    for start in range(0, len(records), batch_size):
        batch = records[start:start + batch_size]

        connection.execute(
            table.insert(),
            batch
        )

    print(f"{table_name}: {len(records):,} rows inserted")


# --------------------------------------------------
# 9. MAIN ETL PIPELINE
# --------------------------------------------------

def load_data():

    print("\n" + "=" * 55)
    print("FINSIGHT - CSV TO POSTGRESQL ETL PIPELINE")
    print("=" * 55)

    dataframes = read_csv_files()

    # Confirm all CSVs refer to the same instrument universe.
    expected_tickers = set(
        dataframes["performance_metrics"]["Ticker"]
    )

    for name, df in dataframes.items():
        actual_tickers = set(df["Ticker"])

        if actual_tickers != expected_tickers:
            raise ValueError(
                f"Ticker mismatch in {name}. "
                f"Missing: {expected_tickers - actual_tickers}; "
                f"Extra: {actual_tickers - expected_tickers}"
            )

    instrument_records = prepare_instruments(
        dataframes["performance_metrics"]
    )

    print(f"\nInstruments to load: {len(instrument_records)}")

    # All inserts happen in one transaction.
    # If anything fails, PostgreSQL rolls everything back.
    with engine.begin() as connection:

        instruments_table = Base.metadata.tables["instruments"]

        connection.execute(
            instruments_table.insert(),
            instrument_records
        )

        instrument_rows = connection.execute(
            select(
                instruments_table.c.ticker,
                instruments_table.c.instrument_id
            )
        ).all()

        instrument_ids = {
            row.ticker: row.instrument_id
            for row in instrument_rows
        }

        print(f"Instrument IDs mapped: {len(instrument_ids)}")

        load_order = [
            "market_data",
            "performance_metrics",
            "risk_metrics",
            "stock_screening",
            "cumulative_returns",
            "common_date_performance",
        ]

        for name in load_order:

            records = prepare_records(
                name,
                dataframes[name],
                instrument_ids
            )

            insert_records(
                connection,
                name,
                records
            )

    print("\n" + "=" * 55)
    print("ETL PIPELINE COMPLETED SUCCESSFULLY!")
    print("=" * 55)


if __name__ == "__main__":
    load_data()
