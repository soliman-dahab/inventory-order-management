# Inventory transfer pilot | Decision memo

**Recommendation.** Test transfers on routes where several products can travel together. Have the inventory planner review the 39 multi-item routes first. They cover 87 of the 317 candidate moves. The April 24 snapshot is historical. Recheck balances before applying these rules to a current business.

### Decision and tradeoff

The two-unit reserve gained 237 units of recorded sales coverage at receiving stores and displaced 77 at sending stores. Its net gain of 160 over the no-transfer simulation required 2,623 moves. The three-unit reserve gained 118 on 1,455 moves. If each additional covered sale has the same contribution, the two-unit rule beats the three-unit rule financially only when the incremental expense for 1,168 more moves is below the contribution from 42 units. Consolidation changes the cost per unit. No realized savings are claimed.

Class A accounts for 929 of 2,326 products and 80.02% of positive net sales. It includes 285 proposed moves. Check those products first, then validate local need. Sales value alone says little about margins, transport costs or delivery time.

### Operational requirements

| Owner | Required action | Acceptance check |
|---|---|---|
| Inventory analyst | Reconcile negative balances and gaps | No negative or missing balances in transfer decisions |
| Planner | Check the sender's remaining stock across all proposed moves | At least two units retained for every product in the pilot |
| Store leads | Confirm counts, incoming orders and item compatibility | Both locations confirm before dispatch |
| Logistics | Price each consolidated route | Expected added contribution exceeds handling and transport costs |
| Manager | Compare with similar stores without transfers over 28 days | Record units received, incremental margin, sending-store shortages and freight |

### Baseline used for comparison

This is a modeled baseline. The dataset does not establish the retailer's actual approval process.

~~~mermaid
flowchart TD
 A[Capture opening stock] --> B[Keep stock at its original store]
 B --> C[Replay 28 days of recorded sales]
 C --> D[Count units covered by opening stock]
~~~

### Proposed workflow

~~~mermaid
flowchart TD
 A[Review zero stock and recent sales] --> B{Counts confirmed?}
 B -->|No| C[Reconcile inventory]
 B -->|Yes| D[Find a sender with spare stock]
 D --> E{Reserve and cost checks pass?}
 E -->|No| F[Hold for buyer review]
 E -->|Yes| G[Approve and group shipments]
 G --> H[Record receipt and compare outcomes]
~~~

### When to stop

Pause if sender shortages increase or incremental margin fails to cover logistics costs. Track missed demand separately in a live pilot. The observed sales history cannot reveal every customer who left empty-handed.
