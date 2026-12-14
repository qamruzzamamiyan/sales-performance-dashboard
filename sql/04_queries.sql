-- 1. Reconciliation: compare with docs/data_quality_report.md
SELECT COUNT(*) AS total_rows, ROUND(SUM(sales), 2) AS total_sales FROM fact_sales;

-- 2. Sales by region (GROUP BY)
SELECT region, ROUND(SUM(sales), 2) AS total_sales
FROM vw_sales GROUP BY region ORDER BY total_sales DESC;

-- 3. Exactly 10 product groups, with fixed tie-breakers
WITH product_totals AS (
  SELECT product_id, product_name, category, sub_category, SUM(sales) AS total_sales
  FROM vw_sales
  GROUP BY product_id, product_name, category, sub_category
), ranked AS (
  SELECT product_totals.*,
         ROW_NUMBER() OVER (
           ORDER BY total_sales DESC, product_id, product_name, category, sub_category
         ) AS sales_rank
  FROM product_totals
)
SELECT sales_rank, product_id, product_name, category, sub_category,
       ROUND(total_sales, 2) AS total_sales
FROM ranked
WHERE sales_rank <= 10
ORDER BY sales_rank;

-- 4. Month over month growth (LAG)
SELECT sales_month, total_sales,
       ROUND((total_sales - LAG(total_sales) OVER (ORDER BY sales_month))
             / NULLIF(LAG(total_sales) OVER (ORDER BY sales_month), 0) * 100, 2) AS mom_growth_pct
FROM vw_monthly_sales ORDER BY sales_month;

-- 5. Running total (SUM OVER)
SELECT sales_month, total_sales,
       SUM(total_sales) OVER (ORDER BY sales_month) AS running_total
FROM vw_monthly_sales ORDER BY sales_month;

-- 6. Best 3 sub-categories in each region (PARTITION BY)
SELECT * FROM (
  SELECT region, sub_category, ROUND(SUM(sales), 2) AS total_sales,
         DENSE_RANK() OVER (PARTITION BY region ORDER BY SUM(sales) DESC) AS rnk
  FROM vw_sales GROUP BY region, sub_category
) WHERE rnk <= 3 ORDER BY region, rnk;
