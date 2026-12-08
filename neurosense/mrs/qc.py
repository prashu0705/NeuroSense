import pandas as pd

def apply_mrs_qc(frame: pd.DataFrame, *, max_crlb_percent: float = 20.0,
                 min_snr: float = 5.0, max_linewidth_hz: float = 10.0) -> pd.DataFrame:
    """Filter MRS rows using explicitly supplied, study-specific QC thresholds.

    Recognised fields: crlb_mean_percent or individual crlb_* columns, snr, linewidth_hz.
    At least one QC field must be available; silent pass-through without QC is prohibited.
    Thresholds must be justified per sequence, field strength and fitting workflow.
    """
    if not isinstance(frame, pd.DataFrame) or frame.empty:
        raise ValueError("MRS table must be a non-empty DataFrame")
    crlb_cols = [c for c in frame.columns if c.lower().startswith("crlb_")]
    has_snr = "snr" in frame.columns
    has_linewidth = "linewidth_hz" in frame.columns
    if not crlb_cols and not has_snr and not has_linewidth:
        raise ValueError("No recognised MRS QC columns found; do not silently accept un-QC'd spectra")
    keep = pd.Series(True, index=frame.index)
    for col in crlb_cols:
        keep &= frame[col].notna() & (frame[col] <= max_crlb_percent)
    if has_snr:
        keep &= frame["snr"].notna() & (frame["snr"] >= min_snr)
    if has_linewidth:
        keep &= frame["linewidth_hz"].notna() & (frame["linewidth_hz"] <= max_linewidth_hz)
    return frame.loc[keep].copy()
