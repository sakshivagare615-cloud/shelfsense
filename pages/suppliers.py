import numpy as np, pandas as pd, plotly.express as px
from src.ui import *

title("Suppliers", "DEMO purchase orders. These results do not describe any real supplier.")
r = np.random.default_rng(3)
o = pd.DataFrame({"supplier": [f"Supplier {x}" for x in r.choice(list("ABCDE"), 200)], "ordered": r.integers(50,300,200), "delay": r.integers(-2,7,200)})
o["received"] = (o.ordered * r.uniform(.85,1,200)).astype(int)
o["rejected"] = (o.received * r.uniform(0,.06,200)).astype(int)
g = o.groupby("supplier").agg(orders=("ordered","size"), on_time=("delay", lambda x:(x<=0).mean()*100), avg_delay=("delay", lambda x:x.clip(lower=0).mean()), ordered=("ordered","sum"), received=("received","sum"), rejected=("rejected","sum")).reset_index()
g["fulfilment"] = g.received / g.ordered * 100
g["reliability"] = .5*g.on_time + .5*(g.received-g.rejected)/g.ordered*100
g = g.sort_values("reliability", ascending=False)
tags([("Best supplier", g.supplier.iloc[0]), ("Needs improvement", g.supplier.iloc[-1])])
plot(px.bar(g, x="supplier", y=["on_time","fulfilment","reliability"], barmode="group", title="Performance (%)"))
st.dataframe(g.round(1), hide_index=True, width="stretch")
st.caption("Reliability = 50% on-time rate + 50% accepted share of ordered quantity.")
