"""Interactive retail sales dashboard for the project's cleaned CSV."""
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

DATA_PATH = Path(__file__).resolve().parent / "data" / "clean" / "sales_clean.csv"
PRODUCT_COLUMNS = ["product_id", "product_name", "category", "sub_category"]
REQUIRED_COLUMNS = [
    "row_id", "order_id", "order_date", "customer_id", "region", "state",
    *PRODUCT_COLUMNS, "sales",
]
SALES_SCALE = 10_000
TEAL = "#087F73"
NAVY = "#254A72"


def load_sales(source):
    """Read the existing pandas output and preserve four-place sales amounts."""
    data = pd.read_csv(source, dtype=str, keep_default_na=False)
    missing = [column for column in REQUIRED_COLUMNS if column not in data.columns]
    if missing:
        raise ValueError(f"Missing columns: {', '.join(missing)}.")
    data = data[REQUIRED_COLUMNS].apply(lambda column: column.str.strip())
    if data.empty or data.eq("").any().any() or data["row_id"].duplicated().any():
        raise ValueError("Use a nonempty cleaned CSV with unique row IDs and no blank required fields.")

    data["order_date"] = pd.to_datetime(data["order_date"], format="%Y-%m-%d", errors="coerce")
    amounts = pd.to_numeric(data["sales"], errors="coerce")
    valid_amounts = data["sales"].str.fullmatch(r"[0-9]+(?:\.[0-9]{1,4})?")
    if data["order_date"].isna().any():
        raise ValueError("Use the valid YYYY-MM-DD order dates from the cleaned CSV.")
    if not valid_amounts.all() or not amounts.lt(100_000_000).all():
        raise ValueError("Use nonnegative sales below 100 million with up to four decimal places.")
    data["sales_units"] = (amounts * SALES_SCALE).round().astype("int64")
    data["year"] = data["order_date"].dt.year
    return data


def format_sales(units, divisor=1):
    amount = Decimal(int(units)) / (SALES_SCALE * divisor)
    return f"{amount.quantize(Decimal('0.01'), rounding=ROUND_HALF_UP):,.2f}"


def select_filter(label, options, all_label):
    return st.selectbox(
        label, [None, *options], format_func=lambda value: all_label if value is None else str(value)
    )


def show_metrics(rows):
    total = rows["sales_units"].sum()
    orders = rows["order_id"].nunique()
    metrics = {
        "Total sales": format_sales(total),
        "Sales lines": f"{len(rows):,}",
        "Orders": f"{orders:,}",
        "Customers": f"{rows['customer_id'].nunique():,}",
        "Average order value": format_sales(total, orders) if orders else "—",
    }
    for column, (label, value) in zip(st.columns(5), metrics.items()):
        column.metric(label, value, border=True)


def show_chart(figure, key, height=330):
    figure.update_layout(
        height=height,
        margin=dict(l=12, r=20, t=16, b=12),
        showlegend=False,
        font=dict(size=13),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
    )
    st.plotly_chart(figure, key=key, width="stretch", config={"displayModeBar": False})


def show_trend(rows, all_dates, year):
    if year is None:
        start, end = all_dates.min(), all_dates.max()
    else:
        start, end = f"{year}-01", f"{year}-12"
    months = pd.period_range(start, end, freq="M")
    monthly = rows.groupby(rows["order_date"].dt.to_period("M"))["sales_units"].sum()
    trend = monthly.reindex(months, fill_value=0).rename_axis("month").reset_index()
    trend["month"] = trend["month"].dt.to_timestamp()
    trend["amount"] = trend["sales_units"] / SALES_SCALE
    figure = px.line(
        trend, x="month", y="amount", markers=True, color_discrete_sequence=[TEAL],
        labels={"month": "Order month", "amount": "Sales"},
    )
    figure.update_traces(hovertemplate="%{x|%b %Y}<br>Sales %{y:,.2f}<extra></extra>")
    figure.update_xaxes(range=[
        trend["month"].iloc[0] - pd.Timedelta(days=10),
        trend["month"].iloc[-1] + pd.Timedelta(days=10),
    ])
    figure.update_yaxes(rangemode="tozero")
    st.subheader("Monthly sales")
    show_chart(figure, "monthly")


def show_geography(rows, region):
    level = "region" if region is None else "state"
    totals = rows.groupby(level)["sales_units"].sum().sort_values().reset_index()
    totals["amount"] = totals["sales_units"] / SALES_SCALE
    figure = px.bar(
        totals, x="amount", y=level, orientation="h", color_discrete_sequence=[NAVY],
        labels={level: level.title(), "amount": "Sales"},
        category_orders={level: totals[level].tolist()},
    )
    figure.update_traces(hovertemplate="%{y}<br>Sales %{x:,.2f}<extra></extra>")
    figure.update_yaxes(title=None, autorange="reversed")
    st.subheader("Sales by region" if region is None else f"Sales by state in {region}")
    show_chart(figure, "geography", height=max(330, 21 * len(totals)))


def show_products(rows):
    ranked = rows.groupby(PRODUCT_COLUMNS, as_index=False)["sales_units"].sum()
    ranked = ranked.sort_values(
        ["sales_units", *PRODUCT_COLUMNS], ascending=[False, True, True, True, True]
    ).head(10)
    ranked.insert(0, "Rank", range(1, len(ranked) + 1))
    ranked["Sales"] = ranked["sales_units"].map(format_sales)
    st.subheader("Top 10 products")
    st.dataframe(
        ranked[["Rank", "product_name", "product_id", "category", "sub_category", "Sales"]]
        .rename(columns={
            "product_name": "Product", "product_id": "Product ID", "category": "Category",
            "sub_category": "Subcategory",
        }),
        hide_index=True, width="stretch",
    )


def main():
    st.set_page_config(page_title="Sales Performance Dashboard", layout="wide")
    st.title("Sales Performance Dashboard")

    with st.expander("Sales data", expanded=not DATA_PATH.is_file()):
        upload = st.file_uploader("Upload the cleaned sales CSV", type=["csv"])
        if DATA_PATH.is_file() and upload is None:
            st.caption("Using data/clean/sales_clean.csv.")
        elif upload is None:
            st.info("Choose sales_clean.csv from your original project to open the dashboard.")

    if upload is None and not DATA_PATH.is_file():
        st.stop()

    try:
        data = load_sales(upload if upload is not None else DATA_PATH)
    except (OSError, ValueError, OverflowError) as error:
        st.error(f"Could not load the cleaned sales CSV. {error}")
        st.stop()

    filters = st.columns(3)
    with filters[0]:
        region = select_filter("Region", sorted(data["region"].unique()), "All regions")
    with filters[1]:
        year = select_filter("Year", sorted(data["year"].unique()), "All years")
    with filters[2]:
        category = select_filter("Category", sorted(data["category"].unique()), "All categories")

    rows = data
    for field, choice in {"region": region, "year": year, "category": category}.items():
        if choice is not None:
            rows = rows.loc[rows[field].eq(choice)]

    show_metrics(rows)
    if rows.empty:
        st.info("No sales match these filters. Choose a different region, year or category.")
        return

    primary, secondary = st.columns([3, 2], gap="large")
    with primary:
        show_trend(rows, data["order_date"], year)
    with secondary:
        show_geography(rows, region)
    show_products(rows)


if __name__ == "__main__":
    main()
