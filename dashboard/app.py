from pathlib import Path
import json
import pandas as pd
import streamlit as st

st.set_page_config(page_title="NeuroSense Research", layout="wide")
st.title("NeuroSense — Research Results")
st.caption("Offline results viewer. Not a clinical diagnostic interface.")
results_dir = Path(st.sidebar.text_input("Results folder", "outputs"))
track = st.sidebar.selectbox("Research track", [
    "Parkinson's", "MCI / dementia", "Multiple sclerosis",
    "Stroke / aphasia", "Epilepsy (EEG)", "Brain lesions — MRS"
])
path = results_dir / "results.json"
if not path.exists():
    st.info("No experiment results are present. Obtain an approved dataset, harmonise it to the feature schema and run the training command.")
    st.code("neurosense train --input data/processed/features.csv --target target --group participant_id --track multiple_sclerosis --output outputs/multiple_sclerosis")
    st.stop()
report = json.loads(path.read_text())
st.subheader(track)
st.warning("Internal participant-held-out evaluation only. Not external validation or clinical performance.")
st.json({k: report.get(k) for k in ["status", "seed", "classes", "split", "limitations"]})
rows = [{"model": name, **metrics} for name, metrics in report.get("results", {}).items()]
if rows:
    st.dataframe(pd.DataFrame(rows), use_container_width=True)
st.subheader("Diagnostic plots")
plots = sorted(results_dir.glob("*.png"))
if not plots:
    st.info("No plots found in this output directory.")
for plot in plots:
    st.image(str(plot), caption=plot.name, use_container_width=True)
