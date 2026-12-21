# Revisit the project in 15 minutes

**First five minutes.** Extract the review archive and open Retail_Review.html. Search STR-1094. Find product PROD-100803. STR-1080 sold 10 in the prior 28 days and has zero on hand. STR-1094 starts with nine and retains four across all recommendations for that product. The four-unit route count refers to distinct products sent between these two stores. Check why a single row cannot explain the entire drop from nine to four.

**Next five minutes.** Read analyze.py in order from snapshot to match to apply_plan. The simulation resets the network at each historical cutoff. For each store and product, covered sales equal the smaller of stock and recorded next-period gross sales. A transfer can help one store and hurt another. The no-transfer baseline covers 70,968 of 74,118 eligible units. Keeping two units covers 71,128. The gain is about 0.22 percentage points. The 317 proposals are for the final snapshot only, separate from the 2,623 historical simulated moves.

**Last five minutes.** Open the forecast test. Recalculate 15,091 divided by 20,302. Absolute errors count underestimates and overestimates without cancellation. The signed bias was −3,243 units. Explain why these numbers suggest manual review.

## Planning methods

- ABC uses network net sales after returns. Sort descending with product number as the tie-breaker. The item crossing 80% remains A and the one crossing 95% remains B. Any nonpositive total goes to review. Classes describe the full sample and never enter the historical forecast or transfer rules.
- Forecasts estimate recorded gross sales. A missing sales row contributes zero observed units. A missing stock interval stays unknown. No stockout correction is attempted.
- For each SKU, compare the last 28 days, half the last 56 days, one third of the last 84 days and the median of three consecutive 28-day totals. Each prediction uses only history through the cutoff. The retrospective comparison uses six earlier windows and two later windows. The methods were explored on this dataset, so a new period is needed for independent validation.
- The median had the lowest pooled weighted absolute percentage error in both periods. On the final two windows it scored 74.33%, versus 76.23% for the last 28 days, 75.17% for 56 and 78.24% for 84. The 56-day method had smaller absolute aggregate bias. The median projects 9,305 units for April 25 through May 22, 2026. Outcomes for that period are unavailable.
- The forecasts cover the full product catalog. The transfer test excludes missing or negative starting balances and covers a different population.

## Power BI

Extract the entire archive. Open PowerBI/Retail.pbip in Power BI Desktop and refresh the model if prompted. Keep its report and semantic model folders together. Five independent summary tables serve five pages with no cross-page relationships. Power Query reads compressed derived snapshots embedded in model.bim. No server credentials are required. To update the snapshot, rerun the scripts in the repository. The downloadable project uses PBIR and a BIM model, and has not been opened in Desktop.

## Interview check

Explain why 714 recent sellers at zero stock led to 317 candidates. Describe how the reserve works and why fewer transfers might be preferable. Reproduce one query and change one assumption before presenting the project. Be clear about which work you performed, where AI assisted, and which outcomes came from simulation.

Data credit — Jimmy Smith (2026), Retail Transactions and Stocks Data, Mendeley Data V1, https://doi.org/10.17632/27x8mjm8k4.1, CC BY 4.0 https://creativecommons.org/licenses/by/4.0/. The case study aggregates records and adds forecasts and simulated policies.
