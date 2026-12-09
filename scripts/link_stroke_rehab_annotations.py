#!/usr/bin/env python3
"""Exploratory link of stroke sensor summaries to anonymized clinical scores (participant N~11)."""
import argparse,io,json,zipfile
from pathlib import Path
import numpy as np,pandas as pd
from scipy.stats import spearmanr

def bh(p):
    a=np.asarray(p); n=len(a); order=np.argsort(a); q=np.minimum.accumulate((a[order]*n/np.arange(1,n+1))[::-1])[::-1]
    out=np.empty(n);out[order]=np.clip(q,0,1);return out

def main():
    p=argparse.ArgumentParser();p.add_argument("--windows",required=True);p.add_argument("--annotations-zip",required=True);p.add_argument("--output",default="outputs/stroke_rehab_clinical")
    a=p.parse_args();out=Path(a.output);out.mkdir(parents=True,exist_ok=True)
    w=pd.read_csv(a.windows);exclude={"participant_id","target","window_index","segment_id","oof_prediction","start_time","end_time"}
    features=[c for c in w if c not in exclude and pd.api.types.is_numeric_dtype(w[c])]
    agg=w.groupby("participant_id").agg({**{c:"median" for c in features},"target":"nunique"}).rename(columns={"target":"n_distinct_rehab_tasks"}).reset_index()
    agg["participant_id"]=agg.participant_id.astype(str);agg["n_windows"]=w.groupby("participant_id").size().to_numpy()
    with zipfile.ZipFile(a.annotations_zip) as z:
        name=next(n for n in z.namelist() if n.lower().endswith("medical-tests-first-clinical-visit-results-v2.xlsx"))
        xls=pd.ExcelFile(io.BytesIO(z.read(name)));clinical=pd.read_excel(xls,sheet_name="Sheet4")
    cols=["Pacient no.","mRS score","NIHSS score","MOCA- Total score","Berg Balance Scale","10-meter Walk Test","Barthel"]
    c=clinical[[x for x in cols if x in clinical]].copy().rename(columns={"Pacient no.":"participant_id"})
    c.participant_id=pd.to_numeric(c.participant_id,errors="coerce").astype("Int64").astype(str)
    for x in cols[1:]:
        if x in c:c[x]=pd.to_numeric(c[x],errors="coerce")
    c=c.drop_duplicates("participant_id");merged=agg.merge(c,on="participant_id",how="inner")
    outcomes=[x for x in cols[1:] if x in merged];results=[]
    for f in features:
        for o in outcomes:
            pair=merged[[f,o]].dropna()
            if len(pair)<8 or pair[f].nunique()<2 or pair[o].nunique()<2:continue
            rho,pv=spearmanr(pair[f],pair[o]);results.append({"feature":f,"outcome":o,"n":len(pair),"rho":float(rho),"p":float(pv)})
    corr=pd.DataFrame(results)
    if len(corr):corr["q_bh"]=bh(corr.p);corr=corr.sort_values("p")
    corr.to_csv(out/"exploratory_spearman_correlations.csv",index=False)
    summary={"sensor_subjects":int(agg.participant_id.nunique()),"matched_clinical_subjects":int(merged.participant_id.nunique()),
      "clinical_outcomes":outcomes,"sensor_features":len(features),"correlation_tests":len(corr),
      "top_unadjusted":corr.head(10).to_dict("records"),
      "interpretation":"Exploratory cross-sectional associations only; ~11 participants, no predictive model, no clinical validation. All repeated windows were aggregated within participant."}
    (out/"summary.json").write_text(json.dumps(summary,indent=2,default=str));print(json.dumps(summary,indent=2,default=str))
if __name__=="__main__":main()
