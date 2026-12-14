# Problem Statement
A retail company has four years (2015-2018) of order data but no single view of its performance.
Managers want to know which regions, categories and products bring in sales and how sales move month by month.

# KPI Definitions
| KPI | Definition |
|---|---|
| Total Sales | Sum of sales |
| Sales Lines | Count of retained order lines |
| Total Orders | Distinct count of order_id |
| Total Customers | Distinct count of customer_id |
| Average Order Value | Total Sales / Total Orders |
| Avg Shipping Days | Average of (ship_date - order_date) |
| YoY Growth % | (This year sales - last year sales) / last year sales |

Limitation: the dataset has no profit, quantity or discount columns, so those are not analysed.
