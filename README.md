# Döner Kebap Sales Management System

**When and where does a döner chain earn its money?**

Sales analytics for a döner business with five outlets: a Python ETL pipeline, a SQL star schema and DAX measures for Power BI. It answers three questions: which outlets earn the most, when the rush hours are, and how fast stock turns over.

![Overview of revenue, outlets, rush hours and stock turnover](docs/overview.png)

> Personal project. The Power BI report in `original-report/` is from April 2026. The Python and SQL pipeline was added in December 2026, with AI assistance (Claude). The outlets and all figures are synthetic.

## The Power BI report

![Power BI report with peak hours, best sellers, customer types and monthly revenue](docs/original-report.png)

[`original-report/doner-kebap.pbix`](original-report/doner-kebap.pbix) covers 9,956 orders from four Stuttgart outlets between January 2023 and June 2024, about €82,400 in revenue. It shows:

- **Rush hours:** 12 to 2 p.m. and 6 to 8 p.m.
- **Best seller:** Döner Classic, about 30% of revenue
- **Customers:** regulars bring in 39% of revenue, students 24%

The monthly chart adds up both years. January to June is in the data twice, so the drop after June is not a real decline.

## The pipeline

The pipeline is a separate, larger example with five outlets and one year of data.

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
- The Power BI report uses its own data set. For the pipeline there are measures and setup steps, but no finished report yet.
