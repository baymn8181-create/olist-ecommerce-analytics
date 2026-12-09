# Olist E-Commerce Analytics: Where a Marketplace Loses Reviews and Margin

![SQL Server](https://img.shields.io/badge/SQL_Server-CC2927?logo=microsoftsqlserver&logoColor=white)
![Python](https://img.shields.io/badge/Python-3776AB?logo=python&logoColor=white)
![pandas](https://img.shields.io/badge/pandas-150458?logo=pandas&logoColor=white)
![Power BI](https://img.shields.io/badge/Power_BI-F2C811?logo=powerbi&logoColor=black)
![DAX](https://img.shields.io/badge/DAX-1F3A5F)

![Overview dashboard](images/01_overview.png)

## 1. Executive summary and business problem

Olist is a Brazilian marketplace. Between Sep 2016 and Aug 2018, 96,478 delivered orders generated **$13.22M** in product revenue (average order value **$137.04**). The questions: what sells, to whom, where, how it is paid for, and where satisfaction and margin leak.

Four findings drive decisions:

| Finding | Evidence | Decision it supports |
|---|---|---|
| Late delivery drives bad reviews | 8.11% of delivered orders were late. Late orders average **2.57 stars vs 4.29** on time and produce **33.7%** of all 1-2 star reviews | Fix delivery performance and estimates on RJ/BA/ES routes first |
| Freight hits low-price categories hardest | Freight is 16.63% of product revenue overall, **22-29%** in furniture_decor, housewares, telephony, electronics | Test a free-shipping threshold in those categories |
| Customers rarely return | **3.00%** (2,801 of 93,358) ordered more than once; they bring 5.51% of revenue | Test a post-delivery repeat offer |
| Demand is concentrated | São Paulo state: **41.98%** of orders; top 10 categories: **62.4%** of revenue | Treat SP and the top categories as the base to protect |

All findings are associations, not proven causes.

## 2. Data: source, size, challenges

Source: the public Olist Brazilian E-Commerce dataset (Kaggle), nine CSV files.

| Table | Rows |
|---|---|
| orders | 99,441 |
| order items | 112,650 (110,197 on delivered orders) |
| payments | 103,886 |
| reviews | 99,224 |
| customers | 99,441 (96,096 unique people) |

Data challenges found and handled:

- `review_id` is not unique (814 repeats; 547 orders have more than one review). Reviews are counted by record, and Q15 is review-weighted.
- 1,537 delivered item lines (1.4%) have no category; they are excluded from category rankings but kept in totals.
- 8 delivered orders have no delivery date (excluded from delivery measures); 6 non-delivered orders have one (excluded by the delivered filter).
- 3 payments of type `not_defined` ($0) are kept as reported; 2 categories are missing from the translation table (24 item lines, in no top-10).
- The geolocation file feeds no question and was not audited.

## 3. Method: cleaning, modelling, analysis

1. **Load.** CSVs were ingested into SQL Server (`OlistDB`) via a Python ETL script (`python/load_to_sql.py`), followed by defining data types, primary keys, and foreign key relationships in SQL Server.
2. **Grain decision.** My first step was one flat join of all tables (119,106 rows for 99,441 orders). Repeated rows inflated every sum, so I rebuilt each metric at the grain of its own table. The flat file is used for exploration only and none of its figures are reported.
3. **Definitions.** Revenue = `SUM(price)` on delivered orders, excluding freight. Q1, Q10, Q14 cover all orders, payments and reviews. Late = delivered after the estimated date. Repeat customer = `customer_unique_id` with more than one delivered order.
4. **Medians for price and freight.** Price: mean 120.65 vs median 74.99. Freight: mean 19.99 vs median 16.26. Both are right-skewed. The choice came from exploration and was confirmed on `order_items`.
5. **Power BI model.** Single-direction one-to-many relationships, a DAX calendar table, `TREATAS` where a measure must filter against relationship direction (Delivered Customers, Average Review Score), one Year/Month slicer synced across three pages.
6. **Validation.** The 15 questions were reconciled across SQL Server, Python and Power BI (money to the cent, ratios to two decimals). The delivery, freight and repeat-customer findings were computed in pandas.

## 4. Key results

| Area | Result |
|---|---|
| Orders | 96,478 delivered (97.02% of 99,441); 1.24% canceled or unavailable |
| Revenue | $13,221,498.11 product revenue; freight $2,198,275.64 (16.63%) |
| Categories | Top 10 of 73 earn 62.4%; health_beauty, watches_gifts, bed_bath_table earn 25.9% |
| Items vs revenue | watches_gifts is #2 by revenue but #7 by items ($199.04 vs $93.44 per item in bed_bath_table) |
| Payments | Credit card: 73.92% of payment records, 78.34% of $16,008,872.12; median 3 installments |
| Geography | SP, RJ, MG: 66.55% of orders; ten cities: 33.72% of revenue |
| Reviews | 57.78% five-star, 14.69% one or two stars, mean 4.09 |
| Delivery | 91.89% on time; late by more than 7 days: mean 1.70 stars, 79.2% are 1-2 stars |
| Trend | Nov 2017 peak $987,765 (8.8x Jan 2017); Jan-Aug 2018 stable at $0.83M-$0.98M a month |

## 5. Recommendations (hypotheses to test; effects are arithmetic on the data, not forecasts)

1. **Late delivery on RJ, BA, ES; reset estimates in MA, CE, PA.** Target: orders more than 7 days late (2,797 reviews) and states with 12-20% late rates. Action: audit seller-to-carrier handoff and carrier performance on those routes; set estimates near observed medians (19, 18, 21 days). Effect: halving the late rate (about 3,900 orders) would avoid about 1,725 one- or two-star reviews (14% of 12,346), an upper bound.
2. **Free-shipping threshold test.** Target: furniture_decor, housewares, telephony, electronics (13.6% of revenue, $426,187 of freight) and orders under $50 (29.8% of orders). Action: A/B test a basket minimum near the $86.58 median order. Effect: conversion cannot be estimated from this data; each 10% of freight subsidised costs about $42.6K over the two years.
3. **Post-delivery repeat offer.** Target: the 93,358 delivered customers (97% ordered once). Action: time-limited offer after delivery, tracked as a 90-day repeat rate. Effect: each +1 point of repeat rate is about 934 customers, about $128K at the $137.04 AOV (about 1.0% of revenue), if repeat orders match the average.

## 6. Assumptions and limitations

- Descriptive analysis only; no causal claims. The late-delivery gap may also reflect product or seller mix.
- Two years, one marketplace. Sep-Dec 2016 is almost empty; read the trend from Jan 2017 to Aug 2018.
- Q15 averages review records, so orders with several reviews count more than once; no significance test was run on category gaps (3.997 to 4.230).
- Cities are grouped by name without the state.
- Purchase time is stored as a date in the Power BI model (day-level analysis only).
- The 12-20% late-rate states and the 1,725 / $42.6K / $128K figures are sizing arithmetic, not results of an experiment.
  
## Power BI Dashboard

- **Download Interactive Dashboard (.pbix):** [Download from Releases](https://github.com/baymn8181-create/olist-ecommerce-analytics/releases/latest)

### Executive Overview
![Executive Overview](olist1.png)

### Sales & Customer Analysis
![Sales & Customer Analysis](olist2.png)

### Payment & Customer Experience
![Payment & Customer Experience](olist3.png)
## 7. Repository structure

```
olist-ecommerce-analytics/
├── README.md
├── sql/                      reference queries, one per question (Q1-Q15)
├── python/
│   ├── load_to_sql.py        ingests raw Kaggle CSVs into SQL Server (OlistDB)
│   └── project1.py           Q1-Q15 at table grain; flat-join block at top is exploratory only
├── powerbi/
│   └── Data_analysis_project_1.pbix
├── docs/
│   ├── Olist_Analytics_Report.pdf     technical report
│   └── Olist_Executive_Report.pdf     findings and recommendations
└── images/
    ├── 01_overview.png
    ├── 02_sales_geography.png
    └── 03_payments_reviews.png
```

## Run it

1. Create an empty database named `OlistDB` in SQL Server.
2. Run `python/load_to_sql.py` to ingest the Kaggle CSV files into `OlistDB`, then apply the schema constraints (PKs/FKs).
3. Edit the hard-coded `C:/Users/...` paths in `python/project1.py`, then run it.
4. Open the `.pbix` file and point the data source to `OlistDB`.
