#!/usr/bin/env python3
"""Map a dataset CSV to NeuroSense's explicit participant-level feature schema."""
import argparse
import pandas as pd

def main():
    p = argparse.ArgumentParser()
    p.add_argument("--input", required=True); p.add_argument("--output", required=True)
    p.add_argument("--participant-col", required=True); p.add_argument("--target-col", required=True)
    p.add_argument("--track", required=True); p.add_argument("--features", required=True,
        help="Comma-separated source numeric columns")
    a = p.parse_args()
    df = pd.read_csv(a.input)
    cols = [c.strip() for c in a.features.split(",") if c.strip()]
    required = [a.participant_col, a.target_col, *cols]
    missing = [c for c in required if c not in df.columns]
    if missing: raise SystemExit(f"Missing source columns: {missing}")
    out = df[required].copy()
    out = out.rename(columns={a.participant_col: "participant_id", a.target_col: "target"})
    out["track"] = a.track
    for col in cols:
        out[col] = pd.to_numeric(out[col], errors="coerce")
    if out["participant_id"].isna().any() or out["target"].isna().any():
        raise SystemExit("Participant IDs and targets cannot be missing.")
    if out.groupby("participant_id")["target"].nunique().max() > 1:
        raise SystemExit("Participant has multiple target labels; define a prespecified longitudinal/aggregation strategy.")
    out.to_csv(a.output, index=False)
    print(f"Saved {len(out)} rows / {out.participant_id.nunique()} participants to {a.output}")
if __name__ == "__main__":
    main()
