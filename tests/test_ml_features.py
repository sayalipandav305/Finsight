import pandas as pd
import pytest

from src.features import ml_features


def test_build_ml_dataset(tmp_path, monkeypatch):
    rows = []

    for ticker in ["^NSEI"] + [f"STOCK{i}" for i in range(15)]:
        for month in pd.date_range("2022-01-01", "2026-12-01", freq="MS"):
            rows.append({
                "Date": month + pd.Timedelta(days=27),
                "Ticker": ticker,
                "Adj Close": 100 + len(rows) * 0.01,
            })

    input_file = tmp_path / "input.csv"
    output_file = tmp_path / "output" / "features.csv"

    pd.DataFrame(rows).to_csv(input_file, index=False)

    monkeypatch.setattr(ml_features, "INPUT_FILE", input_file)
    monkeypatch.setattr(ml_features, "OUTPUT_FILE", output_file)

    ml_features.build_ml_dataset()

    result = pd.read_csv(output_file)

    assert output_file.exists()
    assert result["Ticker"].nunique() == 15
    assert not result.duplicated(["Month", "Ticker"]).any()
    assert result.notnull().all().all()
    assert "Target_Return" in result.columns


def test_missing_required_column(tmp_path, monkeypatch):
    input_file = tmp_path / "invalid.csv"
    pd.DataFrame({
        "Date": ["2024-01-01"],
        "Ticker": ["A"],
    }).to_csv(input_file, index=False)

    monkeypatch.setattr(ml_features, "INPUT_FILE", input_file)

    with pytest.raises(ValueError, match="Missing required columns"):
        ml_features.build_ml_dataset()
