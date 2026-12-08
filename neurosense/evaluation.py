import numpy as np
from sklearn.metrics import balanced_accuracy_score, f1_score, roc_auc_score

def participant_bootstrap_ci(y_true, y_pred, y_prob, groups, *, repeats=500, seed=42):
    """Stratified participant-cluster bootstrap percentile CIs for held-out metrics.

    All rows from a sampled participant are resampled together. The class-stratified
    bootstrap preserves the observed number of test participants per class.
    """
    y = np.asarray(y_true); pred = np.asarray(y_pred); prob = np.asarray(y_prob)
    g = np.asarray(groups).astype(str)
    unique = np.unique(g)
    group_indices = {key: np.flatnonzero(g == key) for key in unique}
    group_class = {}
    for key, idx in group_indices.items():
        labels = np.unique(y[idx])
        if len(labels) != 1:
            raise ValueError("Each participant must have one target label")
        group_class[key] = int(labels[0])
    by_class = {c: [k for k in unique if group_class[k] == c] for c in np.unique(y)}
    rng = np.random.default_rng(seed)
    values = {"balanced_accuracy": [], "macro_f1": [], "roc_auc": []}
    for _ in range(repeats):
        sampled = []
        for keys in by_class.values():
            sampled.extend(rng.choice(keys, size=len(keys), replace=True).tolist())
        idx = np.concatenate([group_indices[key] for key in sampled])
        yt, yp = y[idx], pred[idx]
        values["balanced_accuracy"].append(balanced_accuracy_score(yt, yp))
        values["macro_f1"].append(f1_score(yt, yp, average="macro", zero_division=0))
        if len(np.unique(y)) == 2:
            values["roc_auc"].append(roc_auc_score(yt, prob[idx]))
    return {name: [float(np.percentile(vals, 2.5)), float(np.percentile(vals, 97.5))]
            for name, vals in values.items() if vals}
