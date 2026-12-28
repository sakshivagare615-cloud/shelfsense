import plotly.express as px
from src.ui import *

d, i = data()
title("Inventory", "Demand uses the last 90 days. Review period: 14 days.")
cogs = (i.daily_demand * 365 * i.cost).sum()
turn = cogs / i.stock_value.sum() if i.stock_value.sum() else 0
tags([("Turnover (estimate)", f"{turn:.1f}×"), ("Days of inventory", f"{365/turn:.0f}" if turn else "n/a"), ("Slow movers", (i.speed=="Slow").sum())])
st.caption("Turnover = annualised 90-day COGS ÷ current stock value (no stock history, so not a true average).")
plot(px.scatter(i, x="daily_demand", y="stock", color="status", size="stock_value", hover_name="product", title="Demand against stock"))
pick = st.multiselect("Status", sorted(i.status.unique()))
t = i[i.status.isin(pick)] if pick else i
cols = ["product","status","speed","stock","daily_demand","lead_days","reorder_point","order_qty","excess_value"]
st.dataframe(t[cols].round(1), hide_index=True, width="stretch")
st.download_button("Download reorder list", i[i.order_qty>0][cols].to_csv(index=False), "reorder_list.csv")
