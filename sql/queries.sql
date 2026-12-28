USE retail_inventory_db;

-- 1. Total revenue
SELECT SUM(qty*price) AS revenue FROM sales;

-- 2. Units sold
SELECT SUM(qty) AS units FROM sales;

-- 3. Gross profit
SELECT SUM(qty*(price-cost)) AS profit FROM sales;

-- 4. Margin %
SELECT 100*SUM(qty*(price-cost))/SUM(qty*price) AS margin FROM sales;

-- 5. Monthly revenue
SELECT DATE_FORMAT(date,'%Y-%m') AS m, SUM(qty*price) AS revenue FROM sales GROUP BY m ORDER BY m;

-- 6. Yearly revenue
SELECT YEAR(date) AS y, SUM(qty*price) AS revenue FROM sales GROUP BY y ORDER BY y;

-- 7. Top 10 by revenue
SELECT p.product, SUM(qty*price) AS revenue FROM sales s JOIN products p USING(product_id) GROUP BY p.product_id, p.product ORDER BY revenue DESC LIMIT 10;

-- 8. Bottom 10 by revenue
SELECT p.product, SUM(qty*price) AS revenue FROM sales s JOIN products p USING(product_id) GROUP BY p.product_id, p.product ORDER BY revenue LIMIT 10;

-- 9. Top 10 by profit
SELECT p.product, SUM(qty*(price-cost)) AS profit FROM sales s JOIN products p USING(product_id) GROUP BY p.product_id, p.product ORDER BY profit DESC LIMIT 10;

-- 10. Category sales
SELECT p.category, SUM(qty*price) AS revenue FROM sales s JOIN products p USING(product_id) GROUP BY p.category;

-- 11. Category share %
SELECT p.category, 100*SUM(qty*price)/SUM(SUM(qty*price)) OVER() AS pct FROM sales s JOIN products p USING(product_id) GROUP BY p.category;

-- 12. Store revenue
SELECT store, SUM(qty*price) AS revenue FROM sales GROUP BY store ORDER BY revenue DESC;

-- 13. Month over month growth %
WITH m AS (SELECT DATE_FORMAT(date,'%Y-%m') AS mon, SUM(qty*price) AS rev FROM sales GROUP BY mon) SELECT mon, 100*(rev/LAG(rev) OVER(ORDER BY mon)-1) AS growth FROM m;

-- 14. Fast moving
SELECT product_id, SUM(qty) AS units FROM sales GROUP BY product_id ORDER BY units DESC LIMIT 10;

-- 15. Slow moving
SELECT product_id, SUM(qty) AS units FROM sales GROUP BY product_id ORDER BY units LIMIT 10;

-- 16. Not sold in last 90 days
SELECT p.product FROM products p WHERE NOT EXISTS (SELECT 1 FROM sales s WHERE s.product_id=p.product_id AND s.date > (SELECT DATE_SUB(MAX(date), INTERVAL 90 DAY) FROM sales));

-- 17. Inventory value
SELECT SUM(stock*cost) AS value FROM inventory;

-- 18. Days of stock cover
SELECT i.product_id, i.stock/(SUM(s.qty)/90) AS days FROM inventory i JOIN sales s ON s.product_id=i.product_id AND s.date > (SELECT DATE_SUB(MAX(date), INTERVAL 90 DAY) FROM sales) GROUP BY i.product_id, i.stock ORDER BY days;

-- 19. Reorder candidates (no safety stock)
SELECT i.product_id, i.stock, i.lead_days*SUM(s.qty)/90 AS lead_demand FROM inventory i JOIN sales s ON s.product_id=i.product_id AND s.date > (SELECT DATE_SUB(MAX(date), INTERVAL 90 DAY) FROM sales) GROUP BY i.product_id, i.stock, i.lead_days HAVING i.stock <= lead_demand;

-- 20. Overstock (over 60 days cover)
SELECT i.product_id, i.stock FROM inventory i JOIN sales s ON s.product_id=i.product_id AND s.date > (SELECT DATE_SUB(MAX(date), INTERVAL 90 DAY) FROM sales) GROUP BY i.product_id, i.stock HAVING i.stock > 60*SUM(s.qty)/90;

-- 21. Stock value by supplier (demo)
SELECT supplier, SUM(stock*cost) AS value, AVG(lead_days) AS lead_days FROM inventory GROUP BY supplier;

-- 22. Top customers
SELECT customer_id, SUM(qty*price) AS spend FROM sales WHERE customer_id<>'Guest' GROUP BY customer_id ORDER BY spend DESC LIMIT 10;

-- 23. Repeat customers
SELECT COUNT(*) AS repeaters FROM (SELECT customer_id FROM sales WHERE customer_id<>'Guest' GROUP BY customer_id HAVING COUNT(DISTINCT date)>1) t;

-- 24. Weekday pattern
SELECT DAYNAME(date) AS day, SUM(qty*price) AS revenue FROM sales GROUP BY day ORDER BY revenue DESC;

-- 25. Product rank inside category
SELECT p.category, p.product, RANK() OVER(PARTITION BY p.category ORDER BY SUM(qty*price) DESC) AS rnk FROM sales s JOIN products p USING(product_id) GROUP BY p.category, p.product_id, p.product;

