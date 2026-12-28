from src.ui import *

d, i = data()
title("Business insights", "Each finding comes from the current filters, followed by an action.")
p = d.groupby("product").revenue.sum().sort_values(ascending=False)
n = max(1, round(len(p)*.2))
st.subheader("Revenue concentration")
st.write(f"The top {n} products bring {p.head(n).sum()/p.sum():.0%} of revenue. **Action:** check their stock first.")
m = d.groupby(d.date.dt.month_name()).revenue.sum()
st.subheader("Strongest calendar month")
st.write(f"{m.idxmax()} has the highest total revenue in this data. **Action:** review purchasing before it. Partial years can bias this.")
r = i[i.status=="Reorder"]
st.subheader("Stockout risk (demo stock)")
st.write(f"{len(r)} products are at or below reorder point. **Action:** order {r.order_qty.sum():,} units in total.")
o = i[i.excess_value>0]
st.subheader("Excess stock (demo stock)")
st.write(f"{len(o)} products hold {inr(o.excess_value.sum())} above target. **Action:** pause purchases and consider offers.")
