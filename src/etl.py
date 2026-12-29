"""Extract the raw CSV files, clean them and load a star schema into SQLite."""
import sqlite3
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW, DB, EXPORT = ROOT / "data" / "raw", ROOT / "data" / "sales.db", ROOT / "data" / "export"


def clean_sales(raw, outlets, products):
    """Return (clean rows, rejected rows with a reason)."""
    df = raw.drop_duplicates().copy()
    df["outlet"] = df["outlet"].str.strip().str.title()
    df["payment_type"] = df["payment_type"].fillna("Unknown")
    df["order_time"] = pd.to_datetime(df["order_time"], errors="coerce")

    reason = pd.Series("", index=df.index)
    reason[~df["product_id"].isin(products["product_id"])] = "unknown product"
    reason[~df["outlet"].isin(outlets["outlet"])] = "unknown outlet"
    reason[df["order_time"].isna()] = "invalid time"
    reason[df["quantity"] <= 0] = "quantity not positive"
    bad = reason != ""
    return df[~bad], df[bad].assign(reason=reason[bad])


def build_dim_date(times):
    days = pd.date_range(times.min().normalize(), times.max().normalize())
    return pd.DataFrame({
        "date_key": days.strftime("%Y%m%d").astype(int), "date": days.strftime("%Y-%m-%d"),
        "year": days.year, "month": days.month, "month_name": days.strftime("%b"),
        "weekday": days.day_name(), "is_weekend": (days.weekday >= 5).astype(int)})


def run(raw_dir=RAW, db_path=DB, export_dir=EXPORT):
    raw = {n: pd.read_csv(Path(raw_dir) / f"{n}.csv")
           for n in ("sales", "outlets", "products", "inventory")}
    clean, rejected = clean_sales(raw["sales"], raw["outlets"], raw["products"])
    ids = raw["outlets"].set_index("outlet")["outlet_id"]

    fact = clean.assign(
        date_key=clean["order_time"].dt.strftime("%Y%m%d").astype(int),
        hour=clean["order_time"].dt.hour,
        outlet_id=clean["outlet"].map(ids),
        revenue=(clean["quantity"] * clean["unit_price"]).round(2),
    )[["order_id", "date_key", "hour", "outlet_id", "product_id",
       "quantity", "unit_price", "revenue", "payment_type"]]
    inv = raw["inventory"]
    stock = inv.assign(date_key=pd.to_datetime(inv["month_end"]).dt.strftime("%Y%m%d").astype(int),
                       outlet_id=inv["outlet"].map(ids))[
        ["date_key", "outlet_id", "product_id", "stock_units"]]
    tables = {"dim_date": build_dim_date(clean["order_time"]), "dim_outlet": raw["outlets"],
              "dim_product": raw["products"], "fact_sales": fact, "fact_inventory": stock}

    Path(db_path).unlink(missing_ok=True)
    Path(export_dir).mkdir(parents=True, exist_ok=True)
    con = sqlite3.connect(db_path)
    try:
        con.execute("PRAGMA foreign_keys = ON")
        con.executescript((ROOT / "sql" / "schema.sql").read_text(encoding="utf-8"))
        for name, df in tables.items():
            df.to_sql(name, con, if_exists="append", index=False)
            df.to_csv(Path(export_dir) / f"{name}.csv", index=False)
        con.executescript((ROOT / "sql" / "views.sql").read_text(encoding="utf-8"))
        con.commit()
    finally:
        con.close()
    rejected.to_csv(Path(export_dir) / "rejected_rows.csv", index=False)
    return {"raw": len(raw["sales"]), "loaded": len(fact), "rejected": len(rejected),
            "duplicates": len(raw["sales"]) - len(fact) - len(rejected)}


if __name__ == "__main__":
    print(run())
