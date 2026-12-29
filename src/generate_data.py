"""Create synthetic till and stock exports for five invented döner outlets.

The files contain typical export problems on purpose (duplicate lines, mixed
outlet spellings, missing payment types, negative quantities), so the ETL step
has something real to clean.
"""
from pathlib import Path

import numpy as np
import pandas as pd

RAW = Path(__file__).resolve().parents[1] / "data" / "raw"

OUTLETS = [
    # id, name, city, demand factor
    (1, "Mitte", "Stuttgart", 1.30),
    (2, "Bahnhof", "Stuttgart", 1.55),
    (3, "Marktplatz", "Esslingen", 0.90),
    (4, "Campus", "Ludwigsburg", 1.00),
    (5, "Altstadt", "Heilbronn", 0.75),
]
PRODUCTS = [
    # id, name, category, price EUR, cost EUR, popularity
    (1, "Döner im Brot", "Main", 7.50, 3.10, 30),
    (2, "Dürüm", "Main", 8.50, 3.40, 20),
    (3, "Döner Teller", "Main", 12.50, 5.20, 8),
    (4, "Lahmacun", "Main", 6.50, 2.30, 7),
    (5, "Falafel Wrap", "Vegetarian", 7.00, 2.40, 9),
    (6, "Halloumi im Brot", "Vegetarian", 7.50, 3.00, 6),
    (7, "Pommes", "Side", 3.80, 0.90, 14),
    (8, "Baklava", "Dessert", 3.50, 1.20, 4),
    (9, "Ayran", "Drink", 2.20, 0.60, 13),
    (10, "Cola 0,33l", "Drink", 2.80, 0.80, 14),
]
WEEKDAY = [0.90, 0.92, 0.98, 1.05, 1.30, 1.25, 0.80]
HOURS = np.arange(11, 23)
HOUR_P = np.array([5, 14, 13, 6, 4, 5, 9, 13, 12, 9, 6, 4], dtype=float)
HOUR_P /= HOUR_P.sum()


def make_sales(rng, start="2025-01-01", end="2025-12-31", base_orders=28):
    popularity = np.array([p[5] for p in PRODUCTS], dtype=float)
    popularity /= popularity.sum()
    rows, order_id = [], 0
    for day in pd.date_range(start, end):
        season = 1 + 0.12 * np.sin(2 * np.pi * (day.dayofyear - 100) / 365)
        for outlet_id, name, _, factor in OUTLETS:
            n = rng.poisson(base_orders * factor * WEEKDAY[day.weekday()] * season)
            for hour in rng.choice(HOURS, size=n, p=HOUR_P):
                order_id += 1
                stamp = day + pd.Timedelta(hours=int(hour), minutes=int(rng.integers(60)))
                pay = rng.choice(["Card", "Cash"], p=[0.62, 0.38])
                k = rng.choice([1, 2, 3], p=[0.5, 0.35, 0.15])
                for i in rng.choice(len(PRODUCTS), size=k, replace=False, p=popularity):
                    qty = int(rng.choice([1, 2, 3], p=[0.82, 0.14, 0.04]))
                    rows.append((order_id, stamp, name, PRODUCTS[i][0], qty, PRODUCTS[i][3], pay))
    return pd.DataFrame(rows, columns=["order_id", "order_time", "outlet", "product_id",
                                       "quantity", "unit_price", "payment_type"])


def add_export_problems(sales, rng):
    out = sales.copy()
    pick = lambda share: rng.choice(out.index, size=int(len(out) * share), replace=False)
    idx = pick(0.05)
    out.loc[idx, "outlet"] = " " + out.loc[idx, "outlet"].str.upper()
    out.loc[pick(0.01), "payment_type"] = None
    idx = pick(0.002)
    out.loc[idx, "quantity"] = -out.loc[idx, "quantity"]
    return pd.concat([out, out.loc[pick(0.01)]]).sample(frac=1, random_state=1)


def make_inventory(sales, rng):
    """Month-end stock per outlet and product, tied loosely to units sold."""
    month = sales["order_time"].dt.to_period("M")
    sold = sales.groupby([month, "outlet", "product_id"])["quantity"].sum().reset_index()
    sold["stock_units"] = (sold["quantity"] * rng.uniform(0.08, 0.35, len(sold))).round().astype(int) + 1
    sold["month_end"] = sold["order_time"].dt.to_timestamp(how="end").dt.date
    return sold[["month_end", "outlet", "product_id", "stock_units"]]


def main(seed=42):
    rng = np.random.default_rng(seed)
    RAW.mkdir(parents=True, exist_ok=True)
    sales = make_sales(rng)
    make_inventory(sales, rng).to_csv(RAW / "inventory.csv", index=False)
    add_export_problems(sales, rng).to_csv(RAW / "sales.csv", index=False)
    pd.DataFrame([o[:3] for o in OUTLETS], columns=["outlet_id", "outlet", "city"]).to_csv(
        RAW / "outlets.csv", index=False)
    pd.DataFrame([p[:5] for p in PRODUCTS],
                 columns=["product_id", "product", "category", "list_price", "unit_cost"]).to_csv(
        RAW / "products.csv", index=False)
    print(f"Raw files written to {RAW}")


if __name__ == "__main__":
    main()
