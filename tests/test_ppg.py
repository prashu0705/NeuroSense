import numpy as np
from neurosense.signal.ppg import ppg_features

def test_ppg_extracts_expected_rate():
    fs = 30
    t = np.arange(30 * fs) / fs
    waveform = np.sin(2 * np.pi * 1.2 * t) + 0.05 * np.sin(2 * np.pi * 2.4 * t)
    result = ppg_features(waveform, fs)
    assert 68 <= result["ppg_heart_rate_mean_bpm"] <= 76
