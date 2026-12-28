import plotly.express as px
from src import core
from src.ui import *

d, _ = data()
title("Customer analytics", "Segments use recency (30 days) and median visit days.")
c = core.customers(d)
tags([("Customers", len(c)), ("Repeat rate", f"{(c.visits>1).mean():.0%}"), ("Average spend", inr(c.spend.mean()))])
a, b = st.columns(2)
with a: plot(px.pie(c, names="segment", hole=.55, title="Customer segments"))
with b: plot(px.scatter(c, x="recency", y="spend", color="segment", title="Recency against spend"))
st.subheader("Top customers")
st.dataframe(c.nlargest(15,"spend")[["customer_id","segment","visits","spend","recency"]], hide_index=True, width="stretch")
