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
