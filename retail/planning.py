"""Classify items by net sales and evaluate 28-day recorded sales forecasts."""
from pathlib import Path
import pandas as pd
import numpy as np

out = Path(__file__).resolve().parent / "output"
sku = pd.read_csv(out / "sku_sales.csv").sort_values(
    ["net_sales", "product_no"], ascending=[False, True]
).set_index("product_no")
# Use integer cents to make boundaries stable. Nonpositive items get a review flag.
weight = (sku.net_sales.clip(lower=0) * 100).round().astype("int64")
prior = (weight.cumsum() - weight) / weight.sum()
sku["abc"] = np.select([weight <= 0, prior < .80, prior < .95], ["Review","A","B"], default="C")
sku["share"] = weight / weight.sum()
sales = pd.read_csv(out / "sales.csv", parse_dates=["transaction_date"])
end = sales.transaction_date.max()
panel = sales.query("is_return == 0").pivot_table(index="transaction_date", columns="product_no",
    values="qty_sold", aggfunc="sum").reindex(index=pd.date_range(sales.transaction_date.min(), end),
    columns=sku.index).fillna(0)
assert panel.to_numpy().sum() == 124542 and len(panel) >= 308

def predictions(history):
    methods = {f"Trailing {days}": history.tail(days).sum() * 28 / days for days in (28,56,84)}
    methods["Median of 3"] = pd.concat([history.iloc[len(history)-28*j:len(history)-28*(j-1)].sum() for j in (1,2,3)],axis=1).median(axis=1)
    return methods

rows = []
for n in range(8,0,-1):
    split = len(panel)-28*n
    actual = panel.iloc[split:split+28].sum()
    for method,pred in predictions(panel.iloc[:split]).items():
        error = pred - actual
        rows.append([panel.index[split-1].date(),"Selection" if n>2 else "Test",method,
                     int(actual.sum()),pred.sum(),error.abs().sum(),error.sum()])
scores = pd.DataFrame(rows,columns=["cutoff","phase","method","actual","predicted","absolute_error","bias_units"])
summary = scores.groupby(["phase","method"])[["actual","predicted","absolute_error","bias_units"]].sum()
summary["wape"] = summary.absolute_error / summary.actual
chosen = summary.loc["Selection"].wape.idxmin()
sku["forecast"] = predictions(panel)[chosen]
sku["prior_28"] = panel.tail(28).sum().astype(int)
sku["method"] = chosen
sku["start"] = (end+pd.Timedelta(days=1)).date()
sku["end"] = (end+pd.Timedelta(days=28)).date()
assert len(sku)==2326 and sku.index.is_unique and np.isclose(sku.share.sum(),1)
assert len(scores)==32 and (sku.forecast>=0).all()
sku.to_csv(out/"planning.csv",float_format="%.9f")
scores.to_csv(out/"forecast_windows.csv",index=False)
summary.to_csv(out/"forecast_scores.csv")
print(sku.groupby("abc").agg({"share":["size","sum"],"forecast":"sum"}))
print(summary.to_string(),chosen)
