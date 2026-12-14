# Oracle demo notes

Record your own SQL Developer screen and explain the outputs in your own words.

1. Show the five Oracle tables. Explain that the cleaned CSV enters STG_SALES and the load script fills the dimensions and FACT_SALES.
2. Show the reconciliation grid. Both sales tables have 9,799 rows and 2,261,255.41 in sales to two decimals.
3. Show the monthly query. Explain that GROUP BY groups orders into months and LAG returns the previous month's sales.
4. Show the Top 10. Explain that ROW_NUMBER assigns a rank after products are sorted by total sales.
5. Show the West result. Use the Oracle baseline again when you add the regional slicer to the dashboard.
