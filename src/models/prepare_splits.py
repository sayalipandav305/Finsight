import pandas as pd
from pathlib import Path


# --------------------------------------------------
# FINSIGHT - CHRONOLOGICAL DATA SPLITTING
# --------------------------------------------------

INPUT_FILE = Path("data/processed/ml_features.csv")
OUTPUT_DIR = Path("data/processed/ml_splits")


def prepare_splits():

    print("=" * 60)
    print("FINSIGHT - CHRONOLOGICAL DATA SPLITTING")
    print("=" * 60)

    # 1. Load ML dataset
    df = pd.read_csv(INPUT_FILE)

    df["Month"] = pd.to_datetime(df["Month"])

    df = df.sort_values(
        ["Month", "Ticker"]
    ).reset_index(drop=True)

    # 2. Identify unique months
    months = sorted(df["Month"].unique())

    total_months = len(months)

    # 3. Calculate split sizes
    train_months = round(total_months * 0.70)
    validation_months = round(total_months * 0.15)

    # Remaining months go to testing
    test_months = (
        total_months
        - train_months
        - validation_months
    )

    # 4. Establish chronological boundaries
    train_end = months[train_months - 1]
    validation_end = months[
        train_months + validation_months - 1
    ]

    train = df[df["Month"] <= train_end].copy()

    validation = df[
        (df["Month"] > train_end)
        & (df["Month"] <= validation_end)
    ].copy()

    test = df[
        df["Month"] > validation_end
    ].copy()

    # 5. Verify no month overlap
    train_set = set(train["Month"])
    validation_set = set(validation["Month"])
    test_set = set(test["Month"])

    assert train_set.isdisjoint(validation_set)
    assert train_set.isdisjoint(test_set)
    assert validation_set.isdisjoint(test_set)

    # 6. Verify chronological order
    assert max(train_set) < min(validation_set)
    assert max(validation_set) < min(test_set)

    # 7. Verify 15 stocks per month
    for name, split in [
        ("Train", train),
        ("Validation", validation),
        ("Test", test)
    ]:
        counts = split.groupby("Month")["Ticker"].nunique()

        assert (counts == 15).all(), (
            f"{name} split has incomplete stock coverage."
        )

    # 8. Save datasets
    OUTPUT_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    train.to_csv(
        OUTPUT_DIR / "train.csv",
        index=False
    )

    validation.to_csv(
        OUTPUT_DIR / "validation.csv",
        index=False
    )

    test.to_csv(
        OUTPUT_DIR / "test.csv",
        index=False
    )

    # 9. Display results
    print("\nSPLIT SUMMARY")
    print("-" * 60)

    for name, split in [
        ("TRAIN", train),
        ("VALIDATION", validation),
        ("TEST", test)
    ]:

        print(f"\n{name}")

        print("Rows:", len(split))
        print("Months:", split["Month"].nunique())
        print("Stocks:", split["Ticker"].nunique())

        print(
            "Period:",
            split["Month"].min().date(),
            "to",
            split["Month"].max().date()
        )

    print("\nTOTAL ROWS:", len(train) + len(validation) + len(test))

    print("\nOVERLAP CHECK")
    print("Train / Validation:", len(train_set & validation_set))
    print("Train / Test:", len(train_set & test_set))
    print("Validation / Test:", len(validation_set & test_set))

    print("\nSaved datasets to:", OUTPUT_DIR)

    print("\n" + "=" * 60)
    print("CHRONOLOGICAL SPLITTING COMPLETED")
    print("=" * 60)


if __name__ == "__main__":
    prepare_splits()
