-- Staging table (same columns as sales_clean.csv), then a star schema
CREATE TABLE stg_sales (
  row_id NUMBER, order_id VARCHAR2(20), order_date DATE, ship_date DATE,
  ship_mode VARCHAR2(20), customer_id VARCHAR2(20), customer_name VARCHAR2(60),
  segment VARCHAR2(20), country VARCHAR2(30), city VARCHAR2(40), state VARCHAR2(30),
  postal_code VARCHAR2(5), region VARCHAR2(10), product_id VARCHAR2(20),
  category VARCHAR2(30), sub_category VARCHAR2(30), product_name VARCHAR2(200),
  sales NUMBER(12,4)
);

CREATE TABLE dim_customer (
  customer_id VARCHAR2(20) PRIMARY KEY, customer_name VARCHAR2(60), segment VARCHAR2(20)
);

-- A few product_ids have two different names, so we use our own key
CREATE TABLE dim_product (
  product_key NUMBER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  product_id VARCHAR2(20), product_name VARCHAR2(200),
  category VARCHAR2(30), sub_category VARCHAR2(30)
);

CREATE TABLE dim_location (
  location_key NUMBER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  country VARCHAR2(30), city VARCHAR2(40), state VARCHAR2(30),
  postal_code VARCHAR2(5), region VARCHAR2(10)
);

CREATE TABLE fact_sales (
  row_id NUMBER PRIMARY KEY, order_id VARCHAR2(20), order_date DATE, ship_date DATE,
  ship_mode VARCHAR2(20),
  customer_id VARCHAR2(20) REFERENCES dim_customer,
  product_key NUMBER REFERENCES dim_product,
  location_key NUMBER REFERENCES dim_location,
  sales NUMBER(12,4) CHECK (sales >= 0)
);
