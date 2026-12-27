-- Daily first-pass yield with a 7-day moving average
WITH outcome AS (
    SELECT u.build_day, r.unit_id, MIN(r.passed) AS passed
    FROM test_results r JOIN units u USING (unit_id)
    WHERE r.attempt = 1 GROUP BY r.unit_id
), daily AS (
    SELECT build_day, 100.0 * AVG(passed) AS fpy FROM outcome GROUP BY build_day
)
SELECT build_day, ROUND(fpy, 2) AS fpy,
       ROUND(AVG(fpy) OVER (ORDER BY build_day ROWS 6 PRECEDING), 2) AS fpy_7day
FROM daily ORDER BY build_day;
