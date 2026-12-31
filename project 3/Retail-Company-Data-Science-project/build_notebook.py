import nbformat as nbf
cells = []
def md(s): cells.append(nbf.v4.new_markdown_cell(s.strip()))
def code(s): cells.append(nbf.v4.new_code_cell(s.strip()))

md("""
# Retail Company: Data Science Case Study
Run all cells from top to bottom. Input: `data/raw/customers.csv` and `orders.csv`.
""")
code("""
import pathlib, sqlite3, re, difflib, warnings
import numpy as np, pandas as pd, matplotlib.pyplot as plt, seaborn as sns
from IPython.display import display, Markdown
warnings.filterwarnings("ignore", category=FutureWarning)
warnings.filterwarnings("ignore", message=".*select_dtypes.*")
ROOT = pathlib.Path.cwd().parent if pathlib.Path.cwd().name == "notebooks" else pathlib.Path.cwd()
RAW, CLEAN, OUT = ROOT/"data/raw", ROOT/"data/cleaned", ROOT/"outputs"
CLEAN.mkdir(exist_ok=True); OUT.mkdir(exist_ok=True); sns.set_theme(style="whitegrid")
customers = pd.read_csv(RAW/"customers.csv"); orders = pd.read_csv(RAW/"orders.csv")
print(customers.shape, orders.shape); display(customers.head(), orders.head())
""")

md("## Task 1: Data cleaning")
code("""
log = []
def note(problem, rows, action, reason):
    log.append({"problem": problem, "rows_affected": int(rows), "action": action, "reason": reason})

def tidy(s):
    return s.astype("string").str.strip().str.replace(r"\\s+", " ", regex=True)

def standardise(df, col, canon=None):
    before = df[col].astype("string")
    new = tidy(before)
    key = new.str.casefold()
    if canon:
        lookup = {c.casefold(): c for c in canon}
    else:   # most frequent spelling wins; prefer Title case
        lookup = {k: g.mode().iloc[0].title() for k, g in new.dropna().groupby(key.dropna())}
        counts = key.value_counts()
        for rare in counts[counts < 0.01 * len(df)].index:      # merge likely typos
            m = difflib.get_close_matches(rare, [k for k in counts.index if counts[k] >= 0.01*len(df)], 1, 0.85)
            if m: lookup[rare] = lookup[m[0]]
    df[col] = key.map(lookup).fillna(new)
    note(f"Inconsistent {col} names", (before.notna() & (before != df[col])).sum(), "Standardised spelling and case",
         "One real value must have one label")

def parse_dates(s):
    d = pd.to_datetime(s, format="%Y-%m-%d", errors="coerce")
    other = d.isna() & s.notna()
    if other.any(): d[other] = pd.to_datetime(s[other], format="mixed", dayfirst=True, errors="coerce")
    return d

for name, df in [("customers", customers), ("orders", orders)]:
    for c in df.select_dtypes("object"): df[c] = tidy(df[c]).replace("", pd.NA)
    n = df.duplicated().sum(); df.drop_duplicates(inplace=True)
    note(f"Exact duplicate rows in {name}", n, "Removed", "They would double count")
for name, df, key in [("customers", customers, "customer_id"), ("orders", orders, "order_id")]:
    n = df[key].isna().sum(); df.dropna(subset=[key], inplace=True)
    note(f"Missing {key}", n, "Removed", "Row cannot be identified")
    n = df.duplicated(key).sum(); df.drop_duplicates(key, inplace=True)
    note(f"Repeated {key} with different values", n, "Kept first row", "IDs must be unique")

standardise(customers, "city"); standardise(customers, "plan")
standardise(orders, "category"); standardise(orders, "payment_mode", ["UPI", "Card", "COD", "NetBanking"])
standardise(orders, "status", ["Delivered", "Returned", "Cancelled"])

customers["signup_date"] = parse_dates(customers.signup_date)
orders["order_date"] = parse_dates(orders.order_date)
for c in ["quantity", "unit_price", "discount_pct"]: orders[c] = pd.to_numeric(orders[c], errors="coerce")
customers["age"] = pd.to_numeric(customers.age, errors="coerce")

def drop(mask, problem, reason):
    global orders
    note(problem, mask.sum(), "Removed", reason); orders = orders[~mask].copy()

drop(orders.customer_id.isna() | ~orders.customer_id.isin(customers.customer_id), "Order with missing or unknown customer", "Cannot be linked to a customer")
drop(~orders.order_date.between("2025-01-01", "2026-06-30"), "Missing or out-of-range order date", "Outside the study period")
drop(~orders.status.isin(["Delivered", "Returned", "Cancelled"]), "Missing or unknown status", "Revenue rule needs status")
drop(orders.quantity.isna() | (orders.quantity <= 0) | (orders.quantity > 100) | (orders.quantity % 1 != 0),
     "Invalid quantity (missing, <=0, >100 or fraction)", "Not a plausible retail order")
drop(orders.category.isna() | orders.unit_price.isna() | (orders.unit_price <= 0), "Missing category or invalid price", "Revenue cannot be trusted")

med = orders.groupby("category").unit_price.transform("median")
out = (orders.unit_price > 10 * med) | (orders.unit_price < med / 10)
note("Price outliers (over 10x or under 1/10 of category median)", out.sum(), "Replaced with category median",
     "Likely entry errors; keeps the order for frequency and churn")
orders.loc[out, "unit_price"] = med[out]

bad = orders.discount_pct.isna() | ~orders.discount_pct.between(0, 100)
note("Missing or invalid discount", bad.sum(), "Set to 0", "Assume no discount was recorded"); orders.loc[bad, "discount_pct"] = 0
for df, c in [(orders, "payment_mode"), (customers, "city"), (customers, "plan")]:
    note(f"Missing {c}", df[c].isna().sum(), "Filled 'Unknown'", "Keep the row without guessing"); df[c] = df[c].fillna("Unknown")
bad = customers.age.isna() | ~customers.age.between(10, 100)
note("Missing or implausible age", bad.sum(), "Filled with median age", "Median is robust to extremes")
customers.loc[bad, "age"] = customers.age[~bad].median()
note("Missing signup date", customers.signup_date.isna().sum(), "Left blank", "No reliable replacement")

orders["quantity"] = orders.quantity.astype(int)
orders["net_revenue"] = np.where(orders.status == "Delivered", orders.quantity*orders.unit_price*(1-orders.discount_pct/100), 0)
log = pd.DataFrame(log); log.to_csv(CLEAN/"cleaning_log.csv", index=False)
customers.to_csv(CLEAN/"customers_clean.csv", index=False, date_format="%Y-%m-%d")
orders.to_csv(CLEAN/"orders_clean.csv", index=False, date_format="%Y-%m-%d")
display(log[log.rows_affected > 0]); print(customers.shape, orders.shape)
print("Categories:", sorted(orders.category.unique()), "| Cities:", sorted(customers.city.unique()))
""")

md("## Task 2: SQL business questions\nThe queries are read from `sql/business_questions.sql` and run on SQLite.")
code("""
con = sqlite3.connect(":memory:")
for name, df in [("customers", customers), ("orders", orders)]:
    d = df.copy()
    for c in d.select_dtypes("datetime"): d[c] = d[c].dt.strftime("%Y-%m-%d")
    d.to_sql(name, con, index=False)
text = (ROOT/"sql/business_questions.sql").read_text()
results = {}
for block in re.split(r"(?m)^-- (?=Q\\d)", text)[1:]:
    title, sql = block.split("\\n", 1)
    r = pd.read_sql(sql, con); qid = title.split(":")[0]; results[qid] = r
    r.to_csv(OUT/f"sql_{qid}.csv", index=False)
    display(Markdown(f"**{title}** ({len(r)} rows)"), r if len(r) <= 20 else r.head(10))
""")

md("## Task 3: Exploratory analysis")
code("""
dlv = orders[orders.status == "Delivered"].merge(customers[["customer_id", "city"]], on="customer_id")
shipped = orders[orders.status != "Cancelled"].assign(returned=lambda d: (d.status == "Returned").astype(int))
def show(name, finding, action):
    plt.tight_layout(); plt.savefig(OUT/f"{name}.png", dpi=130); plt.show()
    display(Markdown(f"**Finding:** {finding}\\n\\n**Action:** {action}"))

m = dlv.groupby(dlv.order_date.dt.to_period("M")).net_revenue.sum()
m.plot(figsize=(9, 3.5), marker="o", title="Monthly net revenue (INR)")
q_now, q_prev = m.iloc[-3:].sum(), m.iloc[-6:-3].sum()
show("chart1_trend", f"Best month was {m.idxmax()} and weakest {m.idxmin()}. April-June 2026 was {100*(q_now/q_prev-1):+.1f}% against the previous quarter.",
     "Review what differed in the weak months (stock, offers, marketing) and plan campaigns ahead of them.")

cat = dlv.groupby("category").net_revenue.sum().sort_values(ascending=False)
cat.plot.bar(title="Net revenue by category")
show("chart2_category", f"{cat.index[0]} brings {100*cat.iloc[0]/cat.sum():.0f}% of revenue; {cat.index[-1]} brings {100*cat.iloc[-1]/cat.sum():.0f}%.",
     f"Protect stock and service in {cat.index[0]}; test bundles that add {cat.index[-1]} items.")

city = dlv.groupby("city").net_revenue.sum().sort_values(ascending=False)
city.plot.bar(title="Net revenue by city")
show("chart3_city", f"{city.index[0]} is the largest city ({100*city.iloc[0]/city.sum():.0f}% of revenue).",
     f"Keep delivery strong in {city.index[0]} and trial targeted offers in {city.index[-1]}.")

pay = shipped[shipped.payment_mode != "Unknown"].groupby("payment_mode").returned.mean().mul(100).sort_values(ascending=False)
pay.plot.bar(title="Return rate % by payment mode")
show("chart4_payment", f"{pay.index[0]} has the highest return rate ({pay.iloc[0]:.1f}%) and {pay.index[-1]} the lowest ({pay.iloc[-1]:.1f}%).",
     "Check whether the gap is large and stable before changing payment rules; consider order confirmation for the highest group.")

disc = shipped.assign(band=pd.cut(shipped.discount_pct, [-1, 0, 10, 20, 100], labels=["0", "1-10", "11-20", "21+"]))
g = disc.groupby("band", observed=True).agg(orders=("order_id", "count"), avg_quantity=("quantity", "mean"), return_pct=("returned", "mean"))
g["return_pct"] *= 100
g[["avg_quantity", "return_pct"]].plot.bar(subplots=True, layout=(1, 2), figsize=(9, 3.5), legend=False)
display(g.round(2))
show("chart5_discount", f"From the lowest to highest discount band, average quantity goes {g.avg_quantity.iloc[0]:.2f} to {g.avg_quantity.iloc[-1]:.2f} and return rate {g.return_pct.iloc[0]:.1f}% to {g.return_pct.iloc[-1]:.1f}%.",
     "Test discount levels with an A/B experiment and judge them on net revenue after returns.")

rr = results["Q3a"]
sns.barplot(data=rr, x="category", y="return_rate_pct")
plt.title("Return rate % by category")
show("chart6_returns", f"{rr.category.iloc[0]} is returned most ({rr.return_rate_pct.iloc[0]:.1f}%).",
     f"Record return reasons for {rr.category.iloc[0]} and fix the top ones (size guides, photos, packaging).")
""")

md("### Do higher discounts go with higher quantities or more returns?")
code("""
from scipy.stats import spearmanr, chi2_contingency
rq, pq = spearmanr(shipped.discount_pct, shipped.quantity)
_, pr, _, _ = chi2_contingency(pd.crosstab(disc.band, disc.returned))
def verdict(p): return "statistically significant" if p < 0.05 else "not statistically significant"
display(Markdown(f"- Discount vs quantity: Spearman r = {rq:.3f}, p = {pq:.2g} ({verdict(pq)}).\\n"
 f"- Discount band vs returns: chi-square p = {pr:.2g} ({verdict(pr)}).\\n"
 "- This is association, not proof of cause: discounts were not assigned at random. Small effects can be significant in large data."))
""")

md("""
## Task 4: Customer segmentation (RFM + K-Means)
Delivered orders, as of 30 June 2026. Customers with no delivered order are not segmented.
""")
code("""
from sklearn.preprocessing import StandardScaler
from sklearn.cluster import KMeans
from sklearn.metrics import silhouette_score
asof = pd.Timestamp("2026-06-30")
rfm = dlv.groupby("customer_id").agg(recency=("order_date", lambda s: (asof - s.max()).days),
      frequency=("order_id", "nunique"), monetary=("net_revenue", "sum"))
X = StandardScaler().fit_transform(np.log1p(rfm))
scores = {k: silhouette_score(X, KMeans(k, n_init=10, random_state=42).fit_predict(X)) for k in range(2, 7)}
inertia = {k: KMeans(k, n_init=10, random_state=42).fit(X).inertia_ for k in range(2, 7)}
fig, ax = plt.subplots(1, 2, figsize=(9, 3))
ax[0].plot(*zip(*scores.items()), marker="o"); ax[0].set_title("Silhouette")
ax[1].plot(*zip(*inertia.items()), marker="o"); ax[1].set_title("Elbow (inertia)")
plt.tight_layout(); plt.show()
K = max(range(3, 6), key=scores.get)
display(Markdown(f"**Chosen K = {K}**: best silhouette ({scores[K]:.2f}) among 3 to 5 groups. Two groups (silhouette {scores[2]:.2f}) "
                 "is too coarse for different marketing actions, and more than five is hard to act on."))
rfm["cluster"] = KMeans(K, n_init=10, random_state=42).fit_predict(X)
prof = rfm.groupby("cluster")[["recency", "frequency", "monetary"]].mean()
# rank clusters from best to worst on the three measures together
score = prof.recency.rank(ascending=False) + prof.frequency.rank() + prof.monetary.rank()
order = score.sort_values(ascending=False).index
names = {3: ["Champions", "Regulars", "Lapsing"], 4: ["Champions", "Loyal", "Occasional", "Lapsing"],
         5: ["Champions", "Loyal", "Potential", "Occasional", "Lapsing"]}[K]
actions = {"Champions": "Early access and loyalty rewards; avoid unnecessary discounts",
           "Loyal": "Cross-sell related categories", "Regulars": "Bundles to raise basket value",
           "Potential": "Offer a plan upgrade", "Occasional": "Reminder with a small time-limited offer",
           "Lapsing": "Win-back message with a one-time offer"}
mapping = dict(zip(order, names)); rfm["segment"] = rfm.cluster.map(mapping)
segments = rfm.groupby("segment").agg(customers=("recency", "size"), recency_days=("recency", "mean"),
    orders=("frequency", "mean"), revenue_each=("monetary", "mean"), total_revenue=("monetary", "sum")).loc[names].round(1)
segments["action"] = [actions[n] for n in names]
display(segments); rfm.to_csv(OUT/"customer_segments.csv")
print("Check that each name fits its recency, frequency and revenue above; rename if needed.")
""")

md("""
## Task 5: Churn prediction
**Churn** = no delivered order from 1 April to 30 June 2026. **Features** use orders up to 31 March 2026 only,
for customers with a delivered order by then.
""")
code("""
CUT = pd.Timestamp("2026-03-31")
past = orders[orders.order_date <= CUT]
pdl = past[past.status == "Delivered"]
f = pdl.groupby("customer_id").agg(last=("order_date", "max"), first=("order_date", "min"),
    frequency=("order_id", "nunique"), monetary=("net_revenue", "sum"), avg_value=("net_revenue", "mean"),
    categories=("category", "nunique"))
f["recency"] = (CUT - f["last"]).dt.days
f["tenure"] = (CUT - f["first"]).dt.days
f["orders_last_90d"] = pdl[pdl.order_date > CUT - pd.Timedelta(days=90)].groupby("customer_id").size()
allp = past.groupby("customer_id")
f["return_rate"] = allp.status.apply(lambda s: (s == "Returned").mean())
f["cancel_rate"] = allp.status.apply(lambda s: (s == "Cancelled").mean())
f["avg_discount"] = allp.discount_pct.mean()
f["cod_share"] = allp.payment_mode.apply(lambda s: (s == "COD").mean())
f["orders_last_90d"] = f.orders_last_90d.fillna(0)
f = f.drop(columns=["last", "first"]).join(customers.set_index("customer_id")[["age", "city", "plan"]])
active = set(orders[(orders.status == "Delivered") & orders.order_date.between("2026-04-01", "2026-06-30")].customer_id)
y = pd.Series((~f.index.isin(active)).astype(int), index=f.index, name="churn")
X = pd.get_dummies(f, columns=["city", "plan"], drop_first=True, dtype=int)
assert past.order_date.max() <= CUT
print(f"{len(X)} customers, churn rate {y.mean():.1%}")
""")
code("""
from sklearn.model_selection import train_test_split, StratifiedKFold, cross_val_score
from sklearn.pipeline import make_pipeline
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import precision_score, recall_score, f1_score, roc_auc_score, confusion_matrix
from sklearn.inspection import permutation_importance
Xtr, Xte, ytr, yte = train_test_split(X, y, test_size=0.25, stratify=y, random_state=42)
models = {"Logistic regression": make_pipeline(StandardScaler(), LogisticRegression(max_iter=2000, class_weight="balanced")),
          "Random forest": RandomForestClassifier(n_estimators=300, min_samples_leaf=10, class_weight="balanced", random_state=42)}
rows = {}
for name, mdl in models.items():
    cv = cross_val_score(mdl, Xtr, ytr, cv=StratifiedKFold(5, shuffle=True, random_state=42), scoring="roc_auc")
    mdl.fit(Xtr, ytr); pred = mdl.predict(Xte); prob = mdl.predict_proba(Xte)[:, 1]
    rows[name] = {"cv_auc": cv.mean(), "precision": precision_score(yte, pred), "recall": recall_score(yte, pred),
                  "f1": f1_score(yte, pred), "test_auc": roc_auc_score(yte, prob)}
    print(name, "confusion matrix [[TN FP][FN TP]]:", confusion_matrix(yte, pred).tolist())
res = pd.DataFrame(rows).T.round(3); display(res); res.to_csv(OUT/"model_comparison.csv")
best = res.cv_auc.idxmax()   # choose on training folds, not on the test set
auc = res.loc[best, "test_auc"]
quality = "good" if auc >= .8 else "moderate" if auc >= .65 else "weak"
display(Markdown(f"**Deploy: {best}** (best cross-validated AUC). Test AUC {auc:.2f} is {quality}. If the two models are very close, logistic regression is an easier-to-explain alternative."))
""")
code("""
imp = permutation_importance(models[best], Xte, yte, n_repeats=10, random_state=42, scoring="roc_auc")
imp = pd.Series(imp.importances_mean, index=X.columns).sort_values(ascending=False)
imp.head(8)[::-1].plot.barh(title=f"Churn factors: {best}"); plt.tight_layout(); plt.savefig(OUT/"churn_factors.png", dpi=130); plt.show()
top = list(imp.head(3).index)
display(pd.DataFrame({"churned": f[y == 1].mean(numeric_only=True), "retained": f[y == 0].mean(numeric_only=True)}).round(2))
display(Markdown(f"**Main factors:** {', '.join(top)}. These are associations, not causes.\\n\\n"
  "**What limits the model:** there is no data on complaints, delivery delays, browsing or competitors; "
  "some customers buy rarely, so a 3-month silence is not always a real loss; and plan, city and age are taken "
  "from the current customer file, which may differ from their values on 31 March."))
model = models[best].fit(X, y)
pd.DataFrame({"customer_id": X.index, "churn_score": model.predict_proba(X)[:, 1].round(3)}).sort_values(
    "churn_score", ascending=False).to_csv(OUT/"churn_scores.csv", index=False)
""")

md("## Task 6: Dashboard and manager summary")
code("""
exec((ROOT/"report.py").read_text())
""")
nb = nbf.v4.new_notebook(cells=cells)
nb.metadata["kernelspec"] = {"name": "python3", "display_name": "Python 3", "language": "python"}
nbf.write(nb, "notebooks/retail_analysis.ipynb")
