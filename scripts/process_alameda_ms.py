#!/usr/bin/env python3
"""Create participant/belt-specific exploratory windows from ALAMEDA MS Smart Belt data.

This is descriptive mobility signal processing only. The source has MS subjects but no
healthy-control or per-window clinician severity labels, so this script does not train
or claim an MS diagnosis model.
"""
import argparse,json,re
from pathlib import Path
import numpy as np
import pandas as pd

def norm(s): return re.sub(r"[^a-z0-9]+","_",str(s).lower()).strip("_")

def find_axis(columns,sensor,axis):
    for original in columns:
        key=norm(original)
        if sensor=="acc" and (key in {f"acc_{axis}",f"acceleration_{axis}",f"accelerometer_{axis}",f"a{axis}"} or
          ("acceler" in key and (key.endswith("_"+axis) or key.startswith(axis+"_")))):
            return original
        if sensor=="gyro" and (key in {f"gyro_{axis}",f"gyroscope_{axis}",f"g{axis}"} or
          (("gyro" in key or "angular_velocity" in key) and (key.endswith("_"+axis) or key.startswith(axis+"_")))):
            return original
    return None

def _infer_fs(time_values, default):
    t=pd.to_numeric(pd.Series(time_values),errors="coerce").dropna().to_numpy(dtype=float)
    dif=np.diff(t); dif=dif[dif>0]
    if not len(dif): return default, None
    med=float(np.median(dif))
    # Source's Millis clock uses milliseconds; some exports may use seconds.
    fs=1000.0/med if med>=1 else 1.0/med
    if not 20<=fs<=250: return default,med
    return float(fs),med

def _segments(frame,time_col,median_delta):
    if time_col is None or median_delta is None:
        yield frame
        return
    times=pd.to_numeric(frame[time_col],errors="coerce").to_numpy(dtype=float)
    gaps=np.diff(times)
    cuts=np.where(gaps>2.5*median_delta)[0]+1
    for idx in np.split(np.arange(len(frame)),cuts):
        if len(idx): yield frame.iloc[idx]

def process_file(path,out,default_fs=100.0,window_seconds=5.0):
    out=Path(out); out.mkdir(parents=True,exist_ok=True)
    df=pd.read_csv(path)
    cols=list(df.columns)
    acc=[find_axis(cols,"acc",a) for a in "xyz"]
    gyro=[find_axis(cols,"gyro",a) for a in "xyz"]
    if any(v is None for v in acc):
        summary={"file":Path(path).name,"rows_raw":len(df),"columns":cols,
          "status":"accelerometer_axes_not_recognised","windows":0}
        return summary,pd.DataFrame()
    time_col=next((c for c in cols if norm(c) in {"millis","timestamp","time_ms","timestamp_ms"}),None)
    subject_col=next((c for c in cols if norm(c) in {"pa_id","patient_id","subject_id","participant_id"}),None)
    belt_col=next((c for c in cols if norm(c) in {"belt","belt_id","sensor_location"}),None)
    group_cols=[c for c in [subject_col,belt_col] if c is not None]
    if not group_cols:
        df["_source_group"]="file"
        group_cols=["_source_group"]
    output_rows=[]; sampling=[]; subject_counts={}
    grouped=df.groupby(group_cols,dropna=False,sort=False)
    for group_key,part in grouped:
        if not isinstance(group_key,tuple): group_key=(group_key,)
        group_meta={str(c):str(v) for c,v in zip(group_cols,group_key)}
        part=part.copy()
        if time_col:
            part[time_col]=pd.to_numeric(part[time_col],errors="coerce")
            part=part.dropna(subset=[time_col]).sort_values(time_col)
        fs,delta=_infer_fs(part[time_col],default_fs) if time_col else (default_fs,None)
        sampling.append(fs)
        subject_counts["|".join(group_meta.values())]=len(part)
        # Break long gaps so missing intervals never become artificial adjacent samples.
        for seg_id,seg in enumerate(_segments(part,time_col,delta),start=0):
            feat_cols=acc+[c for c in gyro if c is not None]
            seg=seg.copy()
            seg[feat_cols]=seg[feat_cols].apply(pd.to_numeric,errors="coerce")
            seg=seg.replace([np.inf,-np.inf],np.nan).dropna(subset=acc)
            if len(seg)<max(10,int(fs*window_seconds)): continue
            win=max(1,int(round(fs*window_seconds)))
            for w,start in enumerate(range(0,len(seg)-win+1,win)):
                chunk=seg.iloc[start:start+win]
                a=chunk[acc].to_numpy(dtype=float); amag=np.linalg.norm(a,axis=1)
                row={"source_file":Path(path).name,**group_meta,"segment_id":seg_id,
                     "window_index":w,"sample_count":len(chunk),
                     "sample_rate_hz_inferred":fs,"duration_seconds":window_seconds,
                     "acc_mag_mean_raw_units":float(amag.mean()),
                     "acc_mag_std_raw_units":float(amag.std()),
                     "acc_mag_rms_ac_raw_units":float(np.sqrt(np.mean((amag-amag.mean())**2))),
                     "acc_mag_p95_raw_units":float(np.percentile(amag,95))}
                if all(gyro):
                    g=chunk[gyro].to_numpy(dtype=float); gmag=np.linalg.norm(g,axis=1)
                    row.update({"gyro_mag_mean_raw_units":float(gmag.mean()),
                       "gyro_mag_std_raw_units":float(gmag.std()),
                       "gyro_mag_rms_ac_raw_units":float(np.sqrt(np.mean((gmag-gmag.mean())**2)))})
                if time_col:
                    row["window_start_time"]=float(chunk[time_col].iloc[0])
                    row["window_end_time"]=float(chunk[time_col].iloc[-1])
                output_rows.append(row)
    summary={"file":Path(path).name,"rows_raw":len(df),"columns":cols,
      "subject_column":subject_col,"belt_column":belt_col,"timestamp_column":time_col,
      "group_count":len(subject_counts),"group_sample_counts":subject_counts,
      "sample_rate_hz_inferred_min":float(min(sampling)) if sampling else None,
      "sample_rate_hz_inferred_max":float(max(sampling)) if sampling else None,
      "window_seconds":window_seconds,"window_features":len(output_rows),
      "status":"exploratory_descriptive_only_no_diagnostic_labels"}
    return summary,pd.DataFrame(output_rows)

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--input",nargs="+",required=True);p.add_argument("--output",default="outputs/alameda_ms")
    p.add_argument("--sample-rate",type=float,default=100.0);p.add_argument("--window-seconds",type=float,default=5.0)
    a=p.parse_args();out=Path(a.output);out.mkdir(parents=True,exist_ok=True)
    summaries=[]
    for source in a.input:
        summary,features=process_file(source,out,a.sample_rate,a.window_seconds)
        summaries.append(summary)
        if len(features): features.to_csv(out/(Path(source).stem+"_windows.csv"),index=False)
    (out/"dataset_summary.json").write_text(json.dumps(summaries,indent=2))
    print(json.dumps(summaries,indent=2))
if __name__=="__main__":main()
