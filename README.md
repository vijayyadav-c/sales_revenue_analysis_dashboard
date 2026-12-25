# Sales & Revenue Analysis Dashboard

A Python data-analytics project that turns sales records into an interactive dashboard. Built with **Streamlit, Pandas and Plotly**.

## Features

- Import data from CSV, Excel (`.xlsx` / `.xls`) or SQLite database files.
- KPI cards for total revenue, total profit, orders, units sold and profit margin.
- Monthly revenue and profit trends.
- Revenue by category and region.
- Top-performing products.
- Interactive date, region, category and customer-segment filters.
- View and download filtered sales records as CSV.
- Includes a synthetic 600-row dataset so the dashboard can run immediately.

## Dashboard preview

When the app starts, it displays KPI cards, line/bar/pie charts, filters and a sales-record table.

## Project structure

```text
sales_revenue_analysis_dashboard/
├── app.py
├── requirements.txt
├── README.md
├── PROJECT_REPORT.md
├── .gitignore
├── LICENSE
├── data/
│   └── sample_sales_data.csv
└── sql/
    ├── schema.sql
    └── analysis_queries.sql
```

## Run locally

### 1. Install Python

Use Python 3.10 or newer.

### 2. Download or clone this repository

```bash
git clone https://github.com/YOUR-USERNAME/sales-revenue-analysis-dashboard.git
cd sales-revenue-analysis-dashboard
```

### 3. Create and activate a virtual environment (recommended)

Windows PowerShell:

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

macOS/Linux:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 4. Install dependencies

```bash
pip install -r requirements.txt
```

### 5. Start the dashboard

```bash
streamlit run app.py
```

Streamlit prints a local URL, usually `http://localhost:8501`.

## Input data format

Your uploaded file must contain these columns:

| Column | Description |
|---|---|
| `Order_ID` | Unique order identifier |
| `Order_Date` | Date of the order |
| `Product` | Product name |
| `Category` | Product category |
| `Region` | Sales region |
| `Customer_Segment` | Consumer, Corporate, etc. |
| `Quantity` | Units in the order |
| `Unit_Price` | Price per unit |
| `Revenue` | Sales revenue |
| `Cost` | Cost of the sale |
| `Profit` | Revenue minus cost |

The app reads the first user table from an uploaded SQLite database. Ensure that table has the required columns.

## KPI formulas

- **Total Revenue** = Sum of `Revenue`
- **Total Profit** = Sum of `Profit`
- **Total Orders** = Count of unique `Order_ID`
- **Units Sold** = Sum of `Quantity`
- **Profit Margin (%)** = (Total Profit / Total Revenue) × 100

## Dataset note

`data/sample_sales_data.csv` contains 600 **synthetic demonstration records** generated for this project. They are not real customer or company records. Use an authorized dataset when analyzing real business activity.

## GitHub submission checklist

1. Extract this project folder.
2. Create a new empty GitHub repository.
3. Upload the files and folders from this project (not the ZIP file itself).
4. Commit the files to the `main` branch.
5. Add the repository URL to your task submission.

## Author

Add your name, college, department and academic year here before submitting.
