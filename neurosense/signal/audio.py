import numpy as np

def audio_basic_features(signal, sample_rate: int):
    """Transparent signal descriptors; not a clinically validated voice biomarker."""
    x = np.asarray(signal, dtype=float).ravel()
    if sample_rate <= 0 or len(x) < sample_rate // 4:
        raise ValueError("Audio must be at least 250 ms and sample rate positive")
    x = x - x.mean()
    return {
        "audio_rms": float(np.sqrt(np.mean(x ** 2))),
        "audio_zero_crossing_rate": float(np.mean(np.abs(np.diff(np.signbit(x))))),
    }
