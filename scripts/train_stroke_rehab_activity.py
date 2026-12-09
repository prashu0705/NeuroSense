#!/usr/bin/env python3
"""Patient-held-out recognition of stroke rehabilitation activities from tri-axial accelerometry.

This is task recognition among people with stroke, not stroke diagnosis, severity prediction,
or a clinical screening model. One 5-second non-overlapping window is used per observation.
"""
import argparse,json
from pathlib import Path
import numpy as np,pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from sklearn.dummy import DummyClassifier
from sklearn.ensemble import ExtraTreesClassifier
from sklearn.impute import SimpleImputer
from sklearn.metrics import (accuracy_score,balanced_accuracy_score,f1_score,
    classification_report,confusion_matrix,ConfusionMatrixDisplay)
from sklearn.model_selection import GroupKFold
from sklearn.pipeline import make_pipeline
import joblib
SEED=42;FS=50.0;WINDOW_SECONDS=5.0

def window_features(chunk):
    a=chunk[["x","y","z"]].to_numpy(dtype=float);mag=np.linalg.norm(a,axis=1);signals={"x":a[:,0],"y":a[:,1],"z":a[:,2],"magnitude":mag};out={}
    for name,x in signals.items():
        x=np.asarray(x,dtype=float);c=x-x.mean();dx=np.diff(x)
        out.update({f"{name}_mean":float(x.mean()),f"{name}_std":float(x.std()),
          f"{name}_median":float(np.median(x)),f"{name}_iqr":float(np.percentile(x,75)-np.percentile(x,25)),
          f"{name}_min":float(x.min()),f"{name}_max":float(x.max()),f"{name}_rms":float(np.sqrt(np.mean(x*x))),
          f"{name}_abs_diff_mean":float(np.mean(np.abs(dx))) if len(dx) else 0.,
          f"{name}_zero_crossing_rate":float(np.mean(np.diff(np.signbit(c))!=0))})
        spec=np.abs(np.fft.rfft(c))**2;freq=np.fft.rfftfreq(len(c),d=1/FS)
        if len(spec)>1:
            k=int(np.argmax(spec[1:])+1);q=spec[1:]/(spec[1:].sum()+1e-12)
            out[f"{name}_dominant_frequency_hz"]=float(freq[k])
            out[f"{name}_spectral_entropy"]=float(-np.sum(q*np.log2(q+1e-12)))
    for i,j in [(0,1),(0,2),(1,2)]:
        out[f"corr_{'xyz'[i]}_{'xyz'[j]}"]=float(np.nan_to_num(np.corrcoef(a[:,i],a[:,j])[0,1]))
    return out

def build_windows(path):
    df=pd.read_csv(path);required={"time","x","y","z","Patient ID","Task"}
    if not required.issubset(df.columns):raise ValueError(f"Missing source fields: {sorted(required-set(df.columns))}")
    df=df[list(required)].copy();df["time"]=pd.to_datetime(df["time"],errors="coerce")
    for c in ["x","y","z"]:df[c]=pd.to_numeric(df[c],errors="coerce")
    df=df.dropna(subset=["time","x","y","z","Patient ID","Task"])
    rows=[];n=int(FS*WINDOW_SECONDS)
    for pid,person in df.groupby("Patient ID",sort=True):
        person=person.sort_values("time").reset_index(drop=True)
        for task,part in person.groupby("Task",sort=False):
            part=part.sort_values("time").reset_index(drop=True);t=part.time.astype("int64").to_numpy()/1e9
            cuts=np.where(np.diff(t)>0.10)[0]+1
            for seg,idx in enumerate(np.split(np.arange(len(part)),cuts)):
                if len(idx)<n:continue
                chunked=part.iloc[idx]
                for wi,start in enumerate(range(0,len(chunked)-n+1,n)):
                    w=chunked.iloc[start:start+n];f=window_features(w)
                    f.update({"participant_id":str(pid),"target":str(task),"window_index":int(wi),"segment_id":int(seg)})
                    rows.append(f)
    return pd.DataFrame(rows),len(df)

def subject_weights(groups):
    g=np.asarray(groups).astype(str);counts=pd.Series(g).value_counts().to_dict()
    w=np.array([1/counts[x] for x in g],float);return w*len(w)/w.sum()

def bootstrap_groups(y,pred,groups,repeats=300):
    y=np.asarray(y);pred=np.asarray(pred);g=np.asarray(groups).astype(str);u=np.unique(g)
    ixmap={x:np.flatnonzero(g==x) for x in u};rng=np.random.default_rng(SEED);vals={"balanced_accuracy":[],"macro_f1":[]}
    for _ in range(repeats):
        sampled=rng.choice(u,size=len(u),replace=True);ixs=[];fake=[]
        for j,s in enumerate(sampled):
            ix=ixmap[s];ixs.append(ix);fake.extend([f"{s}_{j}"]*len(ix))
        ix=np.concatenate(ixs);w=subject_weights(fake)
        vals["balanced_accuracy"].append(balanced_accuracy_score(y[ix],pred[ix],sample_weight=w))
        vals["macro_f1"].append(f1_score(y[ix],pred[ix],average="macro",sample_weight=w,zero_division=0))
    return {k:[float(np.percentile(v,2.5)),float(np.percentile(v,97.5))] for k,v in vals.items()}

def main():
    p=argparse.ArgumentParser();p.add_argument("--input",required=True);p.add_argument("--output",default="outputs/stroke_rehab")
    a=p.parse_args();out=Path(a.output);out.mkdir(parents=True,exist_ok=True)
    windows,raw_count=build_windows(a.input)
    if windows.empty:raise ValueError("No complete five-second activity windows")
    meta={"participant_id","target","window_index","segment_id"}
    features=[c for c in windows if c not in meta]
    X=windows[features].replace([np.inf,-np.inf],np.nan);y=windows.target.astype(str).to_numpy()
    g=windows.participant_id.astype(str).to_numpy();n_groups=len(np.unique(g))
    class_subjects=windows.groupby("target").participant_id.nunique().to_dict()
    if min(class_subjects.values())<2:raise ValueError(f"Some activities are represented in fewer than two participants: {class_subjects}")
    splitter=GroupKFold(n_splits=min(5,n_groups));oof=np.empty(len(windows),dtype=object);folds=[]
    for fold,(tr,te) in enumerate(splitter.split(X,y,g),1):
        model=make_pipeline(SimpleImputer(strategy="median"),ExtraTreesClassifier(
          n_estimators=100,max_depth=14,min_samples_leaf=4,max_features="sqrt",
          class_weight="balanced_subsample",random_state=SEED+fold,n_jobs=1))
        model.fit(X.iloc[tr],y[tr],extratreesclassifier__sample_weight=subject_weights(g[tr]))
        oof[te]=model.predict(X.iloc[te])
        folds.append({"fold":fold,"train_subjects":sorted(np.unique(g[tr]).tolist()),
          "test_subjects":sorted(np.unique(g[te]).tolist()),"train_windows":len(tr),"test_windows":len(te)})
    w=subject_weights(g);labels=sorted(np.unique(y).tolist())
    dummy=DummyClassifier(strategy="prior").fit(X,y,sample_weight=w);dp=dummy.predict(X)
    metrics={"accuracy":float(accuracy_score(y,oof,sample_weight=w)),
      "balanced_accuracy":float(balanced_accuracy_score(y,oof,sample_weight=w)),
      "macro_f1":float(f1_score(y,oof,average="macro",sample_weight=w,zero_division=0)),
      "per_class_report":classification_report(y,oof,labels=labels,output_dict=True,sample_weight=w,zero_division=0)}
    baseline={"accuracy":float(accuracy_score(y,dp,sample_weight=w)),
      "balanced_accuracy":float(balanced_accuracy_score(y,dp,sample_weight=w)),
      "macro_f1":float(f1_score(y,dp,average="macro",sample_weight=w,zero_division=0))}
    result={"dataset_scope":"activity recognition among stroke rehabilitation participants; not stroke diagnosis",
      "raw_samples":int(raw_count),"windows":int(len(windows)),"window_duration_seconds":WINDOW_SECONDS,
      "sample_rate_hz_assumed":FS,"participants":int(n_groups),"task_classes":labels,
      "participants_per_task":class_subjects,"features_count":len(features),
      "split":"5-fold GroupKFold by participant; each participant appears in test folds only once",
      "metrics_subject_weighted_oof":metrics,"dummy_most_frequent_baseline":baseline,
      "participant_cluster_bootstrap_95ci":bootstrap_groups(y,oof,g),"folds":folds,
      "limitations":"11 stroke participants from one dataset; internal participant-held-out task recognition only. Not diagnosis, severity prediction, or external validation."}
    windows.assign(oof_prediction=oof).to_csv(out/"stroke_rehab_windows_oof.csv",index=False)
    (out/"stroke_rehab_activity_results.json").write_text(json.dumps(result,indent=2))
    pd.DataFrame(confusion_matrix(y,oof,labels=labels,sample_weight=w),index=labels,columns=labels).to_csv(out/"confusion_matrix_weighted.csv")
    fig,ax=plt.subplots(figsize=(11,9));ConfusionMatrixDisplay.from_predictions(y,oof,labels=labels,
        display_labels=labels,normalize="true",ax=ax,xticks_rotation=70)
    ax.set_title("Stroke rehabilitation task recognition — participant-held-out");fig.tight_layout()
    fig.savefig(out/"confusion_matrix.png",dpi=150);plt.close(fig)
    final=make_pipeline(SimpleImputer(strategy="median"),ExtraTreesClassifier(n_estimators=100,max_depth=14,
       min_samples_leaf=4,max_features="sqrt",class_weight="balanced_subsample",random_state=SEED,n_jobs=1))
    final.fit(X,y,extratreesclassifier__sample_weight=w)
    joblib.dump({"model":final,"features":features,"classes":labels,
      "scope":"Stroke rehabilitation task recognition, not disease diagnosis"},out/"stroke_rehab_activity_model.joblib")
    print(json.dumps({k:result[k] for k in ["raw_samples","windows","participants","task_classes",
      "metrics_subject_weighted_oof","dummy_most_frequent_baseline","participant_cluster_bootstrap_95ci"]},indent=2))
if __name__=="__main__":main()
