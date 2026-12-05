# FinSight
### Financial Intelligence & Risk Analytics Platform

An end-to-end financial analytics platform focused on the Indian stock market, combining Python, PostgreSQL, statistical analysis, financial risk measurement, interactive dashboards, and machine learning.

## Project Overview

FinSight analyzes historical market data for 15 NSE-listed companies against the NIFTY 50 benchmark.

The platform covers data ingestion, preprocessing, financial analytics, statistical hypothesis testing, database integration, interactive visualization, and monthly stock-return prediction experiments.

## Market Coverage

| Parameter | Coverage |
|---|---|
| Market | National Stock Exchange of India |
| Stocks | 15 selected NSE-listed companies |
| Benchmark | NIFTY 50 |
| Daily historical data | December 2021 – December 2026 |
| Monthly ML dataset | July 2022 – November 2026 |

## Technology Stack

| Category | Technologies |
|---|---|
| Programming | Python |
| Data Analysis | Pandas, NumPy |
| Visualization | Matplotlib, Seaborn, Plotly |
| Database | PostgreSQL |
| Database Integration | SQLAlchemy, psycopg |
| Statistical Analysis | SciPy, Statsmodels |
| Machine Learning | Scikit-learn |
| Data Collection | yfinance |
| Testing | Pytest, Ruff |
| Development | Git, GitHub |

## Key Features

### 1. Data Collection and Processing
- Historical NSE stock market data collection
- Data cleaning and preprocessing
- Financial feature engineering
- Data quality checks

### 2. Financial Analytics
- Daily and monthly stock returns
- Cumulative returns and performance comparison
- Moving averages
- Historical and annualized volatility
- Correlation analysis
- Maximum drawdown and recovery analysis
- NIFTY 50 benchmark comparison
- Sharpe ratio, beta and risk metrics

### 3. Statistical Analysis
- Paired statistical hypothesis testing
- Holm multiple-comparison correction
- Newey-West HAC robust standard errors
- HAC robustness checks across different lag specifications

### 4. PostgreSQL Integration
- Relational database for financial and analytical data
- SQL-based analytical queries
- CSV-to-PostgreSQL ETL pipeline
- UPSERT-based loading to support repeatable execution

### 5. Interactive Dashboard
Plotly-based financial dashboard covering stock performance, risk-return relationships, volatility, drawdowns, benchmark sensitivity, and machine learning evaluation.

**Dashboard:** `reports/outputs/finsight_financial_dashboard.html`

### 6. Machine Learning

Monthly stock-return prediction experiment covering 15 stocks.

**Features**
- Previous six monthly returns
- Three-month and six-month compounded returns
- Three-month rolling volatility
- Lagged NIFTY 50 returns
- Stock ticker as a categorical feature

**Models**
- Linear Regression
- Random Forest Regressor
- Gradient Boosting Regressor

**Baselines**
- Zero Return Baseline
- Historical Mean Baseline

**Evaluation**
- Chronological train, validation and test splitting
- Stock-level and month-level error analysis
- Expanding-window walk-forward validation
- Final holdout testing

## Machine Learning Results

Final holdout period: April 2026 – November 2026.

| Model | MAE | RMSE |
|---|---:|---:|
| Historical Mean Baseline | **7.0314** | **9.0408** |
| Linear Regression | 7.1704 | 9.2105 |
| Random Forest | 7.1718 | 9.2585 |
| Zero Return Baseline | 7.1990 | 9.2353 |
| Gradient Boosting | 7.3577 | 9.3152 |

**Key finding:** The Historical Mean Baseline achieved the lowest MAE and RMSE on the final holdout test. The tested machine learning models did not consistently outperform simple baseline strategies.

This demonstrates the importance of comparing predictive models against simple benchmarks rather than assuming that greater model complexity produces better results.

## Project Structure

```text
FinSight/
├── config/
├── data/
├── dashboards/
├── docs/
│   └── architecture.md
├── notebooks/
├── reports/
│   ├── figures/
│   ├── outputs/
│   ├── EDA_FINDINGS_REPORT.md
│   └── ML_MODELING_REPORT.md
├── sql/
├── src/
│   ├── analysis/
│   ├── analytics/
│   ├── cleaning/
│   ├── database/
│   ├── features/
│   ├── ingestion/
│   ├── models/
│   └── visualization/
├── tests/
├── .env.example
├── requirements.txt
└── README.md
```

## Installation and Setup

### Prerequisites
- Python 3.12
- PostgreSQL
- Git

### 1. Clone the repository

```bash
git clone https://github.com/sayalipandav305/Finsight.git
cd Finsight
```

### 2. Create a virtual environment

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure environment variables

```bash
cp .env.example .env
```

Edit `.env` with your local PostgreSQL credentials:

```env
FINSIGHT_DB_USER=your_postgres_username
FINSIGHT_DB_PASSWORD=your_postgres_password
FINSIGHT_DB_HOST=localhost
FINSIGHT_DB_PORT=5432
FINSIGHT_DB_NAME=finsight
```

The database must exist before running the ETL pipeline.

Never commit your actual `.env` file or database credentials.

### 5. Verify database connectivity

```bash
python -m src.database.connection
```

### 6. Run the ETL pipeline

Ensure the required processed CSV files are available, then run:

```bash
python -m src.database.load_data
```

The pipeline loads analytical datasets into PostgreSQL using UPSERT operations.

## Running the Machine Learning Pipeline

Execute the following modules from the project root:

```bash
python -m src.features.ml_features
python -m src.models.prepare_splits
python -m src.models.baseline_model
python -m src.models.train_models
python -m src.models.validation_diagnostics
python -m src.models.benchmark_models
python -m src.models.walk_forward_validation
python -m src.models.final_evaluation
```

## Viewing the Dashboard

After the dashboard has been generated, open:

```bash
open reports/outputs/finsight_financial_dashboard.html
```

The dashboard is a standalone HTML output.

## Testing and Code Quality

Run automated tests:

```bash
python -m pytest -v
```

Run linting:

```bash
ruff check .
```

Current verified test suite: 8 passing tests.

## Project Reports

- [EDA Findings Report](reports/EDA_FINDINGS_REPORT.md)
- [ML Modeling Report](reports/ML_MODELING_REPORT.md)
- [Market Event Notes](reports/market_event_notes.md)
- [Architecture Documentation](docs/architecture.md)

Additional CSV datasets, analytical outputs, and interactive visualizations are available in `reports/outputs/`.

## Limitations

- The ML dataset contains a limited number of monthly observations.
- Stock returns are noisy and difficult to forecast.
- Model performance may change under different market conditions.
- The experiment does not establish a profitable trading strategy.
- Results are not investment recommendations.

## Project Status

Core financial analytics, statistical analysis, PostgreSQL integration, interactive visualization, machine learning experimentation, automated tests, and architecture documentation have been implemented.

## Author

**Sayali Pandav**

[GitHub](https://github.com/sayalipandav305)

---

*FinSight — Exploring Financial Data Through Analytics, Statistics, and Machine Learning.*