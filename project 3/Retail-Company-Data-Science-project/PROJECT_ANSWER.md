# Exam answers: Part A: Retail Company case study

> **These figures come from SAMPLE (synthetic) data.** Run the project on the real `customers.csv` and `orders.csv`, then update every number here before submitting.

## Task 1: Data cleaning
| problem | rows_affected | action | reason |
|---|---|---|---|
| Exact duplicate rows in customers | 20 | Removed | They would double count |
| Exact duplicate rows in orders | 100 | Removed | They would double count |
| Inconsistent city names | 80 | Standardised spelling and case | One real value must have one label |
| Inconsistent category names | 270 | Standardised spelling and case | One real value must have one label |
| Invalid quantity (missing, <=0, >100 or fraction) | 40 | Removed | Not a plausible retail order |
| Price outliers (over 10x or under 1/10 of category median) | 30 | Replaced with category median | Likely entry errors; keeps the order for frequency and churn |
| Missing or invalid discount | 80 | Set to 0 | Assume no discount was recorded |
| Missing payment_mode | 60 | Filled 'Unknown' | Keep the row without guessing |
| Missing or implausible age | 100 | Filled with median age | Median is robust to extremes |

## Task 2: SQL business questions
Queries: `sql/business_questions.sql`

### 2.1 Monthly net revenue and growth
| month | net_revenue | mom_growth_pct |
|---|---|---|
| 2025-01 | 2867177.05 |  |
| 2025-02 | 4297268.96 | 49.88 |
| 2025-03 | 6949437.44 | 61.72 |
| 2025-04 | 5644611.06 | -18.78 |
| 2025-05 | 5432185.68 | -3.76 |
| 2025-06 | 6197474.39 | 14.09 |
| 2025-07 | 5919301.53 | -4.49 |
| 2025-08 | 6186761.92 | 4.52 |
| 2025-09 | 6365384.63 | 2.89 |
| 2025-10 | 6015062.73 | -5.5 |
| 2025-11 | 6038645.21 | 0.39 |
| 2025-12 | 5821716.39 | -3.59 |
| 2026-01 | 5474135.43 | -5.97 |
| 2026-02 | 4647141.09 | -15.11 |
| 2026-03 | 4245783.67 | -8.64 |
| 2026-04 | 4381979.5 | 3.21 |
| 2026-05 | 4380922.98 | -0.02 |
| 2026-06 | 3733288.52 | -14.78 |

### 2.2 Top 10 customers
| customer_id | net_revenue |
|---|---|
| C01461 | 569927.81 |
| C00634 | 454137.1 |
| C00569 | 440457.74 |
| C01098 | 418338.09 |
| C01592 | 366786.53 |
| C01504 | 358577.72 |
| C01705 | 343010.4 |
| C00473 | 341152.47 |
| C00136 | 340640.37 |
| C01248 | 333687.55 |

### 2.3 Return rate by category
| category | returned | shipped | return_rate_pct |
|---|---|---|---|
| Fashion | 1176 | 6109 | 19.25 |
| Electronics | 490 | 3975 | 12.33 |
| Beauty | 243 | 3149 | 7.72 |
| Home | 269 | 3894 | 6.91 |
| Grocery | 335 | 4919 | 6.81 |

### 2.3 Return rate by city
| city | returned | shipped | return_rate_pct |
|---|---|---|---|
| Chennai | 263 | 2263 | 11.62 |
| Mumbai | 573 | 4971 | 11.53 |
| Delhi | 473 | 4135 | 11.44 |
| Hyderabad | 525 | 4610 | 11.39 |
| Bengaluru | 454 | 4034 | 11.25 |
| Pune | 225 | 2033 | 11.07 |

### 2.4 Ordered in 2025 but not in April to June 2026
1,156 customers. Full list: `outputs/sql_Q4.csv`.

### 2.5 Top category in each city (window function)
| city | category | net_revenue |
|---|---|---|
| Bengaluru | Electronics | 8726424.4 |
| Chennai | Electronics | 5094454.8 |
| Delhi | Electronics | 10210393.33 |
| Hyderabad | Electronics | 10521031.76 |
| Mumbai | Electronics | 12189533.22 |
| Pune | Electronics | 4645541.07 |

## Task 3: Exploratory analysis
The findings and actions under each chart are in the notebook.

![Trend](outputs/chart1_trend.png)
![Category](outputs/chart2_category.png)
![City](outputs/chart3_city.png)
![Payment mode](outputs/chart4_payment.png)
![Discount](outputs/chart5_discount.png)
![Returns](outputs/chart6_returns.png)

### Do higher discounts go with higher quantities or more returns?
| discount | avg_quantity | return_rate_pct |
|---|---|---|
| 0% | 2.5 | 9.36 |
| 1-10% | 2.5 | 11.39 |
| 11-20% | 2.82 | 13.6 |
| 21%+ | 2.79 | 15.35 |

Both rise with discount. The quantity link is very weak (Spearman r about 0.07). This shows association, not cause.

## Task 4: Customer segmentation
RFM as of 30 June 2026, grouped with K-Means into 3 groups (best silhouette among 3 to 5 groups; 2 groups scored higher but is too coarse to act on).

| segment | customers | avg_recency_days | avg_orders | avg_revenue | action |
|---|---|---|---|---|---|
| Champions | 558 | 22.8 | 21.8 | 107059.4 | Early access and loyalty rewards |
| Lapsing | 582 | 380.2 | 1.8 | 6105.3 | One-time win-back offer |
| Regulars | 812 | 191.1 | 7.8 | 38554.0 | Bundles to raise basket value |

## Task 5: Churn prediction
Features use data up to 31 March 2026 only. Churn = no delivered order from 1 April to 30 June 2026.

| model | cv_auc | precision | recall | f1 | test_auc |
|---|---|---|---|---|---|
| Logistic regression | 0.884 | 0.9 | 0.784 | 0.838 | 0.916 |
| Random forest | 0.887 | 0.904 | 0.784 | 0.84 | 0.923 |

**Deploy:** the model with the best cross-validated AUC (`cv_auc`). The two are very close, so logistic regression is also a reasonable, easier-to-explain choice.

**Main factors:** days since last order, orders in the last 90 days, and total order count.

![Churn factors](outputs/churn_factors.png)

**Limits:** no data on complaints or delivery delays; rare buyers can look churned; city, age and plan come from the current customer file.

## Task 6: Manager report
- Dashboard: `outputs/dashboard.xlsx`
- One-page summary: `outputs/manager_summary.docx`

## Part B: Multiple choice (120 marks)

### Topic 1: Data cleaning

| Q | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 |
|---|---|---|---|---|---|---|---|---|---|---|
| Answer | B | D | A | C | B | A | D | C | A | B |

| Q | 11 | 12 | 13 | 14 | 15 | 16 | 17 | 18 | 19 | 20 |
|---|---|---|---|---|---|---|---|---|---|---|
| Answer | D | C | B | A | C | D | A | C | B | D |

### Topic 2: SQL

| Q | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 |
|---|---|---|---|---|---|---|---|---|---|---|
| Answer | C | A | D | B | A | C | B | D | C | A |

| Q | 11 | 12 | 13 | 14 | 15 | 16 | 17 | 18 | 19 | 20 |
|---|---|---|---|---|---|---|---|---|---|---|
| Answer | B | D | A | C | D | B | C | A | D | B |

### Topic 3: Exploratory analysis

| Q | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 |
|---|---|---|---|---|---|---|---|---|---|---|
| Answer | A | C | B | D | C | B | A | D | B | C |

| Q | 11 | 12 | 13 | 14 | 15 | 16 | 17 | 18 | 19 | 20 |
|---|---|---|---|---|---|---|---|---|---|---|
| Answer | D | A | C | B | A | D | B | D | C | A |

### Topic 4: Customer segmentation

| Q | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 |
|---|---|---|---|---|---|---|---|---|---|---|
| Answer | D | B | C | A | B | D | C | A | B | D |

| Q | 11 | 12 | 13 | 14 | 15 | 16 | 17 | 18 | 19 | 20 |
|---|---|---|---|---|---|---|---|---|---|---|
| Answer | B | A | C | D | C | A | D | B | A | C |

### Topic 5: Churn prediction

| Q | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 |
|---|---|---|---|---|---|---|---|---|---|---|
| Answer | B | C | A | D | C | A | D | B | A | C |

| Q | 11 | 12 | 13 | 14 | 15 | 16 | 17 | 18 | 19 | 20 |
|---|---|---|---|---|---|---|---|---|---|---|
| Answer | B | D | C | A | B | D | A | D | B | C |

### Topic 6: Reporting and dashboards

| Q | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 |
|---|---|---|---|---|---|---|---|---|---|---|
| Answer | C | D | B | A | D | B | C | A | B | D |

| Q | 11 | 12 | 13 | 14 | 15 | 16 | 17 | 18 | 19 | 20 |
|---|---|---|---|---|---|---|---|---|---|---|
| Answer | A | C | B | D | A | C | B | A | D | C |

## Part C: Coding problems (40 marks)

```python
import pandas as pd
import numpy as np


# Problem 1: order cleaning
def clean_orders(df):
    out = df.copy()
    out["category"] = out["category"].str.strip().str.title()
    out = out.drop_duplicates()
    out = out[~(out["quantity"] <= 0)].copy()
    out["unit_price"] = out["unit_price"].fillna(
        out.groupby("category")["unit_price"].transform("median"))
    return out


# Problem 2: longest buying streak (no pandas)
def longest_streak(dates):
    months = {int(d[:4]) * 12 + int(d[5:7]) for d in dates}
    best = 0
    for m in months:
        if m - 1 not in months:          # start of a streak
            length = 1
            while m + length in months:
                length += 1
            best = max(best, length)
    return best


# Problem 3: three-month moving average
def moving_average(df):
    d = df[df["status"] == "Delivered"].copy()
    d["month"] = pd.to_datetime(d["order_date"]).dt.to_period("M")
    d["net_revenue"] = d["quantity"] * d["unit_price"] * (1 - d["discount_pct"] / 100)
    monthly = d.groupby(["category", "month"])["net_revenue"].sum()
    end = d["month"].max()
    parts = []
    for category, s in monthly.groupby(level="category"):
        s = s.droplevel("category")
        s = s.reindex(pd.period_range(s.index.min(), end, freq="M"), fill_value=0)   # month with no sales = 0
        parts.append(pd.DataFrame({"month": s.index.astype(str), "category": category,
                                   "net_revenue": s.values,
                                   "moving_avg_3m": s.rolling(3).mean().values}))
    if not parts:
        return pd.DataFrame(columns=["month", "category", "net_revenue", "moving_avg_3m"])
    return pd.concat(parts, ignore_index=True)


# Problem 4: model metrics from scratch
def metrics(y_true, y_pred):
    pairs = list(zip(y_true, y_pred))
    tp = sum(t == 1 and p == 1 for t, p in pairs)
    fp = sum(t == 0 and p == 1 for t, p in pairs)
    fn = sum(t == 1 and p == 0 for t, p in pairs)
    correct = sum(t == p for t, p in pairs)
    div = lambda a, b: a / b if b else 0
    precision, recall = div(tp, tp + fp), div(tp, tp + fn)
    return {"precision": precision, "recall": recall,
            "f1": div(2 * precision * recall, precision + recall),
            "accuracy": div(correct, len(pairs))}


# Test runs
if __name__ == "__main__":
    test = pd.DataFrame({"category": [" grocery ", "Grocery", "Grocery", "Home", "Home"],
                         "quantity": [1, 1, 2, 0, 3],
                         "unit_price": [100, 100, np.nan, 50, 200]})
    c = clean_orders(test)
    print("Problem 1\n", c, sep="")
    assert len(c) == 3 and c.unit_price.tolist() == [100, 100, 200]
    # note: rows 0 and 1 differ only in spacing/case, so they become exact duplicates
    s = longest_streak(["2025-11-03", "2025-12-20", "2026-01-05", "2026-03-01", "2025-12-02"])
    print("\nProblem 2:", s)
    assert s == 3 and longest_streak([]) == 0

    sales = pd.DataFrame({"order_date": ["2026-01-05", "2026-02-05", "2026-03-05", "2026-04-05"],
                          "category": ["Home"] * 4, "quantity": [1] * 4,
                          "unit_price": [100, 200, 300, 400], "discount_pct": [0] * 4,
                          "status": ["Delivered"] * 4})
    r = moving_average(sales)
    print("\nProblem 3\n", r, sep="")
    assert r.moving_avg_3m.iloc[2:].tolist() == [200, 300] and r.moving_avg_3m.iloc[:2].isna().all()

    m = metrics([1,0,1,1,0,0,1,0], [1,1,0,1,1,0,1,0])
    print("\nProblem 4:", {k: round(v, 3) for k, v in m.items()})
    assert [round(v, 3) for v in m.values()] == [0.6, 0.75, 0.667, 0.625]
    assert metrics([0], [0])["f1"] == 0
    print("\nAll tests passed")
```

### Test run

```text
Problem 1
  category  quantity  unit_price
0  Grocery         1       100.0
2  Grocery         2       100.0
4     Home         3       200.0

Problem 2: 3

Problem 3
     month category  net_revenue  moving_avg_3m
0  2026-01     Home        100.0            NaN
1  2026-02     Home        200.0            NaN
2  2026-03     Home        300.0          200.0
3  2026-04     Home        400.0          300.0

Problem 4: {'precision': 0.6, 'recall': 0.75, 'f1': 0.667, 'accuracy': 0.625}

All tests passed
```
