CREATE OR REPLACE VIEW vw_sales AS
SELECT f.row_id, f.order_id, f.order_date, f.ship_date, f.ship_mode,
       c.customer_id, c.customer_name, c.segment,
       p.product_name, p.category, p.sub_category,
       l.city, l.state, l.region, f.sales, p.product_id
FROM fact_sales f
JOIN dim_customer c ON c.customer_id = f.customer_id
JOIN dim_product  p ON p.product_key = f.product_key
JOIN dim_location l ON l.location_key = f.location_key;

CREATE OR REPLACE VIEW vw_monthly_sales AS
SELECT TRUNC(order_date, 'MM') AS sales_month, SUM(sales) AS total_sales
FROM fact_sales
GROUP BY TRUNC(order_date, 'MM');
