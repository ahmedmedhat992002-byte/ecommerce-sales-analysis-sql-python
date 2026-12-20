-- E-commerce sales analysis — SQL version of the questions in analysis.py
-- Table `sales`: cleaned, non-cancelled, positive-quantity/price lines
-- from the UCI Online Retail dataset, with Revenue = Quantity * UnitPrice.

-- 1) Monthly revenue, orders and active customers
SELECT strftime('%Y-%m', InvoiceDate) AS month,
       ROUND(SUM(Revenue), 2)        AS revenue_gbp,
       COUNT(DISTINCT InvoiceNo)     AS orders,
       COUNT(DISTINCT CustomerID)    AS customers
FROM sales
GROUP BY month
ORDER BY month;

-- 2) Top 10 products by revenue
SELECT Description,
       SUM(Quantity)          AS units_sold,
       ROUND(SUM(Revenue), 2) AS revenue_gbp
FROM sales
GROUP BY Description
ORDER BY revenue_gbp DESC
LIMIT 10;

-- 3) Revenue share by country
SELECT Country,
       ROUND(SUM(Revenue), 2) AS revenue_gbp,
       ROUND(100.0 * SUM(Revenue) / (SELECT SUM(Revenue) FROM sales), 1) AS share_pct
FROM sales
GROUP BY Country
ORDER BY revenue_gbp DESC
LIMIT 10;

-- 4) Repeat vs one-time customers
SELECT CASE WHEN orders > 1 THEN 'repeat' ELSE 'one-time' END AS segment,
       COUNT(*) AS customers
FROM (
    SELECT CustomerID, COUNT(DISTINCT InvoiceNo) AS orders
    FROM sales
    WHERE CustomerID IS NOT NULL
    GROUP BY CustomerID
)
GROUP BY segment;

-- 5) Average order value by month
SELECT strftime('%Y-%m', InvoiceDate) AS month,
       ROUND(SUM(Revenue) / COUNT(DISTINCT InvoiceNo), 2) AS avg_order_value_gbp
FROM sales
GROUP BY month
ORDER BY month;
