-- Return the name of every failed check. The Python loader aborts on any row.
SELECT 'v1 dimensions' WHERE (SELECT count(*) FROM product)<>2326
 OR (SELECT count(*) FROM store)<>40 OR (SELECT count(*) FROM supplier)<>30
UNION ALL SELECT 'v1 records' WHERE (SELECT count(*) FROM sales)<>125751
 OR (SELECT count(*) FROM stock)<>284755
UNION ALL SELECT 'overlapping intervals' WHERE EXISTS (
 SELECT FROM (SELECT start_date,lag(end_date) OVER(PARTITION BY store,product_no ORDER BY start_date) AS prev FROM stock) t WHERE prev>=start_date)
UNION ALL SELECT 'snapshot disagreement' WHERE EXISTS (
 SELECT FROM snapshot FULL JOIN expected USING(store,product_no)
 WHERE (snapshot.stock,snapshot.recent,snapshot.status) IS DISTINCT FROM (expected.stock,expected.recent,expected.status))
UNION ALL SELECT 'ineligible transfer' WHERE EXISTS (
 SELECT FROM (SELECT *,sum(units) OVER(PARTITION BY reserve,product_no,source) AS sent FROM plan) p
 LEFT JOIN snapshot a ON p.source=a.store AND p.product_no=a.product_no
 LEFT JOIN snapshot b ON p.destination=b.store AND p.product_no=b.product_no
 WHERE a.recent IS DISTINCT FROM 0 OR a.stock-p.sent<p.reserve OR b.stock IS DISTINCT FROM 0 OR b.recent IS DISTINCT FROM p.recent)
UNION ALL SELECT 'scenario totals' WHERE (SELECT count(*) FROM backtest)<>24
 OR (SELECT array_agg(net_units ORDER BY reserve) FROM scenario_summary) IS DISTINCT FROM ARRAY[54,160,118]::bigint[]
 OR (SELECT count(*) FROM transfer_review)<>317;
