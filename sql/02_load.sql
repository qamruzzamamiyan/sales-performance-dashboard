-- First import data/clean/sales_clean.csv into STG_SALES
-- (SQL Developer: right click STG_SALES > Import Data, date format YYYY-MM-DD)

INSERT INTO dim_customer (customer_id, customer_name, segment)
SELECT DISTINCT customer_id, customer_name, segment FROM stg_sales;

INSERT INTO dim_product (product_id, product_name, category, sub_category)
SELECT DISTINCT product_id, product_name, category, sub_category FROM stg_sales;

INSERT INTO dim_location (country, city, state, postal_code, region)
SELECT DISTINCT country, city, state, postal_code, region FROM stg_sales;

INSERT INTO fact_sales (row_id, order_id, order_date, ship_date, ship_mode,
                        customer_id, product_key, location_key, sales)
SELECT s.row_id, s.order_id, s.order_date, s.ship_date, s.ship_mode,
       s.customer_id, p.product_key, l.location_key, s.sales
FROM stg_sales s
JOIN dim_product p
  ON p.product_id = s.product_id AND p.product_name = s.product_name
 AND DECODE(p.category, s.category, 1, 0) = 1
 AND DECODE(p.sub_category, s.sub_category, 1, 0) = 1
JOIN dim_location l
  ON DECODE(l.country, s.country, 1, 0) = 1
 AND DECODE(l.city, s.city, 1, 0) = 1
 AND DECODE(l.state, s.state, 1, 0) = 1
 AND DECODE(l.postal_code, s.postal_code, 1, 0) = 1
 AND DECODE(l.region, s.region, 1, 0) = 1;

COMMIT;
