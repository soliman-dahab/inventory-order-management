-- Use a dedicated, initially empty schema. Refresh only the project tables.
CREATE SCHEMA IF NOT EXISTS retail;
SET LOCAL search_path = retail, pg_catalog;
CREATE TABLE IF NOT EXISTS store (store text PRIMARY KEY);
CREATE TABLE IF NOT EXISTS supplier (supplier text PRIMARY KEY);
CREATE TABLE IF NOT EXISTS product (
 product_no text PRIMARY KEY, supplier text NOT NULL REFERENCES supplier,
 product_division text NOT NULL, product_category text NOT NULL,
 product_subcategory text NOT NULL, product_segment text NOT NULL,
 product_description text NOT NULL
);
CREATE TABLE IF NOT EXISTS sales (
 sale_row bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
 store text NOT NULL REFERENCES store, product_no text NOT NULL REFERENCES product,
 transaction_date date NOT NULL, is_return smallint NOT NULL CHECK (is_return IN (0,1)),
 qty_sold numeric NOT NULL, sales_amount numeric NOT NULL, cogs numeric NOT NULL, sales_type text NOT NULL,
 CHECK (qty_sold=trunc(qty_sold) AND ((is_return=1 AND qty_sold<0) OR (is_return=0 AND qty_sold>=0)))
);
CREATE TABLE IF NOT EXISTS stock (
 store text REFERENCES store, product_no text REFERENCES product,
 start_date date, end_date date NOT NULL, qty_on_hand integer NOT NULL,
 stock_status text NOT NULL, cost_of_stocks numeric NOT NULL,
 PRIMARY KEY(store,product_no,start_date), CHECK(end_date>=start_date)
);
CREATE TABLE IF NOT EXISTS plan (
 reserve integer CHECK(reserve>0), product_no text REFERENCES product,
 source text NOT NULL REFERENCES store, destination text REFERENCES store,
 recent integer NOT NULL CHECK(recent>0), units integer NOT NULL CHECK(units=1),
 PRIMARY KEY(reserve,product_no,destination), CHECK(source<>destination)
);
CREATE TABLE IF NOT EXISTS backtest (
 cutoff date, reserve integer CHECK(reserve>0), moved integer NOT NULL,
 eligible_sales integer NOT NULL, baseline integer NOT NULL, scenario integer NOT NULL,
 gained integer NOT NULL, displaced integer NOT NULL, PRIMARY KEY(cutoff,reserve),
 CHECK(scenario-baseline=gained-displaced AND scenario BETWEEN 0 AND eligible_sales
       AND baseline BETWEEN 0 AND eligible_sales)
);
CREATE INDEX IF NOT EXISTS sales_recent ON sales(transaction_date,store,product_no);
CREATE INDEX IF NOT EXISTS stock_as_of ON stock(end_date,start_date);
TRUNCATE sales,stock,product,store,supplier,plan,backtest RESTART IDENTITY;
CREATE TEMP TABLE stage_product (LIKE product) ON COMMIT DROP;
CREATE TEMP TABLE stage_stock (LIKE stock) ON COMMIT DROP;
CREATE TEMP TABLE stage_sales AS SELECT store,product_no,transaction_date,is_return,qty_sold,sales_amount,cogs,sales_type FROM sales WITH NO DATA;
CREATE TEMP TABLE stage_plan AS SELECT product_no,source,destination,recent,units FROM plan WITH NO DATA;
