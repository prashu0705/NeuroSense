#!/usr/bin/env python3
import argparse
from pathlib import Path
from neurosense.mrs.import_table import load_mrs_metabolite_table
from neurosense.mrs.qc import apply_mrs_qc

def main():
    p = argparse.ArgumentParser()
    p.add_argument("--input", required=True); p.add_argument("--output", required=True)
    p.add_argument("--max-crlb", type=float, default=20.0)
    p.add_argument("--min-snr", type=float, default=5.0)
    p.add_argument("--max-linewidth", type=float, default=10.0)
    a = p.parse_args()
    df = load_mrs_metabolite_table(a.input)
    before = len(df)
    clean = apply_mrs_qc(df, max_crlb_percent=a.max_crlb, min_snr=a.min_snr,
                         max_linewidth_hz=a.max_linewidth)
    Path(a.output).parent.mkdir(parents=True, exist_ok=True)
    clean.to_csv(a.output, index=False)
    print(f"QC retained {len(clean)}/{before} rows. Thresholds are study-specific, not universal.")
if __name__ == "__main__":
    main()
