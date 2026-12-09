#!/usr/bin/env python3
"""Create exploratory window summaries from the open ALAMEDA MS belt sensor CSVs.

This dataset provides real sensor traces but no healthy-control labels or per-window
clinical diagnosis/severity labels. This script therefore produces descriptive signal
windows only; it does not claim MS detection or train a classifier.
"""
import argparse, json, re
from pathlib import Path
import numpy as np
import pandas as pd

def norm(s):
    return re.sub(r"[^a-z0-9]+", "_", str(s).lower()).strip("_")

def find_axis(columns, sensor, axis):
    keys=[norm(c) for c in columns]
    for original,key in zip(columns,keys):
        # Normalize a broad set of common column naming conventions, e.g.
        # acc_x, acceleration_x, accelerometer x, x_acceleration, Ax, etc.
        if sensor=="acc":
            if key in {f"acc_{axis}",f"acceleration_{axis}",f"accelerometer_{axis}",
                       f"{axis}_acc",f"{axis}_acceleration",f"{axis}_accelerometer",
                       f"a{axis}"}:
                return original
            if "acceler" in key and (key.endswith("_"+axis) or key.startswith(axis+"_")):
                return original
        if sensor=="gyro":
            if key in {f"gyro_{axis}",f"gyroscope_{axis}",f"{axis}_gyro",f"{axis}_gyroscope",
                       f"g{axis}"}:
                return original
            if ("gyro" in key or "angular_velocity" in key) and (key.endswith("_"+axis) or key.startswith(axis+"_")):
                return original
    return None

def process(path, out, fs=100.0, window_seconds=5.0):
    out=Path(out)
    out.mkdir(parents=True,exist_ok=True)
    df=pd.read_csv(path)
    columns=list(df.columns)
    axes={sensor:[find_axis(columns,sensor,axis) for axis in ["x","y","z"]]
          for sensor in ["acc","gyro"]}
    if any(v is None for v in axes["acc"]):
        summary={"file":Path(path).name,"rows":len(df),"columns":columns,
                 "sensor_axes":axes,"status":"sensor_axis_columns_not_recognised",
                 "window_features":0}
        (out/(Path(path).stem+"_inspection.json")).write_text(json.dumps(summary,indent=2))
        return summary
    acc_cols=axes["acc"]
    numeric=df[acc_cols].apply(pd.to_numeric,errors="coerce")
    gyro_available=all(v is not None for v in axes["gyro"])
    if gyro_available:
        gyro_cols=axes["gyro"]
        numeric=pd.concat([numeric,df[gyro_cols].apply(pd.to_numeric,errors="coerce")],axis=1)
    numeric=numeric.replace([np.inf,-np.inf],np.nan).dropna().reset_index(drop=True)
    win=max(1,int(round(fs*window_seconds)))
    rows=[]
    for start in range(0,len(numeric)-win+1,win):
        chunk=numeric.iloc[start:start+win]
        a=chunk[acc_cols].to_numpy()
        amag=np.linalg.norm(a,axis=1)
        feats={"source_file":Path(path).name,"window_index":start//win,
          "start_sample":start,"duration_seconds":window_seconds,
          "acc_mag_mean":float(np.mean(amag)),"acc_mag_std":float(np.std(amag)),
          "acc_mag_rms_ac":float(np.sqrt(np.mean((amag-np.mean(amag))**2))),
          "acc_mag_p95":float(np.percentile(amag,95))}
        if gyro_available:
            g=chunk[axes["gyro"]].to_numpy()
            gmag=np.linalg.norm(g,axis=1)
            feats.update({"gyro_mag_mean":float(np.mean(gmag)),"gyro_mag_std":float(np.std(gmag)),
                          "gyro_mag_rms_ac":float(np.sqrt(np.mean((gmag-np.mean(gmag))**2)))})
        rows.append(feats)
    summary={"file":Path(path).name,"rows_raw":len(df),"rows_numeric_complete":len(numeric),
      "columns":columns,"sensor_axes":axes,"gyro_available":gyro_available,
      "sample_rate_hz_assumed":fs,"window_seconds":window_seconds,
      "window_features":len(rows),"status":"exploratory_descriptive_only_no_diagnostic_labels"}
    if rows:
        pd.DataFrame(rows).to_csv(out/(Path(path).stem+"_windows.csv"),index=False)
    (out/(Path(path).stem+"_inspection.json")).write_text(json.dumps(summary,indent=2))
    return summary

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--input",nargs="+",required=True)
    p.add_argument("--output",default="outputs/alameda_ms")
    p.add_argument("--sample-rate",type=float,default=100.0)
    p.add_argument("--window-seconds",type=float,default=5.0)
    a=p.parse_args()
    out=Path(a.output)
    out.mkdir(parents=True,exist_ok=True)
    summaries=[process(f,out,a.sample_rate,a.window_seconds) for f in a.input]
    (out/"dataset_summary.json").write_text(json.dumps(summaries,indent=2))
    print(json.dumps(summaries,indent=2))
if __name__=="__main__":
    main()
