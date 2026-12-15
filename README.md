# Sales Performance Dashboard

HCL Data Analyst training project on retail sales. The goal is to see which months, regions and products drive sales and verify that reported numbers match the source.

## Data and tools

- [Kaggle Superstore Sales Dataset](https://www.kaggle.com/datasets/rohitsahoo/sales-forecasting)
- Python with pandas for cleaning and matplotlib for reference charts
- Oracle SQL Developer for the star schema, joins and analytical queries
- Power BI for the dashboard stage, currently deferred

## Reproduce the analysis

Download the original `train.csv` into `data/raw/`, then run these commands from the project root.

```bash
python -m pip install -r requirements.txt
python scripts/01_clean.py
python scripts/02_analysis.py
```

The first script writes `data/clean/sales_clean.csv`. The second creates CSV summaries and PNG charts in `outputs/`. The row-level CSVs are excluded from Git. Keep the local copies for running the project.

## Run the Streamlit dashboard on your Mac

Open this project folder in VS Code. In its terminal, create a Python
environment, install the requirements, and start the app.

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m streamlit run streamlit_app.py --server.address 127.0.0.1
```

Open [localhost:8501](http://localhost:8501). The app reads
`data/clean/sales_clean.csv` if it exists. Otherwise, use **Sales data** to
upload the cleaned CSV from the original project. To rebuild it, put
`train.csv` in `data/raw/` and run `python scripts/01_clean.py`.

Region, year and category filter all five metrics, the monthly trend and
the Top 10. Selecting a region switches the regional chart to its states.
With all filters cleared, expect **9,799 sales lines** and **2,261,255.41
total sales**. For West, expect **3,140 lines** and **710,219.68 sales**.

Press **Ctrl+C** in the terminal to stop the app. The Streamlit app is the
browser version of this project. The Power BI stage remains deferred.

## Reproduce the Oracle steps

Use an empty project schema. Run `sql/01_ddl.sql` once, import `sales_clean.csv` into `STG_SALES` using `YYYY-MM-DD` for both date fields, and run `sql/02_load.sql` once. Then run the views and queries in `sql/03_views.sql` and `sql/04_queries.sql`. `sql/05_verify.sql` contains read-only validation queries and can be run on the schema you already loaded.

The star schema stores individual order lines in `FACT_SALES` and links them to customer, product and location dimensions. [Model](docs/data_model.md) · [KPI definitions](docs/problem_statement_and_kpis.md) · [Quality checks](docs/test_cases.md) · [Insights](docs/insights.md)

## Verified results

The raw CSV has **9,800** lines and **2,261,536.7827** in sales. The clean CSV has **9,799** lines and **2,261,255.4107** in sales. The difference is **0.0124%**, within the **0.1%** limit. The cleaning rule kept row **3406** and removed row **3407** because all fields except Row ID were identical.

The live Oracle checks, reported during project setup, matched **9,799 rows** and **2,261,255.41** rounded sales in staging and fact, as well as the monthly trend and Top 10 baseline. The refreshed SQL scripts are packaged with the project. The local checks replicate their joins and aggregations. See [test status](docs/test_cases.md) for the verification scope.

| Indicator | Result |
| --- | ---: |
| Distinct orders | 4,922 |
| Distinct customers | 793 |
| West sales lines | 3,140 |
| West sales | 710,219.68 |
| Highest month, November 2018 | 117,938.16 |
| Highest product, Canon imageCLASS 2200 Advanced Copier | 61,599.82 |

![Monthly sales trend](outputs/monthly_trend.png)

![Sales by region](outputs/region_sales.png)

![Top products](outputs/top10_products.png)

Use the [demo notes](docs/demo-notes.md) to record the Oracle walkthrough. The Power BI file and slicer test are deferred.
