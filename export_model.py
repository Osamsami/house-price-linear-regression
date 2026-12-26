"""Reproduce the complete-case fit and export plain linear parameters."""
import json
from pathlib import Path

import pandas as pd
from sklearn.linear_model import LinearRegression
from sklearn.model_selection import train_test_split


def fit():
    data = pd.read_csv("Data/Processed/processed_data.csv")
    train, test = train_test_split(data, test_size=0.2, random_state=42)
    x = train.drop(columns="SalePrice")
    model = LinearRegression().fit(x, train.SalePrice)
    params = {
        "bias": model.intercept_,
        "weights": dict(zip(x.columns, model.coef_)),
        "defaults": x.median().to_dict(),
        "bounds": {name: [float(x[name].min()), float(x[name].max())] for name in x}
    }
    print(len(train), len(test), model.score(test[x.columns], test.SalePrice))
    return params


if __name__ == "__main__":
    Path("app/linear.json").write_text(json.dumps(fit(), allow_nan=False) + "\n")
