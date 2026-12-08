# Harmonised feature-table contract

One row is one participant-level observation for a prespecified analysis window. For longitudinal data, use a prespecified visit-level or participant-level design; never let observations from one participant cross train/test partitions.

Required columns:
- `participant_id`: pseudonymous stable identifier (never name/email/device identifier).
- `target`: endpoint label for this specific experiment.
- `track`: e.g. `parkinsons`, `mci_dementia`, `multiple_sclerosis`, `stroke_aphasia`, `brain_lesions_mrs`.
- Numeric feature columns with units and extraction method documented.

Optional metadata excluded from predictors by default: `site`, `age`, `sex_at_birth`, `device_model`, `os_version`, `session_date`, `diagnosis_source`, `medication_state`.

Do not use participant IDs, filename-derived labels, post-outcome variables or target leakage. Keep demographics out of primary model unless preregistered; report demographic/device/site-only baselines and subgroup fairness analyses separately.

Example header (schema illustration only): `participant_id,target,track,site,voice_f0_mean,voice_jitter,tap_rate_hz,tap_interval_cv,gait_step_interval_cv,accel_rms`.
