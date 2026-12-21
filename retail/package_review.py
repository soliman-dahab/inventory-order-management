"""Package only report assets, never local caches, credentials or raw files."""
import os
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED
import pandas as pd
os.chdir(Path(__file__).resolve().parent)
out=Path('output')
m=pd.read_csv(out/'transfer_review.csv')
a=pd.read_csv(out/'planning.csv')
scores=pd.read_csv(out/'forecast_scores.csv')
assert len(m[m.route_units>1])==87 and m[m.route_units>1].groupby(['source','destination']).ngroups==39
assert m.merge(a,on='product_no').abc.value_counts().to_dict()=={'A':285,'B':26,'C':6}
assert a.forecast.sum()==9305 and a.abc.eq('A').sum()==929
assert round(scores.query("phase=='Test' and method=='Median of 3'").wape.item(),4)==.7433
Path('deliverables').mkdir(exist_ok=True)
with ZipFile('deliverables/Retail_Review.zip','w',ZIP_DEFLATED) as z:
    for f in ['Retail_Review.html','docs/decision.md','docs/walkthrough.md']:
        z.write(f)
    for f in sorted((out/'PowerBI').rglob('*')):
        if f.is_file() and f.suffix in ['.pbip','.pbir','.pbism','.json','.bim'] and '.pbi' not in f.parts:
            z.write(f,f.relative_to(out))
    for name in ['transfer_review','forecast_scores','scenario_summary','store_review']:
        z.write(out/(name+'.csv'),'tables/'+name+'.csv')
with ZipFile('deliverables/Retail_Review.zip') as z:
    assert z.testzip() is None
