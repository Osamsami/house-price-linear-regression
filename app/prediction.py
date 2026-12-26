"""Shared, offline prediction path for the API and Streamlit."""
import json
from math import fsum, isfinite
from pathlib import Path

MODEL = Path(__file__).with_name("linear.json")
REQUIRED = ("LotArea", "OverallQual", "YearBuilt")


class InvalidInput(ValueError):
    pass


def parameters():
    try:
        params = json.loads(MODEL.read_text())
        fields = set(params["weights"])
        if (len(fields) != 37 or not set(REQUIRED).issubset(fields)
                or "Id" not in fields or fields != set(params["defaults"])
                or fields != set(params["bounds"]) or not isfinite(params["bias"])):
            raise ValueError
        for key in fields:
            lo, hi = params["bounds"][key]
            if not all(map(isfinite, (lo, hi, params["weights"][key]))) or not (
                    lo <= params["defaults"][key] <= hi):
                raise ValueError
        return params
    except (OSError, ValueError, KeyError, TypeError, OverflowError) as exc:
        raise RuntimeError("Model unavailable") from exc


def estimate(values):
    p = parameters()
    bounds = p["bounds"]
    if "Id" in values or set(values).difference(bounds):
        raise InvalidInput("Unknown or reserved feature")
    for name in REQUIRED:
        if name not in values:
            raise InvalidInput(f"{name} is required")
    for name, value in values.items():
        lo, hi = bounds[name]
        if type(value) not in (int, float) or not lo <= value <= hi or value % 1:
            raise InvalidInput(f"{name} must be a whole number from {lo:g} to {hi:g}")
    row = {**p["defaults"], **values}
    price = p["bias"] + fsum(row[k] * w for k, w in p["weights"].items())
    if not isfinite(price) or price <= 0:
        raise InvalidInput("This combination produced no usable estimate")
    return round(price, 2)
