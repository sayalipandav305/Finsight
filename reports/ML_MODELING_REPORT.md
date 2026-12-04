# FinSight - Machine Learning Modeling Report

## 1. Project Overview

FinSight is a financial analytics project that studies historical Indian stock market data and explores whether historical market information can help predict future monthly stock returns.

The ML experiment focuses on predicting the next month's percentage return for 15 stocks using historical stock performance and NIFTY 50 market information.

The objective is to evaluate predictive performance honestly against simple baseline strategies.

## 2. Dataset

### Source Dataset

- Processed dataset: `data/processed/market_data_cleaned.csv`
- Historical period: December 2021 to December 2026
- Instruments: 15 stocks and NIFTY 50 benchmark
- Frequency: Daily market data

### ML Dataset

- File: `data/processed/ml_features.csv`
- Target: Next month's stock return (`Target_Return`)
- Stocks: 15
- Monthly observations per stock: 53
- Total observations: 795
- Period: July 2022 to November 2026

December 2026 was excluded because it was an incomplete month.

### Features

The ML dataset contains:

1. `Return_Lag_1` to `Return_Lag_6`: Previous six monthly returns.
2. `Return_3M`: Compounded return over the previous three months.
3. `Return_6M`: Compounded return over the previous six months.
4. `Volatility_3M`: Volatility calculated using the previous three monthly returns.
5. `NIFTY_Return_Lag_1`: Previous month's NIFTY 50 return.
6. `Ticker`: Stock identifier used as a categorical feature.

The target variable is the current month's percentage return.

Feature calculations were independently checked against the monthly SQL dataset and previous-period calculations. All six lag features, rolling features, and NIFTY lag alignment checks passed.

## 3. Chronological Data Splitting

Random splitting was avoided because this is a time-series prediction problem.

All 15 stocks belonging to the same month were kept in the same split.

| Dataset | Period | Months | Observations |
|---|---|---:|---:|
| Training | July 2022 - July 2025 | 37 | 555 |
| Validation | August 2025 - March 2026 | 8 | 120 |
| Test | April 2026 - November 2026 | 8 | 120 |
| Total | July 2022 - November 2026 | 53 | 795 |

The three datasets had no overlapping months.

The validation set was used for model comparison. The training and validation datasets were subsequently combined for final model training. The test dataset was kept separate until final evaluation.

## 4. Baseline Models

Two simple strategies were used for comparison.

### 4.1 Zero Return Baseline

This strategy predicts a 0% return for every stock in every month.

It provides a simple reference point for evaluating whether more complicated models add predictive value.

### 4.2 Historical Mean Baseline

This strategy predicts each stock's average monthly return calculated from the available training history.

For final testing, the historical average was calculated using the combined training and validation data only.

## 5. Machine Learning Models

Three regression algorithms were implemented.

### 5.1 Linear Regression

A linear regression model was used to estimate relationships between historical features and future monthly returns.

Numeric features were standardized, and the ticker variable was one-hot encoded.

### 5.2 Random Forest Regressor

A Random Forest model was trained using 300 decision trees.

Configuration:
- Number of estimators: 300
- Maximum features: 0.8
- Minimum samples per leaf: 3
- Random state: 42

### 5.3 Gradient Boosting Regressor

A Gradient Boosting model was trained using sequential decision trees.

Configuration:
- Number of estimators: 100
- Learning rate: 0.03
- Maximum tree depth: 2
- Minimum samples per leaf: 5
- Random state: 42

Tree-based models used unscaled numeric features and one-hot encoded ticker information.

## 6. Evaluation Metrics

The following metrics were used:

- **Mean Absolute Error (MAE):** Average absolute difference between actual and predicted returns.
- **Root Mean Squared Error (RMSE):** Error metric that penalizes larger prediction errors more heavily.
- **Directional Accuracy:** Percentage of predictions with the same positive or negative direction as actual returns.

Lower MAE and RMSE indicate better return prediction accuracy.

Directional accuracy is not meaningful for the zero-return baseline because a zero prediction has no positive or negative direction. It is therefore reported as N/A.

## 7. Validation Results

The models were evaluated on 120 observations from August 2025 to March 2026.

| Model | MAE | RMSE | Directional Accuracy |
|---|---:|---:|---:|
| Zero Return Baseline | 6.0216 | 8.5333 | N/A |
| Gradient Boosting | 6.1772 | 8.6347 | 55.83% |
| Random Forest | 6.2943 | 8.5590 | 54.17% |
| Historical Mean Baseline | 6.3105 | 8.8883 | N/A |
| Linear Regression | 6.4761 | 9.1149 | 55.83% |

The zero-return baseline achieved the lowest MAE and RMSE during validation.

Gradient Boosting was the strongest ML model by MAE, but it did not outperform the zero-return baseline.

## 8. Validation Error Analysis

Additional analysis examined performance across individual stocks and months.

### Stock-Level Findings

Gradient Boosting achieved lower MAE than the zero-return baseline for five stocks:

| Stock | Baseline MAE | Gradient Boosting MAE |
|---|---:|---:|
| TITAN.NS | 6.7751 | 5.5857 |
| LT.NS | 5.5813 | 5.4300 |
| MARUTI.NS | 8.2770 | 8.1434 |
| SBIN.NS | 7.6750 | 7.5711 |
| TMPV.NS | 11.8004 | 11.7967 |

TITAN.NS showed the largest improvement.

These results are based on only eight validation months and should not be treated as proof of persistent stock-specific predictability.

### Month-Level Findings

Gradient Boosting outperformed the zero-return baseline in four of the eight validation months.

Its performance varied across months, suggesting that prediction errors were sensitive to the market period being evaluated.

## 9. Walk-Forward Validation

An expanding-window walk-forward evaluation was performed using the training dataset.

Methodology:

1. Begin with the first 24 months of training data.
2. Train the models using only data available before the prediction month.
3. Predict all 15 stocks for the next month.
4. Expand the training history by one month.
5. Repeat the process.

This produced 13 monthly evaluation rounds, from July 2024 to July 2025.

Total evaluation observations: 195.

### Results

| Model | MAE | RMSE | Directional Accuracy |
|---|---:|---:|---:|
| Zero Return Baseline | 5.0739 | 6.4260 | N/A |
| Historical Mean Baseline | 5.3139 | 6.7752 | 53.85% |
| Gradient Boosting | 5.3296 | 6.7429 | 52.82% |
| Random Forest | 5.4917 | 6.9974 | 51.79% |
| Linear Regression | 5.6766 | 7.2950 | 50.26% |

The zero-return baseline achieved the lowest MAE and RMSE.

None of the three ML models outperformed it on these evaluation rounds.

## 10. Final Holdout Test Results

After model comparison, the training and validation datasets were combined.

- Development observations: 675
- Final test observations: 120
- Test period: April 2026 to November 2026

All three ML models were retrained using the combined development dataset.

The final test dataset was used only for the final evaluation.

### Final Results

| Model | MAE | RMSE | Directional Accuracy |
|---|---:|---:|---:|
| Historical Mean Baseline | 7.0314 | 9.0408 | 55.00% |
| Linear Regression | 7.1704 | 9.2105 | 54.17% |
| Random Forest | 7.1718 | 9.2585 | 57.50% |
| Zero Return Baseline | 7.1990 | 9.2353 | N/A |
| Gradient Boosting | 7.3577 | 9.3152 | 55.00% |

The Historical Mean Baseline achieved the lowest MAE and RMSE on the final test dataset.

Random Forest achieved the highest directional accuracy at 57.50%, but did not achieve the lowest return prediction error.

No ML model outperformed the Historical Mean Baseline on both MAE and RMSE.

## 11. Key Findings

1. Historical monthly returns and volatility features were successfully engineered and validated.
2. Chronological splitting helped preserve the time order of observations.
3. Linear Regression, Random Forest, and Gradient Boosting were successfully trained and evaluated.
4. The zero-return baseline performed best during validation and walk-forward evaluation.
5. The historical mean baseline performed best on the final holdout test.
6. More complex ML algorithms did not consistently outperform simple benchmarks.
7. Directional accuracy and return prediction error provided different views of model performance.

## 12. Limitations

- The ML dataset contains only 53 monthly observations per stock.
- The validation and final test periods each contain only eight months.
- Monthly stock returns are noisy and difficult to forecast.
- Historical relationships may not remain stable under changing market conditions.
- Directional accuracy does not measure the magnitude of prediction errors.
- The experiment does not establish a profitable trading strategy.
- The results should not be interpreted as investment recommendations.

The small number of evaluation months means that performance estimates have substantial uncertainty.

## 13. Conclusion

FinSight successfully implemented an end-to-end monthly stock-return prediction experiment.

The project included feature engineering, chronological data splitting, baseline development, supervised ML training, validation diagnostics, walk-forward evaluation, and final holdout testing.

The main finding is that the tested machine learning models did not consistently outperform simple baseline strategies.

The Historical Mean Baseline achieved the best MAE and RMSE on the final holdout test, while the Zero Return Baseline performed best during validation and walk-forward evaluation.

This demonstrates the importance of baseline comparisons, chronological evaluation, and honest reporting in financial machine learning.

## 14. Generated Artifacts

### Source Code

- `src/features/ml_features.py`
- `src/models/prepare_splits.py`
- `src/models/baseline_model.py`
- `src/models/train_models.py`
- `src/models/validation_diagnostics.py`
- `src/models/benchmark_models.py`
- `src/models/walk_forward_validation.py`
- `src/models/final_evaluation.py`

### Processed Data

- `data/processed/ml_features.csv`
- `data/processed/ml_splits/train.csv`
- `data/processed/ml_splits/validation.csv`
- `data/processed/ml_splits/test.csv`

### Reports and Results

- `reports/outputs/baseline_validation_metrics.csv`
- `reports/outputs/ml_validation_metrics.csv`
- `reports/outputs/ml_validation_diagnostic_summary.csv`
- `reports/outputs/ml_validation_by_ticker.csv`
- `reports/outputs/ml_validation_by_month.csv`
- `reports/outputs/baseline_comparison.csv`
- `reports/outputs/walk_forward_results.csv`
- `reports/outputs/walk_forward_summary.csv`
- `reports/outputs/final_test_metrics.csv`
- `reports/outputs/final_test_predictions.csv`
- `reports/ML_MODELING_REPORT.md`
