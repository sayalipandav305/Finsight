from pathlib import Path

import pandas as pd
from sqlalchemy import select
from sqlalchemy.dialects.postgresql import insert as pg_insert

from src.database import models  # noqa: F401 - registers models with Base.metadata
from src.database.connection import Base, engine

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
    """Read all required CSV files and validate their ticker columns."""
    print("\nReading CSV files...")
    dataframes = {}

    for name, path in CSV_FILES.items():
        if not path.exists():
            raise FileNotFoundError(f"CSV file not found: {path}")

        df = pd.read_csv(path)

        if "Ticker" not in df.columns:
            raise ValueError(f"Ticker column missing from {path.name}")

        if df["Ticker"].isna().any():
            raise ValueError(f"Null ticker values found in {path.name}")

        df["Ticker"] = df["Ticker"].astype(str).str.strip()

        if df["Ticker"].eq("").any():
            raise ValueError(f"Blank ticker values found in {path.name}")

        dataframes[name] = df
        print(f"{name}: {len(df):,} rows loaded")

    return dataframes


def validate_input_dataframes(dataframes):
    """Validate ticker universes and source-level conflict keys before loading."""
    performance_df = dataframes["performance_metrics"]

    if "Instrument_Type" not in performance_df.columns:
        raise ValueError(
            "Instrument_Type column missing from stock_performance_summary.csv"
        )

    expected_tickers = set(performance_df["Ticker"])

    if not expected_tickers:
        raise ValueError("The performance metrics dataset contains no tickers.")

    conflict_keys = {
        "market_data": ["Ticker", "Date"],
        "performance_metrics": ["Ticker"],
        "risk_metrics": ["Ticker"],
        "stock_screening": ["Ticker"],
        "cumulative_returns": ["Ticker", "Date"],
        "common_date_performance": ["Ticker", "Date"],
    }

    for name, df in dataframes.items():
        actual_tickers = set(df["Ticker"])

        if actual_tickers != expected_tickers:
            raise ValueError(
                f"Ticker mismatch in {name}. "
                f"Missing: {expected_tickers - actual_tickers}; "
                f"Extra: {actual_tickers - expected_tickers}"
            )

        keys = conflict_keys[name]
        missing_columns = set(keys) - set(df.columns)

        if missing_columns:
            raise ValueError(
                f"Missing conflict-key columns in {name}: {sorted(missing_columns)}"
            )

        if df[keys].isna().any().any():
            raise ValueError(f"Null conflict-key values found in {name}")

        duplicate_count = int(df.duplicated(subset=keys).sum())

        if duplicate_count:
            raise ValueError(
                f"{name} contains {duplicate_count} duplicate conflict-key rows "
                f"for keys {keys}."
            )


# --------------------------------------------------
# 5. PREPARE INSTRUMENT MASTER DATA
# --------------------------------------------------


def prepare_instruments(performance_df):
    """Build one instrument record per ticker."""
    instruments_df = performance_df[["Ticker", "Instrument_Type"]].drop_duplicates()

    if instruments_df["Ticker"].duplicated().any():
        raise ValueError("A ticker has conflicting instrument types.")

    if instruments_df["Instrument_Type"].isna().any():
        raise ValueError("Instrument_Type contains null values.")

    instruments_df = instruments_df.rename(
        columns={
            "Ticker": "ticker",
            "Instrument_Type": "instrument_type",
        }
    )

    instruments_df["ticker"] = instruments_df["ticker"].astype(str).str.strip()
    instruments_df["instrument_type"] = (
        instruments_df["instrument_type"].astype(str).str.strip()
    )

    if instruments_df["ticker"].eq("").any():
        raise ValueError("Instrument ticker values cannot be blank.")

    if instruments_df["instrument_type"].eq("").any():
        raise ValueError("Instrument types cannot be blank.")

    records = instruments_df.to_dict(orient="records")
    validate_unique_conflict_keys(records, ["ticker"], "instruments")

    return records


# --------------------------------------------------
# 6. CONVERT CSV VALUES FOR POSTGRESQL
# --------------------------------------------------

DATE_COLUMNS = {"date", "start_date", "end_date"}
DATETIME_COLUMNS = {"retrieved_at_utc"}


def clean_value(column, value):
    """Convert pandas and NumPy values into database-compatible values."""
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
    """Map CSV rows to a table's columns and resolve instrument foreign keys."""
    if name not in COLUMN_MAPPINGS:
        raise ValueError(f"No column mapping configured for table: {name}")

    table = Base.metadata.tables[name]

    if "Ticker" not in df.columns:
        raise ValueError(f"Ticker column missing from input for {name}")

    transformed = df.rename(columns=COLUMN_MAPPINGS[name]).copy()

    transformed["instrument_id"] = transformed["Ticker"].map(instrument_ids)

    if transformed["instrument_id"].isna().any():
        missing = transformed.loc[
            transformed["instrument_id"].isna(), "Ticker"
        ].unique()

        raise ValueError(f"Unknown tickers in {name}: {missing.tolist()}")

    transformed = transformed.drop(columns=["Ticker"])

    expected_columns = list(table.columns.keys())
    missing_columns = set(expected_columns) - set(transformed.columns)

    if missing_columns:
        raise ValueError(f"Missing columns in {name}: {sorted(missing_columns)}")

    transformed = transformed[expected_columns]

    records = []
    for row in transformed.to_dict(orient="records"):
        cleaned = {column: clean_value(column, value) for column, value in row.items()}
        records.append(cleaned)

    primary_keys = [column.name for column in table.primary_key.columns]
    validate_unique_conflict_keys(records, primary_keys, name)

    return records


# --------------------------------------------------
# 8. UPSERT VALIDATION AND DATABASE WRITES
# --------------------------------------------------


def validate_unique_conflict_keys(records, key_columns, table_name):
    """Reject missing or duplicate conflict keys before issuing an UPSERT."""
    if not key_columns:
        raise ValueError(f"No primary/conflict key configured for {table_name}")

    seen_keys = set()

    for row_number, record in enumerate(records, start=1):
        key_values = []

        for column in key_columns:
            if column not in record:
                raise ValueError(
                    f"Conflict key column '{column}' missing from "
                    f"{table_name} record {row_number}."
                )

            value = record[column]

            if value is None:
                raise ValueError(
                    f"Null conflict key '{column}' in {table_name} record {row_number}."
                )

            key_values.append(value)

        conflict_key = tuple(key_values)

        if conflict_key in seen_keys:
            raise ValueError(
                f"Duplicate conflict key {conflict_key} found in {table_name}."
            )

        seen_keys.add(conflict_key)


def upsert_records(connection, table_name, records):
    """Insert new rows and update existing rows using the table primary key."""
    if not records:
        print(f"{table_name}: No records to load")
        return

    table = Base.metadata.tables[table_name]
    primary_keys = [column.name for column in table.primary_key.columns]

    validate_unique_conflict_keys(records, primary_keys, table_name)

    update_columns = {
        column.name for column in table.columns if column.name not in primary_keys
    }

    if not update_columns:
        raise ValueError(
            f"No non-primary-key columns available to update in {table_name}."
        )

    batch_size = 1000

    for start in range(0, len(records), batch_size):
        batch = records[start : start + batch_size]
        statement = pg_insert(table).values(batch)

        update_values = {
            column: statement.excluded[column] for column in update_columns
        }

        statement = statement.on_conflict_do_update(
            index_elements=primary_keys,
            set_=update_values,
        )

        connection.execute(statement)

    print(f"{table_name}: {len(records):,} rows upserted")


# --------------------------------------------------
# 9. MAIN ETL PIPELINE
# --------------------------------------------------


def load_data():
    """Load all processed datasets in one atomic PostgreSQL transaction."""
    print("\n" + "=" * 55)
    print("FINSIGHT - CSV TO POSTGRESQL ETL PIPELINE")
    print("=" * 55)

    dataframes = read_csv_files()
    validate_input_dataframes(dataframes)

    instrument_records = prepare_instruments(dataframes["performance_metrics"])

    print(f"\nInstruments to load: {len(instrument_records)}")

    # All database writes share one transaction.
    # Any exception rolls back the complete ETL load.
    with engine.begin() as connection:
        instruments_table = Base.metadata.tables["instruments"]

        instrument_statement = pg_insert(instruments_table).values(instrument_records)

        instrument_statement = instrument_statement.on_conflict_do_update(
            index_elements=[instruments_table.c.ticker],
            set_={"instrument_type": instrument_statement.excluded.instrument_type},
        )

        connection.execute(instrument_statement)
        print("Instrument records inserted/updated successfully.")

        expected_tickers = [record["ticker"] for record in instrument_records]

        instrument_rows = connection.execute(
            select(
                instruments_table.c.ticker,
                instruments_table.c.instrument_id,
            ).where(instruments_table.c.ticker.in_(expected_tickers))
        ).all()

        instrument_ids = {row.ticker: row.instrument_id for row in instrument_rows}

        missing_tickers = set(expected_tickers) - set(instrument_ids)

        if missing_tickers:
            raise RuntimeError(
                f"Failed to resolve instrument IDs for: {sorted(missing_tickers)}"
            )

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
                instrument_ids,
            )

            upsert_records(connection, name, records)

    print("\n" + "=" * 55)
    print("ETL PIPELINE COMPLETED SUCCESSFULLY!")
    print("=" * 55)


if __name__ == "__main__":
    load_data()
