# Retail Company Data Science Project
Sales, returns, customer segments and churn for an online retailer (January 2025 to June 2026).

> **The included data is synthetic sample data.** All results come from it. Replace it with the real files before submitting.

## Contents
| Path | What it is |
|---|---|
| `notebooks/retail_analysis.ipynb` | Tasks 1 to 6 with outputs |
| `sql/business_questions.sql` | Task 2 queries (SQLite) |
| `data/raw`, `data/cleaned` | Input data, cleaned data and cleaning log |
| `outputs/dashboard.xlsx` | One-page Excel dashboard |
| `outputs/manager_summary.docx` | Manager summary |

## Run with your own data
1. Replace `data/raw/customers.csv` and `orders.csv` with the real files (same column names) and delete `data/raw/SAMPLE_DATA.txt`.
2. `pip install -r requirements.txt`
3. `jupyter nbconvert --to notebook --execute --inplace notebooks/retail_analysis.ipynb`
4. Read the cleaning log, category and city names, segment names and summary. Adjust if they do not fit your data.
