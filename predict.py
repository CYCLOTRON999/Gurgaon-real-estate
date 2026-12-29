"""Predict a Gurgaon listing price in crore from the ten form fields."""

from pathlib import Path

import joblib
import pandas as pd


model_dir = Path(__file__).resolve().parent / "models"
pipeline = joblib.load(model_dir / "pipeline.pkl")
input_options = joblib.load(model_dir / "input_options.pkl")


def predict_price(details):
    """Validate a single property and return its estimated price in crore."""
    if set(details) != set(input_options):
        raise ValueError(f"Expected these fields: {list(input_options)}")

    for name, choices in input_options.items():
        value = details[name]
        if name == "built_up_area":
            if not isinstance(value, (int, float)) or not choices["min"] <= value <= choices["max"]:
                raise ValueError(f"Enter an area between {choices['min']} and {choices['max']} sq ft.")
        elif value not in choices:
            raise ValueError(f"Unsupported value for {name}: {value!r}")

    row = pd.DataFrame([details], columns=pipeline.feature_names_in_)
    return float(pipeline.predict(row)[0])


if __name__ == "__main__":
    example = {
        "property_type": "flat",
        "sector": "sector 69",
        "built_up_area": 1600,
        "bedRoom": 3,
        "bathroom": 2,
        "balcony": "2",
        "agePossession": "Relatively New",
        "floor_category": "mid rise",
        "servant room": 0,
        "store room": 0,
    }
    print(f"Estimated price ₹{predict_price(example):.2f} crore")
