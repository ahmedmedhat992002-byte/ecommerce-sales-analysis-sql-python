# E-commerce Sales Analysis (SQL + Python)

Analysis of 541,909 transaction lines from a UK-based online gift retailer
(Dec 2010 – Dec 2011), using the public **UCI Online Retail** dataset.
Built as a portfolio project by **Ahmed Medhat** — Junior Data Analyst.

## Questions answered
1. How does revenue move month to month, and when is the peak?
2. Which products drive revenue?
3. Which countries matter, and how concentrated is revenue?
4. How much revenue depends on repeat customers?

## Data cleaning decisions (the part that matters)
- **Cancellations separated, not deleted silently:** 9,288 lines are
  cancellations (invoice numbers starting with `C`), worth **−£896,812**.
  They are excluded from sales revenue and reported on their own.
- **Sales = positive quantity, positive price, non-cancelled lines:**
  530,104 lines, 19,960 orders.
- **Missing CustomerID kept for revenue, excluded for customer analysis:**
  24.9% of sales lines have no customer ID, so customer metrics use the
  4,338 identified customers only.
- **December 2011 is a partial month** (data ends 9 Dec 2011), so monthly
  comparisons use full months only.
- **Non-product lines flagged:** `DOTCOM POSTAGE`, `POSTAGE` and `Manual`
  appear in the raw top-10 by revenue — they are charges/adjustments,
  not products, and are called out instead of being presented as bestsellers.

## Key findings
- **Total sales revenue: £10,666,685** across 19,960 orders;
  average order value **£534** (wholesale-style basket sizes).
- **Strong seasonality:** revenue climbs from Sep 2011 and peaks in
  **Nov 2011 at £1,509,496** — roughly 2.9× Feb 2011 (£523,632) —
  consistent with pre-Christmas wholesale ordering.
- **Top real product:** REGENCY CAKESTAND 3 TIER (£174,485), followed by
  PAPER CRAFT, LITTLE BIRDIE (£168,470).
- **UK concentration:** the United Kingdom is **84.6%** of revenue.
  The largest international markets are the Netherlands (£285,446),
  Ireland/EIRE (£283,454), Germany (£228,867) and France (£209,715).
- **Repeat customers carry the business:** 65.6% of identified customers
  ordered more than once, and the **top 10% of customers generate 61.3%**
  of identified-customer revenue — retention of that segment matters more
  than broad acquisition.

![Monthly revenue](charts/monthly_revenue.png)
![Top products](charts/top_products.png)
![Top non-UK markets](charts/top_countries_non_uk.png)

## Tools & reproducibility
- **Python** (pandas, matplotlib): `analysis.py` — cleaning, aggregation, charts.
- **SQL** (SQLite dialect): `queries.sql` — the same five questions in SQL.
  The script cross-checks SQL monthly revenue against pandas and asserts they match.
- Outputs: `summary.csv`, `monthly_revenue.csv`, `top_products.csv`, `top_countries.csv`.

Download the data (45 MB) into `data/online_retail.csv` from the UCI
Machine Learning Repository (dataset 352, "Online Retail"), then run:

```bash
pip install pandas matplotlib
python analysis.py
```

## Limitations
- One retailer, one year, 2010–2011: seasonality is observed once, not proven recurring.
- No cost/margin data, so revenue ≠ profit.
- A quarter of lines lack CustomerID, so customer metrics understate the true base.
