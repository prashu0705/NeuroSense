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
from sklearn.model_selection import GroupShuffleSplit, GroupKFold, cross_validate
from sklearn.metrics import (accuracy_score, balanced_accuracy_score, f1_score,
    precision_score, recall_score, roc_auc_score, average_precision_score,
    confusion_matrix, RocCurveDisplay, PrecisionRecallDisplay)
import joblib

def run_experiment(df, features, target, group, output, seed=42):
    out = Path(output); out.mkdir(parents=True, exist_ok=True)
    X = df[features].replace([np.inf, -np.inf], np.nan)
    encoder = LabelEncoder(); y = encoder.fit_transform(df[target].astype(str))
    groups = df[group].astype(str)
    if groups.nunique() < 10 or len(encoder.classes_) < 2:
        raise ValueError("At least 10 unique participants and 2 target classes are required")
    splitter = GroupShuffleSplit(n_splits=1, test_size=.20, random_state=seed)
    train_idx, test_idx = next(splitter.split(X, y, groups))
    if set(groups.iloc[train_idx]) & set(groups.iloc[test_idx]):
        raise RuntimeError("Participant leakage detected")
    Xtr, Xte = X.iloc[train_idx], X.iloc[test_idx]
    ytr, yte = y[train_idx], y[test_idx]
    gtr, gte = groups.iloc[train_idx], groups.iloc[test_idx]
    cv = GroupKFold(n_splits=min(5, gtr.nunique()))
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
            scoring=["balanced_accuracy", "f1_macro"], n_jobs=-1)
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
        scores[name] = metrics
        joblib.dump({"pipeline": pipe, "label_encoder": encoder, "features": features}, out / f"{name}.joblib")
        cm = confusion_matrix(yte, pred)
        fig, ax = plt.subplots(figsize=(5, 4)); ax.imshow(cm, cmap="Blues")
        ax.set_title(f"{name}: confusion matrix"); ax.set_xlabel("Predicted"); ax.set_ylabel("True")
        ax.set_xticks(range(len(encoder.classes_)), encoder.classes_, rotation=25)
        ax.set_yticks(range(len(encoder.classes_)), encoder.classes_)
        for (i, j), val in np.ndenumerate(cm): ax.text(j, i, str(val), ha="center", va="center")
        fig.tight_layout(); fig.savefig(out / f"{name}_confusion_matrix.png", dpi=160); plt.close(fig)
        if len(encoder.classes_) == 2:
            fig, ax = plt.subplots(); RocCurveDisplay.from_predictions(yte, prob[:, 1], ax=ax)
            fig.savefig(out / f"{name}_roc.png", dpi=160); plt.close(fig)
            fig, ax = plt.subplots(); PrecisionRecallDisplay.from_predictions(yte, prob[:, 1], ax=ax)
            fig.savefig(out / f"{name}_pr.png", dpi=160); plt.close(fig)
    report = {
        "status": "completed_on_user_supplied_dataset", "seed": seed,
        "python": platform.python_version(), "classes": encoder.classes_.tolist(),
        "features": features, "results": scores,
        "split": "participant-grouped 80/20 holdout; GroupKFold on training participants",
        "limitations": "internal held-out evaluation only; not clinical or external validation",
    }
    (out / "results.json").write_text(json.dumps(report, indent=2))
    return report
