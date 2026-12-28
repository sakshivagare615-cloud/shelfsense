import pandas as pd
import streamlit as st
from src import core

st.set_page_config(page_title="ShelfSense", page_icon="🛒", layout="wide")
st.markdown("""<style>
[data-testid="stSidebar"]{background:#12332F}
[data-testid="stSidebar"] :is(span,p,label,h2){color:#EAF5F2}
[data-testid="stSidebar"] [data-testid="stFileUploader"] :is(span,p,button,small){color:#12332F}
.tag{background:#FFF4D6;color:#12332F;border-left:8px solid #E8A317;border-radius:4px 16px 16px 4px;padding:14px 16px;margin-bottom:12px}
.tag span{display:block;font-size:.85rem}.tag b{font-size:1.6rem}
</style>""", unsafe_allow_html=True)

pg = st.navigation([st.Page(f"pages/{f}.py", title=t, icon=i) for f, t, i in [
    ("overview","Overview","🏠"), ("sales","Sales","📈"), ("stock","Inventory","📦"),
    ("suppliers","Suppliers","🚚"), ("forecast","Forecast","🔮"), ("users","Customers","👥"), ("insights","Insights","💡"), ("planner","Planner","🧮")]])

with st.sidebar:
    st.header("ShelfSense")
    up = st.file_uploader("Your sales CSV", type="csv", help=", ".join(core.NEED))
    try:
        raw = core.clean(pd.read_csv(up) if up else core.demo_sales())
    except ValueError as e:
        st.error(str(e))
        st.stop()
    if raw.empty:
        st.error("No valid rows. Check dates, qty, price and cost.")
        st.stop()
    stores = st.multiselect("Store", sorted(raw.store.unique()))
    cats = st.multiselect("Category", sorted(raw.category.unique()))
    dr = st.date_input("Date range", (raw.date.min(), raw.date.max()))
    z = st.slider("Safety factor (z)", 0.0, 3.0, 1.65)
    over = st.slider("Overstock if stock exceeds target ×", 1.0, 3.0, 1.5)
    st.caption("Inventory and supplier records are DEMO data." + ("" if up else " Sales are DEMO data too."))

st.session_state.cur = raw["currency"].iloc[0] if "currency" in raw else "₹"
if "currency" in raw:
    st.sidebar.caption("Real sales file: cost is assumed at 70% of price, so profit is illustrative.")
d = raw[raw.category.isin(cats)] if cats else raw
# stock is company-wide, so reorder maths uses all stores and full history
st.session_state.inv = core.inventory(d, core.demo_stock(raw).query("product_id in @d.product_id"), z=z, over=over)
if stores:
    d = d[d.store.isin(stores)]
if len(dr) == 2:
    d = d[d.date.between(pd.Timestamp(dr[0]), pd.Timestamp(dr[1]))]
if d.empty:
    st.warning("No sales match these filters.")
    st.stop()
st.session_state.sales = d
pg.run()
