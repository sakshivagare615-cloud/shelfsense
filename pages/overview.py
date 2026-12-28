import plotly.express as px
from src.ui import *

d, i = data()
title("Store overview", "Sales follow all filters. Stock figures are current and company-wide.")
tags([("Revenue", inr(d.revenue.sum())), ("Gross profit", inr(d.profit.sum())), ("Units sold", f"{d.qty.sum():,.0f}")])
tags([("Stock value", inr(i.stock_value.sum())), ("Products to reorder", (i.status=="Reorder").sum()), ("Blocked in excess", inr(i.excess_value.sum()))])
m = d.resample("MS", on="date")[["revenue","profit"]].sum().reset_index()
plot(px.area(m, x="date", y=["revenue","profit"], title="Monthly revenue and profit (edge months may be partial)").update_traces(stackgroup=None, fill="tozeroy"))
st.subheader("What to do next")
r = i[i.status=="Reorder"].nlargest(3, "daily_demand")
if len(r):
    st.warning("Reorder first: " + ", ".join(f"{a} ({b} units)" for a, b in zip(r["product"], r.order_qty)))
o = i[i.excess_value>0].nlargest(3, "excess_value")
if len(o):
    st.info("Pause buying or run offers: " + ", ".join(o["product"]))
