import plotly.express as px
from src.ui import *

d, _ = data()
title("Sales", "Which products, categories and stores earn the most.")
metric = st.radio("Measure", ["revenue","profit","qty"], horizontal=True)
p = d.groupby("product")[metric].sum()
a, b = st.columns(2)
with a: plot(px.bar(p.nlargest(10).sort_values(), orientation="h", title="Top 10 products"))
with b: plot(px.bar(p.nsmallest(10), orientation="h", title="Bottom 10 products"))
a, b = st.columns(2)
with a: plot(px.pie(d, names="category", values=metric, hole=.55, title="Category share"))
with b: plot(px.bar(d.groupby("store", as_index=False)[metric].sum(), x="store", y=metric, title="Stores"))
