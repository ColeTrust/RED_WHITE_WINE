import os
import pandas as pd

DATA_PATH = os.path.join(os.path.dirname(__file__), "data", "wine_combined_clean.csv")

COLOR_MAP = {"red": "#7B2D3E", "white": "#D9C36A"}
QUALITY_ORDER = ["Low (3-4)", "Medium (5-6)", "High (7-9)"]

NUMERIC_COLS = [
    "fixed_acidity", "volatile_acidity", "citric_acid", "residual_sugar",
    "chlorides", "free_sulfur_dioxide", "total_sulfur_dioxide", "density",
    "ph", "sulphates", "alcohol", "quality", "total_acidity", "free_so2_ratio",
]

PRETTY_NAMES = {
    "fixed_acidity": "Fixed Acidity",
    "volatile_acidity": "Volatile Acidity",
    "citric_acid": "Citric Acid",
    "residual_sugar": "Residual Sugar",
    "chlorides": "Chlorides",
    "free_sulfur_dioxide": "Free Sulfur Dioxide",
    "total_sulfur_dioxide": "Total Sulfur Dioxide",
    "density": "Density",
    "ph": "pH",
    "sulphates": "Sulphates",
    "alcohol": "Alcohol (%)",
    "quality": "Quality Score",
    "total_acidity": "Total Acidity",
    "free_so2_ratio": "Free SO2 Ratio",
}


def load_wine_data():
    df = pd.read_csv(DATA_PATH)
    df["quality_label"] = pd.Categorical(df["quality_label"], categories=QUALITY_ORDER, ordered=True)
    return df


def pretty(col):
    return PRETTY_NAMES.get(col, col.replace("_", " ").title())
