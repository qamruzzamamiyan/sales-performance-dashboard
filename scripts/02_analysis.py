"""Step 2: KPIs, top products and trend charts (used to cross-check Oracle and Power BI)."""
from pathlib import Path

import pandas as pd
import matplotlib.pyplot as plt

df = pd.read_csv("data/clean/sales_clean.csv", parse_dates=["order_date", "ship_date"])

Path("outputs").mkdir(exist_ok=True)

total_sales = df["sales"].sum()
orders = df["order_id"].nunique()
kpis = pd.Series({
    "Total Sales": round(total_sales, 2),
    "Sales Lines": len(df),
    "Total Orders": orders,
    "Total Customers": df["customer_id"].nunique(),
    "Average Order Value": round(total_sales / orders, 2) if orders else 0,
    "Avg Shipping Days": round((df["ship_date"] - df["order_date"]).dt.days.mean(), 2),
})

yearly = df.groupby(df["order_date"].dt.year)["sales"].sum()
monthly = df.groupby(df["order_date"].dt.to_period("M"))["sales"].sum()
region = df.groupby("region")["sales"].sum().sort_values(ascending=False)
category = df.groupby("category")["sales"].sum().sort_values(ascending=False)
product_columns = ["product_id", "product_name", "category", "sub_category"]
top10 = (
    df.groupby(product_columns, as_index=False)["sales"].sum()
    .sort_values(["sales", *product_columns], ascending=[False, True, True, True, True])
    .head(10)
)
top10.to_csv("outputs/top10_products.csv", index=False, float_format="%.2f")

for name, data in [("kpis", kpis), ("yearly_sales", yearly), ("monthly_sales", monthly),
                   ("region_sales", region), ("category_sales", category),
                   ("top10_products", top10)]:
    data.round(2).to_csv(f"outputs/{name}.csv")
    print(f"\n--- {name} ---")
    print(data.round(2).to_string() if name != "monthly_sales" else data.tail(12).round(2).to_string())

def save(name, title):
    plt.title(title)
    plt.tight_layout()
    plt.savefig(f"outputs/{name}.png", dpi=110)
    plt.close()

plt.figure(figsize=(11, 4))
plt.plot(monthly.index.astype(str), monthly.values, marker="o")
plt.xticks(rotation=90, fontsize=7)
save("monthly_trend", "Monthly Sales Trend")

plt.figure(figsize=(6, 4))
plt.bar(region.index, region.values)
save("region_sales", "Sales by Region")

plt.figure(figsize=(11, 5))
plt.barh([name[:54] for name in top10["product_name"]][::-1], top10["sales"].iloc[::-1])
save("top10_products", "Top 10 Products by Sales")
