-- MySQL 8 schema for the MSME Samadhaan snapshot (load data/clean/*.csv with LOAD DATA LOCAL INFILE).
-- Amounts are Rs crore as published by the Ministry of MSME.
CREATE TABLE state_summary (
  state VARCHAR(80) PRIMARY KEY,
  filed_n INT, filed_cr DECIMAL(12,2),
  pending_app_n INT, pending_app_cr DECIMAL(12,2),      -- applications never viewed by the council
  hearing_n INT, hearing_cr DECIMAL(12,2),              -- converted to a case, under hearing
  total_pending_n INT, total_pending_cr DECIMAL(12,2),
  disposed_n INT, disposed_claim_cr DECIMAL(12,2), disposed_settled_cr DECIMAL(12,2),
  action_taken_n INT, action_taken_cr DECIMAL(12,2),
  pending_now_n INT, pending_now_cr DECIMAL(12,2),
  age_0_15_n INT, age_0_15_cr DECIMAL(12,2), age_16_30_n INT, age_16_30_cr DECIMAL(12,2),
  age_31_60_n INT, age_31_60_cr DECIMAL(12,2), age_61_90_n INT, age_61_90_cr DECIMAL(12,2),
  age_91_180_n INT, age_91_180_cr DECIMAL(12,2), age_181_365_n INT, age_181_365_cr DECIMAL(12,2),
  age_over_1y_n INT, age_over_1y_cr DECIMAL(12,2),
  is_total BOOLEAN
);
CREATE TABLE buyer_category (
  buyer_category VARCHAR(60) PRIMARY KEY,
  filed_n INT, filed_cr DECIMAL(12,2), rejected_n INT, rejected_cr DECIMAL(12,2),
  mutual_n INT, mutual_cr DECIMAL(12,2), ready_n INT, ready_cr DECIMAL(12,2),
  actionable_n INT, actionable_cr DECIMAL(12,2),
  disposed_n INT, disposed_claim_cr DECIMAL(12,2), disposed_settled_cr DECIMAL(12,2),
  hearing_n INT, hearing_cr DECIMAL(12,2),
  buyer_type VARCHAR(30)
);
CREATE TABLE cpse_by_ministry LIKE buyer_category;
ALTER TABLE cpse_by_ministry CHANGE buyer_category ministry VARCHAR(120), DROP COLUMN buyer_type;
CREATE TABLE cpse_treds (
  cpse VARCHAR(160), ministry VARCHAR(120), platform VARCHAR(80), onboarded DATE,
  PRIMARY KEY (cpse, platform)
);
