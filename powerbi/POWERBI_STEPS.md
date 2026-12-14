# Power BI Dashboard Build Steps
1. Get Data > Text/CSV > data/clean/sales_clean.csv (or Oracle view VW_SALES). Rename the table to **Sales**.
   (From Oracle, column names come in CAPITALS.)
2. Check types: order_date and ship_date = Date, sales = Decimal, postal_code = Text.
3. Modeling > New table:

       Calendar = ADDCOLUMNS(CALENDAR(DATE(2015,1,1), DATE(2018,12,31)),
           "Year", YEAR([Date]), "Quarter", "Q" & QUARTER([Date]),
           "MonthNo", MONTH([Date]), "Month", FORMAT([Date], "MMM"))

4. Relate Calendar[Date] to Sales[order_date]. Sort Month by MonthNo. Mark Calendar as date table.
5. Create measures:

       Total Sales = SUM(Sales[sales])
       Total Orders = DISTINCTCOUNT(Sales[order_id])
       Total Customers = DISTINCTCOUNT(Sales[customer_id])
       Avg Order Value = DIVIDE([Total Sales], [Total Orders])
       Avg Shipping Days = AVERAGEX(Sales, DATEDIFF(Sales[order_date], Sales[ship_date], DAY))
       Sales LY = CALCULATE([Total Sales], SAMEPERIODLASTYEAR(Calendar[Date]))
       YoY Growth % = DIVIDE([Total Sales] - [Sales LY], [Sales LY])

6. Visuals:
   - 5 cards: Total Sales, Total Orders, Total Customers, Avg Order Value, Avg Shipping Days
   - Line chart: axis = Year, Quarter, Month (drill-down), value = Total Sales
   - Column chart: region vs Total Sales
   - Bar chart: product_name vs Total Sales, filter Top N = 10 by Total Sales
   - Donut: category; drill-down to sub_category
7. Slicers: Year, region, category, segment.
8. Save as powerbi/sales_dashboard.pbix and export a screenshot to outputs/dashboard.png.
