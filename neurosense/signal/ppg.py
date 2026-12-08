import numpy as np
from scipy.signal import butter, sosfiltfilt, find_peaks

def ppg_features(intensity, sample_rate_hz=None, timestamps_seconds=None):
    """Extract exploratory pulse descriptors from a single-channel optical PPG trace.

    If timestamps_seconds are supplied (recommended for phone-camera frames), the waveform
    is linearly resampled to a regular grid using the median frame interval. The app's Android
    Y-luma channel is only an optical-intensity proxy, not a calibrated green-channel waveform.
    PPG-derived intervals are not ECG-equivalent HRV and are not diagnostic.
    """
    x = np.asarray(intensity, dtype=float).ravel()
    if not np.all(np.isfinite(x)):
        raise ValueError("PPG samples must be finite")
    if timestamps_seconds is not None:
        ts = np.asarray(timestamps_seconds, dtype=float).ravel()
        if ts.size != x.size or ts.size < 2 or np.any(np.diff(ts) <= 0):
            raise ValueError("timestamps must match samples and increase strictly")
        if sample_rate_hz is None:
            sample_rate_hz = float(1.0 / np.median(np.diff(ts)))
        if sample_rate_hz <= 0:
            raise ValueError("sample_rate_hz must be positive")
        grid = np.arange(ts[0], ts[-1], 1.0 / sample_rate_hz)
        x = np.interp(grid, ts, x)
    if sample_rate_hz is None or sample_rate_hz < 10 or x.size < int(sample_rate_hz * 10):
        raise ValueError("PPG needs >=10 s of data sampled at >=10 Hz")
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
