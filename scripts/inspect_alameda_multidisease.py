#!/usr/bin/env python3
"""Inspect real ALAMEDA archives and labelled movement tables without inventing endpoints."""
import argparse,json,zipfile
from pathlib import Path
import pandas as pd

def csv_profile(path):
    df=pd.read_csv(path)
    profile={"file":Path(path).name,"rows":len(df),"columns":list(df.columns),
        "dtypes":{k:str(v) for k,v in df.dtypes.items()}}
    candidates={}
    for c in df.columns:
        unique=df[c].nunique(dropna=True)
        name=c.lower()
        if unique<=30 and (any(w in name for w in ["label","task","dysk","tremor","edss","score","class","state","patient","subject","disease"])):
            candidates[c]={"unique":int(unique),"counts":{str(k):int(v) for k,v in df[c].value_counts(dropna=False).head(30).items()}}
    profile["low_cardinality_label_candidates"]=candidates
    return profile

def zip_profile(path):
    out={"file":Path(path).name,"members":[]}
    with zipfile.ZipFile(path) as z:
        for i in z.infolist():
            out["members"].append({"name":i.filename,"bytes":i.file_size})
            if len(out["members"])>=500: break
    return out

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--csv",nargs="*",default=[])
    p.add_argument("--zip",nargs="*",default=[])
    p.add_argument("--output",default="outputs/alameda_multidisease")
    a=p.parse_args();out=Path(a.output);out.mkdir(parents=True,exist_ok=True)
    report={"csv":[csv_profile(x) for x in a.csv],"archives":[zip_profile(x) for x in a.zip]}
    (out/"dataset_inspection.json").write_text(json.dumps(report,indent=2,default=str))
    print(json.dumps(report,indent=2,default=str))
if __name__=="__main__":main()
