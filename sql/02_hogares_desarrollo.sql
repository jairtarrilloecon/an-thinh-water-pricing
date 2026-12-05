-- selected_months is registered only after filtering by one frozen partition.
-- The first effects use development; final policy evaluation uses the reserved group.
SELECT
    hhcode,
    CAST(MIN("group") AS INTEGER) AS arm,
    COUNT(*) FILTER (WHERE year = 2017 AND month BETWEEN 1 AND 5) AS months_outcome,
    COUNT(C) FILTER (WHERE year = 2017 AND month BETWEEN 1 AND 5) AS observed_outcome,
    AVG(C) FILTER (WHERE year = 2017 AND month BETWEEN 1 AND 5) AS outcome_m3,
    AVG(CASE WHEN C = 0.5 THEN 0 ELSE C END)
        FILTER (WHERE year = 2017 AND month BETWEEN 1 AND 5) AS outcome_floor_zero_m3,
    AVG(LEAST(C, 50))
        FILTER (WHERE year = 2017 AND month BETWEEN 1 AND 5) AS outcome_cap50_m3,
    COUNT(*) FILTER (WHERE year = 2016) AS months_2016,
    COUNT(C) FILTER (WHERE year = 2016) AS observed_2016,
    AVG(C) FILTER (WHERE year = 2016) AS usage_2016_m3,
    SUM(5300 * C * (1 - p)) FILTER (WHERE year = 2016) AS subsidy_2016_vnd,
    SUM(5300 * CASE WHEN C = 0.5 THEN 0 ELSE C END * (1 - p))
        FILTER (WHERE year = 2016) AS subsidy_2016_floor_zero_vnd,
    SUM(5300 * LEAST(C, 50) * (1 - p))
        FILTER (WHERE year = 2016) AS subsidy_2016_cap50_vnd,
    SUM(CASE
        WHEN "group" = 1 AND year = 2015 AND month = 12 THEN 5300 * C * 0.5
        WHEN "group" = 1 AND year = 2016 AND month = 6 THEN 5300 * C * 0.25
        WHEN "group" = 2 AND year = 2016 AND month = 6 THEN 5300 * C * 0.5
        ELSE 0
    END) AS possible_transition_credit_vnd,
    MAX(CASE WHEN Nd IS NOT NULL THEN 1 ELSE 0 END) AS has_monitoring
FROM selected_months
GROUP BY hhcode
ORDER BY hhcode;
