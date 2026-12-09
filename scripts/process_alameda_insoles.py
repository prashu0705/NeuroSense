#!/usr/bin/env python3
"""Inventory ALAMEDA MS 6MWT insole summaries with strict time-aligned EDSS labels."""
import argparse,io,json,zipfile
from pathlib import Path
import pandas as pd

def parse_dt(date,time):
    raw=str(date).strip()
    d=pd.to_datetime(raw,errors="coerce") if raw[:4].isdigit() and "-" in raw else pd.to_datetime(raw,dayfirst=True,errors="coerce")
    return pd.to_datetime(f"{d.date()} {str(time).strip()}",errors="coerce") if pd.notna(d) else pd.NaT

def main():
    p=argparse.ArgumentParser();p.add_argument("--insoles-zip",required=True);p.add_argument("--annotations-zip",required=True);p.add_argument("--output",default="outputs/alameda_insoles")
    a=p.parse_args();out=Path(a.output);out.mkdir(parents=True,exist_ok=True)
    with zipfile.ZipFile(a.insoles_zip) as iz,zipfile.ZipFile(a.annotations_zip) as az:
        records=[]
        for n in iz.namelist():
            if "/agg/ms/" not in n or "/6mWT/" not in n or not n.endswith(".json"):continue
            obj=json.loads(iz.read(n));records.append({"patient_id":str(obj.get("patient_id","")).lower(),
              "start_timestamp":pd.to_datetime(obj.get("start_timestamp"),errors="coerce"),"source_file":Path(n).name,
              "round":n.split("/agg/ms/")[1].split("/")[0],"total_duration":obj.get("total_duration"),
              "avg_cadence":obj.get("avg_cadence"),"steps_left":obj.get("steps",{}).get("left"),
              "steps_right":obj.get("steps",{}).get("right"),"left_contact_ms":obj.get("avg_contact_time",{}).get("left"),
              "right_contact_ms":obj.get("avg_contact_time",{}).get("right"),"left_peak_force":obj.get("avg_peak_force",{}).get("left"),
              "right_peak_force":obj.get("avg_peak_force",{}).get("right")})
        name=next(n for n in az.namelist() if n.endswith("Belt Annotations_MS_NEW 21 12 2023.xlsx"))
        xls=pd.ExcelFile(io.BytesIO(az.read(name)));ann=pd.read_excel(xls,sheet_name="MS Annotation")
        ann=ann[ann.Task.astype(str)=="6mWT"].copy();ann["id_norm"]=ann.ID.astype(str).str.lower()
        ann["annotation_time"]=[parse_dt(r.Date,r.Time) for r in ann.itertuples()]
        matches=[]
        for rec in records:
            cand=ann[ann.id_norm==rec["patient_id"]].copy()
            if cand.empty or pd.isna(rec["start_timestamp"]):continue
            cand["delta_seconds"]=(cand.annotation_time-rec["start_timestamp"]).abs().dt.total_seconds()
            best=cand.sort_values("delta_seconds").iloc[0]
            if best.delta_seconds<=120:
                matches.append({"participant_id":rec["patient_id"],"EDSS":float(best.EDSS),
                  "delta_seconds":float(best.delta_seconds),"Belt":str(best.Belt),"source_file":rec["source_file"]})
    pd.DataFrame(matches).to_csv(out/"strict_timestamp_matched_ms_6mwt.csv",index=False)
    summary={"ms_6mwt_insole_files":len(records),"ms_6mwt_unique_participants":len(set(r["patient_id"] for r in records)),
      "strict_matches_with_EDSS_within_120s":len(matches),"strict_matched_participants":len(set(r["participant_id"] for r in matches)),
      "interpretation":"Insole JSONs are derived summary features, not raw waveforms. Only exact participant/task/time matches receive an EDSS label. The strict subset is too small for supervised model training."}
    (out/"summary.json").write_text(json.dumps(summary,indent=2));print(json.dumps(summary,indent=2))
if __name__=="__main__":main()
