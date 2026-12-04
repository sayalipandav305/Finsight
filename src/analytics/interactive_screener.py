
from pathlib import Path
import json

import pandas as pd


# ============================================================
# FINSIGHT - INTERACTIVE STOCK SCREENER
# ============================================================

BASE_DIR = Path(__file__).resolve().parents[2]

INPUT_FILE = (
    BASE_DIR / "reports" / "outputs"
    / "stock_screening_results.csv"
)

OUTPUT_FILE = (
    BASE_DIR / "reports" / "outputs"
    / "interactive_stock_screener.html"
)

BENCHMARK = "^NSEI"


def load_data():
    """Load and validate stock screening results."""

    if not INPUT_FILE.exists():
        raise FileNotFoundError(
            f"Screening results not found: {INPUT_FILE}"
        )

    df = pd.read_csv(INPUT_FILE)

    required_columns = [
        "Ticker",
        "Annualized_Return_Pct",
        "Annualized_Volatility",
        "Sharpe_Ratio",
        "Maximum_Drawdown",
        "Beta",
        "Screening_Category",
    ]

    missing = [
        col for col in required_columns
        if col not in df.columns
    ]

    if missing:
        raise ValueError(
            f"Missing required columns: {missing}"
        )

    # Exclude NIFTY 50 from individual stock screening.
    df = df[df["Ticker"] != BENCHMARK].copy()

    # Ensure numeric fields are valid.
    numeric_columns = [
        "Annualized_Return_Pct",
        "Annualized_Volatility",
        "Sharpe_Ratio",
        "Maximum_Drawdown",
        "Beta",
    ]

    for column in numeric_columns:
        df[column] = pd.to_numeric(
            df[column],
            errors="coerce"
        )

    df = df.dropna(
        subset=[
            "Annualized_Return_Pct",
            "Annualized_Volatility",
            "Sharpe_Ratio",
            "Maximum_Drawdown",
        ]
    )

    if df.empty:
        raise ValueError("No valid stock records available.")

    print("Stock screening data loaded.")
    print(f"Individual stocks: {len(df)}")

    return df


def generate_html(df):
    """Generate a standalone interactive HTML screener."""

    records = (
        df.astype(object)
        .where(pd.notna(df), None)
        .to_dict(orient="records")
    )

    data_json = json.dumps(records, allow_nan=False)

    html_template = r"""
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">

<title>FinSight | Interactive Stock Screener</title>

<style>
* {
    box-sizing: border-box;
}

body {
    margin: 0;
    padding: 30px;
    background: #f4f6fa;
    color: #172033;
    font-family: -apple-system, BlinkMacSystemFont,
                 "Segoe UI", sans-serif;
}

.container {
    max-width: 1450px;
    margin: auto;
}

.header {
    background: #14213d;
    color: white;
    padding: 30px;
    border-radius: 14px;
    margin-bottom: 24px;
}

.header h1 {
    margin: 0 0 8px;
    font-size: 30px;
}

.header p {
    color: #cbd5e1;
    margin: 0;
}

.metrics {
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    gap: 16px;
    margin-bottom: 24px;
}

.metric-card, .panel {
    background: white;
    border-radius: 12px;
    padding: 22px;
    box-shadow: 0 2px 10px rgba(0,0,0,0.04);
}

.metric-card span {
    color: #64748b;
    font-size: 13px;
}

.metric-card h2 {
    margin: 10px 0 0;
    font-size: 27px;
}

.panel {
    margin-bottom: 24px;
}

.panel h2 {
    margin-top: 0;
    font-size: 19px;
}

.filters {
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    gap: 18px;
}

.filter label {
    display: block;
    margin-bottom: 7px;
    font-size: 13px;
    font-weight: 600;
}

.filter input, .filter select {
    width: 100%;
    padding: 11px;
    border: 1px solid #dbe2ea;
    border-radius: 7px;
    background: white;
    font-size: 14px;
}

.actions {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-top: 20px;
    gap: 12px;
}

button {
    background: #2563eb;
    color: white;
    border: none;
    border-radius: 7px;
    padding: 11px 18px;
    cursor: pointer;
    font-weight: 600;
}

button.secondary {
    background: #e8edf5;
    color: #172033;
}

button:hover {
    opacity: 0.88;
}

.table-wrap {
    overflow-x: auto;
}

table {
    width: 100%;
    border-collapse: collapse;
    min-width: 1050px;
}

th, td {
    text-align: left;
    padding: 14px 12px;
    border-bottom: 1px solid #edf0f4;
    font-size: 13px;
}

th {
    color: #64748b;
    background: #f8fafc;
    font-weight: 700;
}

tbody tr:hover {
    background: #f8fafc;
}

.ticker {
    font-weight: 700;
    color: #1d4ed8;
}

.category {
    display: inline-block;
    padding: 5px 8px;
    margin: 2px;
    background: #eaf0ff;
    color: #254a9b;
    border-radius: 5px;
    font-size: 11px;
}

.positive {
    color: #15803d;
    font-weight: 600;
}

.negative {
    color: #dc2626;
    font-weight: 600;
}

#resultCount {
    color: #64748b;
    font-size: 14px;
}

.footer {
    text-align: center;
    color: #64748b;
    font-size: 12px;
    padding: 15px;
}

@media(max-width: 800px) {
    body {
        padding: 14px;
    }

    .metrics, .filters {
        grid-template-columns: 1fr;
    }
}
</style>
</head>

<body>

<div class="container">

    <header class="header">
        <h1>FinSight Stock Screener</h1>
        <p>
            Interactive Indian equity screening using
            historical performance and risk metrics.
        </p>
    </header>

    <section class="metrics">

        <div class="metric-card">
            <span>Stocks Available</span>
            <h2 id="totalStocks">0</h2>
        </div>

        <div class="metric-card">
            <span>Matching Stocks</span>
            <h2 id="matchingStocks">0</h2>
        </div>

        <div class="metric-card">
            <span>Average Sharpe Ratio</span>
            <h2 id="averageSharpe">--</h2>
        </div>

    </section>

    <section class="panel">

        <h2>Screening Filters</h2>

        <div class="filters">

            <div class="filter">
                <label for="category">Screening Category</label>
                <select id="category">
                    <option value="All">All Categories</option>
                </select>
            </div>

            <div class="filter">
                <label for="minSharpe">Minimum Sharpe Ratio</label>
                <input id="minSharpe"
                       type="number"
                       step="0.1"
                       value="-1">
            </div>

            <div class="filter">
                <label for="minReturn">Minimum Annualized Return (%)</label>
                <input id="minReturn"
                       type="number"
                       step="1"
                       value="-100">
            </div>

            <div class="filter">
                <label for="maxVolatility">Maximum Volatility (%)</label>
                <input id="maxVolatility"
                       type="number"
                       step="1"
                       value="100">
            </div>

            <div class="filter">
                <label for="minDrawdown">
                    Minimum Acceptable Drawdown (%)
                </label>
                <input id="minDrawdown"
                       type="number"
                       step="1"
                       value="-100">
            </div>

            <div class="filter">
                <label for="minBeta">Minimum Beta</label>
                <input id="minBeta"
                       type="number"
                       step="0.1"
                       value="0">
            </div>

            <div class="filter">
                <label for="maxBeta">Maximum Beta</label>
                <input id="maxBeta"
                       type="number"
                       step="0.1"
                       value="3">
            </div>

        </div>

        <div class="actions">
            <span id="resultCount">Showing all stocks</span>

            <div>
                <button class="secondary"
                        onclick="resetFilters()">
                    Reset Filters
                </button>

                <button onclick="downloadCSV()">
                    Export CSV
                </button>
            </div>
        </div>

    </section>

    <section class="panel">

        <h2>Screening Results</h2>

        <div class="table-wrap">
            <table>

                <thead>
                    <tr>
                        <th>Stock</th>
                        <th>Annualized Return</th>
                        <th>Volatility</th>
                        <th>Sharpe Ratio</th>
                        <th>Maximum Drawdown</th>
                        <th>Beta</th>
                        <th>Classification</th>
                    </tr>
                </thead>

                <tbody id="stockTable"></tbody>

            </table>
        </div>

    </section>

    <div class="footer">
        FinSight Financial Analytics Project |
        Historical analysis, not investment advice.
    </div>

</div>

<script>

const stockData = __DATA__;

let filteredStocks = [...stockData];

const filterIds = [
    "category",
    "minSharpe",
    "minReturn",
    "maxVolatility",
    "minDrawdown",
    "minBeta",
    "maxBeta"
];


function populateCategories() {

    const categories = new Set();

    stockData.forEach(stock => {
        (stock.Screening_Category || "")
            .split(",")
            .forEach(category => {
                if (category.trim()) {
                    categories.add(category.trim());
                }
            });
    });

    const select = document.getElementById("category");

    [...categories].sort().forEach(category => {

        const option = document.createElement("option");

        option.value = category;
        option.textContent = category;

        select.appendChild(option);

    });
}


function renderTable(data) {

    const table = document.getElementById("stockTable");

    table.innerHTML = "";

    data.forEach(stock => {

        const row = document.createElement("tr");

        const cells = [
            stock.Ticker,
            formatPercent(stock.Annualized_Return_Pct),
            formatPercent(stock.Annualized_Volatility * 100),
            formatNumber(stock.Sharpe_Ratio),
            formatPercent(stock.Maximum_Drawdown * 100),
            formatNumber(stock.Beta),
            stock.Screening_Category
        ];

        cells.forEach((value, index) => {

            const cell = document.createElement("td");

            if (index === 0) {
                cell.className = "ticker";
            }

            if (index === 1) {
                cell.className =
                    stock.Annualized_Return_Pct >= 0
                    ? "positive" : "negative";
            }

            if (index === 6) {

                (String(value || "").split(",")).forEach(item => {

                    const tag = document.createElement("span");

                    tag.className = "category";
                    tag.textContent = item.trim();

                    cell.appendChild(tag);

                });

            } else {

                cell.textContent = value;

            }

            row.appendChild(cell);

        });

        table.appendChild(row);

    });

    updateSummary(data);

}


function formatPercent(value) {

    return value === null || !Number.isFinite(Number(value))
        ? "N/A"
        : Number(value).toFixed(2) + "%";

}


function formatNumber(value) {

    return value === null || !Number.isFinite(Number(value))
        ? "N/A"
        : Number(value).toFixed(3);

}


function updateSummary(data) {

    document.getElementById("totalStocks").textContent =
        stockData.length;

    document.getElementById("matchingStocks").textContent =
        data.length;

    const validSharpes = data
        .map(stock => Number(stock.Sharpe_Ratio))
        .filter(Number.isFinite);

    const average = validSharpes.length
        ? validSharpes.reduce((a, b) => a + b, 0)
          / validSharpes.length
        : null;

    document.getElementById("averageSharpe").textContent =
        average === null ? "--" : average.toFixed(3);

    document.getElementById("resultCount").textContent =
        `Showing ${data.length} of ${stockData.length} stocks`;

}


function applyFilters() {

    const category =
        document.getElementById("category").value;

    const minSharpe =
        Number(document.getElementById("minSharpe").value);

    const minReturn =
        Number(document.getElementById("minReturn").value);

    const maxVolatility =
        Number(document.getElementById("maxVolatility").value);

    const minDrawdown =
        Number(document.getElementById("minDrawdown").value);

    const minBeta =
        Number(document.getElementById("minBeta").value);

    const maxBeta =
        Number(document.getElementById("maxBeta").value);

    filteredStocks = stockData.filter(stock => {

        const categories =
            (stock.Screening_Category || "")
            .split(",")
            .map(item => item.trim());

        const beta = Number(stock.Beta);

        const betaMatches =
            Number.isFinite(beta) &&
            beta >= minBeta &&
            beta <= maxBeta;

        const categoryMatches =
            category === "All" ||
            categories.includes(category);

        return (
            categoryMatches &&
            Number(stock.Sharpe_Ratio) >= minSharpe &&
            Number(stock.Annualized_Return_Pct) >= minReturn &&
            Number(stock.Annualized_Volatility) * 100
                <= maxVolatility &&
            Number(stock.Maximum_Drawdown) * 100
                >= minDrawdown &&
            betaMatches
        );

    });

    filteredStocks.sort(
        (a, b) => b.Sharpe_Ratio - a.Sharpe_Ratio
    );

    renderTable(filteredStocks);

}


function resetFilters() {

    document.getElementById("category").value = "All";
    document.getElementById("minSharpe").value = -1;
    document.getElementById("minReturn").value = -100;
    document.getElementById("maxVolatility").value = 100;
    document.getElementById("minDrawdown").value = -100;
    document.getElementById("minBeta").value = 0;
    document.getElementById("maxBeta").value = 3;

    applyFilters();

}


function downloadCSV() {

    const headers = [
        "Ticker",
        "Annualized_Return_Pct",
        "Annualized_Volatility",
        "Sharpe_Ratio",
        "Maximum_Drawdown",
        "Beta",
        "Screening_Category"
    ];

    const rows = filteredStocks.map(stock =>
        headers.map(header => {

            const value = stock[header] ?? "";

            return `"${String(value).replace(/"/g, '""')}"`;

        }).join(",")
    );

    const csv = [
        headers.join(","),
        ...rows
    ].join("\n");

    const blob = new Blob(
        [csv],
        { type: "text/csv;charset=utf-8;" }
    );

    const url = URL.createObjectURL(blob);

    const link = document.createElement("a");

    link.href = url;
    link.download = "finsight_filtered_stocks.csv";

    link.click();

    URL.revokeObjectURL(url);

}


filterIds.forEach(id => {

    document.getElementById(id).addEventListener(
        "input",
        applyFilters
    );

    document.getElementById(id).addEventListener(
        "change",
        applyFilters
    );

});


populateCategories();
applyFilters();

</script>

</body>
</html>
"""

    html_content = html_template.replace(
        "__DATA__",
        data_json
    )

    OUTPUT_FILE.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    OUTPUT_FILE.write_text(
        html_content,
        encoding="utf-8"
    )

    print(f"Interactive screener saved: {OUTPUT_FILE}")


def main():

    print("=" * 60)
    print("FINSIGHT - INTERACTIVE STOCK SCREENER")
    print("=" * 60)

    df = load_data()

    print("\nGenerating interactive dashboard...")

    generate_html(df)

    print("\n" + "=" * 60)
    print("INTERACTIVE SCREENER GENERATED SUCCESSFULLY.")
    print("=" * 60)


if __name__ == "__main__":
    main()
