import pandas as pd

def load_mrs_metabolite_table(path):
    """Load metabolite and quality-control estimates exported by specialist MRS software."""
    frame = pd.read_csv(path)
    if not {"participant_id", "target"}.issubset(frame.columns):
        raise ValueError("MRS table requires participant_id and target")
    excluded = {"participant_id", "target", "site", "sequence", "field_strength"}
    numeric = [c for c in frame if c not in excluded and pd.api.types.is_numeric_dtype(frame[c])]
    if not numeric:
        raise ValueError("No numeric metabolite or QC columns found")
    return frame
