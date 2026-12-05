-- Run after registering the original Stata tables as main and history in DuckDB.
-- This view stays local: it exposes household-level records and must not be
-- exported to Git or shared publicly. Main holds the randomized arm.
CREATE OR REPLACE TEMP VIEW analytical_month_sequence AS
WITH assigned AS (
    SELECT hhcode, CAST(MAX("group") AS INTEGER) AS arm
    FROM main
    WHERE "group" IS NOT NULL
    GROUP BY hhcode
),
before_policy AS (
    SELECT h.hhcode, h.year, h.month, h.consume AS usage_m3,
           CAST(NULL AS DOUBLE) AS relative_price,
           'prior_2015' AS period, 'history' AS source
    FROM history h
    WHERE h.year = 2015 AND h.month BETWEEN 1 AND 5
),
experimental_and_later AS (
    SELECT m.hhcode, m.year, m.month, m.C AS usage_m3,
           m.p AS relative_price,
           CASE WHEN m.year = 2016 THEN 'policy_2016'
                ELSE 'outcome_2017' END AS period,
           'main' AS source
    FROM main m
    WHERE m.year = 2016
       OR (m.year = 2017 AND m.month BETWEEN 1 AND 5)
)
SELECT a.hhcode, a.arm, s.year, s.month, s.period, s.source,
       s.usage_m3, s.relative_price,
       CASE WHEN s.period = 'policy_2016'
            THEN 5300 * s.usage_m3 * (1 - s.relative_price)
            ELSE NULL END AS analytic_subsidy_vnd
FROM assigned a
JOIN (
    SELECT * FROM before_policy
    UNION ALL
    SELECT * FROM experimental_and_later
) s USING (hhcode)
WHERE s.month IS NOT NULL;

-- Audit order, periods and missing values locally; publish only aggregates.
SELECT arm, period, COUNT(*) AS household_month_rows,
       COUNT(DISTINCT hhcode) AS households,
       COUNT(*) FILTER (WHERE usage_m3 IS NULL) AS missing_usage,
       COUNT(*) FILTER (WHERE period <> 'prior_2015' AND relative_price IS NULL)
           AS missing_experimental_price
FROM analytical_month_sequence
GROUP BY arm, period
ORDER BY arm, period;
