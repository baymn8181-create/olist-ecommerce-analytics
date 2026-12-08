"""
Olist Brazilian E-Commerce - Python analysis (EDA + Business Questions Q1-Q15)  [FINAL]

Changes in this version (see audit):
  - Q13 reference values corrected to the source data (rank 1 = 1,859,556.83; rank 3 = 346,039.04).
  - Q15 redefined: delivered orders that contain the category, each order counted once per category
    (order-level, not item-weighted). Matches the Power BI measure [Average Review Score].
  - Database name set to Olist_DB.

What changed compared with project1.py (see audit):
  1. EDA no longer runs on the flat (multiplied) dataset. Each variable is
     measured on the table whose grain matches it.
  2. Relative paths (set OLIST_DATA_DIR or put the CSVs in ./data).
  3. Every merge that must not multiply rows uses validate=...
  4. Labels fixed: "Delivered Product Revenue" and "Delivered Order Items"
     (product value + freight is NOT called revenue).
  5. Q1 chart drawn once; Q13 grouped by city AND state; Q15 sorted by mean
     and its population stated explicitly.
  6. Automated validation against the reference values at the end.
"""
import os
from pathlib import Path

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

DATA_DIR = Path(os.environ.get("OLIST_DATA_DIR", "data"))


def read(name):
    return pd.read_csv(DATA_DIR / name)


# ---------------------------------------------------------------------------
# OPTIONAL: load the CSVs into SQL Server (run once, then keep commented out)
# NOTE: to_sql(if_exists="replace") creates tables WITHOUT primary/foreign keys.
# TODO: confirm the database name (code used "Olist_DB"; project brief says "Olist_DB").
# ---------------------------------------------------------------------------
# from sqlalchemy import create_engine
# SERVER_NAME, DATABASE_NAME = "localhost", "Olist_DB"
# engine = create_engine(
#     f"mssql+pyodbc://@{SERVER_NAME}/{DATABASE_NAME}"
#     "?driver=ODBC+Driver+17+for+SQL+Server&trusted_connection=yes"
# )
# for f in ["olist_customers_dataset.csv", "olist_geolocation_dataset.csv",
#           "olist_order_items_dataset.csv", "olist_order_payments_dataset.csv",
#           "olist_order_reviews_dataset.csv", "olist_orders_dataset.csv",
#           "olist_products_dataset.csv", "olist_sellers_dataset.csv",
#           "product_category_name_translation.csv"]:
#     read(f).to_sql(f.replace(".csv", ""), engine, if_exists="replace",
#                    index=False, chunksize=1000)

# ---------------------------------------------------------------------------
# LOAD (each raw table once, at its own grain)
# ---------------------------------------------------------------------------
orders = read("olist_orders_dataset.csv")            # 1 row = 1 order
order_items = read("olist_order_items_dataset.csv")  # 1 row = 1 order-item row
products = read("olist_products_dataset.csv")        # 1 row = 1 product
customers = read("olist_customers_dataset.csv")      # 1 row = 1 customer_id
payments = read("olist_order_payments_dataset.csv")  # 1 row = 1 payment record
reviews = read("olist_order_reviews_dataset.csv")    # 1 row = 1 review record

delivered = orders[orders["order_status"] == "delivered"].copy()
delivered_items = delivered[["order_id"]].merge(
    order_items, on="order_id", how="inner", validate="one_to_many"
)
delivered_items = delivered_items.merge(
    products[["product_id", "product_category_name"]],
    on="product_id", how="left", validate="many_to_one",
)

# ---------------------------------------------------------------------------
# EDA - each variable on the table that matches its grain
# ---------------------------------------------------------------------------
def describe_column(series, name, grain):
    s = series.dropna()
    q1, q3 = s.quantile([0.25, 0.75])
    iqr = q3 - q1
    n_out = int(((s < q1 - 1.5 * iqr) | (s > q3 + 1.5 * iqr)).sum())
    return {
        "variable": name, "grain": grain, "n": len(s),
        "mean": s.mean(), "median": s.median(), "mode": s.mode().iloc[0],
        "max": s.max(), "outliers": n_out,
        "outlier_%": n_out / len(s) * 100, "cv_%": s.std() / s.mean() * 100,
    }


eda_rows = [
    describe_column(order_items["price"], "price", "order-item rows (all)"),
    describe_column(order_items["freight_value"], "freight_value", "order-item rows (all)"),
    describe_column(delivered_items["freight_value"], "freight_value", "order-item rows (delivered)"),
    describe_column(payments["payment_value"], "payment_value", "payment records"),
    describe_column(payments["payment_installments"], "payment_installments", "payment records"),
    describe_column(reviews["review_score"], "review_score", "review records"),
]
for col in ["product_weight_g", "product_length_cm", "product_height_cm", "product_width_cm"]:
    eda_rows.append(describe_column(products[col], col, "products"))

eda_summary = pd.DataFrame(eda_rows).round(2)
print("EDA SUMMARY (outliers = IQR rule, 1.5 x IQR)")
print(eda_summary.to_string(index=False))
print("#" * 50)

results = []  # (check name, got, expected, status)


def check(name, got, expected, tol=0.0, known=False):
    ok = abs(float(got) - float(expected)) <= tol
    status = "PASS" if ok else ("KNOWN MISMATCH" if known else "FAIL")
    results.append((name, got, expected, status))


# ---------------------------------------------------------------------------
# Q1 - Order status distribution (all orders)
# ---------------------------------------------------------------------------
q1_summary = (
    orders.groupby("order_status")["order_id"].nunique().reset_index(name="count")
)
q1_summary["percentage"] = (q1_summary["count"] / q1_summary["count"].sum() * 100).round(2)
q1_summary = q1_summary.sort_values("count", ascending=False).reset_index(drop=True)
print("Q1 - Order status distribution (all orders)")
print(q1_summary)

plt.figure(figsize=(10, 6))
ax = sns.barplot(x="order_status", y="count", data=q1_summary)
ax.bar_label(ax.containers[0], fmt="%d", padding=3)
plt.title("Order Status Distribution")
plt.xlabel("Order Status")
plt.ylabel("Number of Orders")
plt.xticks(rotation=45)
plt.tight_layout()
plt.show()

check("Q1 total orders", q1_summary["count"].sum(), 99441)
check("Q1 delivered", q1_summary.loc[q1_summary.order_status == "delivered", "count"].iloc[0], 96478)
print("#" * 50)

# ---------------------------------------------------------------------------
# Q2-Q6 - Delivered product revenue, items, AOV, freight
# ---------------------------------------------------------------------------
delivered_product_revenue = delivered_items["price"].sum()
delivered_freight = delivered_items["freight_value"].sum()
delivered_order_items = len(delivered_items)
delivered_orders = delivered["order_id"].nunique()

print("Q2 - Delivered Product Revenue (SUM(price), delivered orders)")
print(f"  ${delivered_product_revenue:,.2f}   (not profit, not payment value, excludes freight)")
print("Q3 - Delivered Order Items (order-item rows in delivered orders)")
print(f"  {delivered_order_items:,}")
aov = delivered_product_revenue / delivered_orders
print("Q4 - Delivered AOV (product revenue / delivered orders)")
print(f"  ${aov:.2f}")
freight_ratio = delivered_freight / delivered_product_revenue * 100
print("Q5 - Delivered Freight and Freight-to-Product Ratio")
print(f"  freight ${delivered_freight:,.2f} | product value ${delivered_product_revenue:,.2f} | ratio {freight_ratio:.2f}%")
avg_freight_per_order = delivered_freight / delivered_orders
print("Q6 - Average Freight per Delivered Order")
print(f"  ${avg_freight_per_order:.2f}")

check("Q2 product revenue", delivered_product_revenue, 13221498.11, 0.01)
check("Q3 delivered order items", delivered_order_items, 110197)
check("Q4 AOV", round(aov, 2), 137.04)
check("Q5 freight", delivered_freight, 2198275.64, 0.01)
check("Q5 ratio %", round(freight_ratio, 2), 16.63)
check("Q6 avg freight", round(avg_freight_per_order, 2), 22.79)
print("#" * 50)

# ---------------------------------------------------------------------------
# Q7 - Top 10 categories by delivered product revenue
# ---------------------------------------------------------------------------
q7_summary = (
    delivered_items.groupby("product_category_name")["price"].sum()
    .reset_index(name="revenue")
    .sort_values("revenue", ascending=False).head(10).reset_index(drop=True)
)
q7_summary.index += 1
print("Q7 - Top 10 categories by delivered product revenue")
print(q7_summary.round(2))
check("Q7 #1 beleza_saude (M)", round(q7_summary.loc[1, "revenue"] / 1e6, 2), 1.23)
check("Q7 #2 relogios_presentes (M)", round(q7_summary.loc[2, "revenue"] / 1e6, 2), 1.17)
check("Q7 #3 cama_mesa_banho (M)", round(q7_summary.loc[3, "revenue"] / 1e6, 2), 1.02)
print("#" * 50)

# ---------------------------------------------------------------------------
# Q8 - Top 10 categories by delivered order-item rows
# ---------------------------------------------------------------------------
q8_summary = (
    delivered_items.groupby("product_category_name").size()
    .reset_index(name="order_items")
    .sort_values("order_items", ascending=False).head(10).reset_index(drop=True)
)
q8_summary.index += 1
print("Q8 - Top 10 categories by delivered order-item rows")
print(q8_summary)
top10_categories = q8_summary["product_category_name"].tolist()
check("Q8 #1 cama_mesa_banho", q8_summary.loc[1, "order_items"], 10953)
check("Q8 #2 beleza_saude", q8_summary.loc[2, "order_items"], 9465)
check("Q8 #3 esporte_lazer", q8_summary.loc[3, "order_items"], 8431)
print("#" * 50)

# ---------------------------------------------------------------------------
# Q9 - Median freight per order-item row, top 10 categories by items sold
# (freight_value is charged per order-item row, not per order)
# ---------------------------------------------------------------------------
q9_summary = (
    delivered_items[delivered_items["product_category_name"].isin(top10_categories)]
    .groupby("product_category_name")["freight_value"]
    .agg(median_freight="median", mean_freight="mean")
    .reset_index().sort_values("median_freight", ascending=False).reset_index(drop=True)
)
q9_summary[["median_freight", "mean_freight"]] = q9_summary[["median_freight", "mean_freight"]].round(2)
q9_summary.index += 1
print("Q9 - Freight per order-item row, top 10 categories by items sold")
print(q9_summary)
q9_ref = {
    "ferramentas_jardim": 17.67, "automotivo": 17.60, "utilidades_domesticas": 16.75,
    "moveis_decoracao": 16.35, "esporte_lazer": 16.26, "cama_mesa_banho": 16.19,
    "informatica_acessorios": 15.98, "relogios_presentes": 15.81,
    "beleza_saude": 15.79, "telefonia": 15.10,
}
for _, r in q9_summary.iterrows():
    check(f"Q9 median {r.product_category_name}", r.median_freight, q9_ref[r.product_category_name], 0.005)
print("#" * 50)

# ---------------------------------------------------------------------------
# Q10 - Payment methods (PAYMENT RECORDS, not orders or customers)
# ---------------------------------------------------------------------------
q10_summary = (
    payments.groupby("payment_type")
    .agg(payment_records=("payment_type", "size"), total_payment_value=("payment_value", "sum"))
    .reset_index()
)
q10_summary["pct_of_records"] = (q10_summary["payment_records"] / q10_summary["payment_records"].sum() * 100).round(2)
q10_summary["pct_of_value"] = (q10_summary["total_payment_value"] / q10_summary["total_payment_value"].sum() * 100).round(2)
q10_summary["total_payment_value"] = q10_summary["total_payment_value"].round(2)
q10_summary = q10_summary.sort_values("payment_records", ascending=False).reset_index(drop=True)
q10_summary.index += 1
print("Q10 - Payment methods (percentages are of payment records)")
print(q10_summary)
print("#" * 50)

# ---------------------------------------------------------------------------
# Q11 - Credit-card installments
# ---------------------------------------------------------------------------
cc = payments[payments["payment_type"] == "credit_card"]
print("Q11 - Credit-card installments")
print(f"  median = {cc['payment_installments'].median():.2f} | mean = {cc['payment_installments'].mean():.2f}")
check("Q11 median installments", cc["payment_installments"].median(), 3)
print("#" * 50)

# ---------------------------------------------------------------------------
# Q12 - Top 10 states by delivered orders
# ---------------------------------------------------------------------------
state_names = {
    "AC": "Acre", "AL": "Alagoas", "AP": "Amapá", "AM": "Amazonas", "BA": "Bahia",
    "CE": "Ceará", "DF": "Distrito Federal", "ES": "Espírito Santo", "GO": "Goiás",
    "MA": "Maranhão", "MT": "Mato Grosso", "MS": "Mato Grosso do Sul",
    "MG": "Minas Gerais", "PA": "Pará", "PB": "Paraíba", "PR": "Paraná",
    "PE": "Pernambuco", "PI": "Piauí", "RJ": "Rio de Janeiro",
    "RN": "Rio Grande do Norte", "RS": "Rio Grande do Sul", "RO": "Rondônia",
    "RR": "Roraima", "SC": "Santa Catarina", "SP": "São Paulo", "SE": "Sergipe",
    "TO": "Tocantins",
}
q12_df = delivered[["order_id", "customer_id"]].merge(
    customers[["customer_id", "customer_state"]],
    on="customer_id", how="left", validate="many_to_one",
)
q12_df["customer_state"] = q12_df["customer_state"].map(state_names)
q12_summary = (
    q12_df.groupby("customer_state")["order_id"].nunique()
    .reset_index(name="delivered_orders")
    .sort_values("delivered_orders", ascending=False).head(10).reset_index(drop=True)
)
q12_summary.index += 1
print("Q12 - Top 10 states by delivered orders")
print(q12_summary)
q12_ref = {"São Paulo": 40501, "Rio de Janeiro": 12350, "Minas Gerais": 11354,
           "Rio Grande do Sul": 5345, "Paraná": 4923, "Santa Catarina": 3546,
           "Bahia": 3256, "Distrito Federal": 2080, "Espírito Santo": 1995, "Goiás": 1957}
for _, r in q12_summary.iterrows():
    check(f"Q12 {r.customer_state}", r.delivered_orders, q12_ref[r.customer_state])
print("#" * 50)

# ---------------------------------------------------------------------------
# Q13 - Top 10 customer cities by delivered product revenue
# (grouped by city AND state: 163 city names occur in more than one state)
# ---------------------------------------------------------------------------
q13_df = (
    delivered[["order_id", "customer_id"]]
    .merge(order_items[["order_id", "price"]], on="order_id", how="inner", validate="one_to_many")
    .merge(customers[["customer_id", "customer_city", "customer_state"]],
           on="customer_id", how="left", validate="many_to_one")
)
q13_summary = (
    q13_df.groupby(["customer_city", "customer_state"])["price"].sum()
    .reset_index(name="product_revenue")
    .sort_values("product_revenue", ascending=False).head(10).reset_index(drop=True)
)
q13_summary.index += 1
print("Q13 - Top 10 customer cities by delivered product revenue")
print(q13_summary.round(2))
q13_ref = [1859556.83, 955573.97, 346039.04, 295814.72, 205999.33,
           184657.87, 182319.55, 173273.05, 139008.19, 115890.26]
for rank, ref in enumerate(q13_ref, start=1):
    check(f"Q13 rank {rank}", q13_summary.loc[rank, "product_revenue"], ref, 0.01)
print("#" * 50)

# ---------------------------------------------------------------------------
# Q14 - Review score distribution (review records, all orders)
# ---------------------------------------------------------------------------
q14_summary = reviews.groupby("review_score").size().reset_index(name="review_count")
q14_summary["percentage"] = (q14_summary["review_count"] / q14_summary["review_count"].sum() * 100).round(2)
q14_summary = q14_summary.sort_values("review_score").reset_index(drop=True)
print("Q14 - Review score distribution (review records)")
print(q14_summary)
q14_ref = {1: 11424, 2: 3151, 3: 8179, 4: 19142, 5: 57328}
for _, r in q14_summary.iterrows():
    check(f"Q14 score {int(r.review_score)}", r.review_count, q14_ref[int(r.review_score)])
print("#" * 50)

# ---------------------------------------------------------------------------
# Q15 - Review score by top-10 category (by delivered items)
# POPULATION (stated explicitly): delivered orders that contain at least one item of the
# category; each order is counted once per category; all review records of those orders.
# (Order-level definition - identical to the Power BI measure [Average Review Score].)
# ---------------------------------------------------------------------------
q15_pairs = (
    delivered_items[delivered_items["product_category_name"].isin(top10_categories)]
    [["order_id", "product_category_name"]].drop_duplicates()
)
q15_df = q15_pairs.merge(reviews[["order_id", "review_score"]], on="order_id", how="inner")
q15_summary = (
    q15_df.groupby("product_category_name")["review_score"]
    .agg(mean_score="mean", median_score="median", review_rows="size")
    .sort_values("mean_score", ascending=False)  # all medians are 5.0 -> sort by mean
    .reset_index()
)
q15_summary.index += 1
print("Q15 - Review score by top-10 category (delivered orders, order-level)")
print(q15_summary.round(2))
q15_ref = {"beleza_saude": 4.230, "esporte_lazer": 4.229, "utilidades_domesticas": 4.195,
           "ferramentas_jardim": 4.179, "automotivo": 4.146, "relogios_presentes": 4.121,
           "informatica_acessorios": 4.081, "moveis_decoracao": 4.055, "telefonia": 4.053,
           "cama_mesa_banho": 3.997}
for _, r in q15_summary.iterrows():
    check(f"Q15 mean {r.product_category_name}", r.mean_score, q15_ref[r.product_category_name], 0.0006)
    check(f"Q15 median {r.product_category_name}", r.median_score, 5.0)

# ---------------------------------------------------------------------------
# VALIDATION SUMMARY
# ---------------------------------------------------------------------------
print("#" * 50)
val = pd.DataFrame(results, columns=["check", "got", "expected", "status"])
print(val[val["status"] != "PASS"].to_string(index=False) or "All checks passed")
print(f"\n{(val.status == 'PASS').sum()} PASS | "
      f"{(val.status == 'KNOWN MISMATCH').sum()} KNOWN MISMATCH | "
      f"{(val.status == 'FAIL').sum()} FAIL")




####################################33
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