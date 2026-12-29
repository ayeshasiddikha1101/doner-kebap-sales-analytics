CREATE VIEW v_outlet_kpis AS
SELECT o.outlet, o.city,
       COUNT(DISTINCT s.order_id)                              AS orders,
       ROUND(SUM(s.revenue), 2)                                AS revenue,
       ROUND(SUM(s.revenue - s.quantity * p.unit_cost), 2)     AS gross_profit,
       ROUND(SUM(s.revenue) / COUNT(DISTINCT s.order_id), 2)   AS avg_order_value
FROM fact_sales s
JOIN dim_outlet o USING (outlet_id)
JOIN dim_product p USING (product_id)
GROUP BY o.outlet_id;

CREATE VIEW v_monthly_revenue AS
SELECT year, month, revenue,
       ROUND(100.0 * (revenue - LAG(revenue) OVER w) / LAG(revenue) OVER w, 1) AS growth_pct
FROM (SELECT d.year, d.month, ROUND(SUM(s.revenue), 2) AS revenue
      FROM fact_sales s JOIN dim_date d USING (date_key)
      GROUP BY d.year, d.month)
WINDOW w AS (ORDER BY year, month);

-- Inventory turnover = cost of goods sold / average stock value (at cost)
CREATE VIEW v_inventory_turnover AS
WITH cogs AS (
    SELECT s.product_id, SUM(s.quantity * p.unit_cost) AS cogs
    FROM fact_sales s JOIN dim_product p USING (product_id) GROUP BY s.product_id),
stock AS (
    SELECT product_id, AVG(value) AS avg_stock_value
    FROM (SELECT i.date_key, i.product_id, SUM(i.stock_units * p.unit_cost) AS value
          FROM fact_inventory i JOIN dim_product p USING (product_id)
          GROUP BY i.date_key, i.product_id)
    GROUP BY product_id)
SELECT p.product, ROUND(c.cogs, 2) AS cogs, ROUND(st.avg_stock_value, 2) AS avg_stock_value,
       ROUND(c.cogs / st.avg_stock_value, 1) AS turnover
FROM cogs c JOIN stock st USING (product_id) JOIN dim_product p USING (product_id);
