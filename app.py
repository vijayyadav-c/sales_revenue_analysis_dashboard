import sqlite3
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

st.set_page_config(
    page_title="Sales & Revenue Analysis Dashboard",
    page_icon="📊",
    layout="wide",
)

REQUIRED_COLUMNS = [
    "Order_ID", "Order_Date", "Product", "Category", "Region",
    "Customer_Segment", "Quantity", "Unit_Price", "Revenue", "Cost", "Profit"
]

st.title("📊 Sales & Revenue Analysis Dashboard")
st.write("Explore sales performance, revenue trends, products, customers and regions.")

@st.cache_data
def load_sample_data():
    sample_path = Path(__file__).parent / "data" / "sample_sales_data.csv"
    return pd.read_csv(sample_path)

def load_uploaded_data(uploaded_file):
    suffix = Path(uploaded_file.name).suffix.lower()
    if suffix == ".csv":
        return pd.read_csv(uploaded_file)
    if suffix in [".xlsx", ".xls"]:
        return pd.read_excel(uploaded_file)
    if suffix in [".db", ".sqlite", ".sqlite3"]:
        # Read the first user table from an uploaded SQLite database.
        with sqlite3.connect(uploaded_file) as connection:
            tables = pd.read_sql_query(
                "SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%'",
                connection,
            )["name"].tolist()
            if not tables:
                raise ValueError("The SQLite database does not contain any user tables.")
            table_name = tables[0]
            # Table names are obtained from SQLite metadata and safely quoted.
            return pd.read_sql_query(f'SELECT * FROM "{table_name.replace(chr(34), chr(34)*2)}"', connection)
    raise ValueError("Upload a CSV, Excel (.xlsx/.xls), or SQLite database file.")

def prepare_data(raw):
    data = raw.copy()
    missing = [column for column in REQUIRED_COLUMNS if column not in data.columns]
    if missing:
        raise ValueError("Missing required columns: " + ", ".join(missing))

    data["Order_Date"] = pd.to_datetime(data["Order_Date"], errors="coerce")
    numeric_columns = ["Quantity", "Unit_Price", "Revenue", "Cost", "Profit"]
    for column in numeric_columns:
        data[column] = pd.to_numeric(data[column], errors="coerce")

    data = data.dropna(subset=["Order_Date", "Revenue", "Profit"])
    if data.empty:
        raise ValueError("No valid records remain after checking dates and numeric values.")
    data["Month"] = data["Order_Date"].dt.to_period("M").astype(str)
    return data

with st.sidebar:
    st.header("Data source")
    source = st.radio("Choose data source", ["Sample dataset", "Upload file"])
    uploaded = None
    if source == "Upload file":
        uploaded = st.file_uploader(
            "Upload CSV, Excel or SQLite file",
            type=["csv", "xlsx", "xls", "db", "sqlite", "sqlite3"],
        )

try:
    if source == "Sample dataset":
        raw_data = load_sample_data()
    elif uploaded is not None:
        raw_data = load_uploaded_data(uploaded)
    else:
        st.info("Upload a file in the sidebar, or select Sample dataset.")
        st.stop()

    data = prepare_data(raw_data)
except Exception as error:
    st.error(f"Unable to load the data: {error}")
    st.caption("Check the required column names in the README file.")
    st.stop()

with st.sidebar:
    st.header("Dashboard filters")
    min_date = data["Order_Date"].min().date()
    max_date = data["Order_Date"].max().date()
    date_range = st.date_input(
        "Order date range",
        value=(min_date, max_date),
        min_value=min_date,
        max_value=max_date,
    )
    selected_regions = st.multiselect(
        "Region", sorted(data["Region"].dropna().unique()),
        default=sorted(data["Region"].dropna().unique()),
    )
    selected_categories = st.multiselect(
        "Category", sorted(data["Category"].dropna().unique()),
        default=sorted(data["Category"].dropna().unique()),
    )
    selected_segments = st.multiselect(
        "Customer segment", sorted(data["Customer_Segment"].dropna().unique()),
        default=sorted(data["Customer_Segment"].dropna().unique()),
    )

if isinstance(date_range, tuple) and len(date_range) == 2:
    start_date, end_date = pd.Timestamp(date_range[0]), pd.Timestamp(date_range[1])
else:
    start_date, end_date = pd.Timestamp(min_date), pd.Timestamp(max_date)

filtered = data[
    data["Order_Date"].between(start_date, end_date)
    & data["Region"].isin(selected_regions)
    & data["Category"].isin(selected_categories)
    & data["Customer_Segment"].isin(selected_segments)
].copy()

if filtered.empty:
    st.warning("No records match these filters. Please change your selections.")
    st.stop()

total_revenue = filtered["Revenue"].sum()
total_profit = filtered["Profit"].sum()
total_orders = filtered["Order_ID"].nunique()
units_sold = filtered["Quantity"].sum()
profit_margin = (total_profit / total_revenue * 100) if total_revenue else 0

kpis = st.columns(5)
kpis[0].metric("Total Revenue", f"₹{total_revenue:,.0f}")
kpis[1].metric("Total Profit", f"₹{total_profit:,.0f}")
kpis[2].metric("Total Orders", f"{total_orders:,}")
kpis[3].metric("Units Sold", f"{units_sold:,.0f}")
kpis[4].metric("Profit Margin", f"{profit_margin:.1f}%")

st.divider()
left, right = st.columns(2)

with left:
    monthly = (
        filtered.groupby("Month", as_index=False)[["Revenue", "Profit"]]
        .sum().sort_values("Month")
    )
    fig = px.line(
        monthly, x="Month", y=["Revenue", "Profit"], markers=True,
        title="Monthly Revenue and Profit",
        labels={"value": "Amount (₹)", "Month": "Month"},
    )
    st.plotly_chart(fig, use_container_width=True)

with right:
    category_sales = (
        filtered.groupby("Category", as_index=False)["Revenue"]
        .sum().sort_values("Revenue", ascending=False)
    )
    fig = px.bar(
        category_sales, x="Category", y="Revenue", color="Category",
        title="Revenue by Category", labels={"Revenue": "Revenue (₹)"},
    )
    st.plotly_chart(fig, use_container_width=True)

left, right = st.columns(2)
with left:
    top_products = (
        filtered.groupby("Product", as_index=False)["Revenue"]
        .sum().nlargest(8, "Revenue").sort_values("Revenue")
    )
    fig = px.bar(
        top_products, x="Revenue", y="Product", orientation="h",
        title="Top Products by Revenue", labels={"Revenue": "Revenue (₹)"},
    )
    st.plotly_chart(fig, use_container_width=True)

with right:
    region_sales = filtered.groupby("Region", as_index=False)["Revenue"].sum()
    fig = px.pie(
        region_sales, names="Region", values="Revenue", hole=0.45,
        title="Revenue Share by Region",
    )
    st.plotly_chart(fig, use_container_width=True)

st.subheader("Filtered Sales Records")
st.dataframe(
    filtered.sort_values("Order_Date", ascending=False),
    use_container_width=True,
    hide_index=True,
)
st.download_button(
    "⬇️ Download filtered records as CSV",
    data=filtered.drop(columns=["Month"]).to_csv(index=False).encode("utf-8"),
    file_name="filtered_sales_data.csv",
    mime="text/csv",
)

with st.expander("Required dataset columns"):
    st.write(", ".join(REQUIRED_COLUMNS))
    st.caption("Dates should be readable by Pandas; numeric fields must contain valid numbers.")
