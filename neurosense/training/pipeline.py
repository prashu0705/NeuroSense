from pathlib import Path
import json, platform
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from sklearn.impute import SimpleImputer
from sklearn.preprocessing import StandardScaler, LabelEncoder
from sklearn.pipeline import make_pipeline
from sklearn.ensemble import RandomForestClassifier, ExtraTreesClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.svm import SVC
from sklearn.model_selection import StratifiedGroupKFold, cross_validate
from sklearn.metrics import (accuracy_score, balanced_accuracy_score, f1_score, precision_score,
    recall_score, roc_auc_score, average_precision_score, confusion_matrix, RocCurveDisplay,
    PrecisionRecallDisplay, brier_score_loss)
from sklearn.inspection import permutation_importance
import joblib

def run_experiment(df, features, target, group, output, seed=42):
    out = Path(output); out.mkdir(parents=True, exist_ok=True)
    X = df[features].replace([np.inf, -np.inf], np.nan)
    encoder = LabelEncoder(); y = encoder.fit_transform(df[target].astype(str))
    groups = df[group].astype(str)
    group_labels = df[[group, target]].drop_duplicates()
    if group_labels[group].duplicated().any():
        raise ValueError("Each participant must have one target label for this experiment")
    counts = group_labels[target].value_counts()
    if groups.nunique() < 10 or len(encoder.classes_) < 2 or counts.min() < 5:
        raise ValueError("Need >=10 participants, >=2 classes and >=5 participants per class")
    outer = StratifiedGroupKFold(n_splits=5, shuffle=True, random_state=seed)
    train_idx, test_idx = next(outer.split(X, y, groups))
    Xtr, Xte = X.iloc[train_idx], X.iloc[test_idx]
    ytr, yte = y[train_idx], y[test_idx]
    gtr, gte = groups.iloc[train_idx], groups.iloc[test_idx]
    if set(gtr) & set(gte):
        raise RuntimeError("Participant leakage detected")
    if len(np.unique(yte)) != len(encoder.classes_) or len(np.unique(ytr)) != len(encoder.classes_):
        raise ValueError("Stratified group split did not retain every class; review cohort/group label balance")
    train_group_labels = df.iloc[train_idx][[group, target]].drop_duplicates()
    min_train_class = int(train_group_labels[target].value_counts().min())
    folds = min(5, min_train_class)
    if folds < 2:
        raise ValueError("Insufficient participants per class for grouped CV")
    cv = StratifiedGroupKFold(n_splits=folds, shuffle=True, random_state=seed)
    models = {
        "logistic": LogisticRegression(max_iter=3000, class_weight="balanced"),
        "random_forest": RandomForestClassifier(n_estimators=300, class_weight="balanced", random_state=seed),
        "extra_trees": ExtraTreesClassifier(n_estimators=300, class_weight="balanced", random_state=seed),
        "rbf_svm": SVC(probability=True, class_weight="balanced", random_state=seed),
    }
    scores = {}
    for name, estimator in models.items():
        pipe = make_pipeline(SimpleImputer(strategy="median"), StandardScaler(), estimator)
        cv_result = cross_validate(pipe, Xtr, ytr, groups=gtr, cv=cv,
            scoring=["balanced_accuracy", "f1_macro"], n_jobs=-1, error_score="raise")
        pipe.fit(Xtr, ytr)
        pred, prob = pipe.predict(Xte), pipe.predict_proba(Xte)
        metrics = {
            "accuracy": float(accuracy_score(yte, pred)),
            "balanced_accuracy": float(balanced_accuracy_score(yte, pred)),
            "macro_f1": float(f1_score(yte, pred, average="macro", zero_division=0)),
            "macro_precision": float(precision_score(yte, pred, average="macro", zero_division=0)),
            "macro_recall": float(recall_score(yte, pred, average="macro", zero_division=0)),
            "cv_balanced_accuracy_mean": float(cv_result["test_balanced_accuracy"].mean()),
            "cv_balanced_accuracy_std": float(cv_result["test_balanced_accuracy"].std()),
            "train_participants": int(gtr.nunique()), "test_participants": int(gte.nunique()),
        }
        if len(encoder.classes_) == 2:
            metrics["roc_auc"] = float(roc_auc_score(yte, prob[:, 1]))
            metrics["average_precision"] = float(average_precision_score(yte, prob[:, 1]))
            metrics["brier_score"] = float(brier_score_loss(yte, prob[:, 1]))
        scores[name] = metrics
        joblib.dump({"pipeline": pipe, "label_encoder": encoder, "features": features},
                    out / f"{name}.joblib")
        cm = confusion_matrix(yte, pred)
        fig, ax = plt.subplots(figsize=(5, 4)); ax.imshow(cm, cmap="Blues")
        ax.set_title(f"{name}: confusion matrix"); ax.set_xlabel("Predicted"); ax.set_ylabel("True")
        ax.set_xticks(range(len(encoder.classes_)), encoder.classes_, rotation=25)
        ax.set_yticks(range(len(encoder.classes_)), encoder.classes_)
        for (i, j), val in np.ndenumerate(cm): ax.text(j, i, str(val), ha="center", va="center")
        fig.tight_layout(); fig.savefig(out / f"{name}_confusion_matrix.png", dpi=160); plt.close(fig)
        if len(encoder.classes_) == 2:
            fig, ax = plt.subplots(); RocCurveDisplay.from_predictions(yte, prob[:, 1], ax=ax)
            ax.set_title(f"{name}: ROC"); fig.tight_layout()
            fig.savefig(out / f"{name}_roc.png", dpi=160); plt.close(fig)
            fig, ax = plt.subplots(); PrecisionRecallDisplay.from_predictions(yte, prob[:, 1], ax=ax)
            ax.set_title(f"{name}: PR"); fig.tight_layout()
            fig.savefig(out / f"{name}_pr.png", dpi=160); plt.close(fig)
        importance = permutation_importance(pipe, Xte, yte, scoring="balanced_accuracy",
            n_repeats=10, random_state=seed, n_jobs=-1)
        order = np.argsort(importance.importances_mean)[::-1][:min(25, len(features))]
        (out / f"{name}_permutation_importance.json").write_text(json.dumps(
            [{"feature": features[i], "importance_mean": float(importance.importances_mean[i]),
              "importance_std": float(importance.importances_std[i])} for i in order], indent=2))
    report = {"status": "completed_on_supplied_dataset", "seed": seed,
        "python": platform.python_version(), "classes": encoder.classes_.tolist(),
        "features": features, "results": scores,
        "split": "stratified participant-grouped 80/20 holdout; stratified GroupKFold on training participants",
        "limitations": "internal held-out evaluation only; not external validation or clinical validation"}
    (out / "results.json").write_text(json.dumps(report, indent=2))
    return report
