SELECT * 
FROM olist_orders_dataset o
LEFT JOIN olist_customers_dataset c ON o.customer_id = c.customer_id
LEFT JOIN clean_geolocation cg ON c.customer_zip_code_prefix = cg.geolocation_zip_code_prefix
LEFT JOIN olist_order_items_dataset oi ON o.order_id = oi.order_id
LEFT JOIN olist_products_dataset p ON oi.product_id = p.product_id
LEFT JOIN product_category pc ON p.product_category_name = pc.category_name
LEFT JOIN olist_sellers_dataset s ON oi.seller_id = s.seller_id
LEFT JOIN clean_geolocation sg ON s.seller_zip_code_prefix = sg.geolocation_zip_code_prefix
LEFT JOIN olist_order_payments_dataset pay ON o.order_id = pay.order_id
LEFT JOIN olist_order_reviews_dataset r ON o.order_id = r.order_id;

SELECT COUNT(DISTINCT order_id) AS total_orders
FROM olist_orders_dataset;