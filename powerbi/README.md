# Power BI setup

1. Run the ETL, then use **Get data > Text/CSV** to load the five `dim_*` and `fact_*` files from `data/export`.
2. Set `dim_date[date]` to type Date and mark `dim_date` as the date table.
3. Create one-to-many relationships from each dimension to both fact tables: `date_key`, `outlet_id` and `product_id` (single filter direction).
4. Add the measures from `measures.dax`.
5. Suggested pages: revenue overview, outlet comparison with a city slicer, and stock with turnover by product.

The `.pbix` file is not in the repository yet.
