from pathlib import Path
import pandas as pd

REQUIRED = {"participant_id", "target", "track"}
EXCLUDED_METADATA = REQUIRED | {
    "site", "age", "sex_at_birth", "device_model", "os_version",
    "session_date", "diagnosis_source", "medication_state"
}

def load_feature_table(path: str | Path):
    df = pd.read_csv(path)
    missing = REQUIRED - set(df.columns)
    if missing:
        raise ValueError(f"Missing required columns: {sorted(missing)}")
    if df["participant_id"].isna().any() or df["target"].isna().any():
        raise ValueError("participant_id and target cannot contain missing values")
    features = [c for c in df.columns if c not in EXCLUDED_METADATA]
    bad = [c for c in features if not pd.api.types.is_numeric_dtype(df[c])]
    if not features or bad:
        raise ValueError(f"Expected numeric feature columns; invalid: {bad}")
    return df, features
