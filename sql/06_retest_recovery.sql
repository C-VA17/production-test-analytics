-- Units that failed airflow, then were retested on a DIFFERENT tester.
-- Retests on the drifting T3 are excluded so they cannot blur the picture.
-- High recovery points to the first tester; low recovery points to the unit.
SELECT CASE WHEN a.station = 'T3' AND u.build_day >= 40 THEN 'T3 from day 40'
            WHEN u.motor_lot = 'M07' THEN 'Motor lot M07'
            ELSE 'All other failures' END AS failure_group,
       COUNT(*) AS retested, ROUND(100.0 * AVG(b.passed), 1) AS recovered_pct
FROM test_results a
JOIN test_results b ON b.unit_id = a.unit_id AND b.test_name = a.test_name AND b.attempt = 2
JOIN units u ON u.unit_id = a.unit_id
WHERE a.attempt = 1 AND a.test_name = 'airflow' AND a.passed = 0
  AND a.station <> b.station AND NOT (b.station = 'T3' AND u.build_day >= 40)
GROUP BY failure_group ORDER BY recovered_pct DESC;
