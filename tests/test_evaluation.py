import numpy as np
from neurosense.evaluation import participant_bootstrap_ci

def test_participant_bootstrap_ci_returns_bounds():
    y = np.array([0, 0, 1, 1, 0, 1])
    pred = np.array([0, 1, 1, 1, 0, 0])
    prob = np.array([.1, .7, .8, .9, .2, .4])
    groups = np.array(["a", "b", "c", "d", "e", "f"])
    ci = participant_bootstrap_ci(y, pred, prob, groups, repeats=30, seed=5)
    assert ci["balanced_accuracy"][0] <= ci["balanced_accuracy"][1]
    assert ci["roc_auc"][0] <= ci["roc_auc"][1]
