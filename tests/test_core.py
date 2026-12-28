import pytest
from src import core

d = core.clean(core.demo_sales())

def test_revenue_profit():
    assert (d.revenue == d.qty*d.price).all() and (d.profit <= d.revenue).all()

def test_reorder_never_negative():
    i = core.inventory(d, core.demo_stock(d))
    assert (i.order_qty >= 0).all() and (i.excess_value >= 0).all()

def test_missing_column():
    with pytest.raises(ValueError):
        core.clean(d.drop(columns=["qty","revenue"]))

def test_forecast():
    _, f, _, _ = core.forecast(d, "P00", 30)
    assert len(f) == 30 and (f >= 0).all() and f.index[0] > d.date.max()

def test_convert():
    import pandas as pd
    from prepare_data import convert
    row = dict(Invoice="1", StockCode="85123A", Description="Holder", Quantity=2, InvoiceDate="2011-01-01 10:00", Price=3.0, **{"Customer ID": None}, Country="UK")
    out = convert(pd.DataFrame([row, {**row, "InvoiceDate": "2011-01-01 11:00"}, {**row, "Invoice": "C2"}]))
    assert out.qty.sum() == 4 and out.customer_id.iloc[0] == "Guest"

def test_plan():
    r = core.plan(10, 0, 20, 0, 5, 10, .95, 50, 100, 100, .2)
    assert r["rop"] == 50 and r["qty"] >= 130 and r["cover"] == 2
    assert core.plan(10, 0, 500, 0, 5, 10, .95, 50, 100, 100, .2)["qty"] == 0
    assert core.discount_lift(100, 50, .1) == pytest.approx(0.25)
    assert core.discount_lift(100, 95, .1) is None
