import numpy as np

def motion_features(samples, sample_rate_hz: float):
    x = np.asarray(samples, dtype=float)
    if x.ndim != 2 or x.shape[1] != 3 or len(x) < 10 or sample_rate_hz <= 0:
        raise ValueError("Expected Nx3 samples (N>=10) and positive sample rate")
    mag = np.linalg.norm(x, axis=1)
    centered = mag - mag.mean()
    return {
        "accel_magnitude_mean": float(mag.mean()),
        "accel_magnitude_std": float(mag.std()),
        "accel_magnitude_rms": float(np.sqrt(np.mean(centered ** 2))),
        "accel_magnitude_p95": float(np.percentile(mag, 95)),
    }

def tapping_features(timestamps_seconds):
    t = np.asarray(timestamps_seconds, dtype=float)
    if t.ndim != 1 or len(t) < 3 or np.any(np.diff(t) <= 0):
        raise ValueError("Need at least three strictly increasing tap timestamps")
    intervals = np.diff(t)
    return {
        "tap_rate_hz": float(1.0 / intervals.mean()),
        "tap_interval_mean_s": float(intervals.mean()),
        "tap_interval_std_s": float(intervals.std()),
        "tap_interval_cv": float(intervals.std() / intervals.mean()),
    }
