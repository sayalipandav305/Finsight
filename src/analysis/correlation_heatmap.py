
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns

PROJECT_ROOT = Path(__file__).resolve().parents[2]

INPUT_FILE = (
    PROJECT_ROOT / "reports/outputs/monthly_return_correlation.csv"
)

OUTPUT_FILE = (
    PROJECT_ROOT /
    "reports/outputs/monthly_return_correlation_heatmap.png"
)

# Load correlation matrix
correlation = pd.read_csv(INPUT_FILE, index_col=0)

# Create heatmap
plt.figure(figsize=(15, 12))

sns.heatmap(
    correlation,
    annot=True,
    fmt=".2f",
    cmap="RdYlGn",
    center=0,
    vmin=-1,
    vmax=1,
    linewidths=0.5,
    square=True,
    annot_kws={"size": 7}
)

plt.title(
    "FinSight - Monthly Stock Return Correlation",
    fontsize=16,
    fontweight="bold",
    pad=20
)

plt.xticks(rotation=45, ha="right")
plt.yticks(rotation=0)

plt.tight_layout()

# Save visualization
plt.savefig(
    OUTPUT_FILE,
    dpi=300,
    bbox_inches="tight"
)

plt.show()

print("\nCorrelation heatmap saved successfully!")
print(f"Location: {OUTPUT_FILE}")
