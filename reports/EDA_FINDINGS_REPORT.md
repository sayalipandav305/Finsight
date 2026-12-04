# FINSIGHT
# Exploratory Data Analysis — Findings Report

**Project:** FinSight — Indian Stock Market Analytics

**Analysis Period:** January 2022 – November 2026

**Report Generated:** 04 December 2026

---

## 1. Executive Summary

FinSight is an end-to-end financial analytics project focused on
the historical performance and risk characteristics of Indian
stock market instruments.

This report consolidates the project's exploratory data analysis,
correlation analysis, return distribution analysis, rolling
volatility, statistical hypothesis testing, Newey-West HAC
analysis, robustness testing, and drawdown analysis.

The analysis covers 15 individual stocks and the NIFTY 50 benchmark.

The primary objective is to understand historical return behaviour,
market relationships, volatility, statistical differences and
drawdown risk.

The findings are descriptive and statistical. They should not be
interpreted as forecasts or investment recommendations.

## 2. Dataset Overview

| Attribute | Value |
|---|---|
| Instruments | 16 |
| Individual stocks | 15 |
| Benchmark | NIFTY 50 |
| Complete observations | 944 |
| Monthly periods | 59 |
| Start date | 31 January 2022 |
| End date | 30 November 2026 |
| Data source | Yahoo Finance / yfinance |
| Processing | Python and Pandas |

The incomplete December 2026 observations were excluded from the
59-month analytical period.

Monthly returns are expressed in percentage units.

The analysis uses historical observations and does not establish
future performance.

## 3. Correlation Analysis

**Method:** Pearson correlation coefficient.

Pearson correlation measures the strength and direction of the
linear relationship between two variables.

The correlation matrix contains 16 instruments and uses 59 monthly
return observations.

### 3.1 Correlation with NIFTY 50

| Stock | Correlation |
| --- | --- |
| ICICIBANK.NS | 0.7819 |
| RELIANCE.NS | 0.7273 |
| LT.NS | 0.7134 |
| HDFCBANK.NS | 0.7087 |
| SBIN.NS | 0.6695 |
| AXISBANK.NS | 0.6378 |
| TITAN.NS | 0.6310 |
| BHARTIARTL.NS | 0.6041 |
| ITC.NS | 0.5837 |
| TCS.NS | 0.5600 |
| SUNPHARMA.NS | 0.5379 |
| MARUTI.NS | 0.4480 |
| TMPV.NS | 0.4204 |
| WIPRO.NS | 0.4147 |
| INFY.NS | 0.3794 |

### 3.2 Strongest Stock-to-Stock Relationships

| Stock 1 | Stock 2 | Correlation |
| --- | --- | --- |
| INFY.NS | TCS.NS | 0.7897 |
| TCS.NS | WIPRO.NS | 0.7327 |
| INFY.NS | WIPRO.NS | 0.7279 |
| ICICIBANK.NS | SBIN.NS | 0.6887 |
| HDFCBANK.NS | ICICIBANK.NS | 0.6300 |
| AXISBANK.NS | SBIN.NS | 0.6093 |
| LT.NS | SBIN.NS | 0.5988 |
| AXISBANK.NS | HDFCBANK.NS | 0.5733 |
| BHARTIARTL.NS | RELIANCE.NS | 0.5694 |
| AXISBANK.NS | ICICIBANK.NS | 0.5462 |

### 3.3 Interpretation

ICICI Bank recorded the highest correlation with NIFTY 50 at
0.7819.

Infosys and TCS recorded the strongest stock-to-stock relationship
at 0.7897.

These positive correlations indicate that the instruments
historically exhibited similar monthly return movements.

Correlation does not establish causation or guarantee future
relationships.

## 4. Return Distribution Analysis

**Methods:**

- Mean and median.
- Standard deviation.
- Minimum and maximum returns.
- Skewness.
- Kurtosis.
- IQR-based outlier detection.

All distribution statistics use 59 complete monthly observations
per instrument.

### 4.1 Return Distribution Summary

| ticker | Mean_Return | Median_Return | Std_Dev | Minimum_Return | Maximum_Return | Skewness | Kurtosis | IQR_Outlier_Count |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| BHARTIARTL.NS | 2.174 | 1.720 | 5.695 | -8.120 | 13.420 | 0.116 | -1.203 | 0 |
| SBIN.NS | 2.021 | 1.870 | 7.628 | -18.500 | 21.070 | 0.018 | 0.310 | 2 |
| SUNPHARMA.NS | 1.724 | 2.190 | 6.354 | -8.470 | 13.560 | 0.069 | -0.990 | 0 |
| LT.NS | 1.659 | 0.790 | 6.656 | -18.100 | 17.520 | 0.040 | 0.479 | 1 |
| ICICIBANK.NS | 1.623 | 1.780 | 5.647 | -12.550 | 20.540 | 0.510 | 1.847 | 3 |
| AXISBANK.NS | 1.477 | 0.780 | 7.140 | -16.080 | 23.570 | 0.370 | 0.650 | 1 |
| MARUTI.NS | 1.421 | 0.980 | 7.546 | -17.170 | 21.790 | 0.088 | 0.795 | 2 |
| TITAN.NS | 1.359 | 1.610 | 7.335 | -14.560 | 21.590 | -0.125 | -0.133 | 1 |
| ITC.NS | 1.215 | 1.080 | 6.465 | -20.060 | 16.920 | -0.064 | 1.795 | 4 |
| ^NSEI | 0.783 | 1.140 | 4.209 | -11.310 | 13.440 | 0.122 | 1.069 | 2 |
| RELIANCE.NS | 0.613 | 0.190 | 6.121 | -11.140 | 18.760 | 0.405 | 0.084 | 1 |
| HDFCBANK.NS | 0.587 | 0.620 | 6.274 | -17.600 | 26.200 | 0.630 | 4.645 | 2 |
| TCS.NS | -0.116 | 0.420 | 7.195 | -15.570 | 22.690 | 0.305 | 1.236 | 2 |
| INFY.NS | -0.227 | 0.000 | 7.830 | -20.770 | 19.240 | 0.013 | 0.649 | 1 |
| TMPV.NS | -0.378 | 0.020 | 10.725 | -39.720 | 16.860 | -0.761 | 1.738 | 1 |
| WIPRO.NS | -0.560 | 0.460 | 8.096 | -19.820 | 25.120 | 0.227 | 1.215 | 1 |

### 4.2 Key Findings

- Highest mean monthly return: BHARTIARTL.NS
  (2.174%).
- Highest return standard deviation: TMPV.NS
  (10.725%).
- Highest kurtosis: HDFCBANK.NS
  (4.645).
- Highest positive skewness: HDFCBANK.NS
  (0.630).
- Highest IQR outlier count: ITC.NS
  (4).

### 4.3 Interpretation

Standard deviation measures the variability of monthly returns.

Skewness describes distribution asymmetry, while kurtosis
describes tail behaviour relative to a normal distribution
using the excess-kurtosis convention.

IQR-based outliers are observations outside the conventional
1.5-IQR boundaries. They are statistical flags and are not
automatically errors.

## 5. Rolling Volatility Analysis

**Method:** 12-month rolling annualized volatility.

The calculation uses the rolling standard deviation of monthly
returns multiplied by the square root of 12.

The dataset contains 768 rolling observations,
representing 48 valid rolling windows per instrument.

### 5.1 Latest Annualized Rolling Volatility

| Instrument | Latest Date | Annualized Volatility (%) |
| --- | --- | --- |
| WIPRO.NS | 2026-11-30 | 41.658 |
| TCS.NS | 2026-11-30 | 41.400 |
| TMPV.NS | 2026-11-30 | 38.456 |
| INFY.NS | 2026-11-30 | 37.786 |
| MARUTI.NS | 2026-11-30 | 36.965 |
| SBIN.NS | 2026-11-30 | 36.918 |
| HDFCBANK.NS | 2026-11-30 | 36.899 |
| ITC.NS | 2026-11-30 | 32.377 |
| ICICIBANK.NS | 2026-11-30 | 29.502 |
| LT.NS | 2026-11-30 | 29.468 |
| AXISBANK.NS | 2026-11-30 | 28.837 |
| TITAN.NS | 2026-11-30 | 26.826 |
| RELIANCE.NS | 2026-11-30 | 26.534 |
| BHARTIARTL.NS | 2026-11-30 | 23.282 |
| SUNPHARMA.NS | 2026-11-30 | 21.899 |
| ^NSEI | 2026-11-30 | 21.553 |

### 5.2 Interpretation

Rolling volatility illustrates how return variability changes
over time.

Higher volatility indicates greater historical variability,
but does not independently determine the direction of future
returns.

## 6. Statistical Hypothesis Testing

**Objective:** Compare each stock's monthly returns with
the NIFTY 50 benchmark.

**Methods:**

1. Paired t-test.
2. Wilcoxon signed-rank test.
3. Holm-Bonferroni multiple-testing correction.
4. 95% confidence intervals.

Each stock was evaluated using 59 paired monthly observations.

### 6.1 Results

| Ticker | Mean_Return_Difference | T_Adjusted_P_Value | Wilcoxon_Adjusted_P_Value | T_Test_Significant | Wilcoxon_Significant |
| --- | --- | --- | --- | --- | --- |
| BHARTIARTL.NS | 1.3908 | 0.3574 | 0.7999 | False | False |
| AXISBANK.NS | 0.6939 | 1.0000 | 1.0000 | False | False |
| HDFCBANK.NS | -0.1966 | 1.0000 | 1.0000 | False | False |
| ICICIBANK.NS | 0.8402 | 1.0000 | 1.0000 | False | False |
| INFY.NS | -1.0098 | 1.0000 | 1.0000 | False | False |
| ITC.NS | 0.4317 | 1.0000 | 1.0000 | False | False |
| LT.NS | 0.8763 | 1.0000 | 1.0000 | False | False |
| MARUTI.NS | 0.6381 | 1.0000 | 1.0000 | False | False |
| RELIANCE.NS | -0.1700 | 1.0000 | 1.0000 | False | False |
| SBIN.NS | 1.2380 | 1.0000 | 1.0000 | False | False |
| SUNPHARMA.NS | 0.9405 | 1.0000 | 1.0000 | False | False |
| TCS.NS | -0.8995 | 1.0000 | 1.0000 | False | False |
| TITAN.NS | 0.5754 | 1.0000 | 1.0000 | False | False |
| TMPV.NS | -1.1610 | 1.0000 | 1.0000 | False | False |
| WIPRO.NS | -1.3434 | 1.0000 | 1.0000 | False | False |

### 6.2 Findings

- Stocks tested: 15.
- Significant paired t-tests after Holm correction:
  0.
- Significant Wilcoxon tests after Holm correction:
  0.

No stock demonstrated a statistically significant difference
after Holm correction in the initial paired-test analysis.

The multiple-testing correction reduces the risk of false
positive findings when testing several stocks.

## 7. Newey-West HAC Hypothesis Testing

The Newey-West heteroskedasticity and autocorrelation consistent
(HAC) estimator was implemented to account for potential
heteroskedasticity and autocorrelation in monthly return
differences.

**Model:** Intercept-only OLS regression on the difference
between each stock's monthly return and NIFTY 50's monthly return.

**Initial specification:** Maximum HAC lag of 3 months.

### 7.1 Results

| Ticker | Mean_Return_Difference | HAC_Standard_Error | HAC_P_Value | HAC_Adjusted_P_Value | HAC_Significant |
| --- | --- | --- | --- | --- | --- |
| BHARTIARTL.NS | 1.3908 | 0.4237 | 0.0010 | 0.0154 | True |
| ICICIBANK.NS | 0.8402 | 0.4392 | 0.0558 | 0.7334 | False |
| SBIN.NS | 1.2380 | 0.6382 | 0.0524 | 0.7334 | False |
| AXISBANK.NS | 0.6939 | 0.5839 | 0.2347 | 1.0000 | False |
| HDFCBANK.NS | -0.1966 | 0.5575 | 0.7243 | 1.0000 | False |
| INFY.NS | -1.0098 | 0.7718 | 0.1907 | 1.0000 | False |
| ITC.NS | 0.4317 | 0.8534 | 0.6130 | 1.0000 | False |
| LT.NS | 0.8763 | 0.5320 | 0.0995 | 1.0000 | False |
| MARUTI.NS | 0.6381 | 0.7083 | 0.3676 | 1.0000 | False |
| RELIANCE.NS | -0.1700 | 0.5274 | 0.7472 | 1.0000 | False |
| SUNPHARMA.NS | 0.9405 | 0.5565 | 0.0910 | 1.0000 | False |
| TCS.NS | -0.8995 | 0.6228 | 0.1486 | 1.0000 | False |
| TITAN.NS | 0.5754 | 0.6654 | 0.3871 | 1.0000 | False |
| TMPV.NS | -1.1610 | 1.3707 | 0.3970 | 1.0000 | False |
| WIPRO.NS | -1.3434 | 0.8326 | 0.1066 | 1.0000 | False |

### 7.2 Findings

Statistically significant stocks after Holm correction:
1.

Bharti Airtel recorded a mean monthly return difference of
1.391 percentage points.

Its HAC-adjusted p-value under the 3-month lag specification was
0.0154.

This result is statistically significant under the specified
model, but it requires robustness assessment.

## 8. HAC Robustness Analysis

The HAC analysis was repeated using four maximum lag
specifications:

- 1 month.
- 3 months.
- 6 months.
- 12 months.

### 8.1 Significant Results by Lag

| HAC_Max_Lag | Significant_Stocks | Total_Stocks |
| --- | --- | --- |
| 1 | 0 | 15 |
| 3 | 1 | 15 |
| 6 | 1 | 15 |
| 12 | 1 | 15 |

### 8.2 Bharti Airtel Robustness Results

| HAC_Max_Lag | Mean_Difference | HAC_SE | HAC_P_Value | Adjusted_P_Value | Significant |
| --- | --- | --- | --- | --- | --- |
| 1 | 1.3908 | 0.5024 | 0.0056 | 0.0845 | False |
| 3 | 1.3908 | 0.4237 | 0.0010 | 0.0154 | True |
| 6 | 1.3908 | 0.3998 | 0.0005 | 0.0076 | True |
| 12 | 1.3908 | 0.4290 | 0.0012 | 0.0178 | True |

### 8.3 Interpretation

Bharti Airtel was significant after multiple-testing correction
under lag specifications 3, 6 and 12, but not under lag 1.

Therefore, its statistical significance is sensitive to HAC
lag selection.

The result should not be presented as definitive evidence of
persistent outperformance.

Lag selection should be justified methodologically rather than
chosen according to statistical significance.

## 9. Drawdown and Recovery Analysis

**Methodology:**

1. Initial wealth index of 100.
2. Compounding monthly returns.
3. Calculation of running historical peaks.
4. Calculation of percentage drawdown.
5. Identification of maximum drawdown.
6. Identification of peak, trough and recovery dates.

Drawdown calculations use monthly observations.

The wealth index begins with an initial capital baseline of 100,
positioned at 31 December 2021 before the first monthly return.
This is a synthetic starting-capital reference, not an observed
market-price observation.

The initial baseline is included when calculating running
historical peaks and percentage drawdowns. Therefore, an
instrument that never exceeds its initial wealth level can have
its maximum drawdown measured from this starting baseline.

1 instruments have their maximum drawdown
measured from the initial baseline rather than a later observed
monthly peak.

### 9.1 Maximum Drawdown Results

| Ticker | Maximum_Drawdown_Pct | Peak_Date | Trough_Date | Drawdown_Duration_Months | Recovery_Date | Recovery_Duration_Months | Recovery_Status |
| --- | --- | --- | --- | --- | --- | --- | --- |
| TMPV.NS | -77.063 | 2024-07-31 | 2026-11-30 | 28 | N/A | N/A | Not Recovered |
| TCS.NS | -52.230 | 2024-08-30 | 2026-06-30 | 22 | N/A | N/A | Not Recovered |
| WIPRO.NS | -51.499 | 2021-12-31 | 2026-09-30 | 57 | N/A | N/A | Not Recovered |
| INFY.NS | -45.592 | 2024-08-30 | 2026-09-30 | 25 | N/A | N/A | Not Recovered |
| ITC.NS | -44.429 | 2024-09-30 | 2026-08-31 | 23 | N/A | N/A | Not Recovered |
| MARUTI.NS | -31.051 | 2025-12-31 | 2026-10-30 | 10 | N/A | N/A | Not Recovered |
| HDFCBANK.NS | -30.209 | 2025-07-31 | 2026-10-30 | 15 | N/A | N/A | Not Recovered |
| RELIANCE.NS | -25.482 | 2025-12-31 | 2026-10-30 | 10 | N/A | N/A | Not Recovered |
| TITAN.NS | -23.767 | 2022-02-28 | 2022-06-30 | 4 | 2022-08-30 | 2.000 | Recovered |
| AXISBANK.NS | -22.011 | 2024-06-28 | 2025-01-31 | 7 | 2025-11-28 | 10.000 | Recovered |
| SBIN.NS | -21.036 | 2024-07-31 | 2025-02-28 | 7 | 2025-09-30 | 7.000 | Recovered |
| LT.NS | -18.381 | 2022-01-31 | 2022-06-30 | 5 | 2022-08-30 | 2.000 | Recovered |
| ICICIBANK.NS | -17.985 | 2025-07-31 | 2026-03-30 | 8 | 2026-11-30 | 8.000 | Recovered |
| SUNPHARMA.NS | -16.813 | 2024-09-30 | 2025-02-28 | 5 | 2026-07-31 | 17.000 | Recovered |
| BHARTIARTL.NS | -15.500 | 2025-12-31 | 2026-09-30 | 9 | 2026-11-30 | 2.000 | Recovered |
| ^NSEI | -14.780 | 2025-11-28 | 2026-03-30 | 4 | N/A | N/A | Not Recovered |

### 9.2 Recovery Summary

| Recovery Status | Instruments |
|---|---:|
| Recovered | 7 |
| Not recovered | 9 |
| Total | 16 |

### 9.3 Interpretation

The largest observed maximum drawdown was recorded by
TMPV.NS at
-77.063%.

NIFTY 50 recorded a maximum drawdown of
-14.780%.

7 instruments recovered their maximum drawdown by
the end of the observation period, while 9
had not recovered by the end of the observation period.

Recovery status refers to the maximum drawdown episode and
does not describe every historical drawdown episode.

### 9.4 Data Quality Consideration

TMPV.NS is used in place of TATAMOTORS.NS due to the Tata Motors
demerger and ticker transition.

Its historical return and drawdown calculations require
additional caution because corporate restructuring can affect
comparability across the observation period.

## 10. Consolidated Key Findings

1. ICICI Bank had the highest correlation with NIFTY 50.
2. Infosys and TCS had the strongest stock-to-stock correlation.
3. Bharti Airtel recorded the highest mean monthly return.
4. TMPV had the highest monthly return standard deviation.
5. Wipro and TCS recorded high latest rolling volatility.
6. Initial paired tests found no statistically significant
   differences after Holm correction.
7. Bharti Airtel showed statistical significance under the
   initial HAC lag-3 specification.
8. Bharti Airtel's HAC significance was sensitive to lag choice.
9. TMPV recorded the largest monthly-observed maximum drawdown.
10. The initial capital baseline of 100 was included when
    calculating running peaks and maximum drawdowns.
11. NIFTY 50's maximum drawdown was smaller than that of the
    individual stocks with the largest observed declines.

## 11. Limitations

1. The analysis uses historical monthly observations and cannot
   predict future market performance.

2. Monthly observations may conceal intramonth price movements
   and daily volatility.

3. The study covers a limited period from January 2022 to
   November 2026.

4. Pearson correlation measures linear association and does not
   establish causation.

5. Multiple-testing correction reduces false positive risk but
   does not eliminate all statistical uncertainty.

6. HAC results depend on the selected lag specification.

7. TMPV's corporate restructuring and ticker transition create
   historical comparability limitations.

8. IQR outlier detection identifies statistical extremes but
   does not determine whether an observation is erroneous.

9. Historical returns, volatility and drawdowns do not guarantee
   future outcomes.

10. The analysis does not incorporate transaction costs, taxes,
    slippage or portfolio rebalancing.

## 12. Conclusion

The exploratory data analysis establishes a statistical and
financial foundation for the FinSight project.

The project combines descriptive statistics, correlation
analysis, rolling volatility, paired hypothesis testing,
Newey-West HAC estimation, robustness checks and drawdown
analysis.

The results demonstrate how historical stock performance,
market relationships and risk characteristics can be evaluated
using Python-based financial analytics.

The statistical findings also highlight the importance of
multiple-testing correction, robustness analysis, data quality
and methodological transparency.

The next stage of FinSight will explore machine learning
techniques using chronological validation and appropriate
baseline comparisons.

---

**FinSight — Indian Stock Market Analytics**

*End of EDA Findings Report.*
