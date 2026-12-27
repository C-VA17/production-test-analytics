-- Airflow failure rate by motor lot, worst first
SELECT u.motor_lot, COUNT(*) AS tested,
       ROUND(AVG(r.value), 1) AS mean_airflow,
       ROUND(100.0 * AVG(1 - r.passed), 2) AS fail_pct,
       RANK() OVER (ORDER BY AVG(1 - r.passed) DESC) AS worst_rank
FROM test_results r JOIN units u USING (unit_id)
WHERE r.attempt = 1 AND r.test_name = 'airflow'
GROUP BY u.motor_lot ORDER BY worst_rank;
