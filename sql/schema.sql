CREATE TABLE dim_date (
    date_key INTEGER PRIMARY KEY, date TEXT NOT NULL, year INTEGER, month INTEGER,
    month_name TEXT, weekday TEXT, is_weekend INTEGER);
CREATE TABLE dim_outlet (outlet_id INTEGER PRIMARY KEY, outlet TEXT NOT NULL, city TEXT);
CREATE TABLE dim_product (
    product_id INTEGER PRIMARY KEY, product TEXT NOT NULL, category TEXT,
    list_price REAL, unit_cost REAL);
CREATE TABLE fact_sales (
    order_id INTEGER NOT NULL,
    date_key INTEGER NOT NULL REFERENCES dim_date,
    hour INTEGER,
    outlet_id INTEGER NOT NULL REFERENCES dim_outlet,
    product_id INTEGER NOT NULL REFERENCES dim_product,
    quantity INTEGER NOT NULL CHECK (quantity > 0),
    unit_price REAL, revenue REAL, payment_type TEXT);
CREATE TABLE fact_inventory (
    date_key INTEGER NOT NULL REFERENCES dim_date,
    outlet_id INTEGER NOT NULL REFERENCES dim_outlet,
    product_id INTEGER NOT NULL REFERENCES dim_product,
    stock_units INTEGER NOT NULL);
CREATE INDEX ix_sales_date ON fact_sales(date_key);
CREATE INDEX ix_sales_outlet ON fact_sales(outlet_id);
