import numpy as np
from scipy.signal import butter, sosfiltfilt, find_peaks

def ppg_features(intensity, sample_rate_hz: float) -> dict[str, float]:
    """Extract exploratory pulse/HRV descriptors from a camera or wearable PPG intensity trace.

    Input should be a regular-sampled, single-channel optical intensity waveform (e.g. average
    fingertip green-channel intensity). This does not provide ECG-equivalent HRV or a diagnosis.
    """
    x = np.asarray(intensity, dtype=float).ravel()
    if sample_rate_hz < 10 or x.size < int(sample_rate_hz * 10):
        raise ValueError("PPG needs >=10 s of data sampled at >=10 Hz")
    if not np.all(np.isfinite(x)):
        raise ValueError("PPG samples must be finite")
    x = x - np.median(x)
    sos = butter(3, [0.5, 4.0], btype="bandpass", fs=sample_rate_hz, output="sos")
    filtered = sosfiltfilt(sos, x)
    min_distance = max(1, int(sample_rate_hz * 60 / 180))
    prominence = max(float(np.std(filtered) * 0.25), 1e-8)
    peaks, _ = find_peaks(filtered, distance=min_distance, prominence=prominence)
    if len(peaks) < 5:
        raise ValueError("Insufficient pulse peaks; check contact, light and signal quality")
    ibi = np.diff(peaks) / sample_rate_hz
    bpm = 60.0 / ibi
    diff_ms = np.diff(ibi) * 1000.0
    return {
        "ppg_heart_rate_mean_bpm": float(np.mean(bpm)),
        "ppg_heart_rate_median_bpm": float(np.median(bpm)),
        "ppg_ibi_mean_ms": float(np.mean(ibi) * 1000.0),
        "ppg_ibi_cv": float(np.std(ibi) / np.mean(ibi)),
        "ppg_rmssd_ms": float(np.sqrt(np.mean(diff_ms ** 2))) if diff_ms.size else float("nan"),
        "ppg_peak_count": float(len(peaks)),
    }
