from pathlib import Path

import numpy as np
import pandas as pd

# ============================================================
# FINSIGHT - EDA FINDINGS REPORT GENERATOR
# ============================================================

PROJECT_ROOT = Path(__file__).resolve().parents[2]
OUTPUT_DIR = PROJECT_ROOT / "reports/outputs"
REPORT_FILE = PROJECT_ROOT / "reports/EDA_FINDINGS_REPORT.md"

print("=" * 65)
print("FINSIGHT - EDA FINDINGS REPORT GENERATOR")
print("=" * 65)

# ------------------------------------------------------------
# 1. LOAD ALL ANALYTICAL DATASETS
# ------------------------------------------------------------

def load_file(filename, **kwargs):
    path = OUTPUT_DIR / filename

    if not path.exists():
        raise FileNotFoundError(f"Missing file: {path}")

    return pd.read_csv(path, **kwargs)


monthly = load_file("monthly_returns.csv")
correlation = load_file(
    "monthly_return_correlation.csv",
    index_col=0
)
distribution = load_file(
    "return_distribution_summary.csv",
    index_col=0
)
rolling = load_file("rolling_volatility.csv")
hypothesis = load_file("hypothesis_testing_results.csv")
hac = load_file("hac_hypothesis_testing_results.csv")
robustness = load_file("hac_robustness_results.csv")
drawdown = load_file("drawdown_analysis.csv")

# ------------------------------------------------------------
# 2. VALIDATE THE ANALYTICAL PERIOD
# ------------------------------------------------------------

monthly["month_end_date"] = pd.to_datetime(
    monthly["month_end_date"]
)

monthly = monthly[
    monthly["month_end_date"] < "2026-12-01"
].copy()

if len(monthly) != 944:
    raise ValueError("Unexpected monthly dataset size.")

if monthly["ticker"].nunique() != 16:
    raise ValueError("Unexpected instrument count.")

# ------------------------------------------------------------
# 3. HELPER FUNCTIONS
# ------------------------------------------------------------

def fmt(value, digits=3):

    if pd.isna(value):
        return "N/A"

    if isinstance(value, (pd.Timestamp, np.datetime64)):
        return pd.Timestamp(value).strftime("%Y-%m-%d")

    if isinstance(value, (float, np.floating)):
        return f"{value:.{digits}f}"

    if isinstance(value, (int, np.integer)):
        return str(value)

    return str(value)


def markdown_table(df, columns=None, digits=3):

    if columns is not None:
        df = df[columns]

    headers = list(df.columns)

    lines = [
        "| " + " | ".join(headers) + " |",
        "| " + " | ".join(["---"] * len(headers)) + " |"
    ]

    for _, row in df.iterrows():

        values = [fmt(value, digits) for value in row]

        lines.append(
            "| " + " | ".join(values) + " |"
        )

    return "\n".join(lines)


def section(title, content):

    return f"\n## {title}\n\n{content}\n"


# ------------------------------------------------------------
# 4. CORRELATION FINDINGS
# ------------------------------------------------------------

nifty_corr = (
    correlation["^NSEI"]
    .drop("^NSEI")
    .sort_values(ascending=False)
)

nifty_table = nifty_corr.reset_index()
nifty_table.columns = ["Stock", "Correlation"]

stock_columns = [
    ticker for ticker in correlation.columns
    if ticker != "^NSEI"
]

stock_corr = correlation.loc[
    stock_columns, stock_columns
]

upper = np.triu_indices_from(stock_corr, k=1)

pairs = pd.DataFrame({
    "Stock 1": stock_corr.index[upper[0]],
    "Stock 2": stock_corr.columns[upper[1]],
    "Correlation": stock_corr.to_numpy()[upper]
})

pairs["Absolute"] = pairs["Correlation"].abs()

pairs = pairs.sort_values(
    "Absolute",
    ascending=False
).head(10)

pairs = pairs.drop(columns="Absolute")

# ------------------------------------------------------------
# 5. RETURN DISTRIBUTION FINDINGS
# ------------------------------------------------------------

distribution = distribution.sort_values(
    "Mean_Return",
    ascending=False
)

highest_mean = distribution.iloc[0]
highest_volatility = distribution["Std_Dev"].idxmax()

highest_kurtosis = distribution["Kurtosis"].idxmax()
highest_skewness = distribution["Skewness"].idxmax()

most_outliers = distribution["IQR_Outlier_Count"].idxmax()

# ------------------------------------------------------------
# 6. ROLLING VOLATILITY FINDINGS
# ------------------------------------------------------------

rolling["month_end_date"] = pd.to_datetime(
    rolling["month_end_date"]
)

latest_rolling = (
    rolling.sort_values("month_end_date")
    .groupby("ticker")
    .tail(1)
    .sort_values(
        "rolling_volatility_pct",
        ascending=False
    )
)

# ------------------------------------------------------------
# 7. HYPOTHESIS TESTING
# ------------------------------------------------------------

def to_bool(series):
    return series.astype(str).str.lower().eq("true")


t_significant = to_bool(
    hypothesis["T_Test_Significant"]
).sum()

wilcoxon_significant = to_bool(
    hypothesis["Wilcoxon_Significant"]
).sum()

hypothesis_results = hypothesis[
    [
        "Ticker",
        "Mean_Return_Difference",
        "T_Adjusted_P_Value",
        "Wilcoxon_Adjusted_P_Value",
        "T_Test_Significant",
        "Wilcoxon_Significant"
    ]
].copy()

# ------------------------------------------------------------
# 8. HAC FINDINGS
# ------------------------------------------------------------

hac_significant = to_bool(
    hac["HAC_Significant"]
).sum()

hac_results = hac[
    [
        "Ticker",
        "Mean_Return_Difference",
        "HAC_Standard_Error",
        "HAC_P_Value",
        "HAC_Adjusted_P_Value",
        "HAC_Significant"
    ]
].copy()

robustness["Significant"] = to_bool(
    robustness["Significant"]
)

robustness_counts = (
    robustness.groupby("HAC_Max_Lag")
    .agg(
        Significant_Stocks=("Significant", "sum"),
        Total_Stocks=("Ticker", "count")
    )
    .reset_index()
)

bharti_robustness = robustness[
    robustness["Ticker"] == "BHARTIARTL.NS"
].sort_values("HAC_Max_Lag")

# ------------------------------------------------------------
# 9. DRAWDOWN FINDINGS
# ------------------------------------------------------------

drawdown["Peak_Date"] = pd.to_datetime(
    drawdown["Peak_Date"],
    errors="coerce"
)

drawdown["Trough_Date"] = pd.to_datetime(
    drawdown["Trough_Date"],
    errors="coerce"
)

drawdown["Recovery_Date"] = pd.to_datetime(
    drawdown["Recovery_Date"],
    errors="coerce"
)

drawdown = drawdown.sort_values(
    "Maximum_Drawdown_Pct"
).reset_index(drop=True)

# 31 December 2021 is a synthetic initial-capital baseline,
# not an observed market-price date.
baseline_date = pd.Timestamp("2021-12-31")
baseline_peak_count = drawdown["Peak_Date"].eq(baseline_date).sum()

recovered_count = (
    drawdown["Recovery_Status"] == "Recovered"
).sum()

not_recovered_count = (
    drawdown["Recovery_Status"] == "Not Recovered"
).sum()

if len(drawdown) != 16:
    raise ValueError("Expected drawdown results for 16 instruments.")

if recovered_count + not_recovered_count != len(drawdown):
    raise ValueError("Recovery status counts do not match instrument count.")

if not (drawdown["Maximum_Drawdown_Pct"] <= 0).all():
    raise ValueError("Maximum drawdown percentages must be zero or negative.")

if not (drawdown["Ticker"] == "^NSEI").any():
    raise ValueError("NIFTY 50 benchmark is missing from drawdown results.")

# ------------------------------------------------------------
# 10. DATASET OVERVIEW
# ------------------------------------------------------------

start_date = monthly["month_end_date"].min().strftime("%d %B %Y")
end_date = monthly["month_end_date"].max().strftime("%d %B %Y")

instrument_count = monthly["ticker"].nunique()
observation_count = len(monthly)

# ------------------------------------------------------------
# 11. BUILD REPORT
# ------------------------------------------------------------

report = f"""# FINSIGHT
# Exploratory Data Analysis — Findings Report

**Project:** FinSight — Indian Stock Market Analytics

**Analysis Period:** January 2022 – November 2026

**Report Generated:** {pd.Timestamp.today().strftime("%d %B %Y")}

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
| Instruments | {instrument_count} |
| Individual stocks | 15 |
| Benchmark | NIFTY 50 |
| Complete observations | {observation_count} |
| Monthly periods | 59 |
| Start date | {start_date} |
| End date | {end_date} |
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

{markdown_table(nifty_table, digits=4)}

### 3.2 Strongest Stock-to-Stock Relationships

{markdown_table(pairs, digits=4)}

### 3.3 Interpretation

ICICI Bank recorded the highest correlation with NIFTY 50 at
{fmt(nifty_corr.iloc[0], 4)}.

Infosys and TCS recorded the strongest stock-to-stock relationship
at {fmt(pairs.iloc[0]["Correlation"], 4)}.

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

{markdown_table(
    distribution.reset_index(),
    digits=3
)}

### 4.2 Key Findings

- Highest mean monthly return: {highest_mean.name}
  ({fmt(highest_mean["Mean_Return"])}%).
- Highest return standard deviation: {highest_volatility}
  ({fmt(distribution.loc[highest_volatility, "Std_Dev"])}%).
- Highest kurtosis: {highest_kurtosis}
  ({fmt(distribution.loc[highest_kurtosis, "Kurtosis"])}).
- Highest positive skewness: {highest_skewness}
  ({fmt(distribution.loc[highest_skewness, "Skewness"])}).
- Highest IQR outlier count: {most_outliers}
  ({int(distribution.loc[most_outliers, "IQR_Outlier_Count"])}).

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

The dataset contains {len(rolling)} rolling observations,
representing 48 valid rolling windows per instrument.

### 5.1 Latest Annualized Rolling Volatility

{markdown_table(
    latest_rolling[
        ["ticker", "month_end_date", "rolling_volatility_pct"]
    ].rename(columns={
        "ticker": "Instrument",
        "month_end_date": "Latest Date",
        "rolling_volatility_pct": "Annualized Volatility (%)"
    }),
    digits=3
)}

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

{markdown_table(
    hypothesis_results,
    digits=4
)}

### 6.2 Findings

- Stocks tested: {len(hypothesis)}.
- Significant paired t-tests after Holm correction:
  {t_significant}.
- Significant Wilcoxon tests after Holm correction:
  {wilcoxon_significant}.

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

{markdown_table(
    hac_results,
    digits=4
)}

### 7.2 Findings

Statistically significant stocks after Holm correction:
{hac_significant}.

Bharti Airtel recorded a mean monthly return difference of
{fmt(
    hac.loc[hac["Ticker"] == "BHARTIARTL.NS",
            "Mean_Return_Difference"].iloc[0]
)} percentage points.

Its HAC-adjusted p-value under the 3-month lag specification was
{fmt(
    hac.loc[hac["Ticker"] == "BHARTIARTL.NS",
            "HAC_Adjusted_P_Value"].iloc[0],
    4
)}.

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

{markdown_table(robustness_counts, digits=0)}

### 8.2 Bharti Airtel Robustness Results

{markdown_table(
    bharti_robustness[
        [
            "HAC_Max_Lag",
            "Mean_Difference",
            "HAC_SE",
            "HAC_P_Value",
            "Adjusted_P_Value",
            "Significant"
        ]
    ],
    digits=4
)}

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

{baseline_peak_count} instruments have their maximum drawdown
measured from the initial baseline rather than a later observed
monthly peak.

### 9.1 Maximum Drawdown Results

{markdown_table(
    drawdown[
        [
            "Ticker",
            "Maximum_Drawdown_Pct",
            "Peak_Date",
            "Trough_Date",
            "Drawdown_Duration_Months",
            "Recovery_Date",
            "Recovery_Duration_Months",
            "Recovery_Status"
        ]
    ],
    digits=3
)}

### 9.2 Recovery Summary

| Recovery Status | Instruments |
|---|---:|
| Recovered | {recovered_count} |
| Not recovered | {not_recovered_count} |
| Total | {len(drawdown)} |

### 9.3 Interpretation

The largest observed maximum drawdown was recorded by
{drawdown.iloc[0]["Ticker"]} at
{fmt(drawdown.iloc[0]["Maximum_Drawdown_Pct"])}%.

NIFTY 50 recorded a maximum drawdown of
{fmt(
    drawdown.loc[drawdown["Ticker"] == "^NSEI",
                 "Maximum_Drawdown_Pct"].iloc[0]
)}%.

{recovered_count} instruments recovered their maximum drawdown by
the end of the observation period, while {not_recovered_count}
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
"""

# ------------------------------------------------------------
# 12. SAVE REPORT
# ------------------------------------------------------------

REPORT_FILE.parent.mkdir(
    parents=True,
    exist_ok=True
)

required_report_phrases = [
    "synthetic starting-capital reference",
    "Maximum Drawdown Results",
    "HAC Robustness Analysis",
    "Recovery Summary",
]

missing_phrases = [
    phrase for phrase in required_report_phrases
    if phrase not in report
]

if missing_phrases:
    raise ValueError(
        f"Generated report is missing required sections: {missing_phrases}"
    )

REPORT_FILE.write_text(
    report,
    encoding="utf-8"
)

# ------------------------------------------------------------
# 13. FINAL STATUS
# ------------------------------------------------------------

print("\nEDA REPORT GENERATED SUCCESSFULLY")
print("=" * 65)

print("Report:", REPORT_FILE)
print("Report size:", REPORT_FILE.stat().st_size, "bytes")

print("\nDatasets incorporated:")
print("1. Correlation analysis")
print("2. Return distribution")
print("3. Rolling volatility")
print("4. Hypothesis testing")
print("5. HAC hypothesis testing")
print("6. HAC robustness")
print("7. Drawdown and recovery")

print("\nDrawdown validation:")
print("Instruments:", len(drawdown))
print("Recovered:", recovered_count)
print("Not recovered:", not_recovered_count)
print("Maximum drawdowns measured from initial baseline:", baseline_peak_count)

print("\nObservation period: January 2022 - November 2026")
print("Total observations:", observation_count)
print("Instruments:", instrument_count)

print("\n" + "=" * 65)
print("FINSIGHT EDA REPORT GENERATION COMPLETED")
