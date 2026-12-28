"""Convert UCI Online Retail II (xlsx/csv) for the app and MySQL.
Usage: python prepare_data.py online_retail_II.xlsx
"""
import sys
from pathlib import Path
import pandas as pd
from src import core

def convert(raw, top=100):
    r = raw.rename(columns={"Invoice":"invoice","StockCode":"product_id","Description":"product","Quantity":"qty",
        "InvoiceDate":"date","Price":"price","Customer ID":"customer_id","Country":"store"})
    r = r[~r.invoice.astype(str).str.startswith("C")].drop_duplicates()  # cancellations, exact duplicates
    r = r.dropna(subset=["product","date"]).copy()
    r["product_id"] = r.product_id.astype(str).str.strip().str.upper()
    r = r[r.product_id.str.match(r"\d{5}") & (r.qty > 0) & (r.price > 0)]  # drop postage, fees
    r = r[r.product_id.isin(r.groupby("product_id").qty.sum().nlargest(top).index)]
    r["product"] = r.product_id.map(r.groupby("product_id")["product"].first()).str.strip()
    r["date"] = pd.to_datetime(r.date).dt.normalize()
    r["customer_id"] = r.customer_id.astype("Int64").astype("string").fillna("Guest")
    r["category"] = "Not provided"
    r["cost"] = (r.price * 0.7).round(2)  # ASSUMPTION: dataset has no cost price
    r["currency"] = "£"
    # sum repeated lines so the app's duplicate removal cannot drop real sales
    keys = ["date","store","customer_id","product_id","product","category","price","cost","currency"]
    return r.groupby(keys, as_index=False).qty.sum()

if __name__ == "__main__":
    f = sys.argv[1]
    raw = pd.concat(pd.read_excel(f, sheet_name=None).values()) if f.endswith("xlsx") else pd.read_csv(f, encoding="latin-1")
    d = core.clean(convert(raw))
    out = Path("data/processed"); out.mkdir(parents=True, exist_ok=True)
    d[core.NEED + ["currency"]].to_csv(out/"sales_app.csv", index=False)
    stock = core.demo_stock(d)
    stock[["product_id","product","category"]].to_csv(out/"products.csv", index=False)
    d[core.NEED].drop(columns=["product","category"]).to_csv(out/"sales.csv", index=False, date_format="%Y-%m-%d")
    stock[["product_id","stock","lead_days","supplier","cost"]].to_csv(out/"inventory.csv", index=False)
    print(len(d), "rows written to", out)
