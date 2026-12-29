# Döner Kebap Sales Management System

Sales analytics for a döner business with five outlets: a Python ETL pipeline, a SQL star schema and DAX measures for Power BI. It answers three questions: which outlets earn the most, when the rush hours are, and how fast stock turns over.

![Overview of revenue, outlets, rush hours and stock turnover](docs/overview.png)

> Personal project, first built in May 2026. The original files were lost with an old laptop. This is a December 2026 rebuild, made with AI assistance (Claude). The outlets and all figures are synthetic.

## How it works

1. `src/generate_data.py` creates one year of till and stock exports, including typical export problems.
2. `src/etl.py` removes duplicates, fixes outlet names, sorts out invalid rows with a reason and loads SQLite.
3. `sql/views.sql` calculates outlet KPIs, monthly growth and inventory turnover.
4. `src/report.py` prints the KPIs and draws the chart above.
5. `powerbi/` holds the DAX measures and the steps to build the report.

With the default data, 96,335 raw lines become 95,192 clean ones: 953 duplicates and 190 invalid rows are removed.

## Run it

```bash
pip install -r requirements.txt
python src/generate_data.py
python src/etl.py
python src/report.py
python -m pytest
```

## Data model

`fact_sales` (one row per order line) and `fact_inventory` (month-end stock) share `dim_date`, `dim_outlet` and `dim_product`.

## Limits

- The data is random, so the results say nothing about a real business.
- The Power BI file itself is not included yet, only the measures and setup steps.
