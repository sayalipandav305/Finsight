
from pathlib import Path

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import plotly.express as px


# ============================================================
# FINSIGHT - RISK VISUALIZATION ENGINE
# ============================================================

BASE_DIR = Path(__file__).resolve().parents[2]

INPUT_FILE = BASE_DIR / "reports" / "outputs" / "risk_metrics_summary.csv"
FIGURES_DIR = BASE_DIR / "reports" / "figures"
OUTPUT_DIR = BASE_DIR / "reports" / "outputs"

BENCHMARK = "^NSEI"

sns.set_theme(style="whitegrid", context="notebook")

plt.rcParams["figure.figsize"] = (13, 7)
plt.rcParams["figure.dpi"] = 120
plt.rcParams["savefig.dpi"] = 300


def load_data():
    """Load and validate risk analytics results."""

    if not INPUT_FILE.exists():
        raise FileNotFoundError(
            f"Risk metrics file not found: {INPUT_FILE}"
        )

    df = pd.read_csv(INPUT_FILE)

    required_columns = [
        "Ticker",
        "Annualized_Volatility",
        "Annualized_Return",
        "Sharpe_Ratio",
        "Maximum_Drawdown",
        "Historical_VaR_95",
        "Beta",
    ]

    missing = [
        col for col in required_columns
        if col not in df.columns
    ]

    if missing:
        raise ValueError(
            f"Missing required columns: {missing}"
        )

    df = df.replace([np.inf, -np.inf], np.nan)

    print("Risk metrics loaded successfully.")
    print(f"Instruments: {len(df)}")

    return df


def get_stock_data(df):
    """Exclude the benchmark from stock-only comparisons."""

    return df[df["Ticker"] != BENCHMARK].copy()


def plot_risk_return(df):
    """Plot annualized return against annualized volatility."""

    plt.figure()

    stocks = get_stock_data(df)

    sns.scatterplot(
        data=stocks,
        x="Annualized_Volatility",
        y="Annualized_Return",
        hue="Sharpe_Ratio",
        size="Sharpe_Ratio",
        sizes=(60, 250),
        palette="viridis",
        legend=True
    )

    for _, row in stocks.iterrows():
        plt.annotate(
            row["Ticker"].replace(".NS", ""),
            (row["Annualized_Volatility"], row["Annualized_Return"]),
            fontsize=8,
            xytext=(5, 5),
            textcoords="offset points"
        )

    plt.axhline(0, linestyle="--", linewidth=1)

    plt.title("Risk vs Return Analysis")
    plt.xlabel("Annualized Volatility")
    plt.ylabel("Annualized Return")

    plt.tight_layout()

    plt.savefig(
        FIGURES_DIR / "risk_return_scatter.png",
        bbox_inches="tight"
    )

    plt.close()

    print("Created: risk_return_scatter.png")


def plot_volatility(df):
    """Compare annualized volatility across instruments."""

    data = df.sort_values(
        "Annualized_Volatility",
        ascending=False
    )

    plt.figure()

    sns.barplot(
        data=data,
        x="Annualized_Volatility",
        y="Ticker"
    )

    plt.title("Annualized Volatility Comparison")
    plt.xlabel("Annualized Volatility")
    plt.ylabel("Instrument")

    plt.tight_layout()

    plt.savefig(
        FIGURES_DIR / "volatility_comparison.png",
        bbox_inches="tight"
    )

    plt.close()

    print("Created: volatility_comparison.png")


def plot_sharpe_ratio(df):
    """Rank instruments by Sharpe ratio."""

    data = df.sort_values("Sharpe_Ratio")

    plt.figure()

    sns.barplot(
        data=data,
        x="Sharpe_Ratio",
        y="Ticker"
    )

    plt.axvline(0, linestyle="--", linewidth=1)

    plt.title("Risk-Adjusted Performance - Sharpe Ratio")
    plt.xlabel("Sharpe Ratio")
    plt.ylabel("Instrument")

    plt.tight_layout()

    plt.savefig(
        FIGURES_DIR / "sharpe_ratio_ranking.png",
        bbox_inches="tight"
    )

    plt.close()

    print("Created: sharpe_ratio_ranking.png")


def plot_drawdown(df):
    """Compare maximum drawdown across instruments."""

    data = df.sort_values("Maximum_Drawdown")

    plt.figure()

    sns.barplot(
        data=data,
        x="Maximum_Drawdown",
        y="Ticker"
    )

    plt.title("Maximum Drawdown Comparison")
    plt.xlabel("Maximum Drawdown")
    plt.ylabel("Instrument")

    plt.tight_layout()

    plt.savefig(
        FIGURES_DIR / "maximum_drawdown.png",
        bbox_inches="tight"
    )

    plt.close()

    print("Created: maximum_drawdown.png")


def plot_beta(df):
    """Compare beta against NIFTY 50."""

    data = get_stock_data(df).sort_values("Beta")

    plt.figure()

    sns.barplot(
        data=data,
        x="Beta",
        y="Ticker"
    )

    plt.axvline(1, linestyle="--", linewidth=1)

    plt.title("Market Sensitivity - Beta")
    plt.xlabel("Beta")
    plt.ylabel("Stock")

    plt.tight_layout()

    plt.savefig(
        FIGURES_DIR / "beta_comparison.png",
        bbox_inches="tight"
    )

    plt.close()

    print("Created: beta_comparison.png")


def plot_risk_heatmap(df):
    """Visualize standardized risk metrics."""

    metrics = [
        "Annualized_Volatility",
        "Sharpe_Ratio",
        "Maximum_Drawdown",
        "Historical_VaR_95",
        "Beta",
    ]

    heatmap_data = df.set_index("Ticker")[metrics].copy()

    # Standardize each metric so different units
    # do not distort the heatmap.

    standardized = (
        heatmap_data - heatmap_data.mean()
    ) / heatmap_data.std()

    plt.figure(figsize=(12, 9))

    sns.heatmap(
        standardized,
        annot=True,
        fmt=".2f",
        cmap="RdYlGn",
        center=0,
        linewidths=0.5
    )

    plt.title("Standardized Risk Metrics Heatmap")

    plt.tight_layout()

    plt.savefig(
        FIGURES_DIR / "risk_metrics_heatmap.png",
        bbox_inches="tight"
    )

    plt.close()

    print("Created: risk_metrics_heatmap.png")


def create_interactive_risk_chart(df):
    """Create interactive risk-return scatter plot."""

    stocks = get_stock_data(df)

    fig = px.scatter(
        stocks,
        x="Annualized_Volatility",
        y="Annualized_Return",
        color="Sharpe_Ratio",
        size="Annualized_Volatility",
        hover_name="Ticker",
        hover_data=[
            "Sharpe_Ratio",
            "Maximum_Drawdown",
            "Historical_VaR_95",
            "Beta"
        ],
        title="FinSight - Interactive Risk vs Return Analysis",
        labels={
            "Annualized_Volatility": "Annualized Volatility",
            "Annualized_Return": "Annualized Return",
            "Sharpe_Ratio": "Sharpe Ratio"
        }
    )

    fig.add_hline(y=0, line_dash="dash")

    fig.write_html(
        OUTPUT_DIR / "interactive_risk_return.html"
    )

    print("Created: interactive_risk_return.html")


def main():

    print("=" * 60)
    print("FINSIGHT - RISK VISUALIZATION ENGINE")
    print("=" * 60)

    FIGURES_DIR.mkdir(parents=True, exist_ok=True)
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    df = load_data()

    print("\nGENERATING RISK VISUALIZATIONS...\n")

    plot_risk_return(df)
    plot_volatility(df)
    plot_sharpe_ratio(df)
    plot_drawdown(df)
    plot_beta(df)
    plot_risk_heatmap(df)

    create_interactive_risk_chart(df)

    print("\n" + "=" * 60)
    print("ALL RISK VISUALIZATIONS GENERATED SUCCESSFULLY.")
    print("=" * 60)


if __name__ == "__main__":
    main()
