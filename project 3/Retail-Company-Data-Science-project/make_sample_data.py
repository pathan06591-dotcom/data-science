"""Creates SAMPLE customers.csv and orders.csv. Never overwrites existing files."""
import pathlib, numpy as np, pandas as pd
RAW = pathlib.Path(__file__).parent / "data" / "raw"
if (RAW / "customers.csv").exists() or (RAW / "orders.csv").exists():
    raise SystemExit("data/raw already has data; nothing changed.")
rng = np.random.default_rng(7)
N = 2000
cities = ["Hyderabad", "Mumbai", "Delhi", "Bengaluru", "Chennai", "Pune"]
cust = pd.DataFrame({
    "customer_id": [f"C{i:05d}" for i in range(1, N + 1)],
    "city": rng.choice(cities, N, p=[.2, .22, .2, .18, .1, .1]),
    "age": rng.integers(18, 66, N).astype(float),
    "signup_date": pd.to_datetime("2023-06-01") + pd.to_timedelta(rng.integers(0, 850, N), "D"),
    "plan": rng.choice(["Free", "Silver", "Gold"], N, p=[.6, .25, .15])})
price = {"Electronics": 6000, "Fashion": 1200, "Home": 2200, "Grocery": 350, "Beauty": 700}
start, end = pd.Timestamp("2025-01-01"), pd.Timestamp("2026-06-30")
rows = []
for c in cust.itertuples():
    rate = rng.gamma(1.4, 1 / 1.4) * {"Free": .8, "Silver": 1.2, "Gold": 1.6}[c.plan]   # orders per month
    life = rng.exponential({"Free": 450, "Silver": 750, "Gold": 1100}[c.plan])            # days until lapse
    first = max(start, c.signup_date) + pd.Timedelta(days=int(rng.integers(0, 90)))
    d = first
    while d <= min(end, first + pd.Timedelta(days=int(life))):
        cat = rng.choice(list(price), p=[.18, .28, .18, .22, .14])
        disc = int(rng.choice([0, 5, 10, 20, 30], p=[.35, .2, .2, .15, .1]))
        ret = {"Fashion": .17, "Electronics": .1}.get(cat, .05) + .002 * disc
        u = rng.random()
        status = "Returned" if u < ret else "Cancelled" if u < ret + .06 else "Delivered"
        rows.append((c.customer_id, d, cat, int(rng.integers(1, 5)) + int(disc >= 20 and rng.random() < .3),
                     round(price[cat] * rng.lognormal(0, .35), 2), disc,
                     rng.choice(["UPI", "Card", "COD", "NetBanking"], p=[.45, .27, .2, .08]), status))
        d += pd.Timedelta(days=int(rng.exponential(30 / rate)) + 1)
o = pd.DataFrame(rows, columns="customer_id order_date category quantity unit_price discount_pct payment_mode status".split())
o.insert(0, "order_id", [f"O{i:06d}" for i in range(1, len(o) + 1)])

# inject data quality problems
pick = lambda n: rng.choice(len(o), n, replace=False)
o.loc[pick(150), "category"] = o.category.str.lower()
o.loc[pick(120), "category"] = o.category.str.upper() + " "
o.loc[pick(40), "quantity"] = rng.choice([-2, -1, 0, 500], 40)
o.loc[pick(30), "unit_price"] *= 50
o.loc[pick(80), "discount_pct"] = np.nan
o.loc[pick(60), "payment_mode"] = np.nan
o = pd.concat([o, o.sample(100, random_state=1)]).sample(frac=1, random_state=2)
cust.loc[rng.choice(N, 100, replace=False), "age"] = np.nan
cust.loc[rng.choice(N, 80, replace=False), "city"] = cust.city.str.lower()
cust = pd.concat([cust, cust.sample(20, random_state=3)])
RAW.mkdir(parents=True, exist_ok=True)
cust.to_csv(RAW / "customers.csv", index=False, date_format="%Y-%m-%d")
o.to_csv(RAW / "orders.csv", index=False, date_format="%Y-%m-%d")
(RAW / "SAMPLE_DATA.txt").write_text("These CSVs are synthetic. Delete this file when you add the real ones.\n")
print(len(cust), "customers,", len(o), "orders written")
