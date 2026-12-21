"""Generate an offline dashboard. No browser connections are needed."""
from pathlib import Path
import pandas as pd
import json
root=Path(__file__).resolve().parent
def read(name):
    return pd.read_csv(root/'output'/f'{name}.csv')
plan=read('planning')
moves=read('transfer_review').merge(plan[['product_no','abc']],on='product_no',validate='many_to_one')
tables=[moves.sort_values(['route_units','recent'],ascending=False),read('store_review').sort_values('needs_review',ascending=False),
        plan,read('forecast_scores').sort_values(['phase','wape']),read('scenario_summary')]
data=json.dumps([df.to_dict('records') for df in tables],allow_nan=False).replace('<',r'\u003c')
(root/'Retail_Review.html').write_text((root/'dashboard.html').read_text(encoding='utf8').replace('DATA_HERE',data),encoding='utf8')
