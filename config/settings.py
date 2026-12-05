
import os
from pathlib import Path

from dotenv import load_dotenv

PROJECT_ROOT = Path(__file__).resolve().parent.parent

load_dotenv(PROJECT_ROOT / ".env")

PROJECT_NAME = os.getenv("PROJECT_NAME", "FinSight")
MARKET = os.getenv("MARKET", "INDIAN")

BENCHMARK_TICKER = os.getenv(
    "BENCHMARK_TICKER",
    "^NSEI"
)

DEFAULT_TICKERS = [
    ticker.strip()
    for ticker in os.getenv(
        "DEFAULT_TICKERS",
        "RELIANCE.NS,TCS.NS,INFY.NS"
    ).split(",")
    if ticker.strip()
]

HISTORY_PERIOD = os.getenv(
    "HISTORY_PERIOD",
    "5y"
)

# Database Configuration
DB_USER = os.getenv("FINSIGHT_DB_USER", "")
DB_PASSWORD = os.getenv("FINSIGHT_DB_PASSWORD", "")
DB_HOST = os.getenv("FINSIGHT_DB_HOST", "localhost")
DB_PORT = int(os.getenv("FINSIGHT_DB_PORT", "5432"))
DB_NAME = os.getenv("FINSIGHT_DB_NAME", "finsight")
DATA_DIR = PROJECT_ROOT / "data"

RAW_DATA_DIR = DATA_DIR / "raw"
PROCESSED_DATA_DIR = DATA_DIR / "processed"
EXTERNAL_DATA_DIR = DATA_DIR / "external"

LOG_DIR = PROJECT_ROOT / "logs"

for directory in [
    RAW_DATA_DIR,
    PROCESSED_DATA_DIR,
    EXTERNAL_DATA_DIR,
    LOG_DIR
]:
    directory.mkdir(parents=True, exist_ok=True)
