# Harmonised feature-table contract

One row = one participant-level observation for a prespecified analysis window. If the source has repeat visits, either use a preregistered participant aggregation or use a longitudinal design with all records from one participant kept in the same split.

Required:
- `participant_id`: pseudonymous stable identifier, never a name/email/device identifier.
- `target`: endpoint label for this experiment.
- `track`: disease-specific track: `parkinsons`, `mci_dementia`, `multiple_sclerosis`, `stroke_aphasia`, `epilepsy_eeg`, `brain_lesions_mrs`.
- Numeric feature columns with units and extraction methods documented.

Optional metadata excluded from predictors by default: `site`, `age`, `sex_at_birth`, `device_model`, `os_version`, `session_date`, `diagnosis_source`, `medication_state`.

Never use participant ID, label-derived filenames, post-outcome fields or clinical decisions made after the prediction time as predictors. Missing modality is missing, not zero. Only compare/fuse modalities with matched participants and compatible time windows. Record source cohort and site.

Example header (illustrative, not patient data):
`participant_id,target,track,site,voice_rms,tap_rate_hz,tap_interval_cv,accel_magnitude_rms,ppg_hr_bpm,ppg_rmssd_ms`
