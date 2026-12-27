-- Which test causes the most first-pass failures? (Pareto with cumulative %)
WITH f AS (
    SELECT test_name, COUNT(*) AS failures
    FROM test_results WHERE attempt = 1 AND passed = 0 GROUP BY test_name
)
SELECT test_name, failures,
       ROUND(100.0 * SUM(failures) OVER (ORDER BY failures DESC) / SUM(failures) OVER (), 1) AS cumulative_pct
FROM f ORDER BY failures DESC;
