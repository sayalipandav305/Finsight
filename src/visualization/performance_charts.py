
"""
FinSight - Performance Visualization Engine

Phase 4: Exploratory Data Analysis

Charts:
1. Cumulative performance comparison
2. Stock performance ranking
3. NIFTY 50 benchmark comparison
4. Annualized return comparison
5. Interactive cumulative performance
6. Interactive stock ranking
"""

from pathlib import Path

import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import plotly.express as px


# --------------------------------------------------
# PROJECT PATHS
# --------------------------------------------------

PROJECT_ROOT = Path(__file__).resolve().parents[2]

CUMULATIVE_FILE = (
    PROJECT_ROOT
    / "reports"
    / "outputs"
    / "cumulative_returns.csv"
)

SUMMARY_FILE = (
    PROJECT_ROOT
    / "reports"
    / "outputs"
    / "stock_performance_summary.csv"
)

FIGURES_DIR = PROJECT_ROOT / "reports" / "figures"
OUTPUT_DIR = PROJECT_ROOT / "reports" / "outputs"

FIGURES_DIR.mkdir(parents=True, exist_ok=True)
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

BENCHMARK = "^NSEI"


# --------------------------------------------------
# VISUALIZATION STYLE
# --------------------------------------------------

sns.set_theme(
    style="whitegrid",
    context="notebook"
)

plt.rcParams["figure.figsize"] = (13, 7)
plt.rcParams["figure.dpi"] = 120
plt.rcParams["savefig.dpi"] = 300


# --------------------------------------------------
# LOAD ANALYTICAL DATA
# --------------------------------------------------

def load_analysis_data():

    if not CUMULATIVE_FILE.exists():
        raise FileNotFoundError(
            f"Cumulative returns file not found: "
            f"{CUMULATIVE_FILE}"
        )

    if not SUMMARY_FILE.exists():
        raise FileNotFoundError(
            f"Performance summary not found: "
            f"{SUMMARY_FILE}"
        )

    cumulative = pd.read_csv(CUMULATIVE_FILE)

    summary = pd.read_csv(SUMMARY_FILE)

    cumulative["Date"] = pd.to_datetime(
        cumulative["Date"]
    )

    summary["Start_Date"] = pd.to_datetime(
        summary["Start_Date"]
    )

    summary["End_Date"] = pd.to_datetime(
        summary["End_Date"]
    )

    required_cumulative = [
        "Date",
        "Ticker",
        "Performance_Index"
    ]

    required_summary = [
        "Ticker",
        "Total_Return_Pct",
        "Annualized_Return_Pct",
        "Instrument_Type"
    ]

    if not set(required_cumulative).issubset(
        cumulative.columns
    ):
        raise ValueError(
            "Cumulative returns file has missing columns."
        )

    if not set(required_summary).issubset(
        summary.columns
    ):
        raise ValueError(
            "Performance summary has missing columns."
        )

    if cumulative.empty or summary.empty:
        raise ValueError(
            "Analysis input files cannot be empty."
        )

    print("Analysis files loaded successfully.")

    return cumulative, summary


# --------------------------------------------------
# COMMON DATE ALIGNMENT
# --------------------------------------------------

def align_common_dates(cumulative):

    # Identify the date range shared by every instrument
    date_counts = (
        cumulative.groupby("Date")["Ticker"]
        .nunique()
    )

    instruments = cumulative["Ticker"].nunique()

    common_dates = date_counts[
        date_counts == instruments
    ].index

    if len(common_dates) == 0:
        raise ValueError(
            "No common trading dates found across instruments."
        )

    aligned = cumulative[
        cumulative["Date"].isin(common_dates)
    ].copy()

    # Reset every instrument to 100 on the
    # first common trading date
    aligned = aligned.sort_values(
        ["Ticker", "Date"]
    )

    first_index = (
        aligned.groupby("Ticker")["Performance_Index"]
        .transform("first")
    )

    aligned["Common_Performance_Index"] = (
        aligned["Performance_Index"]
        / first_index
    ) * 100

    print(
        f"Common-date observations: "
        f"{len(common_dates)}"
    )

    return aligned


# --------------------------------------------------
# CHART 1: CUMULATIVE PERFORMANCE
# --------------------------------------------------

def plot_cumulative_performance(aligned):

    plt.figure(figsize=(15, 8))

    sns.lineplot(
        data=aligned,
        x="Date",
        y="Common_Performance_Index",
        hue="Ticker",
        linewidth=1.5
    )

    plt.axhline(
        y=100,
        linestyle="--",
        linewidth=1
    )

    plt.title(
        "FinSight - Cumulative Stock Performance",
        fontsize=17,
        fontweight="bold"
    )

    plt.xlabel("Date")
    plt.ylabel("Performance Index (Base = 100)")

    plt.legend(
        title="Instrument",
        bbox_to_anchor=(1.02, 1),
        loc="upper left"
    )

    plt.tight_layout()

    plt.savefig(
        FIGURES_DIR / "cumulative_performance.png",
        bbox_inches="tight"
    )

    plt.close()

    print("Created: cumulative_performance.png")


# --------------------------------------------------
# CHART 2: STOCK PERFORMANCE RANKING
# --------------------------------------------------

def plot_stock_ranking(summary):

    stocks = summary[
        summary["Instrument_Type"] == "Stock"
    ].copy()

    stocks = stocks.sort_values(
        "Total_Return_Pct",
        ascending=False
    )

    plt.figure(figsize=(13, 8))

    sns.barplot(
        data=stocks,
        x="Total_Return_Pct",
        y="Ticker"
    )

    plt.axvline(
        x=0,
        linestyle="--",
        linewidth=1
    )

    plt.title(
        "FinSight - Five-Year Stock Return Ranking",
        fontsize=17,
        fontweight="bold"
    )

    plt.xlabel("Total Return (%)")
    plt.ylabel("Stock")

    plt.tight_layout()

    plt.savefig(
        FIGURES_DIR / "stock_performance_ranking.png",
        bbox_inches="tight"
    )

    plt.close()

    print("Created: stock_performance_ranking.png")


# --------------------------------------------------
# CHART 3: NIFTY 50 COMPARISON
# --------------------------------------------------

def plot_benchmark_comparison(aligned):

    benchmark_data = aligned[
        aligned["Ticker"] == BENCHMARK
    ][["Date", "Common_Performance_Index"]]

    if benchmark_data.empty:
        raise ValueError(
            "NIFTY 50 benchmark data not found."
        )

    plt.figure(figsize=(15, 8))

    for ticker in aligned["Ticker"].unique():

        stock_data = aligned[
            aligned["Ticker"] == ticker
        ]

        plt.plot(
            stock_data["Date"],
            stock_data["Common_Performance_Index"],
            linewidth=1.3,
            alpha=0.75,
            label=ticker
        )

    plt.plot(
        benchmark_data["Date"],
        benchmark_data["Common_Performance_Index"],
        linewidth=3,
        linestyle="--",
        label="NIFTY 50 Benchmark"
    )

    plt.axhline(
        y=100,
        linestyle=":",
        linewidth=1
    )

    plt.title(
        "FinSight - Stocks vs NIFTY 50",
        fontsize=17,
        fontweight="bold"
    )

    plt.xlabel("Date")
    plt.ylabel("Performance Index (Base = 100)")

    plt.legend(
        bbox_to_anchor=(1.02, 1),
        loc="upper left"
    )

    plt.tight_layout()

    plt.savefig(
        FIGURES_DIR / "nifty_benchmark_comparison.png",
        bbox_inches="tight"
    )

    plt.close()

    print("Created: nifty_benchmark_comparison.png")


# --------------------------------------------------
# CHART 4: ANNUALIZED RETURN COMPARISON
# --------------------------------------------------

def plot_annualized_returns(summary):

    ordered = summary.sort_values(
        "Annualized_Return_Pct",
        ascending=False
    ).copy()

    plt.figure(figsize=(13, 8))

    sns.barplot(
        data=ordered,
        x="Annualized_Return_Pct",
        y="Ticker"
    )

    plt.axvline(
        x=0,
        linestyle="--",
        linewidth=1
    )

    plt.title(
        "FinSight - Annualized Returns (CAGR)",
        fontsize=17,
        fontweight="bold"
    )

    plt.xlabel("Annualized Return (%)")
    plt.ylabel("Instrument")

    plt.tight_layout()

    plt.savefig(
        FIGURES_DIR / "annualized_returns.png",
        bbox_inches="tight"
    )

    plt.close()

    print("Created: annualized_returns.png")


# --------------------------------------------------
# CHART 5: INTERACTIVE CUMULATIVE PERFORMANCE
# --------------------------------------------------

def plot_interactive_performance(aligned):

    fig = px.line(
        aligned,
        x="Date",
        y="Common_Performance_Index",
        color="Ticker",
        title=(
            "FinSight - Interactive Cumulative "
            "Stock Performance"
        ),
        labels={
            "Common_Performance_Index":
                "Performance Index (Base = 100)",
            "Date": "Trading Date",
            "Ticker": "Instrument"
        },
        hover_data={
            "Common_Performance_Index": ":.2f"
        }
    )

    fig.add_hline(
        y=100,
        line_dash="dash"
    )

    fig.update_layout(
        template="plotly_white",
        hovermode="x unified",
        height=750
    )

    fig.write_html(
        OUTPUT_DIR / "interactive_cumulative_performance.html"
    )

    print(
        "Created: interactive_cumulative_performance.html"
    )


# --------------------------------------------------
# CHART 6: INTERACTIVE STOCK RANKING
# --------------------------------------------------

def plot_interactive_ranking(summary):

    stocks = summary[
        summary["Instrument_Type"] == "Stock"
    ].copy()

    stocks = stocks.sort_values(
        "Total_Return_Pct",
        ascending=True
    )

    fig = px.bar(
        stocks,
        x="Total_Return_Pct",
        y="Ticker",
        orientation="h",
        title="FinSight - Interactive Stock Performance Ranking",
        labels={
            "Total_Return_Pct": "Total Return (%)",
            "Ticker": "Stock"
        },
        hover_data={
            "Annualized_Return_Pct": ":.2f"
        }
    )

    fig.update_layout(
        template="plotly_white",
        height=750
    )

    fig.write_html(
        OUTPUT_DIR / "interactive_stock_ranking.html"
    )

    print("Created: interactive_stock_ranking.html")


# --------------------------------------------------
# MAIN EXECUTION
# --------------------------------------------------

def main():

    print("=" * 60)
    print("FINSIGHT - PERFORMANCE VISUALIZATION ENGINE")
    print("=" * 60)

    cumulative, summary = load_analysis_data()

    aligned = align_common_dates(cumulative)

    # Save aligned performance data
    aligned.to_csv(
        OUTPUT_DIR / "common_date_performance.csv",
        index=False
    )

    print("\nGENERATING VISUALIZATIONS...\n")

    plot_cumulative_performance(aligned)

    plot_stock_ranking(summary)

    plot_benchmark_comparison(aligned)

    plot_annualized_returns(summary)

    plot_interactive_performance(aligned)

    plot_interactive_ranking(summary)

    print("\n" + "=" * 60)
    print("ALL VISUALIZATIONS GENERATED SUCCESSFULLY.")
    print("=" * 60)


if __name__ == "__main__":
    main()
