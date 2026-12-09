#!/usr/bin/env python3
"""Train honest subject-held-out baselines on the two UCI Parkinson's voice datasets.

- Oxford classification: 195 voice recordings from 31 people; patient ID is parsed from
  the recording name. Primary endpoint is Parkinson/control status.
- Telemonitoring: 5,875 repeated home voice recordings from 42 people already diagnosed
  with early PD. Targets are clinician motor_UPDRS and total_UPDRS scores; this is regression,
  NOT a healthy-vs-PD classifier.

All splits are grouped by subject. Never split recording rows randomly.
"""
from __future__ import annotations
import argparse, json, re, warnings
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from sklearn.base import clone
from sklearn.compose import make_column_transformer
from sklearn.dummy import DummyClassifier, DummyRegressor
from sklearn.ensemble import RandomForestClassifier, ExtraTreesClassifier, RandomForestRegressor, ExtraTreesRegressor, HistGradientBoostingRegressor
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression, Ridge
from sklearn.metrics import (accuracy_score, balanced_accuracy_score, f1_score, precision_score,
    recall_score, roc_auc_score, average_precision_score, confusion_matrix, classification_report,
    mean_absolute_error, mean_squared_error, r2_score, RocCurveDisplay, ConfusionMatrixDisplay)
from sklearn.model_selection import StratifiedGroupKFold, GroupKFold, cross_validate
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler, LabelEncoder
from sklearn.svm import SVC
from sklearn.inspection import permutation_importance
import joblib

SEED = 42

def _subject_bootstrap_binary(y, pred, prob, groups, repeats=1000, seed=SEED):
    y=np.asarray(y); pred=np.asarray(pred); prob=np.asarray(prob); groups=np.asarray(groups).astype(str)
    unique=np.unique(groups); by_group={g:np.flatnonzero(groups==g) for g in unique}
    group_label={}
    for g,idx in by_group.items():
        labels=np.unique(y[idx])
        if len(labels)!=1: raise ValueError("A subject has multiple diagnosis labels")
        group_label[g]=int(labels[0])
    class_groups={c:[g for g in unique if group_label[g]==c] for c in np.unique(y)}
    rng=np.random.default_rng(seed); stats={"roc_auc":[],"balanced_accuracy":[],"macro_f1":[]}
    for _ in range(repeats):
        sampled=[]
        for gs in class_groups.values():
            sampled.extend(rng.choice(gs,size=len(gs),replace=True).tolist())
        ix=np.concatenate([by_group[g] for g in sampled])
        stats["roc_auc"].append(roc_auc_score(y[ix],prob[ix]))
        stats["balanced_accuracy"].append(balanced_accuracy_score(y[ix],pred[ix]))
        stats["macro_f1"].append(f1_score(y[ix],pred[ix],average="macro",zero_division=0))
    return {k:[float(np.percentile(v,2.5)),float(np.percentile(v,97.5))] for k,v in stats.items()}

def _subject_bootstrap_regression(y, pred, groups, repeats=1000, seed=SEED):
    y=np.asarray(y); pred=np.asarray(pred); groups=np.asarray(groups).astype(str)
    unique=np.unique(groups); by_group={g:np.flatnonzero(groups==g) for g in unique}
    rng=np.random.default_rng(seed); stats={"mae":[],"rmse":[],"r2":[]}
    for _ in range(repeats):
        sampled=rng.choice(unique,size=len(unique),replace=True)
        ix=np.concatenate([by_group[g] for g in sampled])
        stats["mae"].append(mean_absolute_error(y[ix],pred[ix]))
        stats["rmse"].append(mean_squared_error(y[ix],pred[ix])**0.5)
        if np.std(y[ix])>0: stats["r2"].append(r2_score(y[ix],pred[ix]))
    return {k:[float(np.percentile(v,2.5)),float(np.percentile(v,97.5))] for k,v in stats.items() if v}

def train_classification(data_dir: Path, out: Path):
    path=data_dir/"uci_parkinsons_classification.csv"
    df=pd.read_csv(path)
    if not {"name","status"}.issubset(df.columns): raise ValueError(f"Unexpected UCI classification schema: {df.columns.tolist()}")
    extracted=df["name"].astype(str).str.extract(r"_(S\d+)_",expand=False)
    if extracted.isna().any(): raise ValueError("Could not parse participant IDs from UCI recording names")
    groups=extracted.astype(str)
    y=df["status"].astype(int).to_numpy()
    if set(np.unique(y))!={0,1}: raise ValueError("Expected binary UCI status coding 0/1")
    label_counts=pd.DataFrame({"group":groups,"label":y}).drop_duplicates()["label"].value_counts().to_dict()
    if len(label_counts)!=2: raise ValueError("Expected both healthy and PD participants")
    excluded={"name","status"}
    features=[c for c in df.columns if c not in excluded]
    X=df[features].apply(pd.to_numeric,errors="coerce").replace([np.inf,-np.inf],np.nan)
    outer=StratifiedGroupKFold(n_splits=4,shuffle=True,random_state=SEED)
    train_ix,test_ix=next(outer.split(X,y,groups))
    Xtr,Xte=X.iloc[train_ix],X.iloc[test_ix]; ytr,yte=y[train_ix],y[test_ix]
    gtr,gte=groups.iloc[train_ix].to_numpy(),groups.iloc[test_ix].to_numpy()
    if set(gtr)&set(gte): raise RuntimeError("Subject leakage in outer split")
    if set(np.unique(yte))!={0,1}: raise ValueError("Holdout fold lacks one class; revise group split")
    min_groups=min(pd.DataFrame({"g":gtr,"y":ytr}).drop_duplicates()["y"].value_counts())
    cv=StratifiedGroupKFold(n_splits=min(3,int(min_groups)),shuffle=True,random_state=SEED)
    candidates={
      "logistic_regression":make_pipeline(SimpleImputer(strategy="median"),StandardScaler(),
           LogisticRegression(max_iter=5000,class_weight="balanced",random_state=SEED)),
      "random_forest":make_pipeline(SimpleImputer(strategy="median"),
           RandomForestClassifier(n_estimators=500,class_weight="balanced",random_state=SEED,n_jobs=-1)),
      "extra_trees":make_pipeline(SimpleImputer(strategy="median"),
           ExtraTreesClassifier(n_estimators=500,class_weight="balanced",random_state=SEED,n_jobs=-1)),
      "rbf_svm":make_pipeline(SimpleImputer(strategy="median"),StandardScaler(),
           SVC(C=1.0,kernel="rbf",probability=True,class_weight="balanced",random_state=SEED))
    }
    cv_table={}
    for name,model in candidates.items():
        scores=cross_validate(model,Xtr,ytr,groups=gtr,cv=cv,
            scoring=["roc_auc","balanced_accuracy","f1"],n_jobs=-1,error_score="raise")
        cv_table[name]={k:float(np.mean(scores["test_"+k])) for k in ["roc_auc","balanced_accuracy","f1"]}
    selected=max(cv_table,key=lambda n:cv_table[n]["roc_auc"])
    model=candidates[selected].fit(Xtr,ytr)
    prob=model.predict_proba(Xte)[:,1]; pred=model.predict(Xte)
    dummy=DummyClassifier(strategy="prior").fit(Xtr,ytr)
    dummy_prob=dummy.predict_proba(Xte)[:,1]; dummy_pred=dummy.predict(Xte)
    metrics={
      "selected_model":selected,"cv_train_only":cv_table,
      "heldout":{"accuracy":float(accuracy_score(yte,pred)),
        "balanced_accuracy":float(balanced_accuracy_score(yte,pred)),
        "precision":float(precision_score(yte,pred,zero_division=0)),
        "sensitivity_recall":float(recall_score(yte,pred,zero_division=0)),
        "specificity":float(recall_score(1-yte,1-pred,zero_division=0)),
        "f1":float(f1_score(yte,pred,zero_division=0)),
        "roc_auc":float(roc_auc_score(yte,prob)),
        "average_precision":float(average_precision_score(yte,prob)),
        "subject_cluster_bootstrap_95ci":_subject_bootstrap_binary(yte,pred,prob,gte)},
      "dummy_prior_baseline":{"accuracy":float(accuracy_score(yte,dummy_pred)),
        "balanced_accuracy":float(balanced_accuracy_score(yte,dummy_pred)),
        "roc_auc":float(roc_auc_score(yte,dummy_prob))},
      "n_recordings":int(len(df)),"n_subjects":int(groups.nunique()),
      "subject_counts_by_label":{str(k):int(v) for k,v in label_counts.items()},
      "train_subjects":int(len(np.unique(gtr))),"test_subjects":int(len(np.unique(gte))),
      "train_recordings":int(len(train_ix)),"test_recordings":int(len(test_ix)),
      "features":features,"target":"status (0 healthy, 1 Parkinson's disease)",
      "split":"StratifiedGroupKFold by subject; first fold held out; model selected using grouped CV within training subjects",
      "limitations":"31 subjects only; internal held-out subject evaluation; voice feature dataset; not clinical validation"
    }
    out.mkdir(parents=True,exist_ok=True)
    joblib.dump({"model":model,"features":features},out/"uci_pd_voice_classifier.joblib")
    (out/"classification_results.json").write_text(json.dumps(metrics,indent=2))
    fig,ax=plt.subplots(figsize=(5,4)); ConfusionMatrixDisplay.from_predictions(yte,pred,display_labels=["Healthy","PD"],ax=ax)
    ax.set_title(f"UCI PD voice — subject holdout ({selected})"); fig.tight_layout()
    fig.savefig(out/"classification_confusion_matrix.png",dpi=160); plt.close(fig)
    fig,ax=plt.subplots(figsize=(5,4)); RocCurveDisplay.from_predictions(yte,prob,ax=ax)
    ax.set_title("UCI PD voice — subject-held-out ROC"); fig.tight_layout()
    fig.savefig(out/"classification_roc.png",dpi=160); plt.close(fig)
    return metrics

def train_regression(data_dir: Path, out: Path):
    path=data_dir/"uci_parkinsons_telemonitoring.csv"
    df=pd.read_csv(path)
    required={"subject#","motor_UPDRS","total_UPDRS"}
    if not required.issubset(df.columns): raise ValueError(f"Unexpected UCI telemonitoring schema: {df.columns.tolist()}")
    groups=df["subject#"].astype(str).to_numpy()
    voice_features=[c for c in df.columns if c not in {"subject#","age","sex","test_time","motor_UPDRS","total_UPDRS"}]
    X=df[voice_features].apply(pd.to_numeric,errors="coerce").replace([np.inf,-np.inf],np.nan)
    split=__import__("sklearn.model_selection",fromlist=["GroupShuffleSplit"]).GroupShuffleSplit(n_splits=1,test_size=.25,random_state=SEED)
    train_ix,test_ix=next(split.split(X,groups=groups))
    gtr,gte=groups[train_ix],groups[test_ix]
    if set(gtr)&set(gte): raise RuntimeError("Subject leakage in telemonitoring split")
    cv=GroupKFold(n_splits=5)
    candidates={
      "ridge":make_pipeline(SimpleImputer(strategy="median"),StandardScaler(),Ridge(alpha=10.0)),
      "random_forest":make_pipeline(SimpleImputer(strategy="median"),RandomForestRegressor(n_estimators=400,min_samples_leaf=2,random_state=SEED,n_jobs=-1)),
      "extra_trees":make_pipeline(SimpleImputer(strategy="median"),ExtraTreesRegressor(n_estimators=400,min_samples_leaf=2,random_state=SEED,n_jobs=-1)),
      "hist_gradient_boosting":make_pipeline(SimpleImputer(strategy="median"),HistGradientBoostingRegressor(max_iter=200,l2_regularization=1.0,random_state=SEED))
    }
    out.mkdir(parents=True,exist_ok=True)
    all_results={}
    for target in ["motor_UPDRS","total_UPDRS"]:
        y=df[target].astype(float).to_numpy(); ytr,yte=y[train_ix],y[test_ix]
        cv_table={}
        for name,model in candidates.items():
            scores=cross_validate(model,X.iloc[train_ix],ytr,groups=gtr,cv=cv,
                scoring=["neg_root_mean_squared_error","neg_mean_absolute_error","r2"],n_jobs=-1,error_score="raise")
            cv_table[name]={
              "rmse_mean":float(-np.mean(scores["test_neg_root_mean_squared_error"])),
              "rmse_std":float(np.std(-scores["test_neg_root_mean_squared_error"])),
              "mae_mean":float(-np.mean(scores["test_neg_mean_absolute_error"])),
              "r2_mean":float(np.mean(scores["test_r2"]))
            }
        selected=min(cv_table,key=lambda n:cv_table[n]["rmse_mean"])
        model=candidates[selected].fit(X.iloc[train_ix],ytr)
        pred=model.predict(X.iloc[test_ix])
        baseline=DummyRegressor(strategy="mean").fit(X.iloc[train_ix],ytr)
        bpred=baseline.predict(X.iloc[test_ix])
        heldout={
          "mae":float(mean_absolute_error(yte,pred)),
          "rmse":float(mean_squared_error(yte,pred)**0.5),
          "r2":float(r2_score(yte,pred)),
          "subject_cluster_bootstrap_95ci":_subject_bootstrap_regression(yte,pred,gte)
        }
        all_results[target]={
          "selected_model":selected,"cv_train_only":cv_table,"heldout":heldout,
          "mean_baseline":{"mae":float(mean_absolute_error(yte,bpred)),
                           "rmse":float(mean_squared_error(yte,bpred)**0.5),
                           "r2":float(r2_score(yte,bpred))},
          "target_definition":"clinician UPDRS score linearly interpolated between visits per UCI data description"
        }
        joblib.dump({"model":model,"features":voice_features,"target":target},out/f"uci_pd_{target}.joblib")
        fig,ax=plt.subplots(figsize=(5,5)); ax.scatter(yte,pred,alpha=.65)
        lo=float(min(np.min(yte),np.min(pred))); hi=float(max(np.max(yte),np.max(pred)))
        ax.plot([lo,hi],[lo,hi],"--",label="Ideal")
        ax.set_xlabel("Observed UPDRS"); ax.set_ylabel("Predicted UPDRS")
        ax.set_title(f"{target}: held-out subjects ({selected})"); ax.legend()
        fig.tight_layout(); fig.savefig(out/f"{target}_prediction.png",dpi=160); plt.close(fig)
        all_results[target]["n_test_subjects"]=int(len(np.unique(gte)))
    report={
      "n_recordings":int(len(df)),"n_subjects":int(len(np.unique(groups))),
      "train_subjects":int(len(np.unique(gtr))),"test_subjects":int(len(np.unique(gte))),
      "features":voice_features,"split":"GroupShuffleSplit by subject; CV is GroupKFold on training subjects",
      "primary_inputs":"16 voice-derived features only; age, sex, test_time and subject ID excluded",
      "disease_scope":"All participants in this telemonitoring cohort have early-stage Parkinson's disease; this is symptom severity regression, not PD diagnosis.",
      "limitations":"42 subjects; internally held-out subject evaluation; target scores are interpolated; no external cohort validation",
      "targets":all_results
    }
    (out/"telemonitoring_regression_results.json").write_text(json.dumps(report,indent=2))
    return report

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--data-dir",default="data/public"); p.add_argument("--output",default="outputs/uci_parkinsons")
    a=p.parse_args(); data=Path(a.data_dir); out=Path(a.output)
    classification=train_classification(data,out/"classification")
    regression=train_regression(data,out/"regression")
    report={"dataset":"UCI Parkinson's voice + telemonitoring datasets",
        "classification":classification,"progression_regression":regression,
        "integrity":"real UCI source datasets; subject-level holdout; no random recording-row split"}
    (out/"combined_results.json").write_text(json.dumps(report,indent=2))
    lines=["# Real UCI Parkinson's dataset experiments","",
      "## Oxford voice classification (31 subjects; 195 recordings)",
      f"Selected model: **{classification['selected_model']}**",
      f"Subject-held-out ROC-AUC: **{classification['heldout']['roc_auc']:.3f}**",
      f"Balanced accuracy: **{classification['heldout']['balanced_accuracy']:.3f}**",
      f"F1: **{classification['heldout']['f1']:.3f}**",
      f"Subject-bootstrap 95% CI for AUC: {classification['heldout']['subject_cluster_bootstrap_95ci']['roc_auc']}",
      "", "## Telemonitoring UPDRS regression (42 subjects; 5,875 voice recordings)"]
    for target,m in regression["targets"].items():
        lines += [f"### {target}",f"Selected model: **{m['selected_model']}**",
          f"Subject-held-out MAE: **{m['heldout']['mae']:.3f}**",
          f"Subject-held-out RMSE: **{m['heldout']['rmse']:.3f}**",
          f"Subject-held-out R²: **{m['heldout']['r2']:.3f}**",""]
    lines += ["These are internal subject-held-out results on the named public datasets, not clinical validation.",
              "The telemonitoring cohort includes PD participants only; it is not a healthy-vs-PD classifier."]
    (out/"SUMMARY.md").write_text("\n".join(lines))
    print(json.dumps({"classification":classification["heldout"],
      "classification_model":classification["selected_model"],
      "regression":{k:v["heldout"] for k,v in regression["targets"].items()},
      "regression_models":{k:v["selected_model"] for k,v in regression["targets"].items()}},indent=2))

if __name__=="__main__": main()
