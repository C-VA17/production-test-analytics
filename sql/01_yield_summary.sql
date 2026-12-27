-- First-pass yield (passed everything first time) and final yield (after retest)
WITH outcome AS (
    SELECT unit_id, attempt, MIN(passed) AS passed
    FROM test_results GROUP BY unit_id, attempt
)
SELECT COUNT(DISTINCT unit_id) AS units,
       ROUND(100.0 * SUM(attempt = 1 AND passed = 1) / COUNT(DISTINCT unit_id), 2) AS first_pass_yield,
       ROUND(100.0 * SUM(passed) / COUNT(DISTINCT unit_id), 2) AS final_yield
FROM outcome;
