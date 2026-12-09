#!/usr/bin/env python3
"""Participant-grouped wearable-to-fatigue modelling on the public BarKA-MS cohort.

The cohort contains people with MS only. The analysis predicts participant FSMC fatigue
scores measured at the end of rehabilitation (Week 4) from rehabilitation-phase Fitbit
summaries and at follow-up (Week 8) from home-phase summaries. It does NOT classify MS
against healthy controls. Two phase records per participant are held in the same CV fold.
"""
from __future__ import annotations
import argparse,hashlib,json
from pathlib import Path
import numpy as np,pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from sklearn.dummy import DummyRegressor
from sklearn.ensemble import ExtraTreesRegressor,RandomForestRegressor,HistGradientBoostingRegressor
from sklearn.impute import SimpleImputer
from sklearn.linear_model import Ridge
from sklearn.metrics import mean_absolute_error,mean_squared_error,r2_score
from sklearn.model_selection import GroupKFold
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
import joblib

SEED=42
def sha_id(value):
    return hashlib.sha256(str(value).encode()).hexdigest()[:12]

def aggregate_fitbit(path):
    df=pd.read_csv(path)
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
    # First aggregate minute records to daily values to avoid overweighting participants
    # with more minutes of valid device wear.
    daily=df.groupby(["fakeID","Phase","study_day"],as_index=False).agg(
        daily_steps=("Steps","sum"),
        active_minute_rate=("Steps",lambda x:float((x.fillna(0)>0).mean())),
        hr_mean=("HeartRate","mean"),
        hr_std=("HeartRate","std"),
        sleep_minutes=("SleepStage","count"),
        light_sleep_rate=("SleepStage",lambda x:float((x==1).mean())),
        rem_sleep_rate=("SleepStage",lambda x:float((x==2).mean())),
        deep_sleep_rate=("SleepStage",lambda x:float((x==3).mean())),
        observed_minutes=("fakeTime","count"))
    feature_rows=[]
    for (pid,phase),g in daily.groupby(["fakeID","Phase"]):
        raw=df[(df.fakeID==pid)&(df.Phase==phase)]
        feature_rows.append({
          "fakeID":pid,"Phase":phase,
          "phase_rehabilitation":int(phase.lower().startswith("rehab")),
          "monitoring_days":int(g.study_day.nunique()),
          "observed_minutes_total":int(g.observed_minutes.sum()),
          "daily_steps_mean":float(g.daily_steps.mean()),
          "daily_steps_median":float(g.daily_steps.median()),
          "daily_steps_std":float(g.daily_steps.std()),
          "active_minute_rate_mean":float(g.active_minute_rate.mean()),
          "heart_rate_mean":float(g.hr_mean.mean()),
          "heart_rate_std_daily_mean":float(g.hr_std.mean()),
          "heart_rate_median":float(raw.HeartRate.median()),
          "sleep_minutes_daily_mean":float(g.sleep_minutes.mean()),
          "light_sleep_rate_mean":float(g.light_sleep_rate.mean()),
          "rem_sleep_rate_mean":float(g.rem_sleep_rate.mean()),
          "deep_sleep_rate_mean":float(g.deep_sleep_rate.mean()),
          "valid_heart_rate_minutes":int(raw.HeartRate.notna().sum()),
          "valid_sleep_minutes":int(raw.SleepStage.notna().sum())})
    return pd.DataFrame(feature_rows),df

def load_clinical(path):
    clinical=pd.read_csv(path)
    if "fakeID" not in clinical:
        raise ValueError(f"Clinical file columns unexpected: {clinical.columns.tolist()}")
    clinical["fakeID"]=clinical.fakeID.astype(str).str.strip()
    return clinical

def cluster_bootstrap(y,pred,groups,repeats=3000):
    y=np.asarray(y);pred=np.asarray(pred);groups=np.asarray(groups).astype(str)
    uniq=np.unique(groups);idx={g:np.flatnonzero(groups==g) for g in uniq}
    rng=np.random.default_rng(SEED);vals={"mae":[],"rmse":[],"r2":[]}
    for _ in range(repeats):
        sampled=rng.choice(uniq,size=len(uniq),replace=True)
        ix=np.concatenate([idx[g] for g in sampled])
        vals["mae"].append(mean_absolute_error(y[ix],pred[ix]))
        vals["rmse"].append(mean_squared_error(y[ix],pred[ix])**0.5)
        if len(np.unique(y[ix]))>1: vals["r2"].append(r2_score(y[ix],pred[ix]))
    return {k:[float(np.percentile(v,2.5)),float(np.percentile(v,97.5))]
        for k,v in vals.items() if len(v)>20}

def evaluate(frame,target,out):
    features=[c for c in frame.columns if c not in {"fakeID","target","Phase"}]
    X=frame[features].replace([np.inf,-np.inf],np.nan)
    y=frame.target.astype(float).to_numpy()
    groups=frame.fakeID.astype(str).to_numpy()
    n_groups=len(np.unique(groups))
    if n_groups<8: raise ValueError(f"Only {n_groups} participants with linked target; too few for this CV")
    outer=GroupKFold(n_splits=min(5,n_groups))
    candidates={
      "ridge":make_pipeline(SimpleImputer(strategy="median"),StandardScaler(),Ridge(alpha=10.0)),
      "random_forest":make_pipeline(SimpleImputer(strategy="median"),RandomForestRegressor(
        n_estimators=300,min_samples_leaf=2,random_state=SEED,n_jobs=-1)),
      "extra_trees":make_pipeline(SimpleImputer(strategy="median"),ExtraTreesRegressor(
        n_estimators=300,min_samples_leaf=2,random_state=SEED,n_jobs=-1)),
      "hist_gradient_boosting":make_pipeline(SimpleImputer(strategy="median"),
        HistGradientBoostingRegressor(max_iter=150,l2_regularization=1.0,random_state=SEED))
    }
    oof=np.full(len(frame),np.nan);baseline=np.full(len(frame),np.nan);folds=[]
    for fold,(tr,te) in enumerate(outer.split(X,y,groups),1):
        min_groups=len(np.unique(groups[tr]))
        inner=GroupKFold(n_splits=min(4,min_groups))
        cvscores={}
        for name,model in candidates.items():
            fold_mae=[]
            for itr,iva in inner.split(X.iloc[tr],y[tr],groups[tr]):
                fit_idx=tr[itr];val_idx=tr[iva]
                m=candidates[name]
                m.fit(X.iloc[fit_idx],y[fit_idx])
                p=m.predict(X.iloc[val_idx])
                fold_mae.append(mean_absolute_error(y[val_idx],p))
            cvscores[name]=float(np.mean(fold_mae))
        chosen=min(cvscores,key=cvscores.get)
        model=candidates[chosen]
        model.fit(X.iloc[tr],y[tr])
        oof[te]=model.predict(X.iloc[te])
        baseline[te]=float(np.mean(y[tr]))
        folds.append({"fold":fold,"train_participants":int(len(np.unique(groups[tr]))),
          "test_participants":int(len(np.unique(groups[te]))),"selected_model":chosen,
          "inner_grouped_mae":cvscores})
    if np.isnan(oof).any(): raise RuntimeError("Missing out-of-fold predictions")
    metrics={"mae":float(mean_absolute_error(y,oof)),
      "rmse":float(mean_squared_error(y,oof)**0.5),"r2":float(r2_score(y,oof)),
      "participant_cluster_bootstrap_95ci":cluster_bootstrap(y,oof,groups)}
    base={"mae":float(mean_absolute_error(y,baseline)),
      "rmse":float(mean_squared_error(y,baseline)**0.5),"r2":float(r2_score(y,baseline))}
    out.mkdir(parents=True,exist_ok=True)
    # Only aggregated rows are included in the analysis output; IDs are one-way hashed.
    pd.DataFrame({"participant_hash":[sha_id(x) for x in groups],
      "phase":frame.Phase.to_numpy(),"observed":y,"oof_prediction":oof,
      "mean_baseline_prediction":baseline}).to_csv(out/f"{target}_oof_predictions.csv",index=False)
    fig,ax=plt.subplots(figsize=(5,5));ax.scatter(y,oof,alpha=.7)
    lo=min(float(y.min()),float(oof.min()));hi=max(float(y.max()),float(oof.max()))
    ax.plot([lo,hi],[lo,hi],"--",label="Ideal");ax.set_xlabel("Observed FSMC");ax.set_ylabel("OOF predicted FSMC")
    ax.set_title(f"{target}: grouped participant CV");ax.legend();fig.tight_layout()
    fig.savefig(out/f"{target}_prediction.png",dpi=150);plt.close(fig)
    return {"target":target,"n_phase_records":int(len(frame)),"n_participants":n_groups,
      "features":features,"outer_group_cv":"GroupKFold by fakeID with inner GroupKFold model selection",
      "selected_models_by_fold":{f["selected_model"]:sum(x["selected_model"]==f["selected_model"] for x in folds) for f in folds},
      "grouped_cv_oof":metrics,"mean_baseline_oof":base,"folds":folds,
      "interpretation":"Exploratory fatigue-score regression from wearable summaries; not MS diagnosis or clinical decision support."}

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--fitbit",required=True);p.add_argument("--clinical",required=True)
    p.add_argument("--output",default="outputs/barka_ms")
    a=p.parse_args();out=Path(a.output);features,raw=aggregate_fitbit(a.fitbit);clinical=load_clinical(a.clinical)
    merged=features.merge(clinical,on="fakeID",how="inner",validate="many_to_one")
    targets={"Rehabilitation":"FSMC_Total_Week4_Clinic","Home":"FSMC_Total_Week8_Home"}
    results={}
    for phase,target in targets.items():
        if target not in merged: raise ValueError(f"Missing clinical target {target}")
        part=merged[(merged.Phase==phase)&merged[target].notna()].copy()
        part=part.rename(columns={target:"target"})
        if len(part)<8: results[target]={"status":"not_evaluated_too_few_participant_phase_rows","rows":len(part)}
        else: results[target]=evaluate(part,target,out/target)
    # Baseline EDSS and fatigue clinical fields only reported as an inventory, never used
    # as predictors for their own outcome.
    clinical_cols=[c for c in clinical.columns if c!="fakeID"]
    summary={"dataset":"BarKA-MS Fitbit and Fatigue data of people with MS during and after rehabilitation",
      "source":"https://zenodo.org/records/17485784","raw_minute_rows":int(len(raw)),
      "wearable_participant_phase_records":int(len(features)),
      "clinical_participants":int(clinical.fakeID.nunique()),
      "matched_participants":int(merged.fakeID.nunique()),
      "phases":sorted(features.Phase.unique().tolist()),
      "clinical_columns":clinical_cols,"results":results,
      "limitations":"MS-only observational cohort; fatigue prediction by phase is exploratory. Participant-grouped nested CV; sample size and treatment/phase confounding limit generalisability. No MS-vs-healthy diagnosis model."}
    out.mkdir(parents=True,exist_ok=True);(out/"summary.json").write_text(json.dumps(summary,indent=2))
    print(json.dumps(summary,indent=2))
if __name__=="__main__":main()
