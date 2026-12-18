CREATE OR REPLACE VIEW snapshot AS
WITH params AS (SELECT max(transaction_date) AS d FROM sales),
volume AS (
 SELECT store,product_no,sum(qty_sold)::integer AS recent FROM sales CROSS JOIN params
 WHERE transaction_date BETWEEN d-27 AND d AND is_return=0 GROUP BY store,product_no
)
SELECT s.store,s.product_no,s.qty_on_hand AS stock,coalesce(v.recent,0) AS recent,
 CASE WHEN s.qty_on_hand<0 THEN 'Investigate'
      WHEN s.qty_on_hand>0 THEN 'In stock'
      WHEN v.recent>0 THEN 'Review' ELSE 'Zero' END AS status
FROM stock s CROSS JOIN params LEFT JOIN volume v USING(store,product_no)
WHERE d BETWEEN start_date AND end_date;
CREATE OR REPLACE VIEW reserve_2 AS
SELECT product_no,source,destination,recent,units FROM plan WHERE reserve=2;
-- Counts refer to store-product records at the final observation date.
CREATE OR REPLACE VIEW store_review AS
SELECT store, COUNT(*) AS records,
 SUM(CASE WHEN stock=0 THEN 1 ELSE 0 END) AS zero_stock,
 SUM(CASE WHEN stock=0 AND recent>0 THEN 1 ELSE 0 END) AS needs_review,
 SUM(CASE WHEN stock<0 THEN 1 ELSE 0 END) AS negative
FROM snapshot GROUP BY store;

CREATE OR REPLACE VIEW transfer_review AS
SELECT t.product_no, p.supplier, p.product_division,
 t.source, t.destination, t.recent, a.stock AS opening_stock,
 a.stock - SUM(t.units) OVER (PARTITION BY t.source,t.product_no) AS retained,
 COUNT(*) OVER (PARTITION BY t.source,t.destination) AS route_units
FROM reserve_2 t JOIN product p ON t.product_no=p.product_no
JOIN snapshot a ON t.source=a.store AND t.product_no=a.product_no;

CREATE OR REPLACE VIEW scenario_summary AS
SELECT reserve, SUM(moved) AS moved, SUM(gained) AS gained, SUM(displaced) AS displaced,
 SUM(scenario-baseline) AS net_units,
 ROUND(100.0*SUM(scenario-baseline)/SUM(moved),2) AS net_per_100
FROM backtest GROUP BY reserve;

-- Rank by trailing sample net sales across all products within each division.
CREATE OR REPLACE VIEW sku_sales AS
WITH totals AS (
 SELECT product_division,s.product_no,supplier,
 SUM(CASE WHEN is_return=0 THEN qty_sold ELSE 0 END) AS gross_units,
 SUM(CASE WHEN is_return=1 THEN -qty_sold ELSE 0 END) AS returns,
 ROUND(SUM(sales_amount),2) AS net_sales,
 ROUND(SUM(sales_amount-cogs),2) AS gross_profit
 FROM sales s JOIN product p ON s.product_no=p.product_no
 GROUP BY product_division,s.product_no,supplier)
SELECT totals.*,DENSE_RANK() OVER(PARTITION BY product_division ORDER BY net_sales DESC) AS division_rank FROM totals;
