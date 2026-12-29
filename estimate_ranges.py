"""Refresh the empirical error ranges after retraining the final model."""
import json
from pathlib import Path

import pandas as pd
from sklearn.model_selection import GroupKFold, cross_val_predict

from predict import pipeline


def calculate_ranges():
    root = Path(__file__).resolve().parent
    raw = pd.read_csv(root / "dataset/data_viz1.csv").drop_duplicates().reset_index(drop=True)
    rows = pd.read_csv(root / "dataset/model_data.csv")
    prices = rows.pop("price")
    assert raw["price"].equals(prices)
    groups = raw["society"].where(raw["society"] != "independent", "independent " + raw["sector"])
    predictions = cross_val_predict(pipeline, rows, prices, groups=groups, cv=GroupKFold(5))

    # The central 80% of listing-to-prediction ratios, separately for flats and houses.
    ratios = prices / predictions
    ranges = {}
    for kind, values in ratios.groupby(rows["property_type"]):
        ranges[kind] = values.quantile([0.10, 0.90]).tolist()
    (root / "models/ranges.json").write_text(json.dumps(ranges, indent=2) + "\n")


if __name__ == "__main__":
    calculate_ranges()
