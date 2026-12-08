/* ============================================================
   Olist_DB - primary keys, foreign keys and category fixes
   Run once, in order, in SSMS against Olist_DB.

   NOTE: this script has NOT been executed against SQL Server by the
   author of this review. Every precondition below was verified on the
   CSV files with pandas (uniqueness, orphan rows, max lengths), but the
   T-SQL itself must be run and checked by you.
   ============================================================ */
USE Olist_DB;
GO

/* ------------------------------------------------------------
   0. Pre-checks (all of these must return 0 rows / 0)
   ------------------------------------------------------------ */
SELECT COUNT(*) AS orphan_items_orders
FROM olist_order_items_dataset i
LEFT JOIN olist_orders_dataset o ON o.order_id = i.order_id
WHERE o.order_id IS NULL;

SELECT COUNT(*) AS orphan_items_products
FROM olist_order_items_dataset i
LEFT JOIN olist_products_dataset p ON p.product_id = i.product_id
WHERE p.product_id IS NULL;

SELECT COUNT(*) AS orphan_payments
FROM olist_order_payments_dataset x
LEFT JOIN olist_orders_dataset o ON o.order_id = x.order_id
WHERE o.order_id IS NULL;

SELECT COUNT(*) AS orphan_reviews
FROM olist_order_reviews_dataset x
LEFT JOIN olist_orders_dataset o ON o.order_id = x.order_id
WHERE o.order_id IS NULL;
GO

/* ------------------------------------------------------------
   1. Two categories exist in products but not in the translation table.
      Without them the FK products -> product_category fails.
      The English names below are manual translations chosen by the
      reviewer (they are not in the official Olist translation file).
   ------------------------------------------------------------ */
INSERT INTO product_category (category_name, category_name_english)
SELECT v.category_name, v.category_name_english
FROM (VALUES
        ('pc_gamer', 'pc_gamer'),
        ('portateis_cozinha_e_preparadores_de_alimentos', 'portable_kitchen_and_food_preparers')
     ) AS v(category_name, category_name_english)
WHERE NOT EXISTS (SELECT 1 FROM product_category p WHERE p.category_name = v.category_name);
-- Expected: product_category now has 73 rows.
SELECT COUNT(*) AS product_category_rows FROM product_category;
GO

/* ------------------------------------------------------------
   2. Key columns: text columns loaded by pandas to_sql are VARCHAR(MAX)
      and cannot be keys. All ids are 32 characters (verified).
   ------------------------------------------------------------ */
ALTER TABLE olist_orders_dataset          ALTER COLUMN order_id    VARCHAR(32) NOT NULL;
ALTER TABLE olist_orders_dataset          ALTER COLUMN customer_id VARCHAR(32) NOT NULL;
ALTER TABLE olist_customers_dataset       ALTER COLUMN customer_id VARCHAR(32) NOT NULL;
ALTER TABLE olist_products_dataset        ALTER COLUMN product_id  VARCHAR(32) NOT NULL;
ALTER TABLE olist_products_dataset        ALTER COLUMN product_category_name VARCHAR(100) NULL;
ALTER TABLE olist_order_items_dataset     ALTER COLUMN order_id    VARCHAR(32) NOT NULL;
ALTER TABLE olist_order_items_dataset     ALTER COLUMN order_item_id INT      NOT NULL;
ALTER TABLE olist_order_items_dataset     ALTER COLUMN product_id  VARCHAR(32) NOT NULL;
ALTER TABLE olist_order_payments_dataset  ALTER COLUMN order_id    VARCHAR(32) NOT NULL;
ALTER TABLE olist_order_payments_dataset  ALTER COLUMN payment_sequential INT NOT NULL;
ALTER TABLE olist_order_reviews_dataset   ALTER COLUMN order_id    VARCHAR(32) NOT NULL;
GO

/* ------------------------------------------------------------
   3. Primary keys
      - order_items:  (order_id, order_item_id)        0 duplicates (verified)
      - payments:     (order_id, payment_sequential)   0 duplicates (verified)
      - reviews: review_id is NOT unique (814 repeated values), so it cannot
        be a primary key. (review_id, order_id) is unique in the data and is
        used as a composite key (needs review_id to be VARCHAR(32)).
   ------------------------------------------------------------ */
ALTER TABLE olist_orders_dataset      ADD CONSTRAINT PK_orders    PRIMARY KEY (order_id);
ALTER TABLE olist_customers_dataset   ADD CONSTRAINT PK_customers PRIMARY KEY (customer_id);
ALTER TABLE olist_products_dataset    ADD CONSTRAINT PK_products  PRIMARY KEY (product_id);
ALTER TABLE olist_order_items_dataset ADD CONSTRAINT PK_order_items PRIMARY KEY (order_id, order_item_id);
ALTER TABLE olist_order_payments_dataset ADD CONSTRAINT PK_order_payments PRIMARY KEY (order_id, payment_sequential);

ALTER TABLE olist_order_reviews_dataset ALTER COLUMN review_id VARCHAR(32) NOT NULL;
ALTER TABLE olist_order_reviews_dataset ADD CONSTRAINT PK_order_reviews PRIMARY KEY (review_id, order_id);
GO

/* ------------------------------------------------------------
   4. Foreign keys (0 orphan rows in every relationship - verified)
      Products without a category (610 rows) are allowed: the column is NULLable.
   ------------------------------------------------------------ */
ALTER TABLE olist_orders_dataset
    ADD CONSTRAINT FK_orders_customers FOREIGN KEY (customer_id) REFERENCES olist_customers_dataset(customer_id);
ALTER TABLE olist_order_items_dataset
    ADD CONSTRAINT FK_items_orders   FOREIGN KEY (order_id)   REFERENCES olist_orders_dataset(order_id);
ALTER TABLE olist_order_items_dataset
    ADD CONSTRAINT FK_items_products FOREIGN KEY (product_id) REFERENCES olist_products_dataset(product_id);
ALTER TABLE olist_order_payments_dataset
    ADD CONSTRAINT FK_payments_orders FOREIGN KEY (order_id)  REFERENCES olist_orders_dataset(order_id);
ALTER TABLE olist_order_reviews_dataset
    ADD CONSTRAINT FK_reviews_orders  FOREIGN KEY (order_id)  REFERENCES olist_orders_dataset(order_id);
ALTER TABLE olist_products_dataset
    ADD CONSTRAINT FK_products_category FOREIGN KEY (product_category_name) REFERENCES product_category(category_name);
GO

/* ------------------------------------------------------------
   5. Reference queries for the cross-system validation
      (each metric on its own grain - never on the flat 10-table join,
       which has 119,143 rows for 99,441 orders)
   ------------------------------------------------------------ */
-- Q1  distribution of ALL orders by status
SELECT order_status, COUNT(*) AS orders,
       CAST(100.0 * COUNT(*) / SUM(COUNT(*)) OVER () AS DECIMAL(5,2)) AS pct
FROM olist_orders_dataset
GROUP BY order_status ORDER BY orders DESC;

-- Q2, Q3, Q5  delivered product revenue, order-item rows, freight
SELECT SUM(i.price)         AS delivered_product_revenue,   -- 13,221,498.11
       COUNT(*)             AS delivered_order_items,       -- 110,197
       SUM(i.freight_value) AS delivered_freight            -- 2,198,275.64
FROM olist_order_items_dataset i
JOIN olist_orders_dataset o ON o.order_id = i.order_id
WHERE o.order_status = 'delivered';

-- Q4, Q6  AOV and average freight per delivered order
SELECT SUM(i.price)         / COUNT(DISTINCT o.order_id) AS delivered_aov,        -- 137.04
       SUM(i.freight_value) / COUNT(DISTINCT o.order_id) AS avg_freight_per_order -- 22.79
FROM olist_order_items_dataset i
JOIN olist_orders_dataset o ON o.order_id = i.order_id
WHERE o.order_status = 'delivered';

-- Q10  payment methods (percentages are of PAYMENT RECORDS)
SELECT payment_type, COUNT(*) AS payment_records, SUM(payment_value) AS total_payment_value,
       CAST(100.0 * COUNT(*) / SUM(COUNT(*)) OVER () AS DECIMAL(5,2)) AS pct_of_records
FROM olist_order_payments_dataset
GROUP BY payment_type ORDER BY payment_records DESC;

-- Q14  review score distribution (review records)
SELECT review_score, COUNT(*) AS review_count,
       CAST(100.0 * COUNT(*) / SUM(COUNT(*)) OVER () AS DECIMAL(5,2)) AS pct
FROM olist_order_reviews_dataset
GROUP BY review_score ORDER BY review_score;