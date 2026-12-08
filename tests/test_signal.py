import numpy as np
from neurosense.signal.audio import audio_basic_features
from neurosense.signal.motion import motion_features, tapping_features

def test_motion_features():
    result = motion_features(np.ones((100, 3)), 50)
    assert result["accel_magnitude_mean"] > 1.7

def test_tapping_features():
    result = tapping_features([0., .5, 1., 1.5])
    assert abs(result["tap_rate_hz"] - 2.0) < 1e-9

def test_audio_features():
    sr = 8000
    t = np.arange(sr) / sr
    result = audio_basic_features(np.sin(2*np.pi*170*t), sr)
    assert result["audio_rms"] > 0 and result["audio_spectral_centroid_hz"] > 0
