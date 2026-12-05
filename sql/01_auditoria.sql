-- The underlying Stata datasets are loaded into DuckDB as main, history, admin.
-- Only aggregate results may leave the private derived-data directory.

-- Valid household-month keys must be unique.
SELECT count(*) AS duplicate_household_months
FROM (
  SELECT hhcode, CAST(year AS INTEGER) AS year, CAST(month AS INTEGER) AS month
  FROM main
  WHERE month IS NOT NULL
  GROUP BY 1, 2, 3
  HAVING count(*) > 1
);

-- Document the original paper's monitoring restriction separately.
SELECT
  count(DISTINCT CASE WHEN "group" IS NOT NULL THEN hhcode END) AS assigned_households,
  count(DISTINCT CASE WHEN "group" IS NOT NULL AND Nd IS NOT NULL THEN hhcode END) AS monitored_households
FROM main;

-- Check that experimental prices are constant within each arm-month.
SELECT CAST(year AS INTEGER) AS year, CAST(month AS INTEGER) AS month,
       CAST("group" AS INTEGER) AS arm,
       count(DISTINCT p) AS price_levels, min(p) AS min_relative_price,
       max(p) AS max_relative_price
FROM main
WHERE "group" IS NOT NULL AND month IS NOT NULL
GROUP BY 1, 2, 3
ORDER BY 1, 2, 3;

-- Baseline use and missing quarterly monitoring, aggregated by randomized arm.
WITH household AS (
  SELECT hhcode, CAST(max("group") AS INTEGER) AS arm,
         avg(C) FILTER (WHERE year = 2015 AND month BETWEEN 7 AND 12) AS pre_mean_m3,
         count(C) FILTER (WHERE year = 2015 AND month BETWEEN 7 AND 12) AS pre_months,
         max(CASE WHEN Nd IS NOT NULL THEN 1 ELSE 0 END) AS has_monitoring
  FROM main
  GROUP BY hhcode
)
SELECT arm, count(*) AS households, round(avg(pre_mean_m3), 3) AS mean_pre_m3,
       round(avg(pre_months), 3) AS mean_pre_months,
       sum(CASE WHEN has_monitoring = 0 THEN 1 ELSE 0 END) AS without_monitoring
FROM household
WHERE arm IS NOT NULL
GROUP BY arm
ORDER BY arm;

-- Reconcile the July 2015 overlap; a half m³ in the analysis panel can
-- correspond to zero in the earlier billing-history extract.
SELECT
  count(*) AS matched_rows,
  count(*) FILTER (WHERE h.consume = 0) AS historical_zeros,
  count(*) FILTER (WHERE h.consume = 0 AND m.C = 0.5) AS zero_to_half_m3,
  count(*) FILTER (WHERE h.consume = 0 AND m.C IS NULL) AS zero_to_missing,
  count(*) FILTER (WHERE h.consume = 0 AND m.C IS NOT NULL AND m.C <> 0.5)
    AS zero_to_other
FROM main m
JOIN history h
  ON m.hhcode = h.hhcode AND m.year = h.year AND m.month = h.month
WHERE m.year = 2015 AND m.month = 7;
