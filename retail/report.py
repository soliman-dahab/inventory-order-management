from pathlib import Path
import pandas as pd,os
os.chdir(Path(__file__).resolve().parent)
t=pd.read_csv('output/transfer_review.csv').sort_values(['route_units','recent'],ascending=False)
s=pd.read_csv('output/store_review.csv').sort_values('needs_review',ascending=False)
a=pd.read_csv('output/scenario_summary.csv')
def table(d,cols):
    d=d.copy()
    d.columns=cols.split('|')
    return d.to_html(index=False,border=0)
h="""<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Retail inventory | Soliman Dahab</title>
<style>
body{margin:auto;max-width:970px;background:#f7f6f1;color:#13303c;font:16px/1.55 system-ui;padding:4%}h1{font-size:clamp(29px,5vw,46px);line-height:1.1;letter-spacing:-1.4px;margin:20px 0}h2{margin:30px 0 6px;line-height:1.2}small{letter-spacing:1px;font-weight:bold;color:#176658}section{display:flex;gap:8px;flex-wrap:wrap}article{flex:1 1 125px;background:#143947;color:white;padding:15px;border-radius:8px}b{font-size:31px;display:block;color:#a9e6d8}aside{padding:18px;background:#daeee6;border-left:5px solid #197262;margin:18px 0}div{overflow:auto;max-height:375px;background:white}table{border-collapse:collapse;width:100%;white-space:nowrap;font-size:14px}th,td{text-align:right;padding:10px;border-bottom:1px solid #dde3df}th{position:sticky;top:0;background:#e4eae8}td:first-child,th:first-child{text-align:left}tr:hover{background:#f9ebce}input{font:inherit;padding:9px;width:min(95%,410px);margin-bottom:12px}a{color:#166258}footer{margin:28px 0;font-size:14px}summary{cursor:pointer;font-weight:bold;margin:16px 0}
</style>
<small>SOLIMAN DAHAB &nbsp; / &nbsp; RETAIL OPERATIONS &nbsp; / &nbsp; 24 APR 2026</small>
<h1>Which stores could share stock?</h1>
<p>40 stores · 2,326 products · 30 suppliers · June 2025 to April 2026</p>
<section><article><b>2,784</b>Zero balances</article><article><b>714</b>With recent sales</article><article><b>317</b>Proposed moves</article><article><b>321</b>Negative balances</article></section>
<aside>Start with routes where multiple items can travel together. Confirm stock counts and transfer costs first. Stores STR-1094 and STR-1080 form one such route, with four items proposed for transfer from the first store to the second.</aside>
<h2>How much should the sending store keep?</h2>
<p>Each scenario replays eight separate 28-day periods. A gain means a unit of recorded sales covered at the receiving store. Displacement means a unit the sending store could no longer cover. All results below are simulated.</p>
<div>"""+table(a,'Units kept|Moved|Gained|Displaced|Net gain|Net per 100 moved')+"""</div>
<p>Keeping two units produced the highest net gain. Keeping three required 1,168 fewer moves and gave up 42 units of coverage. No shipping costs, receipts or lost sales were modeled.</p>
<h2>Transfer review · two units kept</h2>
<p>One unit per row. Each recipient had zero recorded stock and positive sales over the last 28 days. Each sender had no recorded sales of the item in that period. Route size counts all suggested units between the two stores.</p>
<label>Filter by store, product, division or supplier<br><input type=search placeholder="Try STR-1080" id=q></label> <span id=count>317 rows</span>
<div id=plan>"""+table(t[['source','destination','product_no','recent','opening_stock','retained','route_units','supplier','product_division']],'From|To|Product|To store sales|From stock|Kept|Route size|Supplier|Division')+"""</div>
<details><summary>Review all 40 stores</summary><div>"""+table(s,'Store|Balances|Zero|Zero with sales|Negative')+"""</div></details>
<footer>Negative balances require reconciliation. Missing dates are unknown. Product availability is measured only where a stock interval covers the date. Source · Jimmy Smith (2026), <a href="https://doi.org/10.17632/27x8mjm8k4.1">Retail Transactions and Stocks Data, V1</a> · <a href="https://creativecommons.org/licenses/by/4.0/">CC BY 4.0</a>. Aggregations and simulations added for this independent study.</footer>
<script>
const query=document.querySelector('#q'),rows=document.querySelectorAll('#plan tbody tr');
query.oninput=()=>{let n=0;for(const row of rows){row.hidden=!row.textContent.toLowerCase().includes(query.value.trim().toLowerCase());if(!row.hidden)n++}document.querySelector('#count').textContent=n+' rows'}
</script></html>"""
Path('Retail_Review.html').write_text(h,encoding='utf8')
