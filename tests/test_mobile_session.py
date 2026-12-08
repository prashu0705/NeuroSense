import json
import numpy as np
from neurosense.ingestion.mobile_session import extract_mobile_session

def test_mobile_session_extracts_tapping_motion_and_ppg(tmp_path):
    fs = 20
    events = []
    for i in range(400):
        t = i * 50
        val = np.sin(2 * np.pi * 1.0 * i / fs)
        events.append({"kind":"accel","t":t,"x":val,"y":0.1*val,"z":9.8})
    ppg = []
    for i in range(30 * 20):
        t_ms = i * 50
        ppg.append({"t_ms":t_ms,"optical_intensity":float(np.sin(2*np.pi*1.2*i/fs))})
    payload = {
        "tapping_events":[{"t_ms":t} for t in [0,500,1000,1500,2000]],
        "motion_events":events,
        "modality":"camera_optical_intensity_ppg_experimental",
        "samples":ppg
    }
    source=tmp_path/"session.json"
    source.write_text(json.dumps(payload))
    row=extract_mobile_session(source,"P001","control","parkinsons")
    assert row["tap_rate_hz"] == 2.0
    assert "accel_magnitude_rms" in row
    assert 68 <= row["ppg_heart_rate_mean_bpm"] <= 76
