# SQL results (DuckDB on the 2026-12-09 Samadhaan snapshot)

## q1_national_outcomes

```sql
-- Where every rupee claimed went (all buyer categories).
SELECT 'Rejected' AS outcome, rejected_n AS applications, rejected_cr AS rs_crore FROM buyer_category WHERE buyer_category = 'Grand Total'
UNION ALL SELECT 'Mutually settled', mutual_n, mutual_cr FROM buyer_category WHERE buyer_category = 'Grand Total'
UNION ALL SELECT 'Decided by council', disposed_n, disposed_claim_cr FROM buyer_category WHERE buyer_category = 'Grand Total'
UNION ALL SELECT 'Under hearing', hearing_n, hearing_cr FROM buyer_category WHERE buyer_category = 'Grand Total'
UNION ALL SELECT 'Never viewed', ready_n, ready_cr FROM buyer_category WHERE buyer_category = 'Grand Total';
```

| outcome            |   applications |   rs_crore |
|:-------------------|---------------:|-----------:|
| Rejected           |          82500 |   15580.8  |
| Mutually settled   |          24240 |    3018.42 |
| Decided by council |          65602 |   16616    |
| Under hearing      |          51588 |   14611.6  |
| Never viewed       |          32962 |    5417.53 |

## q2_recovery_by_buyer_type

```sql
-- Paise awarded per rupee claimed in decided cases, government vs private buyers.
SELECT buyer_type,
       SUM(filed_n) AS applications,
       ROUND(SUM(filed_cr) * 100 / SUM(filed_n), 1) AS avg_claim_lakh,
       ROUND(100 * SUM(disposed_settled_cr) / SUM(disposed_claim_cr), 1) AS recovery_pct,
       ROUND(100 * SUM(rejected_n) / SUM(filed_n), 1) AS rejected_pct
FROM buyer_category WHERE buyer_category <> 'Grand Total'
GROUP BY buyer_type ORDER BY avg_claim_lakh DESC;
```

| buyer_type       |   applications |   avg_claim_lakh |   recovery_pct |   rejected_pct |
|:-----------------|---------------:|-----------------:|---------------:|---------------:|
| Government / PSU |          32797 |             57.7 |           49.2 |           26.6 |
| Private / other  |         224095 |             16.2 |           60.3 |           32.9 |

## q3_top_states_pending

```sql
-- States holding the most unresolved money, with their national share.
SELECT state, total_pending_n, total_pending_cr,
       ROUND(100 * total_pending_cr / filed_cr, 1) AS pending_share_of_claims_pct,
       ROUND(100 * total_pending_cr / SUM(total_pending_cr) OVER (), 1) AS share_of_national_pending_pct,
       RANK() OVER (ORDER BY total_pending_cr DESC) AS rnk
FROM state_summary WHERE NOT is_total
ORDER BY total_pending_cr DESC LIMIT 10;
```

| state          |   total_pending_n |   total_pending_cr |   pending_share_of_claims_pct |   share_of_national_pending_pct |   rnk |
|:---------------|------------------:|-------------------:|------------------------------:|--------------------------------:|------:|
| UTTAR PRADESH  |             13137 |            3185.35 |                          67.2 |                            15.9 |     1 |
| DELHI          |              9974 |            3115.24 |                          37.9 |                            15.6 |     2 |
| MAHARASHTRA    |              8252 |            2188.86 |                          19.3 |                            10.9 |     3 |
| GUJARAT        |              9765 |            1610.72 |                          38.1 |                             8   |     4 |
| WEST BENGAL    |              8277 |            1463.98 |                          60.1 |                             7.3 |     5 |
| HARYANA        |              6851 |            1298.78 |                          35.2 |                             6.5 |     6 |
| RAJASTHAN      |              6189 |            1203.61 |                          42.1 |                             6   |     7 |
| ANDHRA PRADESH |              1304 |             910.74 |                          83.4 |                             4.5 |     8 |
| TAMIL NADU     |              2568 |             736.35 |                          19   |                             3.7 |     9 |
| PUNJAB         |              4428 |             696.95 |                          40.1 |                             3.5 |    10 |

## q4_never_viewed_backlog

```sql
-- Applications no council has even opened (all older than one year after filing moved to the ODR portal).
SELECT state, pending_app_n AS never_viewed, pending_app_cr AS never_viewed_cr,
       ROUND(100 * pending_app_n / filed_n, 1) AS pct_of_filed, age_over_1y_n AS older_than_1y
FROM state_summary WHERE NOT is_total AND filed_n >= 1000
ORDER BY pct_of_filed DESC LIMIT 8;
```

| state            |   never_viewed |   never_viewed_cr |   pct_of_filed |   older_than_1y |
|:-----------------|---------------:|------------------:|---------------:|----------------:|
| HIMACHAL PRADESH |           1224 |            181.03 |           92   |            1224 |
| MADHYA PRADESH   |           3282 |            607.34 |           70.1 |            3282 |
| ANDHRA PRADESH   |           1108 |            669.52 |           66.3 |            1108 |
| JHARKHAND        |            888 |            289.34 |           57   |             888 |
| ODISHA           |            828 |            210.43 |           51.6 |             828 |
| UTTARAKHAND      |           1061 |            165.98 |           42.4 |            1061 |
| WEST BENGAL      |           2843 |            150.71 |           24.7 |            2843 |
| HARYANA          |           4154 |            560.85 |           22.2 |            4154 |

## q5_cpse_ministry_concentration

```sql
-- Which administrative ministries' PSUs owe the most to small suppliers.
SELECT ministry, filed_n, filed_cr,
       ROUND(100 * filed_cr / SUM(filed_cr) OVER (), 1) AS share_pct,
       ROUND(ready_cr + hearing_cr, 1) AS pending_cr,
       ROUND(100 * disposed_settled_cr / NULLIF(disposed_claim_cr, 0), 1) AS recovery_pct
FROM cpse_by_ministry WHERE ministry <> 'Grand Total'
ORDER BY filed_cr DESC LIMIT 8;
```

| ministry                                                              |   filed_n |   filed_cr |   share_pct |   pending_cr |   recovery_pct |
|:----------------------------------------------------------------------|----------:|-----------:|------------:|-------------:|---------------:|
| Ministry of Communications                                            |      2450 |    1501.07 |        25.2 |        335.8 |           69.7 |
| Ministry of Petroleum & Natural Gas                                   |      1335 |    1143.15 |        19.2 |        453.9 |           73.4 |
| Ministry of Heavy Industries                                          |      1271 |     909.82 |        15.3 |        339.6 |           20   |
| Ministry of Steel                                                     |       477 |     469.65 |         7.9 |        202.7 |           77   |
| Ministry of Housing & Urban Affairs                                   |       131 |     299.86 |         5   |         96   |            5.6 |
| Ministry of Power                                                     |       418 |     283.75 |         4.8 |        125   |           49.6 |
| Ministry of Water Resources, River Development and Ganga Rejuvenation |       110 |     234.05 |         3.9 |         33.9 |           65.6 |
| Ministry of Mines                                                     |        40 |     183.59 |         3.1 |          1.5 |          111.4 |

## q6_treds_onboarding_by_year

```sql
-- First TReDS onboarding year of each Central PSU.
SELECT yr, COUNT(*) AS cpses
FROM (SELECT cpse, EXTRACT(YEAR FROM MIN(onboarded)) AS yr FROM cpse_treds GROUP BY cpse) t
GROUP BY yr ORDER BY yr;
```

|   yr |   cpses |
|-----:|--------:|
| 2017 |       1 |
| 2018 |      60 |
| 2019 |      75 |
| 2020 |      22 |
| 2021 |       7 |
| 2022 |       8 |
| 2023 |       9 |
| 2024 |      11 |
| 2025 |       3 |
| 2026 |       4 |
