
from pathlib import Path

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

# ============================================================
# FINSIGHT - FINANCIAL INSIGHTS DASHBOARD
# ============================================================

BASE_DIR = Path(__file__).resolve().parents[2]

OUTPUT_DIR = BASE_DIR / "reports" / "outputs"
FIGURES_DIR = BASE_DIR / "reports" / "figures"

PERFORMANCE_FILE = OUTPUT_DIR / "stock_performance_summary.csv"
RISK_FILE = OUTPUT_DIR / "risk_metrics_summary.csv"
SCREENING_FILE = OUTPUT_DIR / "stock_screening_results.csv"
CUMULATIVE_FILE = OUTPUT_DIR / "cumulative_returns.csv"

DASHBOARD_FILE = OUTPUT_DIR / "finsight_financial_dashboard.html"

BENCHMARK = "^NSEI"

FINAL_TEST_FILE = OUTPUT_DIR / "final_test_metrics.csv"


def load_data():
    """Load and combine all financial analysis outputs."""

    files = {
        "Performance": PERFORMANCE_FILE,
        "Risk": RISK_FILE,
        "Screening": SCREENING_FILE,
        "Cumulative": CUMULATIVE_FILE,
    }

    for name, path in files.items():
        if not path.exists():
            raise FileNotFoundError(
                f"{name} file not found: {path}"
            )

    performance = pd.read_csv(PERFORMANCE_FILE)
    risk = pd.read_csv(RISK_FILE)
    screening = pd.read_csv(SCREENING_FILE)
    cumulative = pd.read_csv(
        CUMULATIVE_FILE,
        parse_dates=["Date"]
    )

    df = (
        performance
        .merge(risk, on="Ticker", how="inner")
        .merge(screening, on="Ticker", how="inner",
               suffixes=("", "_Screening"))
    )

    df = df.loc[
        :, ~df.columns.duplicated()
    ].copy()

    required = [
        "Ticker",
        "Annualized_Return_Pct",
        "Total_Return_Pct",
        "Annualized_Volatility",
        "Sharpe_Ratio",
        "Maximum_Drawdown",
        "Beta",
        "Screening_Category",
    ]

    missing = [col for col in required if col not in df.columns]

    if missing:
        raise ValueError(f"Missing columns: {missing}")

    cumulative_required = [
        "Date",
        "Ticker",
        "Performance_Index",
    ]

    missing_cumulative = [
        col for col in cumulative_required
        if col not in cumulative.columns
    ]

    if missing_cumulative:
        raise ValueError(
            f"Missing cumulative columns: {missing_cumulative}"
        )

    print("All financial datasets loaded successfully.")

    return df, cumulative


def create_kpi_cards(df):
    """Create dashboard-level KPI values."""

    stocks = df[df["Ticker"] != BENCHMARK].copy()

    benchmark = df[df["Ticker"] == BENCHMARK]

    if benchmark.empty:
        raise ValueError("NIFTY 50 benchmark not found.")

    best_stock = stocks.loc[
        stocks["Sharpe_Ratio"].idxmax()
    ]

    average_return = stocks["Annualized_Return_Pct"].mean()

    average_volatility = (
        stocks["Annualized_Volatility"].mean() * 100
    )

    benchmark_return = (
        benchmark["Annualized_Return_Pct"].iloc[0]
    )

    return {
        "stock_count": len(stocks),
        "best_stock": best_stock["Ticker"],
        "best_sharpe": best_stock["Sharpe_Ratio"],
        "average_return": average_return,
        "average_volatility": average_volatility,
        "benchmark_return": benchmark_return,
    }


def create_return_chart(stocks):
    """Create annualized return ranking."""

    data = stocks.sort_values(
        "Annualized_Return_Pct",
        ascending=True
    )

    fig = px.bar(
        data,
        x="Annualized_Return_Pct",
        y="Ticker",
        orientation="h",
        color="Annualized_Return_Pct",
        color_continuous_scale="RdYlGn",
        title="Annualized Stock Returns",
        labels={
            "Annualized_Return_Pct": "Annualized Return (%)",
            "Ticker": "Stock",
        }
    )

    fig.add_vline(
        x=0,
        line_dash="dash",
        line_color="gray"
    )

    return fig


def create_risk_return_chart(stocks):
    """Create risk versus return scatter plot."""

    fig = px.scatter(
        stocks,
        x="Annualized_Volatility",
        y="Annualized_Return_Pct",
        color="Sharpe_Ratio",
        size="Annualized_Volatility",
        hover_name="Ticker",
        hover_data=[
            "Maximum_Drawdown",
            "Beta",
            "Screening_Category",
        ],
        color_continuous_scale="Viridis",
        title="Risk vs Return Analysis",
        labels={
            "Annualized_Volatility": "Annualized Volatility",
            "Annualized_Return_Pct": "Annualized Return (%)",
            "Sharpe_Ratio": "Sharpe Ratio",
        }
    )

    fig.add_hline(y=0, line_dash="dash")

    return fig


def create_drawdown_chart(stocks):
    """Create maximum drawdown comparison."""

    data = stocks.sort_values("Maximum_Drawdown")

    fig = px.bar(
        data,
        x="Maximum_Drawdown",
        y="Ticker",
        orientation="h",
        color="Maximum_Drawdown",
        color_continuous_scale="RdYlGn",
        title="Maximum Historical Drawdown",
        labels={
            "Maximum_Drawdown": "Maximum Drawdown",
            "Ticker": "Stock",
        }
    )

    return fig


def create_sharpe_chart(stocks):
    """Create Sharpe ratio ranking."""

    data = stocks.sort_values("Sharpe_Ratio")

    fig = px.bar(
        data,
        x="Sharpe_Ratio",
        y="Ticker",
        orientation="h",
        color="Sharpe_Ratio",
        color_continuous_scale="RdYlGn",
        title="Risk-Adjusted Performance Ranking",
    )

    fig.add_vline(x=0, line_dash="dash")

    return fig


def create_cumulative_chart(cumulative):
    """Create cumulative performance comparison."""

    fig = px.line(
        cumulative,
        x="Date",
        y="Performance_Index",
        color="Ticker",
        title="Historical Cumulative Performance",
        labels={
            "Date": "Date",
            "Performance_Index": "Performance Index",
        }
    )

    fig.update_layout(
        hovermode="x unified",
        legend_title="Instrument",
    )

    return fig


def create_beta_chart(stocks):
    """Create beta comparison against NIFTY 50."""

    data = stocks.dropna(subset=["Beta"]).sort_values("Beta")

    fig = px.bar(
        data,
        x="Beta",
        y="Ticker",
        orientation="h",
        color="Beta",
        color_continuous_scale="RdYlGn_r",
        title="Market Sensitivity - Beta",
    )

    fig.add_vline(
        x=1,
        line_dash="dash",
        line_color="gray",
        annotation_text="Market Beta = 1"
    )

    return fig


def create_insights(stocks, benchmark_return):
    """Generate descriptive financial insights."""

    insights = []

    best_sharpe = stocks.loc[
        stocks["Sharpe_Ratio"].idxmax()
    ]

    best_return = stocks.loc[
        stocks["Annualized_Return_Pct"].idxmax()
    ]

    lowest_volatility = stocks.loc[
        stocks["Annualized_Volatility"].idxmin()
    ]

    worst_drawdown = stocks.loc[
        stocks["Maximum_Drawdown"].idxmin()
    ]

    outperformers = (
        stocks["Annualized_Return_Pct"] > benchmark_return
    ).sum()

    insights.append(
        f"{best_sharpe['Ticker']} recorded the highest "
        f"Sharpe ratio ({best_sharpe['Sharpe_Ratio']:.3f})."
    )

    insights.append(
        f"{best_return['Ticker']} delivered the highest "
        f"annualized return ({best_return['Annualized_Return_Pct']:.2f}%)."
    )

    insights.append(
        f"{lowest_volatility['Ticker']} had the lowest "
        f"annualized volatility "
        f"({lowest_volatility['Annualized_Volatility']:.2%})."
    )

    insights.append(
        f"{worst_drawdown['Ticker']} recorded the largest "
        f"maximum drawdown "
        f"({worst_drawdown['Maximum_Drawdown']:.2%})."
    )

    insights.append(
        f"{outperformers} out of {len(stocks)} stocks "
        f"outperformed NIFTY 50 on annualized return."
    )

    return insights




def create_ml_section():
    """Create ML model evaluation charts and comparison table."""

    if not FINAL_TEST_FILE.exists():
        return """
        <section class="panel">
            <h2>Machine Learning Evaluation</h2>
            <p>ML evaluation results are currently unavailable.</p>
        </section>
        """

    results = pd.read_csv(FINAL_TEST_FILE)

    required = ["Model", "MAE", "RMSE", "Directional_Accuracy"]
    missing = [col for col in required if col not in results.columns]

    if missing:
        raise ValueError(f"Missing ML evaluation columns: {missing}")

    from plotly.offline import plot

    error_data = results.melt(
        id_vars="Model",
        value_vars=["MAE", "RMSE"],
        var_name="Metric",
        value_name="Error"
    )

    error_fig = px.bar(
        error_data,
        x="Model",
        y="Error",
        color="Metric",
        barmode="group",
        title="ML Model Prediction Error - Final Test Set",
        labels={"Error": "Error (percentage points)"}
    )

    directional = results.dropna(
        subset=["Directional_Accuracy"]
    ).copy()

    direction_fig = px.bar(
        directional,
        x="Model",
        y="Directional_Accuracy",
        title="Directional Accuracy - Final Test Set",
        labels={"Directional_Accuracy": "Directional Accuracy (%)"}
    )

    direction_fig.add_hline(
        y=50,
        line_dash="dash",
        annotation_text="50% reference"
    )

    table = results.to_html(
        index=False,
        classes="ml-table",
        float_format=lambda x: f"{x:.2f}",
        na_rep="N/A",
        border=0
    )

    error_html = plot(
        error_fig,
        output_type="div",
        include_plotlyjs=False
    )

    direction_html = plot(
        direction_fig,
        output_type="div",
        include_plotlyjs=False
    )

    return f"""
    <section class="panel">
        <h2>Machine Learning Model Evaluation</h2>
        <p>
            Out-of-sample final test results comparing machine learning
            models against simple historical and zero-return baselines.
        </p>

        <div class="grid">
            <div class="chart">{error_html}</div>
            <div class="chart">{direction_html}</div>
        </div>

        <h3>Final Test Performance Comparison</h3>
        {table}

        <h3>Interpretation and Limitations</h3>
        <ul>
            <li>
                Historical Mean Baseline achieved the lowest MAE and RMSE.
            </li>
            <li>
                Random Forest achieved the highest directional accuracy
                at approximately 57.50%.
            </li>
            <li>
                No machine learning model consistently outperformed
                the simple baselines across all evaluation metrics.
            </li>
            <li>
                Directional accuracy measures the percentage of correctly
                predicted return directions, not prediction magnitude.
            </li>
            <li>
                Historical relationships may not persist in future
                market conditions. These results are not investment advice.
            </li>
        </ul>
    </section>
    """


def build_dashboard(df, cumulative):

    stocks = df[df["Ticker"] != BENCHMARK].copy()

    kpis = create_kpi_cards(df)

    insights = create_insights(
        stocks,
        kpis["benchmark_return"]
    )

    # Create figures
    return_fig = create_return_chart(stocks)
    risk_fig = create_risk_return_chart(stocks)
    drawdown_fig = create_drawdown_chart(stocks)
    sharpe_fig = create_sharpe_chart(stocks)
    cumulative_fig = create_cumulative_chart(cumulative)
    beta_fig = create_beta_chart(stocks)

    # Benchmark comparison table
    benchmark_comparison = pd.DataFrame({
        "Metric": [
            "Annualized Return",
            "Annualized Volatility",
        ],
        "NIFTY 50": [
            kpis["benchmark_return"],
            float(
                df.loc[
                    df["Ticker"] == BENCHMARK,
                    "Annualized_Volatility"
                ].iloc[0]
            ) * 100,
        ],
        "Stock Universe Average": [
            kpis["average_return"],
            kpis["average_volatility"],
        ]
    })

    comparison_fig = go.Figure()

    for column in ["NIFTY 50", "Stock Universe Average"]:
        comparison_fig.add_trace(
            go.Bar(
                x=benchmark_comparison["Metric"],
                y=benchmark_comparison[column],
                name=column,
            )
        )

    comparison_fig.update_layout(
        barmode="group",
        title="NIFTY 50 vs Stock Universe Average",
        yaxis_title="Percentage (%)",
    )

    ml_section_html = create_ml_section()

    # HTML dashboard
    from plotly.offline import plot

    charts = [
        plot(return_fig, output_type="div", include_plotlyjs="cdn"),
        plot(risk_fig, output_type="div", include_plotlyjs=False),
        plot(sharpe_fig, output_type="div", include_plotlyjs=False),
        plot(drawdown_fig, output_type="div", include_plotlyjs=False),
        plot(cumulative_fig, output_type="div", include_plotlyjs=False),
        plot(beta_fig, output_type="div", include_plotlyjs=False),
        plot(comparison_fig, output_type="div", include_plotlyjs=False),
    ]

    insight_html = "".join(
        f"<li>{insight}</li>" for insight in insights
    )

    dashboard_html = f"""
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">

<title>FinSight Financial Dashboard</title>

<style>
* {{ box-sizing: border-box; }}

body {{
    margin: 0;
    padding: 28px;
    background: #f3f6fb;
    color: #172033;
    font-family: -apple-system, BlinkMacSystemFont,
                 "Segoe UI", sans-serif;
}}

.container {{
    max-width: 1500px;
    margin: auto;
}}

.header {{
    background: #14213d;
    color: white;
    padding: 32px;
    border-radius: 14px;
    margin-bottom: 24px;
}}

.header h1 {{
    font-size: 32px;
    margin: 0 0 8px;
}}

.header p {{
    color: #cbd5e1;
    margin: 0;
}}

.kpis {{
    display: grid;
    grid-template-columns: repeat(4, 1fr);
    gap: 16px;
    margin-bottom: 24px;
}}

.card, .panel {{
    background: white;
    padding: 22px;
    border-radius: 12px;
    box-shadow: 0 2px 10px rgba(0,0,0,.04);
}}

.card span {{
    color: #64748b;
    font-size: 13px;
}}

.card h2 {{
    margin: 10px 0 0;
    font-size: 25px;
}}

.grid {{
    display: grid;
    grid-template-columns: repeat(2, minmax(0, 1fr));
    gap: 20px;
    margin-bottom: 20px;
}}

.chart {{
    min-width: 0;
    overflow: hidden;
}}

.panel h2 {{
    font-size: 20px;
    margin-top: 0;
}}

.insights li {{
    margin: 12px 0;
    line-height: 1.6;
}}

.note {{
    color: #64748b;
    font-size: 12px;
    margin-top: 22px;
}}

@media(max-width: 900px) {{
    .kpis, .grid {{
        grid-template-columns: 1fr;
    }}
}}

</style>
</head>

<body>

<div class="container">

<header class="header">
    <h1>FinSight</h1>
    <p>Indian Equity Market | Financial Analytics Dashboard</p>
    <p>Historical analysis of {kpis['stock_count']} stocks against NIFTY 50</p>
</header>

<section class="kpis">

    <div class="card">
        <span>Stocks Analysed</span>
        <h2>{kpis['stock_count']}</h2>
    </div>

    <div class="card">
        <span>Highest Sharpe Stock</span>
        <h2>{kpis['best_stock'].replace('.NS', '')}</h2>
    </div>

    <div class="card">
        <span>Average Annualized Return</span>
        <h2>{kpis['average_return']:.2f}%</h2>
    </div>

    <div class="card">
        <span>Average Annualized Volatility</span>
        <h2>{kpis['average_volatility']:.2f}%</h2>
    </div>

</section>

<section class="grid">

    <div class="panel chart">
        {charts[0]}
    </div>

    <div class="panel chart">
        {charts[1]}
    </div>

    <div class="panel chart">
        {charts[2]}
    </div>

    <div class="panel chart">
        {charts[3]}
    </div>

    <div class="panel chart">
        {charts[4]}
    </div>

    <div class="panel chart">
        {charts[5]}
    </div>

</section>

<section class="panel chart">
    {charts[6]}
</section>

{ml_section_html}

<section class="panel insights">
    <h2>Automated Financial Insights</h2>
    <ul>{insight_html}</ul>
</section>

<section class="panel">
    <h2>Methodology & Data Notes</h2>
    <ul>
        <li>Annualized returns use CAGR.</li>
        <li>Annualized volatility uses 252 trading days.</li>
        <li>Sharpe ratio uses a 6% assumed annual risk-free rate.</li>
        <li>Beta is calculated against NIFTY 50.</li>
        <li>Historical drawdown is calculated from adjusted closing prices.</li>
        <li>TMPV historical metrics require caution because of the Tata Motors demerger.</li>
    </ul>
    <p class="note">
        FinSight is an educational financial analytics project.
        Historical performance does not predict future returns.
        This dashboard does not provide investment recommendations.
    </p>
</section>

</div>

</body>
</html>
"""

    DASHBOARD_FILE.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    DASHBOARD_FILE.write_text(
        dashboard_html,
        encoding="utf-8"
    )

    print(f"\nDashboard created: {DASHBOARD_FILE}")


def main():

    print("=" * 60)
    print("FINSIGHT - FINANCIAL INSIGHTS DASHBOARD")
    print("=" * 60)

    df, cumulative = load_data()

    print("\nBuilding financial dashboard...")

    build_dashboard(df, cumulative)

    print("\n" + "=" * 60)
    print("FINANCIAL DASHBOARD GENERATED SUCCESSFULLY.")
    print("=" * 60)


if __name__ == "__main__":
    main()
