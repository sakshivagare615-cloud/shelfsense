import streamlit as st
import plotly.express as px

def data():
    return st.session_state.sales, st.session_state.inv

def title(text, note):
    st.title(text)
    st.caption(note)

def tags(items):
    """KPI cards styled like shelf price tags."""
    for col, (label, value) in zip(st.columns(len(items)), items):
        col.markdown(f'<div class="tag"><span>{label}</span><b>{value}</b></div>', unsafe_allow_html=True)

def inr(x):
    c = st.session_state.get("cur", "₹")
    if c != "₹":
        return f"{c}{x/1e6:.2f} M" if x >= 1e6 else f"{c}{x:,.0f}"
    return f"₹{x/1e7:.2f} Cr" if x >= 1e7 else f"₹{x/1e5:.2f} L" if x >= 1e5 else f"₹{x:,.0f}"

def plot(fig):
    fig.update_layout(paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="white", margin=dict(l=10, r=10, t=48, b=10))
    st.plotly_chart(fig, width="stretch")

px.defaults.color_discrete_sequence = ["#0F766E", "#E8A317", "#C2410C", "#4C6EF5", "#7A9E9A"]
