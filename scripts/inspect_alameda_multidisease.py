#!/usr/bin/env python3
"""Inspect public ALAMEDA feature/annotation files; report real schema and target distributions."""
import argparse,json,zipfile,io
from pathlib import Path
import pandas as pd

LABEL_TOKENS=("label","task","dysk","tremor","edss","score","class","state","patient","subject","disease","severity","group")
def frame_profile(df,name):
    result={"name":name,"rows":int(len(df)),"columns":[str(c) for c in df.columns],
      "dtypes":{str(k):str(v) for k,v in df.dtypes.items()}}
    candidates={}
    for c in df.columns:
        n=df[c].nunique(dropna=True); cn=str(c).lower()
        if n<=40 and any(t in cn for t in LABEL_TOKENS):
            candidates[str(c)]={"n_unique":int(n),
              "value_counts":{str(k):int(v) for k,v in df[c].value_counts(dropna=False).head(40).items()}}
    result["label_candidates"]=candidates
    return result

def inspect_csv(path):
    df=pd.read_csv(path)
    return frame_profile(df,Path(path).name)

def inspect_zip(path,max_members=1000):
    out={"name":Path(path).name,"members":[],"tabular_profiles":[]}
    with zipfile.ZipFile(path) as z:
        for info in z.infolist()[:max_members]:
            if info.is_dir(): continue
            member={"name":info.filename,"bytes":info.file_size}
            out["members"].append(member)
            low=info.filename.lower()
            try:
                raw=z.read(info)
                if low.endswith(".csv"):
                    df=pd.read_csv(io.BytesIO(raw))
                    out["tabular_profiles"].append(frame_profile(df,info.filename))
                elif low.endswith((".xlsx",".xls")):
                    book=pd.ExcelFile(io.BytesIO(raw))
                    for sheet in book.sheet_names:
                        df=pd.read_excel(book,sheet_name=sheet,nrows=5000)
                        profile=frame_profile(df,f"{info.filename}::{sheet}")
                        profile["rows_sampled_for_profile"]=min(5000,info.file_size)
                        out["tabular_profiles"].append(profile)
            except Exception as exc:
                member["inspection_error"]=str(exc)
    return out

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--csv",nargs="*",default=[])
    p.add_argument("--zip",nargs="*",default=[])
    p.add_argument("--output",default="outputs/alameda_multidisease")
    a=p.parse_args(); out=Path(a.output); out.mkdir(parents=True,exist_ok=True)
    report={"csv":[inspect_csv(x) for x in a.csv],"archives":[inspect_zip(x) for x in a.zip]}
    (out/"dataset_inspection.json").write_text(json.dumps(report,indent=2,default=str))
    print(json.dumps(report,indent=2,default=str))
if __name__=="__main__":main()
