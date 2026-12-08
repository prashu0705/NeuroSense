import json
import numpy as np
from neurosense.ingestion.mobile_session import extract_mobile_session

def test_mobile_session_extracts_tapping_motion_and_separate_ppg(tmp_path):
    fs = 20
    events = []
    for i in range(400):
        t = i * 50
        val = np.sin(2 * np.pi * 1.0 * i / fs)
        events.append({"kind":"accel","t":t,"x":val,"y":0.1*val,"z":9.8})
    ppg = [{"t_ms":i*50,"optical_intensity":float(np.sin(2*np.pi*1.2*i/fs))}
           for i in range(30*fs)]
    payload = {"tapping_events":[{"t_ms":t} for t in [0,500,1000,1500,2000]],
               "motion_events":events}
    ppg_payload = {"modality":"camera_optical_intensity_ppg_experimental","samples":ppg}
    source=tmp_path/"session.json"; source.write_text(json.dumps(payload))
    ppg_file=tmp_path/"ppg.json"; ppg_file.write_text(json.dumps(ppg_payload))
    row=extract_mobile_session(source,"P001","control","parkinsons",ppg_session_path=ppg_file)
    assert row["tap_rate_hz"] == 2.0
    assert "accel_magnitude_rms" in row
    assert 68 <= row["ppg_heart_rate_mean_bpm"] <= 76
