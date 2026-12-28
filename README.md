# 🛒 ShelfSense: Retail Inventory & Supply Chain Intelligence

A multi-page Streamlit dashboard that helps a retailer decide what to reorder, what is overstocked and what sells best.

**Live demo:** https://shelfsense-irgk3fltsgnk3bmhptreib.streamlit.app/

## Features
- Sales and profit analysis by product, category and store
- Inventory status, reorder list and reorder planner (safety stock, EOQ)
- 7 to 90 day demand forecast, compared with a moving-average baseline
- Customer segmentation, supplier scorecard and business insights

**Tech:** Python, Pandas, NumPy, Plotly, Statsmodels, Streamlit, SQL, Pytest

## Run locally (Windows PowerShell)
```powershell
py -m venv .venv
.\.venv\Scripts\python -m pip install -r requirements.txt
.\.venv\Scripts\python -m streamlit run app.py
.\.venv\Scripts\python -m pytest
```

## Data
Built-in sales, inventory and supplier data are **synthetic demo data**, so findings are not real business results.

Upload a CSV with these columns: `date, store, customer_id, product_id, product, category, qty, price, cost`.

### Using a public dataset
Download [Online Retail II](https://archive.ics.uci.edu/dataset/502/online+retail+ii) (CC BY 4.0), then run:
```powershell
.\.venv\Scripts\python prepare_data.py online_retail_II.xlsx
```
Upload `data/processed/sales_app.csv` in the sidebar.

## Method
- Reorder point = daily demand × lead time + safety stock
- Safety stock = z × daily demand std × √lead time
- Forecast model is chosen on a validation window and scored on a later test window

## Limitations
- The converter keeps the top 100 products by units and shows country as store
- Cost is assumed at 70% of price; the dataset has no category field
- Inventory and supplier records are demo data
- Excel workbook, Power BI report and PDF report are not built