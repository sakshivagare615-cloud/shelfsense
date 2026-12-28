import numpy as np
import pandas as pd

NEED = ["date", "store", "customer_id", "product_id", "product", "category", "qty", "price", "cost"]

def demo_sales(seed=7):
    """Synthetic DEMO data. Not real business records."""
    r = np.random.default_rng(seed)
    cats = ["Grocery", "Dairy", "Personal Care", "Home", "Snacks"]
    days = pd.date_range("2025-07-01", "2026-12-27")
    rows = []
    for i in range(30):
        cost = r.uniform(20, 400)
        price = cost * r.uniform(1.1, 1.5)
        base, trend = r.gamma(2, 2), r.uniform(-.5, .8)
        lam = base * (1 + trend * np.linspace(0, 1, len(days))) * np.where(days.dayofweek >= 5, 1.4, 1)
        for d, q in zip(days, r.poisson(np.clip(lam, .05, None))):
            if q:
                rows.append((d, f"Store {r.integers(1,4)}", f"C{int(r.integers(1,401)**1.0):03d}", f"P{i:02d}",
                             f"{cats[i%5]} item {i//5+1}", cats[i%5], q, round(price, 2), round(cost, 2)))
    return pd.DataFrame(rows, columns=NEED)

def clean(df):
    miss = set(NEED) - set(df.columns)
    if miss:
        raise ValueError(f"Missing columns: {', '.join(sorted(miss))}")
    d = df.drop_duplicates().copy()
    d["date"] = pd.to_datetime(d["date"], errors="coerce")
    for c in ["qty", "price", "cost"]:
        d[c] = pd.to_numeric(d[c], errors="coerce")
    d = d.dropna(subset=NEED)
    d = d[(d.qty > 0) & (d.price > 0) & (d.cost >= 0)]
    d["revenue"] = d.qty * d.price
    d["profit"] = d.qty * (d.price - d.cost)
    return d

def demo_stock(d, seed=11):
    """DEMO inventory and supplier assignment."""
    r = np.random.default_rng(seed)
    p = d.groupby("product_id").agg(product=("product","first"), category=("category","first"), cost=("cost","last")).reset_index()
    avg = d.groupby("product_id").qty.sum() / max((d.date.max()-d.date.min()).days + 1, 1)
    n = len(p)
    p["stock"] = np.round(p.product_id.map(avg).values * r.uniform(2, 70, n)).astype(int)
    p["incoming"], p["reserved"] = 0, 0
    p["supplier"] = [f"Supplier {x}" for x in r.choice(list("ABCDE"), n)]
    p["lead_days"], p["moq"] = r.integers(3, 15, n), 10
    return p

def inventory(d, stock, z=1.65, review=14, over=1.5):
    end = d.date.max()
    days = pd.date_range(end - pd.Timedelta(days=89), end)
    daily = d[d.date >= days[0]].pivot_table(index="date", columns="product_id", values="qty", aggfunc="sum").reindex(days).fillna(0)
    p = stock.copy()
    p["daily_demand"] = p.product_id.map(daily.mean()).fillna(0)
    p["safety"] = z * p.product_id.map(daily.std()).fillna(0) * np.sqrt(p.lead_days)
    p["reorder_point"] = p.daily_demand * p.lead_days + p.safety
    pos = p.stock + p.incoming - p.reserved
    target = p.daily_demand * (p.lead_days + review) + p.safety
    need = (pos <= p.reorder_point) & (p.daily_demand > 0)
    p["order_qty"] = np.where(need, np.maximum(np.ceil(target - pos), p.moq), 0).astype(int)
    p["stock_value"] = p.stock * p.cost
    p["excess_value"] = np.clip(pos - target * over, 0, None) * p.cost
    p["status"] = np.select([p.daily_demand == 0, need, p.excess_value > 0], ["Non-moving", "Reorder", "Overstock"], "Healthy")
    p["speed"] = np.where(p.daily_demand >= p.daily_demand.quantile(.75), "Fast",
                 np.where(p.daily_demand <= p.daily_demand.quantile(.25), "Slow", "Medium"))
    return p

def customers(d):
    d = d[d.customer_id.astype(str) != "Guest"]
    c = d.groupby("customer_id").agg(last=("date","max"), visits=("date","nunique"), spend=("revenue","sum"))
    c["recency"] = (d.date.max() - c["last"]).dt.days
    active, loyal = c.recency <= 30, c.visits >= c.visits.median()
    c["segment"] = np.select([active & loyal, active, loyal], ["Champions", "Recent", "At risk"], "Inactive")
    return c.reset_index()

def forecast(d, pid, horizon=30):
    from statsmodels.tsa.holtwinters import ExponentialSmoothing
    days = pd.date_range(d.date.min(), d.date.max())
    s = d[d.product_id == pid].groupby("date").qty.sum().reindex(days, fill_value=0).astype(float)
    if len(s) < 120:
        raise ValueError("At least 120 days of history needed")
    models = {
        "Moving average": lambda t, h: np.repeat(t.iloc[-28:].mean(), h),
        "Holt-Winters": lambda t, h: np.clip(np.asarray(ExponentialSmoothing(t, trend="add", damped_trend=True, seasonal="add", seasonal_periods=7).fit().forecast(h)), 0, None),
    }
    # pick on validation window, report error on the later untouched test window
    tr, val, test = s.iloc[:-60], s.iloc[-60:-30], s.iloc[-30:]
    best = min(models, key=lambda m: np.abs(models[m](tr, 30) - val.values).mean())
    err = {m: models[m](s.iloc[:-30], 30) - test.values for m in models}
    scores = pd.DataFrame({m: {"MAE": np.abs(e).mean(), "RMSE": np.sqrt((e**2).mean())} for m, e in err.items()}).T.round(2)
    future = pd.Series(models[best](s, horizon), index=pd.date_range(days[-1] + pd.Timedelta(days=1), periods=horizon))
    return s, future, best, scores

def plan(daily, std, stock, incoming, lead, review, service, cost, price, order_cost, holding):
    from statistics import NormalDist
    safety = NormalDist().inv_cdf(service) * std * lead ** 0.5
    rop = daily * lead + safety
    pos = stock + incoming
    eoq = (2 * daily * 365 * order_cost / (cost * holding)) ** 0.5 if cost * holding > 0 else 0
    need = daily > 0 and pos <= rop
    qty = int(np.ceil(max(daily * (lead + review) + safety - pos, eoq))) if need else 0
    return {"safety": safety, "rop": rop, "eoq": eoq, "qty": qty,
            "cover": stock / daily if daily > 0 else None,
            "margin": (price - cost) / price if price > 0 else 0}

def discount_lift(price, cost, discount):
    """Extra unit sales needed to keep the same profit, or None if sold at or below cost."""
    new = price * (1 - discount) - cost
    return (price - cost) / new - 1 if new > 0 and price > cost else None
