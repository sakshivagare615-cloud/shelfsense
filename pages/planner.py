import pandas as pd
from src import core
from src.ui import *

d, i = data()
title("Reorder planner", "Change the inputs to test a purchase decision. Defaults come from sales and demo stock.")
names = i.set_index("product_id")["product"]
pid = st.selectbox("Product", names.index, format_func=names.get)
row = i.set_index("product_id").loc[pid]
s = d[d.product_id == pid]
if s.empty:
    st.warning("No sales for this product with the current filters."); st.stop()
daily = s.groupby("date").qty.sum().reindex(pd.date_range(d.date.max() - pd.Timedelta(days=89), d.date.max()), fill_value=0)
a, b, c = st.columns(3)
k = str(pid)
dem = a.number_input("Daily demand (units)", 0.0, value=float(round(daily.mean(), 2)), key="d"+k)
stock = a.number_input("Current stock", 0, value=int(row.stock), key="s"+k)
incoming = a.number_input("Incoming stock", 0, value=0, key="i"+k)
lead = b.number_input("Lead time (days)", 1, 120, int(row.lead_days), key="l"+k)
review = b.number_input("Review period (days)", 1, 90, 14)
service = b.slider("Service level %", 80, 99, 95) / 100
cost = c.number_input("Unit cost", 0.01, value=max(0.01, float(s.cost.iloc[-1])), key="c"+k)
price = c.number_input("Selling price", 0.01, value=max(0.01, float(s.price.iloc[-1])), key="p"+k)
order_cost = c.number_input("Cost per order", 0.0, value=200.0)
holding = c.number_input("Yearly holding cost % of unit cost", 1.0, 100.0, 20.0) / 100
r = core.plan(dem, daily.std(), stock, incoming, lead, review, service, cost, price, order_cost, holding)
tags([("Order now", f"{r['qty']:,} units"), ("Reorder point", f"{r['rop']:,.0f}"), ("Safety stock", f"{r['safety']:,.0f}")])
tags([("Stock lasts", f"{r['cover']:,.0f} days" if r['cover'] is not None else "No demand"), ("Economic order qty", f"{r['eoq']:,.0f}"), ("Gross margin", f"{r['margin']:.0%}")])
if r["qty"]:
    st.warning(f"Reorder now. This purchase costs {inr(r['qty']*cost)}.")
    if r["cover"] < lead:
        st.error("Stock may run out before the delivery arrives.")
else:
    st.success("No order needed now.")
st.subheader("Discount check")
disc = st.slider("Discount %", 0, 50, 10) / 100
lift = core.discount_lift(price, cost, disc)
if lift is None:
    st.error("This price gives no profit per unit.")
else:
    st.info(f"Sales must rise {lift:.0%} to earn the same gross profit as without the discount.")
with st.expander("Formulas used"):
    st.markdown("Safety stock = z × daily std × √lead time  \nReorder point = daily demand × lead time + safety stock  \nEOQ = √(2 × yearly demand × order cost ÷ yearly holding cost per unit)  \nOrder = larger of EOQ and the gap to target stock, only at or below the reorder point")
