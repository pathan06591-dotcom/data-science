-- SQLite. Tables: customers, orders (cleaned data).
-- Net revenue = quantity * unit_price * (1 - discount_pct/100), Delivered orders only.

-- Q1: Monthly net revenue and month-on-month growth %
WITH m AS (
  SELECT strftime('%Y-%m', order_date) AS month,
         SUM(quantity * unit_price * (1 - discount_pct / 100.0)) AS revenue
  FROM orders WHERE status = 'Delivered' GROUP BY month)
SELECT month, ROUND(revenue, 2) AS net_revenue,
       ROUND(100.0 * (revenue - LAG(revenue) OVER (ORDER BY month)) / LAG(revenue) OVER (ORDER BY month), 2) AS mom_growth_pct
FROM m ORDER BY month;

-- Q2: Top 10 customers by net revenue
SELECT customer_id, ROUND(SUM(quantity * unit_price * (1 - discount_pct / 100.0)), 2) AS net_revenue
FROM orders WHERE status = 'Delivered'
GROUP BY customer_id ORDER BY net_revenue DESC LIMIT 10;

-- Q3a: Return rate by category (returned / (delivered + returned))
SELECT category, SUM(status = 'Returned') AS returned, COUNT(*) AS shipped,
       ROUND(100.0 * AVG(status = 'Returned'), 2) AS return_rate_pct
FROM orders WHERE status IN ('Delivered', 'Returned')
GROUP BY category ORDER BY return_rate_pct DESC;

-- Q3b: Return rate by city
SELECT c.city, SUM(o.status = 'Returned') AS returned, COUNT(*) AS shipped,
       ROUND(100.0 * AVG(o.status = 'Returned'), 2) AS return_rate_pct
FROM orders o JOIN customers c USING (customer_id)
WHERE o.status IN ('Delivered', 'Returned')
GROUP BY c.city ORDER BY return_rate_pct DESC;

-- Q4: Ordered in 2025 but not in April to June 2026 (any order status)
SELECT DISTINCT customer_id FROM orders
WHERE order_date BETWEEN '2025-01-01' AND '2025-12-31'
EXCEPT
SELECT customer_id FROM orders WHERE order_date BETWEEN '2026-04-01' AND '2026-06-30';

-- Q5: Top category in each city (window function)
WITH s AS (
  SELECT c.city, o.category, SUM(o.quantity * o.unit_price * (1 - o.discount_pct / 100.0)) AS revenue
  FROM orders o JOIN customers c USING (customer_id)
  WHERE o.status = 'Delivered' GROUP BY c.city, o.category),
r AS (SELECT *, RANK() OVER (PARTITION BY city ORDER BY revenue DESC) AS rnk FROM s)
SELECT city, category, ROUND(revenue, 2) AS net_revenue FROM r WHERE rnk = 1 ORDER BY city;
