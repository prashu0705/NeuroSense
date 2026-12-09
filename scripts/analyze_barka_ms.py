#!/usr/bin/env python3
"""Participant-grouped wearable-to-fatigue modelling on public BarKA-MS.

The cohort contains people with MS only. Week-4 FSMC fatigue is paired with Fitbit
summaries from the rehabilitation phase; Week-8 FSMC is paired with home-phase summaries.
Only Fitbit-derived variables enter X. No demographics, EDSS or any clinical outcome
columns are predictors. Both phase records of a participant remain in one CV fold.
"""
from __future__ import annotations
import argparse,hashlib,json
from pathlib import Path
import numpy as np,pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from sklearn.ensemble import ExtraTreesRegressor,RandomForestRegressor,HistGradientBoostingRegressor
from sklearn.impute import SimpleImputer
from sklearn.linear_model import Ridge
from sklearn.metrics import mean_absolute_error,mean_squared_error,r2_score
from sklearn.model_selection import GroupKFold
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

SEED=42
WEARABLE_FEATURES=[
 "phase_rehabilitation","monitoring_days","observed_minutes_total",
 "daily_steps_mean","daily_steps_median","daily_steps_std","active_minute_rate_mean",
 "heart_rate_mean","heart_rate_std_daily_mean","heart_rate_median",
 "sleep_minutes_daily_mean","light_sleep_rate_mean","rem_sleep_rate_mean","deep_sleep_rate_mean",
 "valid_heart_rate_minutes","valid_sleep_minutes"
]
CLINICAL_TARGETS=[
 "EDSS","FSMC_Total_Week0_Clinic","FSMC_Total_Week4_Clinic","FSMC_Total_Week8_Home",
 "FSMC_Cognitive_Week0_Clinic","FSMC_Cognitive_Week4_Clinic","FSMC_Cognitive_Week8_Home",
 "FSMC_Motor_Week0_Clinic","FSMC_Motor_Week4_Clinic","FSMC_Motor_Week8_Home"
]

def sha_id(value):
    return hashlib.sha256(str(value).encode()).hexdigest()[:12]

def read_source_csv(path):
    # The Zenodo exports may be semicolon- or comma-delimited. Test parsers against
    # the actual required header fields; do not guess from extension or default comma.
    expected={"fakeid","faketime","weekday","steps","heartrate","sleepstage","phase"}
    choices=[";",",","\\t"]
    chosen=None
    for sep in choices:
        sample=pd.read_csv(path,sep=sep,nrows=3,encoding="utf-8-sig",low_memory=False)
        norm={''.join(ch for ch in str(c).lower() if ch.isalnum()) for c in sample.columns}
        if expected.issubset(norm):
            chosen=sep
            break
    if chosen is None:
        sample=pd.read_csv(path,sep=None,engine="python",nrows=3,encoding="utf-8-sig")
        norm={''.join(ch for ch in str(c).lower() if ch.isalnum()) for c in sample.columns}
        if expected.issubset(norm):
            chosen=None
        else:
            raise ValueError(f"Could not identify BarKA-MS delimiter/schema; observed columns: {sample.columns.tolist()}")
    frame=pd.read_csv(path,sep=chosen,engine="python" if chosen is None else "c",
                      encoding="utf-8-sig",low_memory=False)
    # Canonicalize known field names case-insensitively, preserving all other columns.
    wanted={"fakeid":"fakeID","faketime":"fakeTime","weekday":"WeekDay",
            "steps":"Steps","heartrate":"HeartRate","sleepstage":"SleepStage","phase":"Phase"}
    renames={}
    for col in frame.columns:
        key=''.join(ch for ch in str(col).lower() if ch.isalnum())
        if key in wanted: renames[col]=wanted[key]
    frame=frame.rename(columns=renames)
    frame.columns=[str(c).strip() for c in frame.columns]
    return frame
def aggregate_fitbit(path):
    df=read_source_csv(path)
    required={"fakeID","fakeTime","WeekDay","Steps","HeartRate","SleepStage","Phase"}
    if not required.issubset(df.columns):
        raise ValueError(f"Fitbit table missing columns: {sorted(required-set(df.columns))}")
    df["fakeID"]=df["fakeID"].astype(str).str.strip()
    df["Phase"]=df["Phase"].astype(str).str.strip()
    df["fakeTime"]=pd.to_datetime(df["fakeTime"],errors="coerce")
    for c in ["Steps","HeartRate","SleepStage"]:
        df[c]=pd.to_numeric(df[c],errors="coerce")
    df=df.dropna(subset=["fakeID","fakeTime","Phase"])
    df["study_day"]=df["fakeTime"].dt.date.astype(str)
    daily=df.groupby(["fakeID","Phase","study_day"],as_index=False).agg(
        daily_steps=("Steps","sum"),
        active_minute_rate=("Steps",lambda x:float((x.fillna(0)>0).mean())),
        hr_mean=("HeartRate","mean"),hr_std=("HeartRate","std"),
        sleep_minutes=("SleepStage","count"),
        light_sleep_rate=("SleepStage",lambda x:float((x==1).mean())),
        rem_sleep_rate=("SleepStage",lambda x:float((x==2).mean())),
        deep_sleep_rate=("SleepStage",lambda x:float((x==3).mean())),
        observed_minutes=("fakeTime","count"))
    rows=[]
    for (pid,phase),g in daily.groupby(["fakeID","Phase"]):
        raw=df[(df.fakeID==pid)&(df.Phase==phase)]
        rows.append({
          "fakeID":pid,"Phase":phase,"phase_rehabilitation":int(phase.lower().startswith("rehab")),
          "monitoring_days":int(g.study_day.nunique()),"observed_minutes_total":int(g.observed_minutes.sum()),
          "daily_steps_mean":float(g.daily_steps.mean()),"daily_steps_median":float(g.daily_steps.median()),
          "daily_steps_std":float(g.daily_steps.std()),"active_minute_rate_mean":float(g.active_minute_rate.mean()),
          "heart_rate_mean":float(g.hr_mean.mean()),"heart_rate_std_daily_mean":float(g.hr_std.mean()),
          "heart_rate_median":float(raw.HeartRate.median()),"sleep_minutes_daily_mean":float(g.sleep_minutes.mean()),
          "light_sleep_rate_mean":float(g.light_sleep_rate.mean()),"rem_sleep_rate_mean":float(g.rem_sleep_rate.mean()),
          "deep_sleep_rate_mean":float(g.deep_sleep_rate.mean()),"valid_heart_rate_minutes":int(raw.HeartRate.notna().sum()),
          "valid_sleep_minutes":int(raw.SleepStage.notna().sum())})
    return pd.DataFrame(rows),df

def load_clinical(path):
    clinical=read_source_csv(path)
    if "fakeID" not in clinical: raise ValueError(f"Unexpected clinical table columns: {clinical.columns.tolist()}")
    clinical["fakeID"]=clinical.fakeID.astype(str).str.strip()
    return clinical

def cluster_bootstrap(y,pred,groups,repeats=3000):
    y=np.asarray(y);pred=np.asarray(pred);groups=np.asarray(groups).astype(str)
    unique=np.unique(groups);ixmap={g:np.flatnonzero(groups==g) for g in unique}
    rng=np.random.default_rng(SEED);values={"mae":[],"rmse":[],"r2":[]}
    for _ in range(repeats):
        sampled=rng.choice(unique,size=len(unique),replace=True)
        ix=np.concatenate([ixmap[g] for g in sampled])
        values["mae"].append(mean_absolute_error(y[ix],pred[ix]))
        values["rmse"].append(mean_squared_error(y[ix],pred[ix])**0.5)
        if np.std(y[ix])>0: values["r2"].append(r2_score(y[ix],pred[ix]))
    return {k:[float(np.percentile(v,2.5)),float(np.percentile(v,97.5))]
        for k,v in values.items() if len(v)>20}

def evaluate(frame,target,out):
    features=[c for c in WEARABLE_FEATURES if c in frame.columns]
    if len(features)<8: raise ValueError("Insufficient wearable feature columns for analysis")
    X=frame[features].replace([np.inf,-np.inf],np.nan)
    y=pd.to_numeric(frame.target,errors="coerce").to_numpy(dtype=float)
    groups=frame.fakeID.astype(str).to_numpy()
    if len(np.unique(groups))<8: raise ValueError("Fewer than 8 participants with target; do not fit a model")
    outer=GroupKFold(n_splits=min(5,len(np.unique(groups))))
    candidates={
      "ridge":make_pipeline(SimpleImputer(strategy="median"),StandardScaler(),Ridge(alpha=10.0)),
      "random_forest":make_pipeline(SimpleImputer(strategy="median"),RandomForestRegressor(
        n_estimators=300,min_samples_leaf=2,random_state=SEED,n_jobs=-1)),
      "extra_trees":make_pipeline(SimpleImputer(strategy="median"),ExtraTreesRegressor(
        n_estimators=300,min_samples_leaf=2,random_state=SEED,n_jobs=-1)),
      "hist_gradient_boosting":make_pipeline(SimpleImputer(strategy="median"),
        HistGradientBoostingRegressor(max_iter=150,l2_regularization=1.0,random_state=SEED))}
    oof=np.full(len(frame),np.nan);baseline=np.full(len(frame),np.nan);folds=[]
    for fold,(tr,te) in enumerate(outer.split(X,y,groups),1):
        inner=GroupKFold(n_splits=min(4,len(np.unique(groups[tr]))))
        cvscores={}
        for name,candidate in candidates.items():
            fold_mae=[]
            for itr,iva in inner.split(X.iloc[tr],y[tr],groups[tr]):
                fit_ix=tr[itr];valid_ix=tr[iva]
                model=make_pipeline(*candidate.steps)
                model.fit(X.iloc[fit_ix],y[fit_ix])
                fold_mae.append(mean_absolute_error(y[valid_ix],model.predict(X.iloc[valid_ix])))
            cvscores[name]=float(np.mean(fold_mae))
        chosen=min(cvscores,key=cvscores.get)
        model=make_pipeline(*candidates[chosen].steps)
        model.fit(X.iloc[tr],y[tr])
        oof[te]=model.predict(X.iloc[te]);baseline[te]=float(np.mean(y[tr]))
        folds.append({"fold":fold,"train_participants":int(len(np.unique(groups[tr]))),
          "test_participants":int(len(np.unique(groups[te]))),"selected_model":chosen,"inner_grouped_mae":cvscores})
    if np.isnan(oof).any(): raise RuntimeError("Missing out-of-fold predictions")
    metrics={"mae":float(mean_absolute_error(y,oof)),
      "rmse":float(mean_squared_error(y,oof)**0.5),"r2":float(r2_score(y,oof)),
      "participant_cluster_bootstrap_95ci":cluster_bootstrap(y,oof,groups)}
    base={"mae":float(mean_absolute_error(y,baseline)),
      "rmse":float(mean_squared_error(y,baseline)**0.5),"r2":float(r2_score(y,baseline))}
    out.mkdir(parents=True,exist_ok=True)
    pd.DataFrame({"participant_hash":[sha_id(x) for x in groups],"phase":frame.Phase.to_numpy(),
      "observed":y,"oof_prediction":oof,"mean_baseline_prediction":baseline}).to_csv(
      out/f"{target}_oof_predictions.csv",index=False)
    fig,ax=plt.subplots(figsize=(5,5));ax.scatter(y,oof,alpha=.7)
    lo=min(float(y.min()),float(oof.min()));hi=max(float(y.max()),float(oof.max()))
    ax.plot([lo,hi],[lo,hi],"--",label="Ideal");ax.set_xlabel("Observed FSMC");ax.set_ylabel("OOF predicted FSMC")
    ax.set_title(f"{target}: grouped participant CV");ax.legend();fig.tight_layout()
    fig.savefig(out/f"{target}_prediction.png",dpi=150);plt.close(fig)
    return {"target":target,"phase_records":int(len(frame)),"participants":int(len(np.unique(groups))),
      "wearable_only_predictors":features,"outer_group_cv":"GroupKFold by fakeID with inner GroupKFold model selection",
      "selected_models_by_fold":{f["selected_model"]:sum(x["selected_model"]==f["selected_model"] for x in folds) for f in folds},
      "grouped_cv_oof":metrics,"mean_baseline_oof":base,"folds":folds,
      "interpretation":"Exploratory fatigue-score regression from Fitbit summaries; no clinical outcomes or demographics used as predictors. Not MS diagnosis."}

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--fitbit",required=True);p.add_argument("--clinical",required=True)
    p.add_argument("--output",default="outputs/barka_ms")
    a=p.parse_args()
    wearable,raw=aggregate_fitbit(a.fitbit);clinical=load_clinical(a.clinical)
    merged=wearable.merge(clinical,on="fakeID",how="inner",validate="many_to_one")
    mapping={"Rehabilitation":"FSMC_Total_Week4_Clinic","Home":"FSMC_Total_Week8_Home"}
    results={}
    for phase,target in mapping.items():
        if target not in merged: raise ValueError(f"Missing clinical target {target}")
        part=merged[(merged.Phase==phase)&merged[target].notna()].copy()
        part=part.rename(columns={target:"target"})
        if len(part)<8: results[target]={"status":"not_evaluated_too_few_phase_records","records":len(part)}
        else: results[target]=evaluate(part,target,Path(a.output)/target)
    clinical_cols=[c for c in clinical.columns if c!="fakeID"]
    summary={"dataset":"BarKA-MS Fitbit and Fatigue data during and after rehabilitation",
      "source":"https://zenodo.org/records/17485784","raw_minute_rows":int(len(raw)),
      "wearable_participant_phase_records":int(len(wearable)),"clinical_participants":int(clinical.fakeID.nunique()),
      "matched_participants":int(merged.fakeID.nunique()),"phases":sorted(wearable.Phase.unique().tolist()),
      "clinical_outcome_columns":clinical_cols,"results":results,
      "limitations":"MS-only observational cohort. Week-4/Week-8 fatigue endpoints are phase-aligned to Rehab/Home summaries. Participant-grouped internal CV only; treatment-phase, wear-time and small-cohort confounding remain. No MS-vs-healthy diagnosis model."}
    out=Path(a.output);out.mkdir(parents=True,exist_ok=True)
    (out/"summary.json").write_text(json.dumps(summary,indent=2))
    print(json.dumps(summary,indent=2))
if __name__=="__main__":main()
