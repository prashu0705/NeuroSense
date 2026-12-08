import pandas as pd

def apply_mrs_qc(frame: pd.DataFrame, *, max_crlb_percent: float = 20.0,
                 min_snr: float = 5.0, max_linewidth_hz: float = 10.0) -> pd.DataFrame:
    """Return rows passing explicitly supplied MRS quality thresholds.

    Expected optional columns: crlb_mean_percent, snr, linewidth_hz.
    Thresholds are study parameters, not universal clinical cut-offs. The caller must prespecify
    them based on acquisition, fitting software, metabolite and protocol.
    """
    if not isinstance(frame, pd.DataFrame) or frame.empty:
        raise ValueError("MRS table must be a non-empty DataFrame")
    keep = pd.Series(True, index=frame.index)
    if "crlb_mean_percent" in frame:
        keep &= frame["crlb_mean_percent"].notna() & (frame["crlb_mean_percent"] <= max_crlb_percent)
    if "snr" in frame:
        keep &= frame["snr"].notna() & (frame["snr"] >= min_snr)
    if "linewidth_hz" in frame:
        keep &= frame["linewidth_hz"].notna() & (frame["linewidth_hz"] <= max_linewidth_hz)
    return frame.loc[keep].copy()
