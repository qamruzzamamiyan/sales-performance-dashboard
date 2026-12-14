-- Oracle verification queries. Run under the project's sales schema.
SELECT 'STG_SALES' AS table_name, COUNT(*) AS sales_lines,
       COUNT(DISTINCT row_id) AS unique_row_ids, SUM(sales) AS exact_sales,
       ROUND(SUM(sales), 2) AS rounded_sales
FROM stg_sales
UNION ALL
SELECT 'FACT_SALES', COUNT(*), NULL, SUM(sales), ROUND(SUM(sales), 2)
FROM fact_sales;

WITH monthly AS (
    SELECT TRUNC(order_date, 'MM') AS sales_month, SUM(sales) AS total_sales
    FROM stg_sales
    GROUP BY TRUNC(order_date, 'MM')
)
SELECT TO_CHAR(sales_month, 'YYYY-MM') AS sales_month,
       ROUND(total_sales, 2) AS total_sales,
       ROUND(LAG(total_sales) OVER (ORDER BY sales_month), 2) AS previous_month_sales
FROM monthly
ORDER BY sales_month;

WITH product_sales AS (
    SELECT product_id, product_name, category, sub_category, SUM(sales) AS total_sales
    FROM stg_sales
    GROUP BY product_id, product_name, category, sub_category
), ranked AS (
    SELECT product_sales.*,
           ROW_NUMBER() OVER (
               ORDER BY total_sales DESC, product_id, product_name, category, sub_category
           ) AS sales_rank
    FROM product_sales
)
SELECT sales_rank, product_id, product_name, category, sub_category,
       ROUND(total_sales, 2) AS total_sales
FROM ranked
WHERE sales_rank <= 10
ORDER BY sales_rank;

SELECT region, COUNT(*) AS sales_lines, ROUND(SUM(sales), 2) AS total_sales
FROM stg_sales
GROUP BY region
ORDER BY total_sales DESC, region;

SELECT COUNT(CASE WHEN row_id IS NULL OR order_id IS NULL OR order_date IS NULL
                        OR ship_date IS NULL OR customer_id IS NULL
                        OR product_id IS NULL OR region IS NULL OR sales IS NULL
                  THEN 1 END) AS required_field_blanks,
       COUNT(CASE WHEN sales < 0 THEN 1 END) AS negative_sales_rows,
       COUNT(CASE WHEN ship_date < order_date THEN 1 END) AS early_ship_rows,
       COUNT(row_id) - COUNT(DISTINCT row_id) AS duplicate_nonnull_row_ids
FROM stg_sales;

-- Inspect which source line remains from the candidate duplicate pair.
SELECT row_id, order_id, product_id, sales
FROM stg_sales
WHERE row_id IN (3406, 3407)
ORDER BY row_id;
