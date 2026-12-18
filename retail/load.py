"""Load validated CSVs, refresh the retail schema atomically and export BI tables."""
import os
from pathlib import Path
import psycopg

os.chdir(Path(__file__).resolve().parent)
out = Path("output")

def script(name):
    return Path("postgres", name + ".sql").read_text()

def copy_csv(cur, name, table):
    with (out / (name + ".csv")).open("rb") as f, cur.copy(
        f"COPY {table} FROM STDIN WITH (FORMAT csv, HEADER MATCH)"
    ) as pipe:
        while chunk := f.read(1024 * 1024):
            pipe.write(chunk)

with psycopg.connect(os.environ["DATABASE_URL"]) as db, db.cursor() as cur:
    cur.execute(script("schema"))
    for name in ["product", "sales", "stock"]:
        copy_csv(cur, name, "stage_" + name)
    cur.execute("""
        INSERT INTO store SELECT store FROM stage_sales UNION SELECT store FROM stage_stock;
        INSERT INTO supplier SELECT DISTINCT supplier FROM stage_product;
        INSERT INTO product SELECT * FROM stage_product;
        INSERT INTO sales(store,product_no,transaction_date,is_return,qty_sold,sales_amount,cogs,sales_type)
            SELECT * FROM stage_sales;
        INSERT INTO stock SELECT * FROM stage_stock;
    """)
    for floor in (1, 2, 3):
        cur.execute("TRUNCATE stage_plan")
        copy_csv(cur, f"reserve_{floor}", "stage_plan")
        cur.execute("INSERT INTO plan SELECT %s, * FROM stage_plan", (floor,))
    copy_csv(cur, "backtest", "backtest")
    cur.execute(script("views"))
    cur.execute("CREATE TEMP TABLE expected AS SELECT * FROM snapshot WITH NO DATA")
    copy_csv(cur, "snapshot", "expected")
    failures = cur.execute(script("checks")).fetchall()
    if failures:
        raise ValueError(failures)
    for name in ("store_review", "transfer_review", "scenario_summary", "sku_sales"):
        with cur.copy(f"COPY (SELECT * FROM {name} ORDER BY 1,2,3) TO STDOUT WITH CSV HEADER") as pipe:
            with (out / (name + ".csv")).open("wb") as f:
                for chunk in pipe:
                    f.write(chunk)
    print(cur.execute("SELECT * FROM scenario_summary ORDER BY reserve").fetchall())
