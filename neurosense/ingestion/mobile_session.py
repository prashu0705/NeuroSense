import json
from pathlib import Path
import numpy as np
from scipy.io import wavfile
from neurosense.signal.audio import audio_basic_features
from neurosense.signal.motion import motion_features, tapping_features
from neurosense.signal.ppg import ppg_features

def _motion_block(events, kind, prefix):
    rows = [e for e in events if e.get("kind") == kind]
    if len(rows) < 10:
        return {}
    rows.sort(key=lambda e: int(e["t"]))
    selected, last_t = [], None
    for event in rows:
        current = int(event["t"])
        if current != last_t:
            selected.append(event)
            last_t = current
    if len(selected) < 10:
        return {}
    times = np.asarray([int(e["t"]) for e in selected], dtype=float) / 1000.0
    positive = np.diff(times)
    positive = positive[positive > 0]
    if positive.size == 0:
        return {}
    sample_rate = float(1.0 / np.median(positive))
    xyz = np.asarray([[e["x"], e["y"], e["z"]] for e in selected], dtype=float)
    return motion_features(xyz, sample_rate, prefix=prefix)

def _audio_features(path):
    sample_rate, audio = wavfile.read(str(path))
    x = np.asarray(audio)
    if x.ndim == 2:
        x = x.mean(axis=1)
    if np.issubdtype(x.dtype, np.integer):
        info = np.iinfo(x.dtype)
        x = x.astype(float) / float(max(abs(info.min), info.max))
    else:
        x = x.astype(float)
    return audio_basic_features(x, int(sample_rate))

def _ppg_features(payload):
    samples = payload.get("samples", [])
    if payload.get("modality") != "camera_optical_intensity_ppg_experimental" or len(samples) < 10:
        return {}
    values = np.asarray([float(e["optical_intensity"]) for e in samples], dtype=float)
    times = np.asarray([int(e["t_ms"]) for e in samples], dtype=float) / 1000.0
    try:
        return ppg_features(values, timestamps_seconds=times)
    except ValueError:
        # Poor-quality or absent PPG is not represented as a zero waveform.
        return {}

def extract_mobile_session(session_path, participant_id, target, track, audio_wav=None,
                           ppg_session_path=None):
    """Convert Flutter task exports to one participant feature row.

    Tapping/motion/voice are in the main session JSON; camera PPG is a separate JSON export.
    Supply the PPG file explicitly with ppg_session_path when available. Labels must come
    from the approved study design, never from sensor traces or filenames.
    """
    payload = json.loads(Path(session_path).read_text(encoding="utf-8"))
    row = {"participant_id": str(participant_id), "target": str(target), "track": str(track)}
    taps = payload.get("tapping_events", [])
    if len(taps) >= 3:
        times = np.asarray([int(e["t_ms"]) for e in taps], dtype=float) / 1000.0
        try:
            row.update(tapping_features(times))
        except ValueError:
            pass
    events = payload.get("motion_events", [])
    row.update(_motion_block(events, "accel", "accel"))
    row.update(_motion_block(events, "gyro", "gyro"))
    if ppg_session_path:
        ppg_payload = json.loads(Path(ppg_session_path).read_text(encoding="utf-8"))
    else:
        ppg_payload = payload
    row.update(_ppg_features(ppg_payload))
    audio_path = Path(audio_wav) if audio_wav else (
        Path(payload["voice_file_local_path"]) if payload.get("voice_file_local_path") else None)
    if audio_path is not None and audio_path.exists() and audio_path.suffix.lower() == ".wav":
        row.update(_audio_features(audio_path))
    return row
