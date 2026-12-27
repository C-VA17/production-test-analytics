-- Airflow failure rate by tester, in 10-day periods
SELECT (u.build_day - 1) / 10 + 1 AS period, r.station,
       COUNT(*) AS tested, ROUND(100.0 * AVG(1 - r.passed), 2) AS fail_pct
FROM test_results r JOIN units u USING (unit_id)
WHERE r.attempt = 1 AND r.test_name = 'airflow'
GROUP BY period, r.station ORDER BY period, r.station;
