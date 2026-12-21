# Run the PostgreSQL analysis

Tested with Python 3.12, pandas 2.2.3 and PostgreSQL 16. Use a dedicated database. The loader refreshes the seven tables in its retail schema inside one transaction. Any failed check rolls back the database changes.

From the repository root in a macOS or Linux shell with PostgreSQL running and a local role allowed to create databases, run

    cd retail
    python3 -m venv .venv
    source .venv/bin/activate
    python -m pip install -r requirements.txt
    createdb retail_lab
    export DATABASE_URL=postgresql:///retail_lab
    python fetch.py
    python analyze.py
    python load.py
    python planning.py
    python powerbi.py
    python report.py
    python package_review.py

For an existing empty database, skip createdb and set DATABASE_URL to its connection URI. Keep credentials outside Git. If the publisher blocks automatic downloads, use [Download All](https://data.mendeley.com/datasets/27x8mjm8k4/1) and save the original archive as raw/v1.zip before rerunning fetch.py. The script checks both CSV hashes. Subsequent runs reuse the archive. Open Retail_Review.html locally.

## Walk through a decision

1. Query the 24 April 2026 snapshot. The 28-day lookback includes the cutoff date. Of 22,701 balances, 2,784 were zero, including 714 with recent gross sales. Another 321 were negative and need investigation.
2. Review candidate moves. The recipient needs recent sales and zero stock. The sender needs no observed gross sales of the product in 28 days and enough units left after all proposed moves. The 317 proposed transfers use a two-unit reserve.
3. Compare all scenarios. Never add plans together. Power BI can connect to the retail views or use the four CSVs exported by load.py.

~~~sql
SELECT * FROM retail.store_review ORDER BY needs_review DESC;
SELECT * FROM retail.transfer_review
WHERE source='STR-1094' AND destination='STR-1080';
SELECT * FROM retail.scenario_summary ORDER BY reserve;
SELECT * FROM retail.sku_sales WHERE division_rank <= 5;
~~~

## Data audit
Jimmy Smith (2026), [Retail Transactions and Stocks Data, Mendeley Data V1](https://doi.org/10.17632/27x8mjm8k4.1), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Both CSV checksums match the publisher metadata in files.json. Derived tables select and rename fields, bound dates, aggregate and simulate transfers. The project has no retailer affiliation.

- June 1, 2025 through April 24, 2026. 125,751 sales rows and 284,755 stock intervals. No exact duplicates or overlapping intervals. Sales rows can cover multiple transactions. No unique order identifier, shipment dates or supplier lead times. Currency and geography are unconfirmed.
- Product No identifies 2,326 items across 30 suppliers. Descriptions are not unique. Use product_no to join. Sales include 124,542 gross units and 7,547 returned units. Net sales in SQL include signed returns. The movement model uses gross non-return sales.
- Include both endpoints of stock intervals. Cap 9999-12-31 at the last sales date. The 8,607 internal gaps represent 299,671 unknown store-product days. Do not fill with zero. Exclude negative stock from simulation. At the final snapshot 321 of 22,701 records were negative. Negative records require manual review. Zero stock is a signal, not proof of unmet demand.
- Snapshot recent is gross quantity in the prior 28 days including the cutoff. No sales rows means no observed sales. This assumption can misclassify sparse reporting. Of 2,784 zero balances, 714 had recent sales. The two-unit rule matches 317 of those across 158 products, 37 sending stores and 38 receiving stores.

## Simulation design
At each cutoff, sort eligible receivers by recent volume then store ID. Allocate one unit per recipient from the same product at stores with zero recent gross sales, largest starting inventory first, retaining a specified floor. Donors can serve multiple stores. Assert balanced flows, reserve compliance and one unit per recipient.

Freeze inventory after each hypothetical transfer. Compare the lesser of starting inventory and subsequent 28-day gross sales at each eligible store-product against the equivalent no-transfer case. Reset for each window. No receipts, returns to stock, travel delay, costs or substitutions. Historical sales omit unobserved demand. This stress test cannot demonstrate realized sales growth or savings.

The first six windows yielded net coverage gains of 83, 136 and 105 for reserves 1, 2 and 3. The final two yielded -29, 24 and 13. This is a retrospective breakdown of the same eight windows, not independent prospective validation.

