# ShelfSense: Retail Inventory & Supply Chain Intelligence
Run (Windows PowerShell, inside this folder):

    py -m venv .venv
    .\.venv\Scripts\python -m pip install -r requirements.txt
    .\.venv\Scripts\python -m streamlit run app.py
    .\.venv\Scripts\python -m pytest

**Data:** built-in sales, inventory and supplier data are synthetic DEMO data. Findings are not real business results.
Upload a CSV with: date, store, customer_id, product_id, product, category, qty, price, cost. Inventory and suppliers stay demo.

**Method:** reorder point = daily demand x lead time + safety stock (z x std x sqrt(lead)). Model chosen on a validation window, scored on a later test window.

## Real data
Download Online Retail II from https://archive.ics.uci.edu/dataset/502/online+retail+ii (CC BY 4.0), then:

    .\.venv\Scripts\python -m pip install openpyxl
    .\.venv\Scripts\python prepare_data.py online_retail_II.xlsx

Upload data/processed/sales_app.csv in the sidebar. Scope: top 100 products by units; country is shown as store.
Cost (70% of price), inventory and suppliers are assumptions or demo. No category field exists.

## Deploy
Push this folder to GitHub, then on share.streamlit.io create an app from the repo with main file app.py.

## Not yet built
Excel workbook, Power BI report, PDF report.
