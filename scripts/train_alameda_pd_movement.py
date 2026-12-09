#!/usr/bin/env python3
"""Participant-grouped ALAMEDA Parkinson's dyskinesia/tremor symptom experiments.

Window-level targets describe symptoms inside a PD cohort; they do not classify
Parkinson's disease vs healthy controls. Grouped CV is by subject_id. Labels with
fewer than three positive or negative subjects are not evaluated cross-subject.
"""
import argparse,json
from pathlib import Path
import numpy as np,pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from sklearn.ensemble import ExtraTreesClassifier
from sklearn.dummy import DummyClassifier
from sklearn.impute import SimpleImputer
from sklearn.metrics import (accuracy_score,balanced_accuracy_score,f1_score,precision_score,
 recall_score,roc_auc_score,average_precision_score,ConfusionMatrixDisplay,RocCurveDisplay)
from sklearn.model_selection import StratifiedGroupKFold
from sklearn.pipeline import make_pipeline
import joblib

SEED=42
def subject_weights(groups):
    g=np.asarray(groups).astype(str); n=pd.Series(g).value_counts().to_dict()
    w=np.array([1/n[x] for x in g],float); return w*len(w)/w.sum()

def cluster_ci(y,pred,prob,groups,repeats=300):
    y=np.asarray(y);pred=np.asarray(pred);prob=np.asarray(prob);g=np.asarray(groups).astype(str)
    unique=np.unique(g); ixmap={x:np.flatnonzero(g==x) for x in unique}
    rng=np.random.default_rng(SEED); values={k:[] for k in ["roc_auc","balanced_accuracy","macro_f1"]}
    for _ in range(repeats):
        sampled=rng.choice(unique,size=len(unique),replace=True); parts=[]; fake=[]
        for j,s in enumerate(sampled):
            ix=ixmap[s];parts.append(ix);fake.extend([f"{s}_{j}"]*len(ix))
        ix=np.concatenate(parts); yy=y[ix];pp=pred[ix];pr=prob[ix];w=subject_weights(fake)
        if len(np.unique(yy))<2:continue
        values["roc_auc"].append(roc_auc_score(yy,pr,sample_weight=w))
        values["balanced_accuracy"].append(balanced_accuracy_score(yy,pp,sample_weight=w))
        values["macro_f1"].append(f1_score(yy,pp,average="macro",sample_weight=w,zero_division=0))
    return {k:[float(np.percentile(v,2.5)),float(np.percentile(v,97.5))]
            for k,v in values.items() if len(v)>=20}

def load(path):
    d=pd.read_csv(path)
    if "subject_id" not in d:raise ValueError(f"Missing subject_id in {path}")
    targets=[c for c in ["Impact_dyskinesias","Time_with_dyskinesias","Constancy_of_rest",
        "Kinetic_tremor","Postural_tremor","Rest_tremor"] if c in d]
    excluded=set(targets)|{"subject_id","start_timestamp","end_timestamp"}
    feats=[c for c in d if c not in excluded and pd.api.types.is_numeric_dtype(d[c])]
    if len(feats)<10:raise ValueError("Expected numeric accelerometer-derived features")
    return d,feats,targets

def evaluate(d,features,target,out):
    y=pd.to_numeric(d[target],errors="coerce"); ok=y.notna()
    d=d.loc[ok].copy();y=y.loc[ok].astype(int).to_numpy();g=d.subject_id.astype(str).to_numpy()
    pos=np.unique(g[y==1]);neg=np.unique(g[y==0])
    result={"target":target,"rows":len(d),"subjects":len(np.unique(g)),
      "positive_windows":int((y==1).sum()),"negative_windows":int((y==0).sum()),
      "subjects_with_positive":len(pos),"subjects_with_negative":len(neg)}
    if min(len(pos),len(neg))<3:
        result["status"]="not_evaluated_too_few_positive_or_negative_subjects_for_cross_subject_validation"
        return result
    X=d[features].replace([np.inf,-np.inf],np.nan)
    splitter=StratifiedGroupKFold(n_splits=3,shuffle=True,random_state=SEED)
    oof=np.full(len(d),np.nan);dummy_oof=np.full(len(d),-1,dtype=int);folds=[]
    for fold,(tr,te) in enumerate(splitter.split(X,y,g),1):
        model=make_pipeline(SimpleImputer(strategy="median"),ExtraTreesClassifier(
            n_estimators=120,min_samples_leaf=2,max_features="sqrt",class_weight="balanced",
            random_state=SEED+fold,n_jobs=1))
        wt=subject_weights(g[tr])
        model.fit(X.iloc[tr],y[tr],extratreesclassifier__sample_weight=wt)
        oof[te]=model.predict_proba(X.iloc[te])[:,1]
        dm=DummyClassifier(strategy="prior").fit(X.iloc[tr],y[tr],sample_weight=wt)
        dummy_oof[te]=dm.predict(X.iloc[te])
        folds.append({"fold":fold,"heldout_subjects":sorted(np.unique(g[te]).tolist()),
          "train_subjects":len(np.unique(g[tr])),"test_windows":len(te)})
    pred=(oof>=0.5).astype(int); w=subject_weights(g)
    metrics={"accuracy":float(accuracy_score(y,pred,sample_weight=w)),
      "balanced_accuracy":float(balanced_accuracy_score(y,pred,sample_weight=w)),
      "precision":float(precision_score(y,pred,sample_weight=w,zero_division=0)),
      "sensitivity":float(recall_score(y,pred,sample_weight=w,zero_division=0)),
      "specificity":float(recall_score(1-y,1-pred,sample_weight=w,zero_division=0)),
      "macro_f1":float(f1_score(y,pred,average="macro",sample_weight=w,zero_division=0)),
      "roc_auc":float(roc_auc_score(y,oof,sample_weight=w)),
      "average_precision":float(average_precision_score(y,oof,sample_weight=w)),
      "subject_cluster_bootstrap_95ci":cluster_ci(y,pred,oof,g)}
    dm={"accuracy":float(accuracy_score(y,dummy_oof,sample_weight=w)),
      "balanced_accuracy":float(balanced_accuracy_score(y,dummy_oof,sample_weight=w)),
      "macro_f1":float(f1_score(y,dummy_oof,average="macro",sample_weight=w,zero_division=0))}
    result.update({"status":"completed_stratified_group_cv_by_subject","model":"ExtraTrees",
      "metrics_subject_weighted_oof":metrics,"dummy_prior_baseline_subject_weighted":dm,
      "folds":folds,"limitations":"Only 11 PD participants. Internal symptom-window evaluation, not PD diagnosis or external clinical validation."})
    out.mkdir(parents=True,exist_ok=True)
    pd.DataFrame({"subject_id":g,"true":y,"oof_probability":oof,"oof_prediction":pred,
        "dummy_prediction":dummy_oof}).to_csv(out/f"{target}_oof.csv",index=False)
    fig,ax=plt.subplots(figsize=(4,4));ConfusionMatrixDisplay.from_predictions(y,pred,labels=[0,1],
        display_labels=["No","Yes"],sample_weight=w,ax=ax);ax.set_title(target);fig.tight_layout()
    fig.savefig(out/f"{target}_confusion.png",dpi=140);plt.close(fig)
    fig,ax=plt.subplots(figsize=(4,4));RocCurveDisplay.from_predictions(y,oof,sample_weight=w,ax=ax)
    ax.set_title(target);fig.tight_layout();fig.savefig(out/f"{target}_roc.png",dpi=140);plt.close(fig)
    final=make_pipeline(SimpleImputer(strategy="median"),ExtraTreesClassifier(n_estimators=120,
      min_samples_leaf=2,max_features="sqrt",class_weight="balanced",random_state=SEED,n_jobs=1))
    final.fit(X,y,extratreesclassifier__sample_weight=w)
    joblib.dump({"model":final,"features":features,"target":target,
        "scope":"PD motor symptom labels only; not diagnosis"},out/f"{target}_reference_model.joblib")
    return result

def main():
    p=argparse.ArgumentParser();p.add_argument("--dyskinesia",required=True);p.add_argument("--tremor",required=True)
    p.add_argument("--output",default="outputs/alameda_pd_symptoms");a=p.parse_args()
    out=Path(a.output);d,fd,dt=load(a.dyskinesia);t,ft,tt=load(a.tremor);res={}
    for target in dt:res[target]=evaluate(d,fd,target,out/target)
    for target in tt:res[target]=evaluate(t,ft,target,out/target)
    summary={"dataset":"ALAMEDA PD dyskinesia and tremor window feature datasets",
      "dyskinesia_rows":len(d),"tremor_rows":len(t),
      "dyskinesia_subjects":sorted(d.subject_id.astype(str).unique().tolist()),
      "tremor_subjects":sorted(t.subject_id.astype(str).unique().tolist()),
      "dyskinesia_feature_count":len(fd),"tremor_feature_count":len(ft),
      "interpretation":"Within-PD symptom annotation tasks only; targets do not indicate disease status.",
      "results":res}
    out.mkdir(parents=True,exist_ok=True);(out/"summary.json").write_text(json.dumps(summary,indent=2))
    print(json.dumps(summary,indent=2))
if __name__=="__main__":main()
