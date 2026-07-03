# Sales & Business Analytics & Automated Reporting System

A professional Flask web application for automated sales data processing, analytics, visualization, business insights, and report generation. The app opens directly to the dashboard and does not include authentication.

## Features

- Responsive Bootstrap 5 dashboard with sidebar navigation
- KPI cards for sales, profit, orders, customers, AOV, product, region, and category performance
- Drag-and-drop CSV and Excel upload
- Automated duplicate removal, missing-value handling, numeric validation, name standardization, and date conversion
- Monthly sales and profit analytics
- Top products, top customers, category sales, region sales, profit distribution, and AOV reporting
- Matplotlib chart generation
- Rule-based AI-style business insights
- Excel report, cleaned CSV, summary CSV, and chart downloads

## Setup

```bash
cd Sales_Business_Analytics_System
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python app.py
```

Open `http://127.0.0.1:5000` in a browser.

## Required Dataset Columns

Uploaded files should include:

- Order ID
- Order Date
- Customer Name
- Product
- Category
- Region
- Quantity
- Sales
- Profit

## Reports

Generated files are saved under `reports/`:

- `reports/excel/sales_business_report.xlsx`
- `reports/csv/cleaned_sales_data.csv`
- `reports/csv/business_summary.csv`
- `reports/charts/*.png`

##Author
  KISHORE K
