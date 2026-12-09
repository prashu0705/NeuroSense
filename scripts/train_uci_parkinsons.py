#!/usr/bin/env python3
"""Run reproducible experiments on the two original UCI Parkinson voice datasets.

Classification unit: one participant. Multiple recordings are median-aggregated per
participant before modeling. Nested stratified CV selects among models inside each
training fold; all participants receive one out-of-fold prediction.

Telemonitoring unit: repeated recordings, but GroupShuffleSplit / GroupKFold ensure
participants never cross partitions. Its targets are UPDRS severity scores; all
participants already have Parkinson's disease, so this is regression, not diagnosis.
"""
from __future__ import annotations
import argparse, json, platform
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from sklearn.dummy import DummyClassifier, DummyRegressor
from sklearn.ensemble import RandomForestClassifier, ExtraTreesClassifier, RandomForestRegressor, ExtraTreesRegressor, HistGradientBoostingRegressor
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression, Ridge
from sklearn.metrics import (accuracy_score, balanced_accuracy_score, f1_score, precision_score,
    recall_score, roc_auc_score, average_precision_score, confusion_matrix, classification_report,
    mean_absolute_error, mean_squared_error, r2_score, RocCurveDisplay, ConfusionMatrixDisplay)
from sklearn.model_selection import StratifiedKFold, GroupShuffleSplit, GroupKFold, cross_validate
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
import joblib

SEED=42

def _bootstrap_binary(y, pred, prob, repeats=3000, seed=SEED):
    y=np.asarray(y); pred=np.asarray(pred); prob=np.asarray(prob)
    groups={c:np.flatnonzero(y==c) for c in np.unique(y)}
    if len(groups)!=2: raise ValueError("Binary bootstrap requires two classes")
    rng=np.random.default_rng(seed)
    scores={"roc_auc":[],"balanced_accuracy":[],"macro_f1":[],"sensitivity":[],"specificity":[]}
    for _ in range(repeats):
        ix=np.concatenate([rng.choice(g,size=len(g),replace=True) for g in groups.values()])
        yt,yp,pp=y[ix],pred[ix],prob[ix]
        if len(np.unique(yt))<2: continue
        scores["roc_auc"].append(roc_auc_score(yt,pp))
        scores["balanced_accuracy"].append(balanced_accuracy_score(yt,yp))
        scores["macro_f1"].append(f1_score(yt,yp,average="macro",zero_division=0))
        scores["sensitivity"].append(recall_score(yt,yp,zero_division=0))
        scores["specificity"].append(recall_score(1-yt,1-yp,zero_division=0))
    return {k:[float(np.percentile(v,2.5)),float(np.percentile(v,97.5))]
            for k,v in scores.items() if v}

def _bootstrap_regression(y, pred, groups, repeats=1500, seed=SEED):
    y=np.asarray(y); pred=np.asarray(pred); groups=np.asarray(groups).astype(str)
    unique=np.unique(groups); idx={g:np.flatnonzero(groups==g) for g in unique}
    rng=np.random.default_rng(seed); values={"mae":[],"rmse":[],"r2":[]}
    for _ in range(repeats):
        sampled=rng.choice(unique,size=len(unique),replace=True)
        ix=np.concatenate([idx[g] for g in sampled])
        values["mae"].append(mean_absolute_error(y[ix],pred[ix]))
        values["rmse"].append(mean_squared_error(y[ix],pred[ix])**0.5)
        if np.std(y[ix])>0: values["r2"].append(r2_score(y[ix],pred[ix]))
    return {k:[float(np.percentile(v,2.5)),float(np.percentile(v,97.5))]
            for k,v in values.items() if v}

def _classifier_candidates(seed):
    return {
      "logistic_regression":make_pipeline(SimpleImputer(strategy="median"),StandardScaler(),
        LogisticRegression(max_iter=5000,class_weight="balanced",random_state=seed)),
      "random_forest":make_pipeline(SimpleImputer(strategy="median"),
        RandomForestClassifier(n_estimators=500,class_weight="balanced",random_state=seed,n_jobs=-1)),
      "extra_trees":make_pipeline(SimpleImputer(strategy="median"),
        ExtraTreesClassifier(n_estimators=500,class_weight="balanced",random_state=seed,n_jobs=-1)),
      "rbf_svm":make_pipeline(SimpleImputer(strategy="median"),StandardScaler(),
        __import__("sklearn.svm",fromlist=["SVC"]).SVC(C=1.0,kernel="rbf",probability=True,
          class_weight="balanced",random_state=seed))
    }

def train_classification(data_dir:Path,out:Path):
    path=data_dir/"uci_parkinsons_classification.csv"
    df=pd.read_csv(path)
    if not {"name","status"}.issubset(df.columns):
        raise ValueError(f"Unexpected UCI classification schema: {df.columns.tolist()}")
    subject=df["name"].astype(str).str.extract(r"_(S\d+)_",expand=False)
    if subject.isna().any(): raise ValueError("Unable to parse participant codes from the name column")
    numeric=[c for c in df.columns if c not in {"name","status"}]
    df[numeric]=df[numeric].apply(pd.to_numeric,errors="coerce")
    per_subject=df.assign(participant_id=subject).groupby("participant_id",as_index=False).agg(
        {**{c:"median" for c in numeric},"status":"first"})
    label_counts=per_subject["status"].astype(int).value_counts().to_dict()
    if per_subject.groupby("participant_id")["status"].nunique().max()!=1:
        raise ValueError("A participant has conflicting status labels")
    X=per_subject[numeric].replace([np.inf,-np.inf],np.nan)
    y=per_subject["status"].astype(int).to_numpy()
    if set(np.unique(y))!={0,1}: raise ValueError("Expected binary status values 0 and 1")
    min_count=int(pd.Series(y).value_counts().min())
    outer=StratifiedKFold(n_splits=min(4,min_count),shuffle=True,random_state=SEED)
    oof_prob=np.full(len(y),np.nan); oof_pred=np.full(len(y),-1,dtype=int)
    fold_results=[]; selected_counts={}
    for fold,(train_ix,test_ix) in enumerate(outer.split(X,y),start=1):
        Xtr,Xte=X.iloc[train_ix],X.iloc[test_ix]; ytr,yte=y[train_ix],y[test_ix]
        inner_n=min(3,int(pd.Series(ytr).value_counts().min()))
        if inner_n<2: raise ValueError("Too few participants per class for inner CV")
        inner=StratifiedKFold(n_splits=inner_n,shuffle=True,random_state=SEED+fold)
        candidates=_classifier_candidates(SEED+fold)
        cv_scores={}
        for name,model in candidates.items():
            scores=cross_validate(model,Xtr,ytr,cv=inner,scoring=["roc_auc","balanced_accuracy","f1"],
                                  n_jobs=-1,error_score="raise")
            cv_scores[name]={k:float(np.mean(scores["test_"+k]))
                             for k in ["roc_auc","balanced_accuracy","f1"]}
        selected=max(cv_scores,key=lambda k:(cv_scores[k]["roc_auc"],cv_scores[k]["balanced_accuracy"]))
        model=candidates[selected].fit(Xtr,ytr)
        probs=model.predict_proba(Xte)[:,1]
        preds=(probs>=0.5).astype(int)
        oof_prob[test_ix]=probs; oof_pred[test_ix]=preds
        selected_counts[selected]=selected_counts.get(selected,0)+1
        fold_results.append({"fold":fold,"train_participants":len(train_ix),
            "test_participants":len(test_ix),"selected_model":selected,
            "inner_cv":cv_scores})
    if np.isnan(oof_prob).any() or np.any(oof_pred<0):
        raise RuntimeError("Not every participant received an out-of-fold prediction")
    metrics={
      "evaluation":"Nested stratified participant-level cross-validation; one median feature row per participant",
      "primary_estimate":"Out-of-fold predictions pooled across all participants; each participant is held out exactly once",
      "n_recordings":int(len(df)),"n_participants":int(len(per_subject)),
      "file_subject_ids":sorted(per_subject["participant_id"].astype(str).unique().tolist()),
      "file_participant_class_counts":{"healthy_0":int(label_counts.get(0,0)),"parkinsons_1":int(label_counts.get(1,0))},
      "uci_metadata_note":"UCI describes 31 participants (23 PD/8 controls), but the distributed CSV's name field parses to 32 IDs (verify provenance; file label counts 24 PD/8 controls). The discrepancy is explicitly retained rather than silently dropping a subject.",
      "selected_models_by_outer_fold":selected_counts,"folds":fold_results,
      "out_of_fold":{
        "accuracy":float(accuracy_score(y,oof_pred)),
        "balanced_accuracy":float(balanced_accuracy_score(y,oof_pred)),
        "precision":float(precision_score(y,oof_pred,zero_division=0)),
        "sensitivity":float(recall_score(y,oof_pred,zero_division=0)),
        "specificity":float(recall_score(1-y,1-oof_pred,zero_division=0)),
        "macro_f1":float(f1_score(y,oof_pred,average="macro",zero_division=0)),
        "roc_auc":float(roc_auc_score(y,oof_prob)),
        "average_precision":float(average_precision_score(y,oof_prob)),
        "participant_bootstrap_95ci":_bootstrap_binary(y,oof_pred,oof_prob)
      },
      "limitation":"Small voice-only cohort with repeated recordings; evaluation is participant-level internal CV, not external or prospective clinical validation."
    }
    # Fit final deployable research model after nested CV. Model choice by most frequent inner-CV selection.
    final_name=max(selected_counts,key=lambda k:(selected_counts[k],k))
    final_model=_classifier_candidates(SEED)[final_name].fit(X,y)
    out.mkdir(parents=True,exist_ok=True)
    joblib.dump({"model":final_model,"features":numeric,"aggregation":"participant median",
                 "target":"status","classes":["healthy","parkinsons"]},
                out/"uci_pd_voice_classifier.joblib")
    (out/"classification_results.json").write_text(json.dumps(metrics,indent=2))
    pd.DataFrame({"participant_id":per_subject["participant_id"],"true_status":y,
                  "oof_probability_pd":oof_prob,"oof_prediction":oof_pred}).to_csv(out/"classification_oof_predictions.csv",index=False)
    fig,ax=plt.subplots(figsize=(5,4)); ConfusionMatrixDisplay.from_predictions(
        y,oof_pred,display_labels=["Healthy","PD"],ax=ax)
    ax.set_title("UCI PD voice — participant-level nested CV"); fig.tight_layout()
    fig.savefig(out/"classification_confusion_matrix.png",dpi=160); plt.close(fig)
    fig,ax=plt.subplots(figsize=(5,4)); RocCurveDisplay.from_predictions(y,oof_prob,ax=ax)
    ax.set_title("UCI PD voice — participant-level OOF ROC"); fig.tight_layout()
    fig.savefig(out/"classification_roc.png",dpi=160); plt.close(fig)
    return metrics

def train_regression(data_dir:Path,out:Path):
    df=pd.read_csv(data_dir/"uci_parkinsons_telemonitoring.csv")
    required={"subject#","motor_UPDRS","total_UPDRS"}
    if not required.issubset(df.columns): raise ValueError(f"Unexpected telemonitoring schema: {df.columns.tolist()}")
    groups=df["subject#"].astype(str).to_numpy()
    features=[c for c in df.columns if c not in {"subject#","age","sex","test_time","motor_UPDRS","total_UPDRS"}]
    X=df[features].apply(pd.to_numeric,errors="coerce").replace([np.inf,-np.inf],np.nan)
    tr,te=next(GroupShuffleSplit(n_splits=1,test_size=.25,random_state=SEED).split(X,groups=groups))
    gtr,gte=groups[tr],groups[te]
    cv=GroupKFold(n_splits=5)
    candidates={
      "ridge":make_pipeline(SimpleImputer(strategy="median"),StandardScaler(),Ridge(alpha=10.0)),
      "random_forest":make_pipeline(SimpleImputer(strategy="median"),RandomForestRegressor(
        n_estimators=400,min_samples_leaf=2,random_state=SEED,n_jobs=-1)),
      "extra_trees":make_pipeline(SimpleImputer(strategy="median"),ExtraTreesRegressor(
        n_estimators=400,min_samples_leaf=2,random_state=SEED,n_jobs=-1)),
      "hist_gradient_boosting":make_pipeline(SimpleImputer(strategy="median"),
        HistGradientBoostingRegressor(max_iter=200,l2_regularization=1.0,random_state=SEED))
    }
    out.mkdir(parents=True,exist_ok=True)
    all_results={}
    for target in ["motor_UPDRS","total_UPDRS"]:
        y=df[target].astype(float).to_numpy(); ytr,yte=y[tr],y[te]
        cv_table={}
        for name,model in candidates.items():
            scores=cross_validate(model,X.iloc[tr],ytr,groups=gtr,cv=cv,
              scoring=["neg_root_mean_squared_error","neg_mean_absolute_error","r2"],
              n_jobs=-1,error_score="raise")
            cv_table[name]={"rmse_mean":float(-np.mean(scores["test_neg_root_mean_squared_error"])),
              "rmse_std":float(np.std(-scores["test_neg_root_mean_squared_error"])),
              "mae_mean":float(-np.mean(scores["test_neg_mean_absolute_error"])),
              "r2_mean":float(np.mean(scores["test_r2"]))}
        selected=min(cv_table,key=lambda n:cv_table[n]["rmse_mean"])
        model=candidates[selected].fit(X.iloc[tr],ytr); pred=model.predict(X.iloc[te])
        baseline=DummyRegressor(strategy="mean").fit(X.iloc[tr],ytr); bpred=baseline.predict(X.iloc[te])
        heldout={"mae":float(mean_absolute_error(yte,pred)),
          "rmse":float(mean_squared_error(yte,pred)**0.5),"r2":float(r2_score(yte,pred)),
          "subject_cluster_bootstrap_95ci":_bootstrap_regression(yte,pred,gte)}
        all_results[target]={"selected_model":selected,"cv_train_only":cv_table,"heldout":heldout,
          "mean_baseline":{"mae":float(mean_absolute_error(yte,bpred)),
            "rmse":float(mean_squared_error(yte,bpred)**0.5),"r2":float(r2_score(yte,bpred))},
          "target_definition":"UPDRS scores linearly interpolated between clinical visits in UCI dataset"}
        joblib.dump({"model":model,"features":features,"target":target},out/f"uci_pd_{target}.joblib")
        fig,ax=plt.subplots(figsize=(5,5)); ax.scatter(yte,pred,alpha=.65)
        lo=float(min(yte.min(),pred.min())); hi=float(max(yte.max(),pred.max()))
        ax.plot([lo,hi],[lo,hi],"--",label="Ideal")
        ax.set_xlabel("Observed UPDRS"); ax.set_ylabel("Predicted UPDRS")
        ax.set_title(f"{target}: held-out subjects ({selected})"); ax.legend()
        fig.tight_layout(); fig.savefig(out/f"{target}_prediction.png",dpi=160); plt.close(fig)
        all_results[target]["n_test_subjects"]=int(len(np.unique(gte)))
    report={"n_recordings":int(len(df)),"n_subjects":int(len(np.unique(groups))),
      "train_subjects":int(len(np.unique(gtr))),"test_subjects":int(len(np.unique(gte))),
      "features":features,"split":"GroupShuffleSplit by subject; GroupKFold within training subjects",
      "primary_inputs":"16 voice-derived features; age, sex, test_time and subject ID excluded",
      "disease_scope":"All participants have early-stage PD; this is UPDRS symptom-severity regression, not diagnosis.",
      "limitations":"42 subjects; held-out subject evaluation; interpolated target scores; no external cohort validation",
      "targets":all_results}
    (out/"telemonitoring_regression_results.json").write_text(json.dumps(report,indent=2))
    return report

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--data-dir",default="data/public"); p.add_argument("--output",default="outputs/uci_parkinsons")
    args=p.parse_args()
    data,out=Path(args.data_dir),Path(args.output)
    classification=train_classification(data,out/"classification")
    regression=train_regression(data,out/"regression")
    report={"dataset":"UCI Parkinson's voice and telemonitoring datasets",
      "classification":classification,"progression_regression":regression,
      "integrity":"real public source tables; classification aggregated to one row per participant; telemonitoring split by subject"}
    (out/"combined_results.json").write_text(json.dumps(report,indent=2))
    lines=["# Real UCI Parkinson's dataset experiments",
      "", "## Oxford voice classification — participant-level nested CV",
      f"- Participants used: {classification['n_participants']} (CSV IDs; see metadata discrepancy)",
      f"- Recordings: {classification['n_recordings']}",
      f"- ROC-AUC: **{classification['out_of_fold']['roc_auc']:.3f}**",
      f"- Balanced accuracy: **{classification['out_of_fold']['balanced_accuracy']:.3f}**",
      f"- Sensitivity: **{classification['out_of_fold']['sensitivity']:.3f}**",
      f"- Specificity: **{classification['out_of_fold']['specificity']:.3f}**",
      f"- Participant-bootstrap 95% AUC CI: {classification['out_of_fold']['participant_bootstrap_95ci']['roc_auc']}",
      "", "## Telemonitoring UPDRS regression — held-out participants"]
    for target,m in regression["targets"].items():
        lines += [f"### {target}",f"- Selected model: {m['selected_model']}",
          f"- MAE: **{m['heldout']['mae']:.3f}**; RMSE: **{m['heldout']['rmse']:.3f}**; R²: **{m['heldout']['r2']:.3f}**",
          f"- Mean-baseline MAE: {m['mean_baseline']['mae']:.3f}; RMSE: {m['mean_baseline']['rmse']:.3f}",""]
    lines += ["The telemonitoring regression cohort contains PD participants only; it is not a PD/control classifier.",
      "Results are internal cross-validation / held-out subject estimates, not external or prospective clinical validation."]
    (out/"SUMMARY.md").write_text("\n".join(lines))
    print(json.dumps({"classification":classification["out_of_fold"],
      "regression":{k:v["heldout"] for k,v in regression["targets"].items()}},indent=2))
if __name__=="__main__": main()
