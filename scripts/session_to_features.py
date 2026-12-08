#!/usr/bin/env python3
import argparse
from pathlib import Path
import pandas as pd
from neurosense.ingestion.mobile_session import extract_mobile_session

def main():
    p = argparse.ArgumentParser(description="Convert Flutter session exports to one participant feature CSV row.")
    p.add_argument("--session", required=True, help="Main tapping/motion/voice session JSON")
    p.add_argument("--ppg-session", help="Optional separate camera-PPG session JSON")
    p.add_argument("--participant-id", required=True, help="Pseudonymous study code, never a direct identifier")
    p.add_argument("--target", required=True, help="Approved study label; not inferred from sensors")
    p.add_argument("--track", required=True)
    p.add_argument("--audio-wav", help="Optional WAV path if not referenced in main session JSON")
    p.add_argument("--output", required=True)
    a = p.parse_args()
    row = extract_mobile_session(a.session, a.participant_id, a.target, a.track,
        audio_wav=a.audio_wav, ppg_session_path=a.ppg_session)
    feature_count = len(row) - 3
    if feature_count < 1:
        raise SystemExit("No usable features extracted; inspect session and signal quality.")
    dest = Path(a.output); dest.parent.mkdir(parents=True, exist_ok=True)
    pd.DataFrame([row]).to_csv(dest, index=False)
    print(f"Saved one participant row with {feature_count} extracted features to {dest}")
if __name__ == "__main__":
    main()
