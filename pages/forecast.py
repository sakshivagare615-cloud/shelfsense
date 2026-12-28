import pandas as pd, plotly.express as px
from src import core
from src.ui import *

d, _ = data()
title("Demand forecast", "Estimates only, not guaranteed future sales.")
names = d.drop_duplicates("product_id").set_index("product_id")["product"]
pid = st.selectbox("Product", names.index, format_func=names.get)
h = st.slider("Days ahead", 7, 90, 30)
try:
    s, f, best, scores = core.forecast(d, pid, h)
except ValueError as e:
    st.warning(str(e)); st.stop()
change = (f.mean()/s.iloc[-30:].mean()-1)*100 if s.iloc[-30:].mean() else 0
tags([("Expected units", f"{f.sum():,.0f}"), ("Model used", best), ("Against last 30 days", f"{change:+.0f}%")])
line = pd.concat([pd.DataFrame({"date":s.index[-120:], "units":s.values[-120:], "type":"Actual"}), pd.DataFrame({"date":f.index, "units":f.values, "type":"Forecast"})])
plot(px.line(line, x="date", y="units", color="type", title="Daily demand"))
st.write("Error on the last 30 days (lower is better; Moving average is the baseline)")
st.dataframe(scores)
