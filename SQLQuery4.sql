USE Olist_DB;
GO

-- Q1: كل الأوردرات حسب الحالة
SELECT order_status, COUNT(*) AS orders,
       CAST(100.0 * COUNT(*) / SUM(COUNT(*)) OVER () AS DECIMAL(5,2)) AS pct
FROM olist_orders_dataset GROUP BY order_status ORDER BY orders DESC;

-- Q2, Q3, Q5: إيراد المنتجات، عدد الأصناف، الشحن
SELECT SUM(i.price) AS product_revenue,
       COUNT(*) AS items,
       SUM(i.freight_value) AS freight,
       CAST(100.0 * SUM(i.freight_value) / SUM(i.price) AS DECIMAL(5,2)) AS freight_ratio_pct
FROM olist_order_items_dataset i
JOIN olist_orders_dataset o ON o.order_id = i.order_id
WHERE o.order_status = 'delivered';

-- Q4, Q6: AOV ومتوسط الشحن لكل أوردر
SELECT SUM(i.price)         / COUNT(DISTINCT o.order_id) AS aov,
       SUM(i.freight_value) / COUNT(DISTINCT o.order_id) AS avg_freight_per_order,
       COUNT(DISTINCT o.order_id) AS delivered_orders
FROM olist_order_items_dataset i
JOIN olist_orders_dataset o ON o.order_id = i.order_id
WHERE o.order_status = 'delivered';

-- Q7: أعلى 10 فئات بالإيراد
SELECT TOP 10 p.product_category_name, SUM(i.price) AS revenue
FROM olist_order_items_dataset i
JOIN olist_orders_dataset o ON o.order_id = i.order_id
JOIN olist_products_dataset p ON p.product_id = i.product_id
WHERE o.order_status = 'delivered' AND p.product_category_name IS NOT NULL
GROUP BY p.product_category_name ORDER BY revenue DESC;

-- Q8: أعلى 10 فئات بعدد الأصناف
SELECT TOP 10 p.product_category_name, COUNT(*) AS items_sold
FROM olist_order_items_dataset i
JOIN olist_orders_dataset o ON o.order_id = i.order_id
JOIN olist_products_dataset p ON p.product_id = i.product_id
WHERE o.order_status = 'delivered' AND p.product_category_name IS NOT NULL
GROUP BY p.product_category_name ORDER BY items_sold DESC;

-- Q9: ميديان الشحن لأعلى 10 فئات (بعدد الأصناف)
WITH top10 AS (
    SELECT TOP 10 p.product_category_name
    FROM olist_order_items_dataset i
    JOIN olist_orders_dataset o ON o.order_id = i.order_id
    JOIN olist_products_dataset p ON p.product_id = i.product_id
    WHERE o.order_status = 'delivered' AND p.product_category_name IS NOT NULL
    GROUP BY p.product_category_name ORDER BY COUNT(*) DESC)
SELECT DISTINCT p.product_category_name,
       PERCENTILE_CONT(0.5) WITHIN GROUP (ORDER BY i.freight_value)
           OVER (PARTITION BY p.product_category_name) AS median_freight
FROM olist_order_items_dataset i
JOIN olist_orders_dataset o ON o.order_id = i.order_id
JOIN olist_products_dataset p ON p.product_id = i.product_id
JOIN top10 t ON t.product_category_name = p.product_category_name
WHERE o.order_status = 'delivered'
ORDER BY median_freight DESC;

-- Q10: طرق الدفع (سجلات الدفع)
SELECT payment_type, COUNT(*) AS payment_records, ROUND(SUM(payment_value),2) AS total_payment_value,
       CAST(100.0 * COUNT(*) / SUM(COUNT(*)) OVER () AS DECIMAL(5,2)) AS pct
FROM olist_order_payments_dataset GROUP BY payment_type ORDER BY payment_records DESC;

-- Q11: ميديان أقساط الكريديت كارد
SELECT DISTINCT PERCENTILE_CONT(0.5) WITHIN GROUP (ORDER BY payment_installments) OVER () AS median_installments
FROM olist_order_payments_dataset WHERE payment_type = 'credit_card';

-- Q12: أعلى 10 ولايات بالأوردرات
SELECT TOP 10 c.customer_state, COUNT(DISTINCT o.order_id) AS delivered_orders
FROM olist_orders_dataset o
JOIN olist_customers_dataset c ON c.customer_id = o.customer_id
WHERE o.order_status = 'delivered'
GROUP BY c.customer_state ORDER BY delivered_orders DESC;

-- Q13: أعلى 10 مدن بالإيراد
SELECT TOP 10 c.customer_city, SUM(i.price) AS revenue
FROM olist_order_items_dataset i
JOIN olist_orders_dataset o ON o.order_id = i.order_id
JOIN olist_customers_dataset c ON c.customer_id = o.customer_id
WHERE o.order_status = 'delivered'
GROUP BY c.customer_city ORDER BY revenue DESC;

-- Q14: توزيع التقييمات
SELECT review_score, COUNT(*) AS review_count,
       CAST(100.0 * COUNT(*) / SUM(COUNT(*)) OVER () AS DECIMAL(5,2)) AS pct
FROM olist_order_reviews_dataset GROUP BY review_score ORDER BY review_score;

-- Q15: متوسط التقييم لأعلى 10 فئات (أوردرات delivered فيها الفئة)
WITH top10 AS (
    SELECT TOP 10 p.product_category_name
    FROM olist_order_items_dataset i
    JOIN olist_orders_dataset o ON o.order_id = i.order_id
    JOIN olist_products_dataset p ON p.product_id = i.product_id
    WHERE o.order_status = 'delivered' AND p.product_category_name IS NOT NULL
    GROUP BY p.product_category_name ORDER BY COUNT(*) DESC),
pairs AS (
    SELECT DISTINCT i.order_id, p.product_category_name
    FROM olist_order_items_dataset i
    JOIN olist_orders_dataset o ON o.order_id = i.order_id
    JOIN olist_products_dataset p ON p.product_id = i.product_id
    JOIN top10 t ON t.product_category_name = p.product_category_name
    WHERE o.order_status = 'delivered')
SELECT pr.product_category_name, AVG(CAST(r.review_score AS FLOAT)) AS avg_review_score
FROM pairs pr JOIN olist_order_reviews_dataset r ON r.order_id = pr.order_id
GROUP BY pr.product_category_name ORDER BY avg_review_score DESC;