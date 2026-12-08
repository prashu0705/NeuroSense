import pandas as pd
from neurosense.mrs.qc import apply_mrs_qc

def test_explicit_mrs_qc():
    frame = pd.DataFrame({"crlb_mean_percent": [10, 30], "snr": [8, 9], "linewidth_hz": [5, 5]})
    assert len(apply_mrs_qc(frame, max_crlb_percent=20, min_snr=5, max_linewidth_hz=8)) == 1
