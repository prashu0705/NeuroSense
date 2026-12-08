import numpy as np
from scipy.signal import periodogram

def audio_basic_features(signal, sample_rate: int):
    """Transparent acoustic descriptors; not a clinically validated voice biomarker."""
    x = np.asarray(signal, dtype=float).ravel()
    if sample_rate <= 0 or len(x) < sample_rate // 4:
        raise ValueError("Audio must be at least 250 ms and sample rate positive")
    x = x - x.mean()
    rms = float(np.sqrt(np.mean(x ** 2)))
    zcr = float(np.mean(np.abs(np.diff(np.signbit(x)))))
    freq, power = periodogram(x, fs=sample_rate)
    total = float(power.sum())
    centroid = float((freq * power).sum() / total) if total > 0 else float("nan")
    return {"audio_rms": rms, "audio_zero_crossing_rate": zcr,
            "audio_spectral_centroid_hz": centroid}
