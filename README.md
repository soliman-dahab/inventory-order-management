# Retail inventory and store transfers

**Can stores cover more sales with stock they already have?** This independent case study uses 410,506 sales and stock records from 40 stores, 2,326 products and 30 suppliers. Python models transfers and PostgreSQL independently reconstructs the final stock snapshot.

[Database diagram](retail/docs/model.md) · [Reproduce the analysis](retail/README.md) · [SQL checks](retail/postgres/checks.sql) · [Source data](https://doi.org/10.17632/27x8mjm8k4.1)

[**Download the dashboard and Power BI project**](https://github.com/soliman-dahab/inventory-order-management/raw/refs/heads/main/retail/deliverables/Retail_Review.zip) · [Decision memo and process maps](retail/docs/decision.md) · [Walkthrough](retail/docs/walkthrough.md)

Extract the archive and open Retail_Review.html in a browser. The PowerBI folder includes an editable project with DAX measures and embedded data. Report definitions were schema-checked. Desktop rendering remains unverified.

![Proposed stock transfers grouped by sales class](retail/docs/overview.jpg)

## What a buyer could do

Review 317 proposed one-unit moves across 158 products. Start with routes where items could travel together. For example, STR-1094 could send four products to STR-1080. Confirm shelf counts, incoming orders and freight costs before any move.

| Units retained per sending store and product | Simulated moves | Units gained | Units displaced | Net coverage gain | Net per 100 moves |
|---:|---:|---:|---:|---:|---:|
| 1 | 4,259 | 308 | 254 | 54 | 1.27 |
| 2 | 2,623 | 237 | 77 | 160 | 6.10 |
| 3 | 1,455 | 145 | 27 | 118 | 8.11 |

Across eight independent inventory resets with 28-day replay windows, keeping two units covered the most additional recorded sales. Keeping three required 1,168 fewer moves for 42 fewer units covered. Actual demand during stockouts and transfer costs are unknown. These figures are simulations.

## Product priorities and forecasting

Class A covers 929 products and 80.02% of positive net sales. Of the proposed moves, 285 involve these products. The median of three recent four-week sales totals had 74.33% weighted absolute error in the last two windows. That level of error makes automated ordering risky. Use the list for human review.

## Explore

From the retail directory, follow the setup guide to generate a searchable offline report and CSV exports for BI. The earlier fictional SQLite demo remains separate in the original project folders. Its order-to-ship query requires timestamps unavailable in the retail dataset.

Data credit — Jimmy Smith (2026), *Retail Transactions and Stocks Data*, Mendeley Data V1, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The analysis transforms and aggregates the original data and adds simulated transfers.
