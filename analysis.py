"""E-commerce sales analysis — UCI Online Retail dataset.
Cleans transaction lines, separates cancellations, and produces
summary tables + charts used in README.md. Run: python analysis.py
"""
import sqlite3
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

ROOT = Path(__file__).resolve().parent
df = pd.read_csv(ROOT / "data" / "online_retail.csv", encoding="ISO-8859-1",
                 parse_dates=["InvoiceDate"], dtype={"InvoiceNo": str, "StockCode": str, "CustomerID": str})
raw_rows = len(df)
df["Revenue"] = df["Quantity"] * df["UnitPrice"]
df["IsCancellation"] = df["InvoiceNo"].str.startswith("C", na=False)

# Sales = positive, non-cancelled lines with a real price
sales = df[(~df["IsCancellation"]) & (df["Quantity"] > 0) & (df["UnitPrice"] > 0)].copy()
cancels = df[df["IsCancellation"]].copy()

monthly = sales.set_index("InvoiceDate").resample("M").agg(
    revenue=("Revenue", "sum"), orders=("InvoiceNo", "nunique"),
    customers=("CustomerID", "nunique")).round(2)
monthly.index = monthly.index.strftime("%Y-%m")
# Dec 2011 is partial (data ends 9 Dec) — flag it, don't compare it raw
monthly["note"] = ""
monthly.loc[monthly.index[-1], "note"] = "partial month (data ends 9 Dec 2011)"

top_products = (sales.groupby("Description")["Revenue"].sum()
                .sort_values(ascending=False).head(10).round(2))
top_countries = (sales.groupby("Country")["Revenue"].sum()
                 .sort_values(ascending=False).head(10).round(2))
uk_share = top_countries.get("United Kingdom", 0) / sales["Revenue"].sum() * 100

# RFM-style customer summary (identified customers only)
cust = sales.dropna(subset=["CustomerID"]).groupby("CustomerID").agg(
    orders=("InvoiceNo", "nunique"), revenue=("Revenue", "sum"),
    last_purchase=("InvoiceDate", "max"))
repeat_share = (cust["orders"] > 1).mean() * 100
top10_cust_share = cust["revenue"].nlargest(max(1, len(cust)//10)).sum() / cust["revenue"].sum() * 100

summary = {
    "raw_rows": raw_rows,
    "sales_rows": len(sales),
    "cancellation_rows": len(cancels),
    "cancellation_value_gbp": round(cancels["Revenue"].sum(), 2),
    "total_revenue_gbp": round(sales["Revenue"].sum(), 2),
    "orders": int(sales["InvoiceNo"].nunique()),
    "identified_customers": int(sales["CustomerID"].nunique()),
    "missing_customer_rows_pct": round(sales["CustomerID"].isna().mean()*100, 1),
    "avg_order_value_gbp": round(sales.groupby("InvoiceNo")["Revenue"].sum().mean(), 2),
    "uk_revenue_share_pct": round(uk_share, 1),
    "repeat_customer_share_pct": round(repeat_share, 1),
    "top10pct_customers_revenue_share_pct": round(top10_cust_share, 1),
    "best_full_month": monthly.iloc[:-1]["revenue"].idxmax(),
    "best_full_month_revenue_gbp": float(monthly.iloc[:-1]["revenue"].max()),
}
pd.Series(summary).to_csv(ROOT / "summary.csv", header=["value"])
monthly.to_csv(ROOT / "monthly_revenue.csv")
top_products.to_csv(ROOT / "top_products.csv", header=["revenue_gbp"])
top_countries.to_csv(ROOT / "top_countries.csv", header=["revenue_gbp"])

# Same questions in SQL (SQLite) — see queries.sql; results must match pandas
con = sqlite3.connect(":memory:")
sales.to_sql("sales", con, index=False)
sql_monthly = pd.read_sql(
    "SELECT strftime('%Y-%m', InvoiceDate) AS month, ROUND(SUM(Revenue),2) AS revenue "
    "FROM sales GROUP BY month ORDER BY month", con)
assert (abs(sql_monthly.set_index("month")["revenue"] - monthly["revenue"]) < 0.01).all(), "SQL/pandas mismatch"

# Charts
plt.rcParams.update({"figure.dpi": 150, "axes.spines.top": False, "axes.spines.right": False})
fig, ax = plt.subplots(figsize=(9, 4.2))
full = monthly.iloc[:-1]
ax.bar(full.index, full["revenue"]/1000, color="#2563eb")
ax.set_ylabel("Revenue (£000s)"); ax.set_title("Monthly revenue — full months only (Dec 2010–Nov 2011)")
plt.setp(ax.get_xticklabels(), rotation=45, ha="right"); fig.tight_layout()
fig.savefig(ROOT / "charts" / "monthly_revenue.png"); plt.close(fig)

fig, ax = plt.subplots(figsize=(9, 4.6))
top_products.iloc[::-1].plot.barh(ax=ax, color="#0f766e")
ax.set_xlabel("Revenue (£)"); ax.set_title("Top 10 products by revenue")
fig.tight_layout(); fig.savefig(ROOT / "charts" / "top_products.png"); plt.close(fig)

fig, ax = plt.subplots(figsize=(9, 4.2))
non_uk = top_countries.drop(labels=["United Kingdom"], errors="ignore")
non_uk.iloc[::-1].plot.barh(ax=ax, color="#b45309")
ax.set_xlabel("Revenue (£)"); ax.set_title("Top markets outside the UK by revenue")
fig.tight_layout(); fig.savefig(ROOT / "charts" / "top_countries_non_uk.png"); plt.close(fig)

print(pd.Series(summary).to_string())
print("\nMonthly:\n", monthly.to_string())
print("\nTop products:\n", top_products.to_string())
print("\nTop countries:\n", top_countries.to_string())
