# PostgreSQL data model

The product number identifies an item. Descriptions repeat. One sales row may summarize several transactions, while one stock row represents an inclusive range of dates. Joining sales directly to all historical stock rows would multiply totals.

~~~mermaid
erDiagram
    supplier ||--o{ product : supplies
    product ||--o{ sales : sold
    store ||--o{ sales : records
    product ||--o{ stock : held
    store ||--o{ stock : carries
    store ||--o{ plan : sends
    store ||--o{ plan : receives
    product ||--o{ plan : moves
    supplier {
        text supplier PK
    }
    product {
        text product_no PK
        text supplier FK
        text product_division
        text product_category
    }
    store {
        text store PK
    }
    sales {
        bigint sale_row PK
        text store FK
        text product_no FK
        date transaction_date
        numeric qty_sold
    }
    stock {
        text store PK,FK
        text product_no PK,FK
        date start_date PK
        date end_date
        int qty_on_hand
    }
    plan {
        int reserve PK
        text product_no PK,FK
        text destination PK,FK
        text source FK
        int units
    }
    backtest {
        date cutoff PK
        int reserve PK
        int baseline
        int scenario
    }
~~~

The diagram shows selected columns. [Full schema](../postgres/schema.sql) · [Views](../postgres/views.sql)

The backtest table stands alone. It contains network totals by cutoff and reserve, so a join to individual moves would repeat those totals. The plan table is replaced on each refresh and describes the final snapshot only.

| View | One row per | Business use |
|---|---|---|
| snapshot | Store and product with a current interval | Compare current stock with recent sales |
| reserve_2 | Proposed receiving store and product | Select a single policy |
| store_review | Store | Prioritize zero and negative counts |
| transfer_review | Proposed move under the two-unit policy | Check remaining stock and group routes |
| scenario_summary | Reserve rule | Balance coverage against transfer volume |
| sku_sales | Product | Rank net sales within divisions |
