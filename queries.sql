USE blinkit_ops;


-- A3: row counts and checksum 
SELECT COUNT(*) FROM clusters;
SELECT COUNT(*) FROM dark_stores;
SELECT COUNT(*) FROM categories;
SELECT COUNT(*) FROM orders;

SELECT SUM(delivery_minutes) AS total_delivery_minutes,
	   SUM(order_value_inr) AS total_order_value_inr
FROM orders;

-- A4a :
SELECT COUNT(*) AS missing_stores FROM orders o
LEFT JOIN dark_stores s
    ON o.store_id = s.store_id
WHERE s.store_id IS NULL;

-- A4b:
SELECT
    s.store_id,
    s.store_name,
    COUNT(o.order_id) AS order_count FROM dark_stores s
LEFT JOIN orders o
    ON s.store_id = o.store_id
GROUP BY s.store_id, s.store_name
ORDER BY order_count ASC;

-- A4c:
SELECT
    s.store_id,
    s.store_name,
    COUNT(*) AS order_count FROM dark_stores s
LEFT JOIN orders o
    ON s.store_id = o.store_id
GROUP BY s.store_id, s.store_name
ORDER BY order_count ASC;

-- A5:              
START TRANSACTION;

SELECT COUNT(*) AS store16_week8_count FROM orders
WHERE store_id = 16 AND order_week = 8;

DELETE FROM orders
WHERE store_id = 16 AND order_week = 8;

SELECT COUNT(*) AS total_after_delete FROM orders;
ROLLBACK;

SELECT COUNT(*) AS total_orders
FROM orders;

-- C1

SELECT c.city,
    COUNT(o.order_id) AS orders,
    ROUND(100.0 * SUM(o.within_10_min) / COUNT(*), 1) AS compliance_pct,
    ROUND(AVG(o.delivery_minutes), 2) AS avg_delivery_minutes FROM orders o
JOIN dark_stores ds
    ON o.store_id = ds.store_id
JOIN clusters c
    ON ds.cluster_id = c.cluster_id
GROUP BY c.city
ORDER BY c.city;

-- C2

SELECT order_hour,
    COUNT(order_id) AS orders,
    ROUND(100.0 * SUM(within_10_min) / COUNT(*), 1) AS compliance_pct,
    ROUND(AVG(delivery_minutes), 2) AS avg_delivery_minutes FROM orders
GROUP BY order_hour
ORDER BY order_hour;

-- C3

SELECT c.cluster_name,c.city,
    COUNT(o.order_id) AS orders,
    ROUND(100.0 * SUM(o.within_10_min) / COUNT(*), 1) AS compliance_pct,
    ROUND(AVG(o.delivery_minutes), 2) AS avg_delivery_minutes FROM orders o
JOIN dark_stores ds
    ON o.store_id = ds.store_id
JOIN clusters c
    ON ds.cluster_id = c.cluster_id
GROUP BY c.cluster_name, c.city
ORDER BY compliance_pct ASC;

-- C4

SELECT c.category_name,
    COUNT(o.order_id) AS orders,
    ROUND(100.0 * SUM(o.within_10_min) / COUNT(*), 1) AS compliance_pct,
    ROUND(AVG(o.delivery_minutes), 2) AS avg_delivery_minutes FROM orders o
JOIN categories c
    ON o.category_id = c.category_id
GROUP BY c.category_name
ORDER BY compliance_pct ASC;

-- C5

WITH cell_stats AS (
    SELECT c.cluster_name,o.day_part,
        COUNT(o.order_id) AS orders,
        ROUND(100.0 * SUM(o.within_10_min) / COUNT(*), 1) AS compliance_pct FROM orders o
JOIN dark_stores ds
        ON o.store_id = ds.store_id
JOIN clusters c
        ON ds.cluster_id = c.cluster_id
GROUP BY c.cluster_name, o.day_part
HAVING COUNT(o.order_id) >= 100),

ranked_cells AS (
    SELECT cluster_name,day_part,orders,compliance_pct,
        RANK() OVER (ORDER BY compliance_pct ASC) AS rnk FROM cell_stats)

SELECT cluster_name,day_part,orders,compliance_pct,rnk FROM ranked_cells 
WHERE rnk <= 3
ORDER BY rnk;

-- C6

WITH cluster_stats AS (
    SELECT c.city,c.cluster_name,
        COUNT(o.order_id) AS orders,
        ROUND(100.0 * SUM(o.within_10_min) / COUNT(*), 1) AS compliance_pct FROM orders o
    JOIN dark_stores ds
        ON o.store_id = ds.store_id
    JOIN clusters c
        ON ds.cluster_id = c.cluster_id
GROUP BY c.city, c.cluster_name),

ranked_clusters AS (
    SELECT city,cluster_name,orders,compliance_pct,
        RANK() OVER (PARTITION BY city ORDER BY compliance_pct ASC) AS rnk FROM cluster_stats
)

SELECT city,cluster_name,orders,compliance_pct FROM ranked_clusters
WHERE rnk = 1
ORDER BY city;

-- C7

WITH store_stats AS (
    SELECT ds.store_id,ds.store_name,
        COUNT(o.order_id) AS orders,
        ROUND(100.0 * SUM(o.within_10_min) / COUNT(*), 1) AS compliance_pct FROM orders o
    JOIN dark_stores ds
        ON o.store_id = ds.store_id
GROUP BY ds.store_id, ds.store_name)

SELECT store_id,store_name,orders,compliance_pct FROM store_stats
WHERE compliance_pct < (
    SELECT
        100.0 * SUM(within_10_min) / COUNT(*) FROM orders
) - 20
ORDER BY compliance_pct ASC;

-- C8

SELECT c.city,o.order_week,
    COUNT(o.order_id) AS orders,
    ROUND(100.0 * SUM(o.within_10_min) / COUNT(*), 1) AS compliance_pct FROM orders o
JOIN dark_stores ds
    ON o.store_id = ds.store_id
JOIN clusters c
    ON ds.cluster_id = c.cluster_id
GROUP BY c.city, o.order_week
ORDER BY c.city, o.order_week;

-- C9

SELECT c.cluster_name,o.day_part,
    COUNT(o.order_id) AS late_orders,
    SUM(o.order_value_inr) AS late_order_value_inr FROM orders o
JOIN dark_stores ds
    ON o.store_id = ds.store_id
JOIN clusters c
    ON ds.cluster_id = c.cluster_id
WHERE o.delivery_minutes > 10
GROUP BY c.cluster_name, o.day_part
ORDER BY late_orders DESC
LIMIT 3;

-- C9b

SELECT
    COUNT(*) AS total_late_orders FROM orders
WHERE delivery_minutes > 10;

-- C10(a)

SELECT
    COUNT(*) AS total_rows,
    COUNT(DISTINCT order_id) AS order_id_distinct,
    COUNT(DISTINCT store_id) AS store_id_distinct,
    COUNT(DISTINCT category_id) AS category_id_distinct,
    COUNT(DISTINCT order_hour) AS order_hour_distinct,
    COUNT(DISTINCT day_part) AS day_part_distinct
FROM orders;

-- C10(b)

CREATE INDEX idx_orders_store_hour
ON orders (store_id, order_hour);
SHOW INDEX FROM orders;
 
 -- C10(c)
 
SELECT * FROM orders
WHERE store_id = 5;

SELECT * FROM orders
WHERE store_id = 5 AND order_hour = 19;

SELECT * FROM orders
WHERE order_hour = 19;

-- Part B Task 6: Python and SQL Comparison

WITH python_results AS (
    SELECT 'Andheri-Bandra West' AS cluster_name,
           'Evening' AS day_part,
           294 AS python_orders,
           9.2 AS python_compliance,
           267 AS python_late
UNION ALL

SELECT 'Whitefield-Marathahalli','Morning',151,23.8,115
UNION ALL

SELECT 'Koramangala-HSR','Afternoon',214,59.8,86),

sql_results AS (
    SELECT c.cluster_name,o.day_part,
        COUNT(*) AS sql_orders,
        ROUND(100.0 * SUM(o.within_10_min) / COUNT(*), 1) AS sql_compliance,

	SUM( CASE WHEN o.delivery_minutes > 10 THEN 1
	ELSE 0
	END) AS sql_late FROM orders o
    JOIN dark_stores ds
        ON o.store_id = ds.store_id
    JOIN clusters c
        ON ds.cluster_id = c.cluster_id

    GROUP BY c.cluster_name, o.day_part
)

SELECT
    CONCAT(p.cluster_name, ' - ', p.day_part) AS cell,
    p.python_orders,
    s.sql_orders,
    p.python_compliance,
    s.sql_compliance,
    p.python_late,
    s.sql_late,

    CASE
        WHEN p.python_orders = s.sql_orders
         AND p.python_late = s.sql_late
         AND ABS(p.python_compliance - s.sql_compliance) <= 0.1
        THEN 'YES'
        ELSE 'NO'
    END AS match_result

FROM python_results p
JOIN sql_results s
    ON p.cluster_name = s.cluster_name
   AND p.day_part = s.day_part;
   
   
-- D1-H2: Fresh Produce vs all other orders

SELECT
CASE
WHEN cat.category_name = 'Fresh Produce'
THEN 'Fresh Produce'
ELSE 'All other orders'
END AS order_group,

COUNT(*) AS orders,

ROUND(100.0 * SUM(o.within_10_min) / COUNT(*),1) AS compliance_pct
FROM orders o
JOIN categories cat
    ON o.category_id = cat.category_id
JOIN dark_stores ds
    ON o.store_id = ds.store_id
JOIN clusters c
    ON ds.cluster_id = c.cluster_id

WHERE NOT (c.cluster_name = 'Koramangala-HSR' AND o.day_part = 'Afternoon')

GROUP BY
CASE
WHEN cat.category_name = 'Fresh Produce'
THEN 'Fresh Produce'
ELSE 'All other orders'
END
ORDER BY order_group;


-- D3-B: Baseline compliance outside three bottleneck patterns

SELECT
    COUNT(*) AS orders,
    ROUND(100.0 * SUM(o.within_10_min) / COUNT(*),1) AS compliance_pct
FROM orders o
JOIN dark_stores ds
    ON o.store_id = ds.store_id
JOIN clusters c
    ON ds.cluster_id = c.cluster_id

WHERE NOT (
    (c.cluster_name = 'Andheri-Bandra West'
        AND o.day_part = 'Evening')
    OR
    (c.cluster_name = 'Whitefield-Marathahalli'
        AND o.day_part = 'Morning')
    OR
    (c.cluster_name = 'Koramangala-HSR'
        AND o.day_part = 'Afternoon')
);


