#!/usr/bin/env python3
"""Analyze the open brain-MRS meta-analysis tables as study-level reference data.

These are group-level meta-analysis summaries, not raw spectra and not individual patients.
The script makes descriptive plots/tables only; it does not train a clinical classifier.
"""
import argparse, json
from pathlib import Path
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

def load_table(path):
    df=pd.read_csv(path)
    df=df.loc[:,~df.columns.astype(str).str.startswith("Unnamed")]
    for col in ["N","Mean","StdDev","CI_Low","CI_High"]:
        if col in df: df[col]=pd.to_numeric(df[col],errors="coerce")
    return df

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--clinical",required=True); p.add_argument("--healthy",required=True)
    p.add_argument("--output",default="outputs/mrs_meta")
    a=p.parse_args(); out=Path(a.output); out.mkdir(parents=True,exist_ok=True)
    clinical=load_table(a.clinical); healthy=load_table(a.healthy)
    required={"Metabolite","Groups","N","Mean","CI_Low","CI_High"}
    if not required.issubset(clinical.columns): raise ValueError(f"Clinical summary missing columns: {sorted(required-set(clinical.columns))}")
    if not required.issubset(healthy.columns): raise ValueError(f"Healthy summary missing columns: {sorted(required-set(healthy.columns))}")
    groups=sorted(str(x) for x in clinical["Groups"].dropna().unique())
    metabolites=sorted(str(x) for x in clinical["Metabolite"].dropna().unique())
    overview={"clinical_rows":len(clinical),"healthy_rows":len(healthy),
      "clinical_groups":groups,"metabolites":metabolites,
      "clinical_group_counts":clinical.groupby("Groups")["Metabolite"].count().to_dict(),
      "interpretation":"Literature meta-analysis/group-level pooled summaries; rows are not individual patient observations and are not valid for patient-level diagnosis ML."}
    (out/"mrs_meta_overview.json").write_text(json.dumps(overview,indent=2,default=str))
    for metabolite in ["tNAA","NAA","tCho","tCr","Glx","Glu","Myo","Lac","GABA"]:
        subset=clinical[clinical["Metabolite"].astype(str)==metabolite].dropna(subset=["Mean","CI_Low","CI_High"])
        if len(subset)<2: continue
        subset=subset.sort_values("Mean")
        fig,ax=plt.subplots(figsize=(8,max(3,0.45*len(subset))))
        x=subset["Mean"].to_numpy()
        err_low=x-subset["CI_Low"].to_numpy(); err_high=subset["CI_High"].to_numpy()-x
        ax.errorbar(x,range(len(subset)),xerr=[err_low,err_high],fmt="o",capsize=3)
        ax.set_yticks(range(len(subset)),subset["Groups"].astype(str))
        ax.set_xlabel("Published pooled relative concentration (mean and CI)")
        ax.set_title(f"MRS meta-analysis: {metabolite}")
        fig.tight_layout(); fig.savefig(out/f"clinical_{metabolite}.png",dpi=160); plt.close(fig)
    clinical.to_csv(out/"clinical_meta_clean.csv",index=False)
    healthy.to_csv(out/"healthy_meta_clean.csv",index=False)
    print(json.dumps(overview,indent=2,default=str))

if __name__=="__main__": main()
