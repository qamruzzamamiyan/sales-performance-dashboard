"""Step 1: clean the raw sales CSV and write a data-quality report."""
from pathlib import Path

import pandas as pd

df = pd.read_csv("data/raw/train.csv", dtype={"Postal Code": str})

# Column names that work in Oracle: lower case, no spaces or hyphens
df.columns = [c.strip().lower().replace(" ", "_").replace("-", "_") for c in df.columns]

raw_rows = len(df)
raw_sales = pd.to_numeric(df["sales"], errors="coerce").sum()

# Nulls
null_counts = df.isnull().sum()
null_postal = int(df["postal_code"].isnull().sum())
df.loc[(df["city"] == "Burlington") & (df["state"] == "Vermont")
       & df["postal_code"].isnull(), "postal_code"] = "05401"
df["postal_code"] = df["postal_code"].str.replace(".0", "", regex=False).str.zfill(5)

# Duplicates: row_id is always unique, so compare all the other columns
dup_mask = df.duplicated(subset=[c for c in df.columns if c != "row_id"])
dup_rows = int(dup_mask.sum())
dup_sales = pd.to_numeric(df.loc[dup_mask, "sales"], errors="coerce").sum()
df = df[~dup_mask]

# Dates arrive as dd/mm/yyyy; anything unreadable becomes NaT
for col in ["order_date", "ship_date"]:
    df[col] = pd.to_datetime(df[col], format="%d/%m/%Y", errors="coerce")
bad_dates = int((df["order_date"].isna() | df["ship_date"].isna()
                 | (df["ship_date"] < df["order_date"])).sum())
df = df[df["order_date"].notna() & df["ship_date"].notna()
        & (df["ship_date"] >= df["order_date"])]

# Negative or missing amounts
df["sales"] = pd.to_numeric(df["sales"], errors="coerce")
negative = int((df["sales"] < 0).sum())
invalid_sales = int(df["sales"].isna().sum())
df = df[df["sales"].notna() & (df["sales"] >= 0)]

Path("data/clean").mkdir(parents=True, exist_ok=True)
Path("docs").mkdir(exist_ok=True)
df.to_csv("data/clean/sales_clean.csv", index=False, date_format="%Y-%m-%d")

clean_rows = len(df)
clean_sales = df["sales"].sum()
diff_pct = abs(raw_sales - clean_sales) / abs(raw_sales) * 100 if raw_sales else 0

report = f"""# Data Quality Report

| Check | Result | Action |
|---|---|---|
| Null values | {int(null_counts.sum())} (postal_code: {null_postal}) | Filled Burlington, Vermont with 05401 |
| Duplicate rows (ignoring row_id) | {dup_rows} (sales {dup_sales:,.2f}) | Removed |
| Invalid dates / ship before order | {bad_dates} | Removed |
| Negative amounts | {negative} | Removed |
| Blank or unreadable sales amounts after date checks | {invalid_sales} | Removed |

## Reconciliation

| Stage | Rows | Total sales |
|---|---|---|
| Raw CSV | {raw_rows} | {raw_sales:,.2f} |
| Clean CSV | {clean_rows} | {clean_sales:,.2f} |

Difference: {diff_pct:.4f}% (limit 0.1%)
"""
Path("docs/data_quality_report.md").write_text(report, encoding="utf-8")
print(report)
assert diff_pct <= 0.1, "Sales difference is above 0.1%"
