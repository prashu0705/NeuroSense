import numpy as np
from neurosense.signal.ppg import ppg_features

def test_ppg_extracts_expected_rate():
    fs = 30
    t = np.arange(30 * fs) / fs
    waveform = np.sin(2 * np.pi * 1.2 * t) + 0.05 * np.sin(2 * np.pi * 2.4 * t)
    result = ppg_features(waveform, fs)
    assert 68 <= result["ppg_heart_rate_mean_bpm"] <= 76

def test_ppg_resamples_irregular_camera_timestamps():
    fs = 24
    t = np.arange(20 * fs) / fs
    t = t + np.random.default_rng(3).normal(0, 0.003, size=t.size)
    t = np.maximum.accumulate(t + np.arange(t.size) * 1e-6)
    waveform = np.sin(2 * np.pi * 1.1 * t)
    result = ppg_features(waveform, timestamps_seconds=t)
    assert 63 <= result["ppg_heart_rate_mean_bpm"] <= 69
