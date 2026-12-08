# import os
# import pandas as pd
# from sqlalchemy import create_engine

# # 1. الاتصال بـ SQL Server (عدّل Server Name بناءً على جهازك)
# SERVER_NAME = "localhost"  # أو اسم السيرفر لديك
# DATABASE_NAME = "OlistDB"

# # استخدام Windows Authentication
# engine = create_engine(
#     f"mssql+pyodbc://@{SERVER_NAME}/{DATABASE_NAME}?driver=ODBC+Driver+17+for+SQL+Server&trusted_connection=yes"
# )

# data_folder = r"C:\Users\OVER CLOCK\Downloads\python"

# # 2. رفع كل الملفات دفعة واحدة
# files = [
#     "olist_customers_dataset.csv",
#     "olist_geolocation_dataset.csv",
#     "olist_order_items_dataset.csv",
#     "olist_order_payments_dataset.csv",
#     "olist_order_reviews_dataset.csv",
#     "olist_orders_dataset.csv",
#     "olist_products_dataset.csv",
#     "olist_sellers_dataset.csv",
#     "product_category_name_translation.csv",
# ]

# for file in files:
#     table_name = file.replace(".csv", "")
#     file_path = os.path.join(data_folder , file)
#     df = pd.read_csv(file_path)
#     df.to_sql(
#         table_name, engine, if_exists="replace", index=False, chunksize=1000
#     )
#     print(f"upload file done: {table_name}")


#############################################################################################################
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sn

# EXPLORATORY ONLY: stats below are on the flat 10-table join
# (119,143 rows for 99,441 orders). Sums and counts are inflated.
# Do NOT use these numbers in the report. Q1-Q15 below use each table's own grain.

df = pd.read_csv("C:/Users/OVER CLOCK/Downloads/python/olist_flat_dataset.csv" , low_memory= False)
# print(df.head())
# print(df.info())
# print(df.isna().sum())
# print(df.select_dtypes(include="int").columns)
# print(df.columns.to_list())
print(len(df))

date_columns = [
    'order_purchase_timestamp',
    'order_approved_at',
    'order_delivered_carrier_date',
    'order_delivered_customer_date',
    'order_estimated_delivery_date',
    'shipping_limit_date',
    'review_creation_date',
    'review_answer_timestamp'
]

# for col in date_columns:
#     if col in df.columns:
#         df[col] = pd.to_datetime(df[col], errors='coerce')

for col in date_columns:
    df[col] = pd.to_datetime(
        df[col],
        errors='coerce',
        format='mixed'
    )


# 1. أعمدة النصوص (String/Object)
string_cols = [
    'order_id', 'customer_id', 'order_status', 'customer_unique_id',
    'customer_zip_code_prefix', 'customer_city', 'customer_state',
    'seller_id', 'seller_zip_code_prefix', 'seller_city', 'seller_state',
    'product_id', 'product_category_name', 'product_category_name_english',
    'payment_type', 'review_id', 'review_comment_title', 'review_comment_message'
]

# 2. أعمدة الأرقام الصحيحة (Integer)
int_cols = [
    'order_item_id', 'payment_sequential', 'payment_installments',
    'review_score', 'product_name_lenght', 'product_description_lenght',
    'product_photos_qty'
]

# 3. أعمدة الأرقام العشرية (Float)
float_cols = [
    'price', 'freight_value', 'payment_value', 'product_weight_g',
    'product_length_cm', 'product_height_cm', 'product_width_cm',
    'latitude', 'longitude'
]

# تطبيق الضبط على DataFrame
for col in string_cols:
    if col in df.columns:
        df[col] = df[col].astype(str).replace({'nan': None, 'None': None})

for col in int_cols:
    if col in df.columns:
        df[col] = pd.to_numeric(df[col], errors='coerce').astype('Int64')

for col in float_cols:
    if col in df.columns:
        df[col] = pd.to_numeric(df[col], errors='coerce').astype(float)

# فحص النتيجة النهائية للأنواع
# print(df.dtypes)        


# 1. الإحصاءات الأساسية (Mean, Std, Min, Quantiles, Max)
print(df['price'].describe())

cv_percentage = (df['price'].std() / df['price'].mean()) * 100

print(f"Coefficient of Variation (CV): {cv_percentage:.2f}%")
# 2. المنوال (Mode)
print("Mode:", df['price'].mode()[0])

# 3. عدد القيم الشاذة (Outliers Count بـ IQR)
Q1 = df['price'].quantile(0.25)
Q3 = df['price'].quantile(0.75)
IQR = Q3 - Q1
outliers = df[(df['price'] < (Q1 - 1.5 * IQR)) | (df['price'] > (Q3 + 1.5 * IQR))]
print("Outliers Count:", len(outliers))

outliers_pct = (len(outliers) / len(df['price'].dropna())) * 100
print(f"Outliers Percentage: {outliers_pct:.2f}%")

print("#" * 50)


print(df['freight_value'].describe())

cv_percentage = (df['freight_value'].std() / df['freight_value'].mean()) * 100

print(f"Coefficient of Variation (CV): {cv_percentage:.2f}%")
# 2. المنوال (Mode)
print("Mode:", df['freight_value'].mode()[0])

# 3. عدد القيم الشاذة (Outliers Count بـ IQR)
Q1 = df['freight_value'].quantile(0.25)
Q3 = df['freight_value'].quantile(0.75)
IQR = Q3 - Q1
outliers = df[(df['freight_value'] < (Q1 - 1.5 * IQR)) | (df['freight_value'] > (Q3 + 1.5 * IQR))]
print("Outliers Count:", len(outliers))
outliers_pct = (len(outliers) / len(df['freight_value'].dropna())) * 100
print(f"Outliers Percentage: {outliers_pct:.2f}%")

print("#" * 50)

print(df['payment_value'].describe())

# حساب النسبة المئوية للـ Std Dev من الـ Mean لعمود معين
cv_percentage = (df['payment_value'].std() / df['payment_value'].mean()) * 100

print(f"Coefficient of Variation (CV): {cv_percentage:.2f}%")
# 2. المنوال (Mode)
print("Mode:", df['payment_value'].mode()[0])

# 3. عدد القيم الشاذة (Outliers Count بـ IQR)
Q1 = df['payment_value'].quantile(0.25)
Q3 = df['payment_value'].quantile(0.75)
IQR = Q3 - Q1
outliers = df[(df['payment_value'] < (Q1 - 1.5 * IQR)) | (df['payment_value'] > (Q3 + 1.5 * IQR))]
print("Outliers Count:", len(outliers))
# حساب نسبة الشواذ تلقائياً
outliers_pct = (len(outliers) / len(df['payment_value'].dropna())) * 100
print(f"Outliers Percentage: {outliers_pct:.2f}%")


print("#" * 50)

print(df['review_score'].describe())

# حساب النسبة المئوية للـ Std Dev من الـ Mean لعمود معين
cv_percentage = (df['review_score'].std() / df['review_score'].mean()) * 100

print(f"Coefficient of Variation (CV): {cv_percentage:.2f}%")
# 2. المنوال (Mode)
print("Mode:", df['review_score'].mode()[0])

# 3. عدد القيم الشاذة (Outliers Count بـ IQR)
Q1 = df['review_score'].quantile(0.25)
Q3 = df['review_score'].quantile(0.75)
IQR = Q3 - Q1
outliers = df[(df['review_score'] < (Q1 - 1.5 * IQR)) | (df['review_score'] > (Q3 + 1.5 * IQR))]
print("Outliers Count:", len(outliers))
# حساب نسبة الشواذ تلقائياً
outliers_pct = (len(outliers) / len(df['review_score'].dropna())) * 100
print(f"Outliers Percentage: {outliers_pct:.2f}%")



print("#" * 50)


print(df['payment_installments'].describe())

# حساب النسبة المئوية للـ Std Dev من الـ Mean لعمود معين
cv_percentage = (df['payment_installments'].std() / df['payment_installments'].mean()) * 100

print(f"Coefficient of Variation (CV): {cv_percentage:.2f}%")
# 2. المنوال (Mode)
print("Mode:", df['payment_installments'].mode()[0])

# 3. عدد القيم الشاذة (Outliers Count بـ IQR)
Q1 = df['payment_installments'].quantile(0.25)
Q3 = df['payment_installments'].quantile(0.75)
IQR = Q3 - Q1
outliers = df[(df['payment_installments'] < (Q1 - 1.5 * IQR)) | (df['payment_installments'] > (Q3 + 1.5 * IQR))]
print("Outliers Count:", len(outliers))
# حساب نسبة الشواذ تلقائياً
outliers_pct = (len(outliers) / len(df['payment_installments'].dropna())) * 100
print(f"Outliers Percentage: {outliers_pct:.2f}%")


print("#" * 50)


print(df['product_weight_g'].describe())

# حساب النسبة المئوية للـ Std Dev من الـ Mean لعمود معين
cv_percentage = (df['product_weight_g'].std() / df['product_weight_g'].mean()) * 100

print(f"Coefficient of Variation (CV): {cv_percentage:.2f}%")
# 2. المنوال (Mode)
print("Mode:", df['product_weight_g'].mode()[0])

# 3. عدد القيم الشاذة (Outliers Count بـ IQR)
Q1 = df['product_weight_g'].quantile(0.25)
Q3 = df['product_weight_g'].quantile(0.75)
IQR = Q3 - Q1
outliers = df[(df['product_weight_g'] < (Q1 - 1.5 * IQR)) | (df['product_weight_g'] > (Q3 + 1.5 * IQR))]
print("Outliers Count:", len(outliers))
# حساب نسبة الشواذ تلقائياً
outliers_pct = (len(outliers) / len(df['product_weight_g'].dropna())) * 100
print(f"Outliers Percentage: {outliers_pct:.2f}%")



print("#" * 50)



print(df['product_length_cm'].describe())

# حساب النسبة المئوية للـ Std Dev من الـ Mean لعمود معين
cv_percentage = (df['product_length_cm'].std() / df['product_length_cm'].mean()) * 100

print(f"Coefficient of Variation (CV): {cv_percentage:.2f}%")
# 2. المنوال (Mode)
print("Mode:", df['product_length_cm'].mode()[0])

# 3. عدد القيم الشاذة (Outliers Count بـ IQR)
Q1 = df['product_length_cm'].quantile(0.25)
Q3 = df['product_length_cm'].quantile(0.75)
IQR = Q3 - Q1
outliers = df[(df['product_length_cm'] < (Q1 - 1.5 * IQR)) | (df['product_length_cm'] > (Q3 + 1.5 * IQR))]
print("Outliers Count:", len(outliers))
# حساب نسبة الشواذ تلقائياً
outliers_pct = (len(outliers) / len(df['product_length_cm'].dropna())) * 100
print(f"Outliers Percentage: {outliers_pct:.2f}%")

print("#" * 50)

print(df['product_height_cm'].describe())

# حساب النسبة المئوية للـ Std Dev من الـ Mean لعمود معين
cv_percentage = (df['product_height_cm'].std() / df['product_height_cm'].mean()) * 100

print(f"Coefficient of Variation (CV): {cv_percentage:.2f}%")
# 2. المنوال (Mode)
print("Mode:", df['product_height_cm'].mode()[0])

# 3. عدد القيم الشاذة (Outliers Count بـ IQR)
Q1 = df['product_height_cm'].quantile(0.25)
Q3 = df['product_height_cm'].quantile(0.75)
IQR = Q3 - Q1
outliers = df[(df['product_height_cm'] < (Q1 - 1.5 * IQR)) | (df['product_height_cm'] > (Q3 + 1.5 * IQR))]
print("Outliers Count:", len(outliers))
# حساب نسبة الشواذ تلقائياً
outliers_pct = (len(outliers) / len(df['product_height_cm'].dropna())) * 100
print(f"Outliers Percentage: {outliers_pct:.2f}%")



print("#" * 50)


print(df['product_width_cm'].describe())

# حساب النسبة المئوية للـ Std Dev من الـ Mean لعمود معين
cv_percentage = (df['product_width_cm'].std() / df['product_width_cm'].mean()) * 100

print(f"Coefficient of Variation (CV): {cv_percentage:.2f}%")
# 2. المنوال (Mode)
print("Mode:", df['product_width_cm'].mode()[0])

# 3. عدد القيم الشاذة (Outliers Count بـ IQR)
Q1 = df['product_width_cm'].quantile(0.25)
Q3 = df['product_width_cm'].quantile(0.75)
IQR = Q3 - Q1
outliers = df[(df['product_width_cm'] < (Q1 - 1.5 * IQR)) | (df['product_width_cm'] > (Q3 + 1.5 * IQR))]
print("Outliers Count:", len(outliers))
# حساب نسبة الشواذ تلقائياً
outliers_pct = (len(outliers) / len(df['product_width_cm'].dropna())) * 100
print(f"Outliers Percentage: {outliers_pct:.2f}%")

#######################################
# answer buisness question
###########################
# question one
print('#' * 50)
orders = pd.read_csv(
    "C:/Users/OVER CLOCK/Downloads/python/olist_orders_dataset.csv"
)

q1_df = orders[["order_id", "order_status"]].copy()

# print(q1_df.head())
# print(q1_df.shape)
q1_summary = (
    q1_df.groupby("order_status")["order_id"]
         .nunique()
         .reset_index(name="count")
)

q1_summary["percentage"] = (
    q1_summary["count"]
    / q1_summary["count"].sum()
    * 100
)

q1_summary["percentage"] = (
    q1_summary["percentage"]
    .round(2)
    # .astype(int)
    # .astype(str)
    # + "%"
)

q1_summary = q1_summary.sort_values(
    "count",
    ascending=False
).reset_index(drop=True)

print(q1_summary)

import seaborn as sns

plt.figure(figsize=(10, 6))
plt.bar(
    q1_summary["order_status"],
    q1_summary["count"]
    #  q1_summary["percentage"].str.replace("%", "").astype(float)
)


ax = sns.barplot(x='order_status', y='count', data=q1_summary)
ax.bar_label(ax.containers[0], fmt='%d', padding=3)

plt.title("Order Status Distribution")
plt.xlabel("Order Status")
plt.ylabel("Number of Orders")
# plt.ylabel("Percentage of Orders")
plt.xticks(rotation=45)
plt.tight_layout()
plt.show()

## Check code

# print(q1_df["order_status"].value_counts())
# print()
# print("Total orders:", q1_df["order_id"].nunique())
# print("Total rows:", len(q1_df))

print('#' * 50)
# question two

order_items = pd.read_csv(
    "C:/Users/OVER CLOCK/Downloads/python/olist_order_items_dataset.csv"
)

q2_orders = orders[orders["order_status"] == "delivered"][
    ["order_id"]
].copy()
q2_df = q2_orders.merge(
    order_items,
    on="order_id",
    how="inner"
)
total_product_revenue = q2_df["price"].sum()
total_freight_value = q2_df["freight_value"].sum()

total_revenue = total_product_revenue + total_freight_value

print(f"Total Product Revenue: ${total_product_revenue:,.2f}")
print(f"Total Freight Value: ${total_freight_value:,.2f}")
print(f"Total Revenue: ${total_revenue:,.2f}")

# print(f"Total Product Revenue: ${total_product_revenue:,.2f}")


print('#' * 50)

# question three
total_items_sold = len(q2_df)

print(f"Total Items Sold:, {total_items_sold:,}")

print('#' * 50)

# question four

total_order_deliverd = len(q2_orders)
Average_order_value = total_product_revenue / total_order_deliverd 
print(f"Average_order_value(AOV): $ {Average_order_value:.2f}")

print('#' * 50)
# question five

total_freight = q2_df['freight_value'].sum()
total_products = q2_df['price'].sum()

freight_ratio = (total_freight / total_products) * 100

print(f"total freight value: ${total_freight:,.2f}")
print(f"total product value: ${total_products:,.2f}")
print(f"freight to product ratio: {freight_ratio:.2f}%")

print('#' * 50)
# question six

avg_freight_per_order = total_freight / total_order_deliverd

print(f"Average Freight per Order: ${avg_freight_per_order:.2f}")

print('#' * 50)
# question seven

products = pd.read_csv(
    "C:/Users/OVER CLOCK/Downloads/python/olist_products_dataset.csv"
)
print(products.columns.tolist())

q7_df = orders[orders["order_status"] == "delivered"][
    ["order_id"]
].merge(
    order_items[["order_id", "product_id", "price"]],
    on="order_id",
    how="inner"
)

q7_df = q7_df.merge(
    products[["product_id", "product_category_name"]],
    on="product_id",
    how="left"
)

print(q7_df.head())


q7_summary = (
    q7_df.groupby("product_category_name")["price"]
         .sum()
         .reset_index(name="revenue")
         .sort_values(by="revenue", ascending=False)
         .head(10)
         .reset_index(drop= True)
)
q7_summary.index = q7_summary.index + 1
print(q7_summary)

print('#' * 50)
# question eight

# products = pd.read_csv(
#     "C:/Users/OVER CLOCK/Downloads/python/olist_products_dataset.csv"
# )

q8_df = orders[orders["order_status"] == "delivered"][
    ["order_id"]
].merge(
    order_items[["order_id", "product_id"]],
    on="order_id",
    how="inner"
)

q8_df = q8_df.merge(
    products[["product_id", "product_category_name"]],
    on="product_id",
    how="left"
)

q8_summary = (
    q8_df.groupby("product_category_name")
         .size()
         .reset_index(name="items_sold")
         .sort_values("items_sold", ascending=False)
         .head(10)
         .reset_index(drop=True)
)

q8_summary.index = q8_summary.index + 1
print(q8_summary)



print('#' * 50)

# Question Nine

# Get the Top 10 Categories from Question 8
# top10_categories_list = q8_summary["product_category_name"].tolist()


# # Create Q9 DataFrame
# q9_df = orders[orders["order_status"] == "delivered"][
#     ["order_id"]
# ].merge(
#     order_items[["order_id", "product_id", "freight_value"]],
#     on="order_id",
#     how="inner"
# )

# q9_df = q9_df.merge(
#     products[["product_id", "product_category_name"]],
#     on="product_id",
#     how="left"
# )


# # Keep only the Top 10 Categories
# q9_df = q9_df[
#     q9_df["product_category_name"].isin(top10_categories_list)
# ]


# # Calculate Average Freight per Category
# q9_summary = (
#     q9_df.groupby("product_category_name")["freight_value"]
#          .median()
#          .reset_index(name="median_freight")
#          .sort_values("median_freight", ascending=False)
#          .reset_index(drop=True)
# )


# q9_summary.index = q9_summary.index + 1

# print(q9_summary)
# Question Nine - Executive Reporting
top10_categories_list = q8_summary["product_category_name"].tolist()

# Create Q9 DataFrame
q9_df = orders[orders["order_status"] == "delivered"][["order_id"]].merge(
    order_items[["order_id", "product_id", "freight_value"]],
    on="order_id",
    how="inner",
)

q9_df = q9_df.merge(
    products[["product_id", "product_category_name"]],
    on="product_id",
    how="left",
)

# Filter Top 10 Categories
q9_df = q9_df[q9_df["product_category_name"].isin(top10_categories_list)]

# Aggregate Freight Value (Median + Mean)
q9_summary = (
    q9_df.groupby("product_category_name")["freight_value"]
    .agg(median_freight="median", mean_freight="mean")
    .reset_index()
    .sort_values(by="median_freight", ascending=False)
    .reset_index(drop=True)
)

q9_summary["mean_freight"] = q9_summary["mean_freight"].round(2)
q9_summary.index = q9_summary.index + 1

print(q9_summary)
print("Mean:", q9_df["freight_value"].mean())
print("Median:", q9_df["freight_value"].median())
print("Max:", q9_df["freight_value"].max())

Q1 = q9_df["freight_value"].quantile(0.25)
Q3 = q9_df["freight_value"].quantile(0.75)

IQR = Q3 - Q1

lower_bound = Q1 - 1.5 * IQR
upper_bound = Q3 + 1.5 * IQR

outliers = q9_df[
    (q9_df["freight_value"] < lower_bound) |
    (q9_df["freight_value"] > upper_bound)
]

print("Outliers:", len(outliers))
print("Outliers %:", len(outliers) / len(q9_df) * 100)
print('#' * 50)
# question 10

order_payments = pd.read_csv(
    "C:/Users/OVER CLOCK/Downloads/python/olist_order_payments_dataset.csv")

q10_summary = (
     order_payments
    .groupby("payment_type")
    .agg(
        payment_count=("payment_type", "size"),
        total_payment=("payment_value", "sum")
    )
    .reset_index()
)

# Percentage of total payment records
q10_summary["percentage"] = (
    q10_summary["payment_count"]
    / q10_summary["payment_count"].sum()
    * 100
)

# Round numbers
q10_summary["percentage"] = q10_summary["percentage"].round(2)
q10_summary["total_payment"] = q10_summary["total_payment"].round(2)

# Sort by number of payments
q10_summary = (
    q10_summary
    .sort_values("payment_count", ascending=False)
    .reset_index(drop=True)
)

q10_summary.index = q10_summary.index + 1

print(q10_summary)


print('#' * 50)
# Question Eleven
# q11_df = order_payments[order_payments["payment_type"] == "credit_card"].copy()

# q11_summary = pd.DataFrame({
#     "median_installments": [q11_df["payment_installments"].median()]
#     "mean_installments": [round(q11_df["payment_installments"].mean(), 2)]
# })  
# q11_summary.index = [1]
# q11_summary.index = q11_summary.index + 1

# print(q11_summary)
# Question Eleven
q11_df = order_payments[order_payments["payment_type"] == "credit_card"].copy()

q11_summary = pd.DataFrame({
    "median_installments": [q11_df["payment_installments"].median()],
    "mean_installments": [q11_df["payment_installments"].mean().round(2)]
})

q11_summary.index = [1]

print(q11_summary)


print('#' * 50)
# Question Twelve
customers = pd.read_csv(
    "C:/Users/OVER CLOCK/Downloads/python/olist_customers_dataset.csv")

state_names = {
    "AC": "Acre",
    "AL": "Alagoas",
    "AP": "Amapá",
    "AM": "Amazonas",
    "BA": "Bahia",
    "CE": "Ceará",
    "DF": "Distrito Federal",
    "ES": "Espírito Santo",
    "GO": "Goiás",
    "MA": "Maranhão",
    "MT": "Mato Grosso",
    "MS": "Mato Grosso do Sul",
    "MG": "Minas Gerais",
    "PA": "Pará",
    "PB": "Paraíba",
    "PR": "Paraná",
    "PE": "Pernambuco",
    "PI": "Piauí",
    "RJ": "Rio de Janeiro",
    "RN": "Rio Grande do Norte",
    "RS": "Rio Grande do Sul",
    "RO": "Rondônia",
    "RR": "Roraima",
    "SC": "Santa Catarina",
    "SP": "São Paulo",
    "SE": "Sergipe",
    "TO": "Tocantins"
}

q12_df = orders[
    orders["order_status"] == "delivered"
][["order_id", "customer_id"]].merge(
    customers[["customer_id", "customer_state"]],
    on="customer_id",
    how="left"
)

# تحويل الاختصار إلى اسم الولاية
q12_df["customer_state"] = q12_df["customer_state"].map(state_names)

q12_summary = (
    q12_df.groupby("customer_state")["order_id"]
    .nunique()
    .reset_index(name="delivered_orders")
    .sort_values("delivered_orders", ascending=False)
    .head(10)
    .reset_index(drop=True)
)

q12_summary.index = q12_summary.index + 1

print(q12_summary)

print('#' * 50)


# Question Thirteen
q13_df = (
    orders[orders["order_status"] == "delivered"]
    .merge(order_items, on="order_id", how="inner")
    .merge(customers[["customer_id", "customer_city"]], on="customer_id", how="left")
)

q13_summary = (
    q13_df.groupby("customer_city")["price"]
    .sum()
    .reset_index(name="total_revenue")
    .sort_values(by="total_revenue", ascending=False)
    .head(10)
    .reset_index(drop=True)
)

q13_summary.index = q13_summary.index + 1

print(q13_summary)
print("Q13 rows:", len(q13_df))
print("Unique order-item rows:", q13_df[["order_id", "order_item_id"]].drop_duplicates().shape[0])
print("Customer duplicates:", customers["customer_id"].duplicated().sum())
print("Missing customer city:", q13_df["customer_city"].isna().sum())
print("Total delivered product sales:", q13_df["price"].sum())
print('#' * 50)
#ouestion fourteen
review = pd.read_csv(
    "C:/Users/OVER CLOCK/Downloads/python/olist_order_reviews_dataset.csv")

q14_summary = (
     review.groupby("review_score")
    .size()
    .reset_index(name="review_count")
)

q14_summary["percentage"] = (
    q14_summary["review_count"]
    / q14_summary["review_count"].sum()
    * 100
)

q14_summary["percentage"] = q14_summary["percentage"].round(2)

q14_summary = (
    q14_summary
    .sort_values("review_score")
    .reset_index(drop=True)
)

print(q14_summary)

print('#' * 50)

# Question Fifteen
order_reviews = pd.read_csv(
    "C:/Users/OVER CLOCK/Downloads/python/olist_order_reviews_dataset.csv")
top_10_categories = q8_summary["product_category_name"].tolist()

# الدمج لحساب التقييمات لكل فئة
# q15_df = (
#     order_items.merge(products, on="product_id", how="inner")
#     .merge(order_reviews, on="order_id", how="inner")
# )

# # التصفية والتجميع
# q15_summary = (
#     q15_df[q15_df["product_category_name"].isin(top_10_categories)]
#     .groupby("product_category_name")["review_score"]
#     .agg(
#         median_score="median",
#         mean_score="mean"
#     )
#     .reset_index()
#     .sort_values(by="median_score", ascending=False)
#     .reset_index(drop=True)
# )

# q15_summary.index = q15_summary.index + 1
# print(q15_summary)
#q15_fixed_df
#q15_fixed_summary

# Q15 - Corrected Version

top_10_categories = q8_summary["product_category_name"].tolist()

# Get delivered orders and their product categories
q15_order_categories = (
    orders[orders["order_status"] == "delivered"][["order_id"]]
    .merge(
        order_items[["order_id", "product_id"]],
        on="order_id",
        how="inner"
    )
    .merge(
        products[["product_id", "product_category_name"]],
        on="product_id",
        how="inner"
    )
)

# Remove item-level duplication:
# one order + one category should appear only once
q15_order_categories = (
    q15_order_categories[
        ["order_id", "product_category_name"]
    ]
    .drop_duplicates()
)

# Attach reviews
q15_fixed_df = q15_order_categories.merge(
    order_reviews[["order_id", "review_id", "review_score"]],
    on="order_id",
    how="inner"
)

# Keep only the Top 10 categories from Q8
q15_fixed_df = q15_fixed_df[
    q15_fixed_df["product_category_name"].isin(top_10_categories)
]

# Calculate mean and median
q15_fixed_summary = (
    q15_fixed_df
    .groupby("product_category_name")["review_score"]
    .agg(
        median_score="median",
        mean_score="mean"
    )
    .reset_index()
    .sort_values("mean_score", ascending=False)
    .reset_index(drop=True)
)

q15_fixed_summary.index = q15_fixed_summary.index + 1

print(q15_fixed_summary)

print("Q15 rows:", len(q15_fixed_df))
print(
    "Unique order-category-review rows:",
    q15_fixed_df[
        ["order_id", "product_category_name", "review_id"]
    ].drop_duplicates().shape[0]
)
print(
    "Duplicate order-category pairs:",
    q15_fixed_df[
        ["order_id", "product_category_name"]
    ].duplicated().sum()
)
print(
    "Missing review score:",
    q15_fixed_df["review_score"].isna().sum()
)
print(
    "Categories returned:",
    q15_fixed_summary["product_category_name"].nunique()
)

print("Duplicate order-category-review rows:",
      q15_fixed_df[
          ["order_id", "product_category_name", "review_id"]
      ].duplicated().sum())

print(
    "Duplicate review IDs:",
    q15_fixed_df["review_id"].duplicated().sum()
)

print(
    "Order-category pairs with multiple reviews:",
    (
        q15_fixed_df
        .groupby(["order_id", "product_category_name"])["review_id"]
        .nunique()
        .gt(1)
        .sum()
    )
)

print(
    "Review IDs with multiple categories:",
    (
        q15_fixed_df
        .groupby("review_id")["product_category_name"]
        .nunique()
        .gt(1)
        .sum()
    )
)
print(
    "Review IDs linked to multiple orders:",
    (
        q15_fixed_df
        .groupby("review_id")["order_id"]
        .nunique()
        .gt(1)
        .sum()
    )
)

print(
    "Duplicate order-review pairs:",
    q15_fixed_df[
        ["order_id", "review_id"]
    ].duplicated().sum()
)

print("Original review rows:", len(order_reviews))

print(
    "Original duplicate review IDs:",
    order_reviews["review_id"].duplicated().sum()
)

print(
    "Original duplicate order-review pairs:",
    order_reviews[
        ["order_id", "review_id"]
    ].duplicated().sum()
)
print('#' * 50)
print(
    "Original review IDs linked to multiple orders:",
    (
        order_reviews
        .groupby("review_id")["order_id"]
        .nunique()
        .gt(1)
        .sum()
    )
)
duplicate_order_reviews = (
    order_reviews[
        order_reviews[["order_id", "review_id"]].duplicated(keep=False)
    ]
    .sort_values(["order_id", "review_id"])
)

print(duplicate_order_reviews[
    ["order_id", "review_id", "review_score"]
].head(20))

print("#" * 50)

print("Original review rows:", len(order_reviews))

print(
    "Original duplicate review IDs:",
    order_reviews["review_id"].duplicated().sum()
)

print(
    "Original duplicate order-review pairs:",
    order_reviews[
        ["order_id", "review_id"]
    ].duplicated().sum()
)

print(
    "Original review IDs linked to multiple orders:",
    (
        order_reviews
        .groupby("review_id")["order_id"]
        .nunique()
        .gt(1)
        .sum()
    )
)

print("#" * 50)


duplicate_review_ids = (
    order_reviews[
        order_reviews["review_id"].duplicated(keep=False)
    ]
    .sort_values(["review_id", "order_id"])
)

print(
    duplicate_review_ids[
        ["order_id", "review_id", "review_score"]
    ].head(30)
)

print("#" * 50)


multiple_reviews_orders = (
    order_reviews
    .groupby("order_id")
    .size()
    .loc[lambda x: x > 1]
)

print("Orders with multiple reviews:", len(multiple_reviews_orders))

print(
    order_reviews[
        order_reviews["order_id"].isin(
            multiple_reviews_orders.head(10).index
        )
    ][["order_id", "review_id", "review_score"]]
    .sort_values(["order_id", "review_id"])
)


print("#" * 50)

print(q15_fixed_summary)