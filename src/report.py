"""Print the main KPIs and draw an overview chart from the SQLite database."""
import sqlite3
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]


def main():
    con = sqlite3.connect(ROOT / "data" / "sales.db")
    q = lambda sql: pd.read_sql(sql, con)
    outlets = q("SELECT * FROM v_outlet_kpis ORDER BY revenue DESC")
    monthly = q("SELECT * FROM v_monthly_revenue")
    turnover = q("SELECT * FROM v_inventory_turnover ORDER BY turnover DESC")
    hours = q("SELECT hour, COUNT(DISTINCT order_id) AS orders FROM fact_sales GROUP BY hour")
    con.close()
    for title, df in (("Outlets", outlets), ("Monthly revenue", monthly), ("Inventory turnover", turnover)):
        print(f"\n{title}\n{df.to_string(index=False)}")

    fig, ax = plt.subplots(2, 2, figsize=(12, 7.5))
    blue = "#2f6f9f"
    ax[0, 0].plot(monthly["month"], monthly["revenue"] / 1000, marker="o", color=blue)
    ax[0, 0].set(title="Revenue by month (thousand EUR)", ylim=(0, None), xticks=range(1, 13))
    ax[0, 1].barh(outlets["outlet"][::-1], outlets["revenue"][::-1] / 1000, color=blue)
    ax[0, 1].set_title("Revenue by outlet (thousand EUR)")
    ax[1, 0].bar(hours["hour"], hours["orders"], color=blue)
    ax[1, 0].set(title="Orders by hour of day", xticks=hours["hour"])
    ax[1, 1].barh(turnover["product"][::-1], turnover["turnover"][::-1], color=blue)
    ax[1, 1].set_title("Inventory turnover by product (times per year)")
    for a in ax.flat:
        a.spines[["top", "right"]].set_visible(False)
    fig.suptitle("Döner sales overview 2025 (synthetic data)")
    fig.tight_layout()
    fig.savefig(ROOT / "docs" / "overview.png", dpi=130)


if __name__ == "__main__":
    main()
