# FinSight

### Financial Intelligence & Risk Analytics Platform

FinSight is an end-to-end financial analytics and machine learning project focused on the Indian stock market.

The project combines Python-based data analysis, SQL analytics, financial risk measurement, interactive visualization, and machine learning experiments to study historical stock market behaviour.

## Objectives

- Analyze NSE-listed stock market data.
- Evaluate historical financial performance.
- Calculate financial risk metrics.
- Compare stock returns against the NIFTY 50 benchmark.
- Analyze volatility, correlations, and maximum drawdowns.
- Generate interactive financial dashboards.
- Explore monthly stock-return prediction using machine learning.

## Market Coverage

- Market: National Stock Exchange of India (NSE)
- Stocks: 15 selected NSE-listed companies
- Benchmark: NIFTY 50
- Historical daily data: December 2021 – December 2026
- Monthly ML dataset: July 2022 – November 2026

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
| Development Tools | Git, GitHub |

## Key Features

### 1. Data Collection and Processing
- Historical NSE stock market data collection.
- Data cleaning and preprocessing.
- Daily financial feature engineering.
- Data quality checks.

### 2. Financial Analysis
- Daily and monthly stock returns.
- Cumulative returns and performance comparison.
- Moving averages.
- Historical and annualized volatility.
- Correlation analysis.
- Maximum drawdown and recovery analysis.
- Stock performance comparison against NIFTY 50.

### 3. Statistical Analysis
- Paired statistical hypothesis testing.
- Holm multiple-comparison correction.
- Newey-West HAC robust standard errors.
- HAC robustness checks across different lag specifications.

### 4. SQL Analytics
PostgreSQL integration with analytical queries for monthly returns, stock performance, and financial aggregations.

### 5. Interactive Financial Dashboard
An interactive Plotly dashboard for exploring financial market data and analytical results.

### 6. Machine Learning

A monthly stock-return prediction experiment covering 15 stocks.

**Engineered features**
- Previous six monthly returns.
- Three-month and six-month compounded returns.
- Three-month rolling volatility.
- Lagged NIFTY 50 returns.
- Stock ticker as a categorical feature.

**Models evaluated**
- Linear Regression
- Random Forest Regressor
- Gradient Boosting Regressor

**Baselines**
- Zero Return Baseline
- Historical Mean Baseline

**Evaluation methods**
- Chronological train, validation, and test splitting.
- Stock-level and month-level error analysis.
- Expanding-window walk-forward validation.
- Final holdout testing.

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

See [ML Modeling Report](reports/ML_MODELING_REPORT.md) for the detailed methodology and findings.

## Model Evaluation Methodology

| Dataset | Period | Observations |
|---|---|---:|
| Training | July 2022 – July 2025 | 555 |
| Validation | August 2025 – March 2026 | 120 |
| Final Test | April 2026 – November 2026 | 120 |

The data was split chronologically to preserve time order and reduce data leakage.

## Running the Machine Learning Pipeline

Activate the virtual environment:

```bash
source .venv/bin/activate
```

Run the modules from the project root:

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

## Project Reports

- [EDA Findings Report](reports/EDA_FINDINGS_REPORT.md)
- [ML Modeling Report](reports/ML_MODELING_REPORT.md)

## Limitations

- The ML dataset contains a limited number of monthly observations.
- Stock returns are noisy and difficult to forecast.
- Model performance may change under different market conditions.
- The experiment does not establish a profitable trading strategy.
- Results are not investment recommendations.

## Project Status

Core financial analytics, SQL integration, statistical analysis, interactive dashboard, and the initial machine learning experimentation pipeline have been implemented.

Further improvements and research are ongoing.

---

**FinSight — Exploring Financial Data Through Analytics, Statistics, and Machine Learning.**