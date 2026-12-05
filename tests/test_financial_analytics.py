import numpy as np
import pandas as pd
import pytest

from src.analytics.risk_analysis import (
    calculate_annualized_returns,
    calculate_beta,
    calculate_maximum_drawdown,
    calculate_sharpe_ratio,
    calculate_value_at_risk,
    calculate_volatility,
)


def test_annualized_volatility():
    df = pd.DataFrame({
        "Ticker": ["A"] * 4,
        "Daily_Return": [0.01, -0.01, 0.02, -0.02],
    })

    result = calculate_volatility(df)

    expected = np.std(
        [0.01, -0.01, 0.02, -0.02], ddof=1
    ) * np.sqrt(252)

    assert result.loc[0, "Annualized_Volatility"] == pytest.approx(expected)


def test_sharpe_ratio_is_finite():
    volatility = pd.DataFrame({
        "Ticker": ["A"],
        "Daily_Volatility": [0.01],
        "Mean_Daily_Return": [0.002],
        "Annualized_Volatility": [0.01 * np.sqrt(252)],
    })

    result = calculate_sharpe_ratio(volatility)

    assert np.isfinite(result.loc[0, "Sharpe_Ratio"])


def test_annualized_return():
    df = pd.DataFrame({
        "Ticker": ["A", "A"],
        "Date": pd.to_datetime(["2024-01-01", "2025-01-01"]),
        "Adj Close": [100, 110],
    })

    result = calculate_annualized_returns(df)

    expected = (110 / 100) ** (365.25 / 366) - 1

    assert result.loc[0, "Annualized_Return"] == pytest.approx(expected)


def test_maximum_drawdown():
    df = pd.DataFrame({
        "Ticker": ["A"] * 4,
        "Date": pd.date_range("2024-01-01", periods=4),
        "Adj Close": [100, 120, 90, 110],
    })

    result = calculate_maximum_drawdown(df)

    assert result.loc[0, "Maximum_Drawdown"] == pytest.approx(-0.25)


def test_historical_var():
    df = pd.DataFrame({
        "Ticker": ["A"] * 100,
        "Daily_Return": np.arange(100) / 1000 - 0.05,
    })

    result = calculate_value_at_risk(df)

    expected = df["Daily_Return"].quantile(0.05)

    assert result.loc[0, "Historical_VaR_95"] == pytest.approx(expected)


def test_beta_against_benchmark():
    benchmark_returns = np.array([-0.02, -0.01, 0.01, 0.02])

    df = pd.DataFrame({
        "Date": list(pd.date_range("2024-01-01", periods=4)) * 2,
        "Ticker": ["^NSEI"] * 4 + ["A"] * 4,
        "Daily_Return": list(benchmark_returns)
        + list(2 * benchmark_returns),
    })

    result = calculate_beta(df)

    assert result.loc[0, "Ticker"] == "A"
    assert result.loc[0, "Beta"] == pytest.approx(2.0)
