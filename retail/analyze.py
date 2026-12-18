"""Rebuild with python analyze.py after fetch.py. All dates are inclusive."""
import pandas as pd
from pathlib import Path
import os
os.chdir(Path(__file__).resolve().parent)
out=Path('output')
out.mkdir(exist_ok=True)
s,i=[pd.read_csv('raw/retail_'+v+'_ml_apl.csv') for v in ('sales','inventory')]
k=['Store','Product No']
p=['Product No','Supplier','Product Division','Product Category','Product Subcategory','Product Segment','Product Description']
products=pd.concat([s[p],i[p]]).drop_duplicates()
assert products['Product No'].is_unique
assert not i.duplicated().any() and not s.duplicated().any()
i=i.sort_values(k+['Start Date'])
end=s['Transaction Date'].max()
i['End Date']=i['End Date'].clip(upper=end)
assert (i['End Date']>=i['Start Date']).all()
prev=i.groupby(k)['End Date'].shift()
assert not (prev>=i['Start Date']).any()
gap=(pd.to_datetime(i['Start Date'])-pd.to_datetime(prev)).dt.days-1
print('gap count,days',gap.gt(0).sum(),gap.sum())
print('rows,negative,zero',len(s),len(i),i['Qty on hand'].lt(0).sum(),i['Qty on hand'].eq(0).sum())
def export(df,name):
    df=df.copy()
    df.columns=df.columns.str.lower().str.replace(' ','_')
    df.to_csv(out/(name+'.csv'),index=False)
export(products,'product')
export(i[k+['Start Date','End Date','Qty on hand','Stock Status','Cost of Stocks']],'stock')
export(s[k+['Transaction Date','Is Return','Qty Sold','Sales Amount','Cogs','Sales Type']],'sales')
def units(start,stop):
    df=s[(s['Transaction Date']>start)&(s['Transaction Date']<=stop)&(s['Is Return']==0)]
    return df.groupby(k)['Qty Sold'].sum().astype(int)
def date(d,n):
    return (pd.Timestamp(d)+pd.Timedelta(days=n)).date().isoformat()
def snapshot(day):
    x=i[(i['Start Date']<=day)&(i['End Date']>=day)].set_index(k)[['Qty on hand']].rename(columns={'Qty on hand':'stock'})
    x['recent']=units(date(day,-28),day).reindex(x.index,fill_value=0)
    x=x.reset_index()
    x['status']='In stock'
    x.loc[x.stock<0,'status']='Investigate'
    x.loc[x.stock==0,'status']='Zero'
    x.loc[(x.stock==0)&(x.recent>0),'status']='Review'
    return x
def match(x,reserve):
    # One unit per receiver. Pair same-product stores by demand then spare capacity.
    donors=x[(x.stock>=reserve+1)&(x.recent==0)].sort_values(['stock','Store'],ascending=[False,True])
    pool={}
    for store,sku,qty in donors[k+['stock']].values:
        pool.setdefault(sku,[]).append([store,qty-reserve])
    rows=[]
    for dest,sku,recent in x[x.status=='Review'].sort_values(['recent','Store'],ascending=[False,True])[k+['recent']].values:
        if pool.get(sku):
            src=pool[sku][0]
            rows.append([sku,src[0],dest,recent,1])
            src[1]-=1
            if not src[1]: pool[sku].pop(0)
    return pd.DataFrame(rows,columns=['Product No','source','destination','recent','units'])
def apply_plan(x,plan,reserve):
    y=x.set_index(k)
    def flows(col):
        return plan.rename(columns={col:'Store'}).groupby(k).units.sum().reindex(y.index,fill_value=0)
    incoming,outgoing=flows('destination'),flows('source')
    assert incoming.sum()==outgoing.sum()==len(plan)
    assert (y.stock[outgoing>0]-outgoing[outgoing>0]>=reserve).all()
    assert (incoming<=1).all()
    return y.stock+incoming-outgoing
x=snapshot(end)
export(x,'snapshot')
print(x.status.value_counts())
results=[]
for j in range(8,0,-1):
    day=date(end,-28*j)
    a=snapshot(day)
    a=a[a.stock>=0]
    target=units(day,date(day,28)).reindex(a.set_index(k).index,fill_value=0)
    base=a.set_index(k).stock.clip(upper=target)
    for r in [1,2,3]:
        plan=match(a,r)
        after=apply_plan(a,plan,r).clip(upper=target)
        diff=after-base
        results.append([day,r,len(plan),target.sum(),base.sum(),after.sum(),diff.clip(lower=0).sum(),-diff.clip(upper=0).sum()])
test=pd.DataFrame(results,columns=['cutoff','reserve','moved','eligible_sales','baseline','scenario','gained','displaced'])
export(test,'backtest')
print(test.groupby('reserve').sum(numeric_only=True).to_string())
for r in (1,2,3):
    plan=match(x,r)
    apply_plan(x,plan,r)
    print(r,len(plan),plan.source.nunique(),plan.destination.nunique(),plan['Product No'].nunique())
    export(plan,'reserve_'+str(r))
