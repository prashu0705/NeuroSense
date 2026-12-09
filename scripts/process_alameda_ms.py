#!/usr/bin/env python3
"""Create exploratory window summaries from the open ALAMEDA MS belt sensor CSVs.

The published files contain MS wearable sensor traces but no healthy-control labels or
per-window clinical diagnosis/severity labels. This script therefore creates signal-quality
and descriptive motion windows only; it does not claim MS detection or train a classifier.
"""
import argparse, json, re
from pathlib import Path
import numpy as np
import pandas as pd

def norm(s): return re.sub(r"[^a-z0-9]+","_",str(s).lower()).strip("_")

def find_axis(columns, sensor, axis):
    keys=[norm(c) for c in columns]
    patterns=[f"{sensor}_{axis}",f"{sensor}eleration_{axis}",f"{sensor}_{axis}_"]
    for original,key in zip(columns,keys):
        if any(p in key for p in patterns): return original
    # common source column variants
    for original,key in zip(columns,keys):
        if sensor=="acc" and "acceleration" in key and key.endswith("_"+axis): return original
        if sensor=="gyro" and "gyroscope" in key and key.endswith("_"+axis): return original
    return None

def process(path, out, fs=100.0, window_seconds=5.0):
    df=pd.read_csv(path)
    columns=list(df.columns)
    axes={}
    for sensor in ["acc","gyro"]:
        axes[sensor]=[find_axis(columns,sensor,axis) for axis in ["x","y","z"]]
    if any(v is None for v in axes["acc"]):
        # Provide an inspectable schema report instead of silently guessing.
        return {"file":Path(path).name,"rows":len(df),"columns":columns,
                "status":"sensor_axis_columns_not_recognised","window_features":0}
    numeric=df[axes["acc"]].apply(pd.to_numeric,errors="coerce")
    gyro_available=all(v is not None for v in axes["gyro"])
    if gyro_available: numeric=pd.concat([numeric,df[axes["gyro"]].apply(pd.to_numeric,errors="coerce")],axis=1)
    numeric=numeric.replace([np.inf,-np.inf],np.nan)
    numeric=numeric.dropna().reset_index(drop=True)
    win=max(1,int(round(fs*window_seconds)))
    rows=[]
    for start in range(0,len(numeric)-win+1,win):
        chunk=numeric.iloc[start:start+win]
        a=chunk[axes["acc"]].to_numpy()
        amag=np.linalg.norm(a,axis=1)
        feats={"source_file":Path(path).name,"window_index":start//win,
          "start_sample":start,"duration_seconds":window_seconds,
          "acc_mag_mean":float(np.mean(amag)),"acc_mag_std":float(np.std(amag)),
          "acc_mag_rms_ac":float(np.sqrt(np.mean((amag-np.mean(amag))**2))),
          "acc_mag_p95":float(np.percentile(amag,95))}
        if gyro_available:
            g=chunk[axes["gyro"]].to_numpy(); gmag=np.linalg.norm(g,axis=1)
            feats.update({"gyro_mag_mean":float(np.mean(gmag)),"gyro_mag_std":float(np.std(gmag)),
                          "gyro_mag_rms_ac":float(np.sqrt(np.mean((gmag-np.mean(gmag))**2)))})
        rows.append(feats)
    result={"file":Path(path).name,"rows_raw":len(df),"rows_numeric_complete":len(numeric),
      "columns":columns,"sensor_axes":axes,"sample_rate_hz_assumed":fs,
      "window_seconds":window_seconds,"window_features":len(rows),
      "status":"exploratory_descriptive_only_no_diagnostic_labels"}
    out.mkdir(parents=True,exist_ok=True)
    if rows: pd.DataFrame(rows).to_csv(out/(Path(path).stem+"_windows.csv"),index=False)
    return result

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--input",nargs="+",required=True); p.add_argument("--output",default="outputs/alameda_ms")
    p.add_argument("--sample-rate",type=float,default=100.0); p.add_argument("--window-seconds",type=float,default=5.0)
    a=p.parse_args(); out=Path(a.output)
    summaries=[process(f,out,a.sample_rate,a.window_seconds) for f in a.input]
    (out/"dataset_summary.json").write_text(json.dumps(summaries,indent=2))
    print(json.dumps(summaries,indent=2))
if __name__=="__main__": main()
