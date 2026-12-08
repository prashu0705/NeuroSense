import pandas as pd
import pytest
from neurosense.schema import load_feature_table

def test_schema_rejects_missing_participant_id(tmp_path):
    path = tmp_path / "bad.csv"
    pd.DataFrame({"target": [0, 1], "track": ["x", "x"], "feat": [1., 2.]}).to_csv(path, index=False)
    with pytest.raises(ValueError): load_feature_table(path)

def test_schema_accepts_numeric_features(tmp_path):
    path = tmp_path / "good.csv"
    pd.DataFrame({"participant_id": ["p1", "p2"], "target": [0, 1],
                  "track": ["x", "x"], "feat": [1., 2.]}).to_csv(path, index=False)
    frame, features = load_feature_table(path)
    assert len(frame) == 2 and features == ["feat"]
