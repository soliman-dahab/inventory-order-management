"""Produce a portable Power BI Project with a snapshot of the derived data."""
import base64, gzip, hashlib, json, os
from pathlib import Path
import pandas as pd
os.chdir(Path(__file__).resolve().parent)
root=Path("output/PowerBI")
def write(path,body):
    f=root/path
    f.parent.mkdir(exist_ok=True,parents=True)
    f.write_text(json.dumps(body,indent=2),encoding="utf8")
def uid(text):
    return hashlib.sha256(text.encode()).hexdigest()[:20]
schema="https://developer.microsoft.com/json-schemas/fabric/item/"
def report(kind,version):
    return schema+"report/definition/"+kind+"/"+version+"/schema.json"
write("Retail.pbip",{"$schema":schema.replace("item/","pbip/")+"pbipProperties/1.0.0/schema.json","version":"1.0","artifacts":[{"report":{"path":"Retail.Report"}}],"settings":{"enableAutoRecovery":True}})
write("Retail.SemanticModel/definition.pbism",{"$schema":schema+"semanticModel/definitionProperties/1.0.0/schema.json","version":"1.0","settings":{}})
write("Retail.Report/definition.pbir",{"$schema":schema+"report/definitionProperties/2.0.0/schema.json","version":"4.0","datasetReference":{"byPath":{"path":"../Retail.SemanticModel"}}})
base="Retail.Report/definition/"
write(base+"version.json",{"$schema":report("versionMetadata","1.0.0"),"version":"2.0.0"})
write(base+"report.json",{"$schema":report("report","2.1.0"),"themeCollection":{}})
tables=[]
pages=[]
def page(name,title,df,measures,category,chart,details):
    data=base64.b64encode(gzip.compress(df.to_csv(index=False).encode(),mtime=0)).decode()
    columns=[]
    types=[]
    for col,dtype in df.dtypes.items():
        typ,m={"i":("int64","Int64.Type"),"f":("double","type number")}.get(dtype.kind,("string","type text"))
        types.append('{"'+col+'", '+m+'}')
        columns.append(dict(name=col,dataType=typ,sourceColumn=col,summarizeBy="none"))
    expr=['let','    Source = Csv.Document(Binary.Decompress(Binary.FromText("'+data+'", BinaryEncoding.Base64), Compression.GZip), [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),','    Headers = Table.PromoteHeaders(Source),','    Typed = Table.TransformColumnTypes(Headers, {'+', '.join(types)+'}, "en-US")','in','    Typed']
    tables.append(dict(name=name,columns=columns,partitions=[dict(name=name,mode="import",source=dict(type="m",expression=expr))],measures=[dict(name=k,expression=v,formatString="0.0%" if "%" in k else "#,0") for k,v in measures.items()]))
    pid=uid(name)
    pages.append(pid)
    folder=base+"pages/"+pid+"/"
    write(folder+"page.json",{"$schema":report("page","2.0.0"),"name":pid,"displayName":title,"displayOption":"FitToPage","height":720,"width":1280})
    def projection(field):
        kind="Measure" if field in measures else "Column"
        return dict(field={kind:dict(Expression=dict(SourceRef=dict(Entity=name)),Property=field)},queryRef=name+"."+field,nativeQueryRef=field)
    def visual(i,kind,x,y,w,h,roles):
        vid=uid(name+str(i))
        query={role:dict(projections=[projection(field) for field in fields]) for role,fields in roles.items()}
        write(folder+"visuals/"+vid+"/visual.json",{"$schema":report("visualContainer","2.1.0"),"name":vid,"position":dict(x=x,y=y,z=i,width=w,height=h,tabOrder=i),"visual":dict(visualType=kind,query=dict(queryState=query))})
    for i,m in enumerate(list(measures)[:3]):
        visual(i,"card",20+i*420,18,400,128,{"Values":[m]})
    visual(3,"clusteredBarChart",20,166,495,530,{"Category":[category],"Y":[chart]})
    visual(4,"tableEx",535,166,725,530,{"Values":details})
def read(file):
    return pd.read_csv("output/"+file+".csv")
page("Stores","01  |  Stock review",read("store_review"),{"Balances":"SUM(Stores[records])","Zero with sales":"SUM(Stores[needs_review])","Negative balances":"SUM(Stores[negative])"},"store","Zero with sales",["store","Balances","zero_stock","Zero with sales","Negative balances"])
moves=read("transfer_review")
moves["route"]=moves.source+" to "+moves.destination
page("Moves","02  |  Proposed transfers",moves,{"Moves proposed":"COUNTROWS(Moves)","Products":"DISTINCTCOUNT(Moves[product_no])","Receiving stores":"DISTINCTCOUNT(Moves[destination])"},"product_division","Moves proposed",["route","product_no","recent","opening_stock","retained","supplier"])
plan=read("planning")
page("Items","03  |  ABC and 28-day outlook",plan[["product_no","abc","product_division","forecast","net_sales","prior_28"]],{"SKU count":"COUNTROWS(Items)","Net sales":"SUM(Items[net_sales])","Projected units":"SUM(Items[forecast])","Recent units":"SUM(Items[prior_28])"},"abc","Net sales",["abc","product_division","SKU count","Net sales","Recent units","Projected units"])
test=read("forecast_scores").query("phase=='Test'")
page("Accuracy","04  |  Forecast error by method",test,{"Median WAPE %":"""CALCULATE([WAPE %], Accuracy[method] = "Median of 3")""","28 day WAPE %":"""CALCULATE([WAPE %], Accuracy[method] = "Trailing 28")""","56 day WAPE %":"""CALCULATE([WAPE %], Accuracy[method] = "Trailing 56")""","WAPE %":"DIVIDE(SUM(Accuracy[absolute_error]), SUM(Accuracy[actual]))"},"method","WAPE %",["method","actual","predicted","bias_units","WAPE %"])
rules=read("scenario_summary")
rules["policy"]=rules.reserve.astype(str)+" kept"
page("Policies","05  |  Simulated coverage",rules,{"Keep one":"CALCULATE(SUM(Policies[net_units]), Policies[reserve]=1)","Keep two":"CALCULATE(SUM(Policies[net_units]), Policies[reserve]=2)","Keep three":"CALCULATE(SUM(Policies[net_units]), Policies[reserve]=3)","Net gain":"SUM(Policies[gained])-SUM(Policies[displaced])"},"policy","Net gain",["policy","moved","gained","displaced","net_units","net_per_100"])
write(base+"pages/pages.json",{"$schema":report("pagesMetadata","1.0.0"),"pageOrder":pages,"activePageName":pages[0]})
write("Retail.SemanticModel/model.bim",dict(name="Retail",compatibilityLevel=1600,model=dict(culture="en-US",defaultPowerBIDataSourceVersion="powerBI_V3",sourceQueryCulture="en-US",tables=tables)))
