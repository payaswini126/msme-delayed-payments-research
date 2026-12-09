-- name: q1_national_outcomes
-- Where every rupee claimed went (all buyer categories).
SELECT 'Rejected' AS outcome, rejected_n AS applications, rejected_cr AS rs_crore FROM buyer_category WHERE buyer_category = 'Grand Total'
UNION ALL SELECT 'Mutually settled', mutual_n, mutual_cr FROM buyer_category WHERE buyer_category = 'Grand Total'
UNION ALL SELECT 'Decided by council', disposed_n, disposed_claim_cr FROM buyer_category WHERE buyer_category = 'Grand Total'
UNION ALL SELECT 'Under hearing', hearing_n, hearing_cr FROM buyer_category WHERE buyer_category = 'Grand Total'
UNION ALL SELECT 'Never viewed', ready_n, ready_cr FROM buyer_category WHERE buyer_category = 'Grand Total';

-- name: q2_recovery_by_buyer_type
-- Paise awarded per rupee claimed in decided cases, government vs private buyers.
SELECT buyer_type,
       SUM(filed_n) AS applications,
       ROUND(SUM(filed_cr) * 100 / SUM(filed_n), 1) AS avg_claim_lakh,
       ROUND(100 * SUM(disposed_settled_cr) / SUM(disposed_claim_cr), 1) AS recovery_pct,
       ROUND(100 * SUM(rejected_n) / SUM(filed_n), 1) AS rejected_pct
FROM buyer_category WHERE buyer_category <> 'Grand Total'
GROUP BY buyer_type ORDER BY avg_claim_lakh DESC;

-- name: q3_top_states_pending
-- States holding the most unresolved money, with their national share.
SELECT state, total_pending_n, total_pending_cr,
       ROUND(100 * total_pending_cr / filed_cr, 1) AS pending_share_of_claims_pct,
       ROUND(100 * total_pending_cr / SUM(total_pending_cr) OVER (), 1) AS share_of_national_pending_pct,
       RANK() OVER (ORDER BY total_pending_cr DESC) AS rnk
FROM state_summary WHERE NOT is_total
ORDER BY total_pending_cr DESC LIMIT 10;

-- name: q4_never_viewed_backlog
-- Applications no council has even opened (all older than one year after filing moved to the ODR portal).
SELECT state, pending_app_n AS never_viewed, pending_app_cr AS never_viewed_cr,
       ROUND(100 * pending_app_n / filed_n, 1) AS pct_of_filed, age_over_1y_n AS older_than_1y
FROM state_summary WHERE NOT is_total AND filed_n >= 1000
ORDER BY pct_of_filed DESC LIMIT 8;

-- name: q5_cpse_ministry_concentration
-- Which administrative ministries' PSUs owe the most to small suppliers.
SELECT ministry, filed_n, filed_cr,
       ROUND(100 * filed_cr / SUM(filed_cr) OVER (), 1) AS share_pct,
       ROUND(ready_cr + hearing_cr, 1) AS pending_cr,
       ROUND(100 * disposed_settled_cr / NULLIF(disposed_claim_cr, 0), 1) AS recovery_pct
FROM cpse_by_ministry WHERE ministry <> 'Grand Total'
ORDER BY filed_cr DESC LIMIT 8;

-- name: q6_treds_onboarding_by_year
-- First TReDS onboarding year of each Central PSU.
SELECT yr, COUNT(*) AS cpses
FROM (SELECT cpse, EXTRACT(YEAR FROM MIN(onboarded)) AS yr FROM cpse_treds GROUP BY cpse) t
GROUP BY yr ORDER BY yr;
