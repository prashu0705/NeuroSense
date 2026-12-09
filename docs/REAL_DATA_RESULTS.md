# NeuroSense — real dataset experiment results (9 December 2026)

The measurements below come from downloaded public data. Results are exploratory, not clinical validation.

## UCI Parkinson's voice classification (dataset 174)
Source: https://archive.ics.uci.edu/dataset/174/parkinsons (CC BY 4.0). 195 recordings. The UCI metadata reports 31 people (23 PD, 8 healthy), while the distributed CSV parses to 32 participant IDs and 24/8 labels. The discrepancy is documented rather than silently dropping a participant.

One median-aggregated row per participant; nested stratified participant-level CV; model selection inside each training fold. Out-of-fold pooled metrics:
- ROC-AUC 0.839; 95% participant-bootstrap CI 0.682–0.958.
- Balanced accuracy 0.625; sensitivity 0.875; specificity 0.375; macro-F1 0.634.
Low specificity and wide confidence intervals; small voice-only cohort. Not a useful validated diagnostic model.

## UCI Parkinson's telemonitoring (dataset 189)
5,875 voice recordings from 42 participants who already have early-stage Parkinson's. Targets are interpolated motor_UPDRS and total_UPDRS, so this is symptom-severity regression, not PD-vs-control classification. GroupShuffleSplit held out 11 subjects; 16 voice features were used, excluding age, sex, time and participant ID.
- motor_UPDRS Ridge: MAE 7.066, RMSE 8.464, R² -0.239; mean baseline MAE 6.484, RMSE 7.604.
- total_UPDRS Ridge: MAE 8.895, RMSE 10.507, R² -0.351; mean baseline MAE 7.343, RMSE 9.115.
Both models underperformed a simple mean baseline on held-out participants: negative result.

## ALAMEDA Parkinson's dyskinesia/tremor
Records: https://zenodo.org/records/10724649 and https://zenodo.org/records/10782573. Each CSV contains 4,151 symptom windows, 92 numeric accelerometer-derived features and 11 participants. These are within-PD motor symptom tasks, not PD diagnosis.
- Impact_dyskinesias: subject-weighted AUC 0.367, BAcc 0.458; dummy BAcc 0.500.
- Time_with_dyskinesias: AUC 0.449, BAcc 0.480; dummy 0.500.
- Constancy_of_rest: AUC 0.463, BAcc 0.476; dummy 0.500.
- Postural_tremor: AUC 0.385, BAcc 0.483; dummy 0.500.
- Rest_tremor: AUC 0.544, BAcc 0.538; dummy 0.500.
- Kinetic_tremor: not evaluated; positive examples occur in only one participant.
All near chance, only 11 people, so not clinically useful.

## ALAMEDA stroke rehabilitation activity
Source: https://zenodo.org/records/10785265. 1,260,000 50-Hz accelerometer samples from 11 participants and 14 rehabilitation activity classes. Five-second windows; participant-level GroupKFold.
- Subject-weighted accuracy 0.225; balanced accuracy 0.235; macro-F1 0.230.
- Most-frequent baseline: accuracy 0.102; balanced accuracy 0.071; macro-F1 0.013.
- Participant bootstrap 95% CI: BAcc 0.185–0.277; macro-F1 0.176–0.268.
This is activity recognition among stroke rehabilitation participants, not stroke diagnosis or severity prediction.

Clinical linkage: 11 people matched to mRS/NIHSS/MoCA/Berg/10-m walk/Barthel assessment tables; 47 features; 282 exploratory correlations. Largest raw association: x-z accelerometer correlation vs NIHSS, rho 0.843, p 0.0011, but BH q 0.316. No association survives multiple-testing correction.

## ALAMEDA MS Smart Belt / insole
Source: https://zenodo.org/records/10782633. B4/B6 sensor files have 6,981 and 10,154 samples respectively (17,135 total), 100-Hz accelerometer/gyroscope. This source contains no healthy-control or clinical severity labels; descriptive signal characterization only.

Insole bundle source: https://zenodo.org/records/10724684. 28 MS 6mWT summary JSONs from 18 participants; only 4 records strictly match EDSS annotations within 120 seconds. Too few for supervised prediction. The pipeline refuses to assign EDSS across mismatched visits.

## Brain MRS extension
Included source tables are pooled literature meta-analysis values (Gudmundson et al., 2023; https://doi.org/10.1016/j.ab.2023.115227), not individual patient spectra. Descriptive metabolite reference plots only. No downloadable patient-level lesion MRS data were verified from the previously cited Mendeley v3 record.

## Data access limits
mPower, DementiaBank, AphasiaBank, ADNI and ONDRI/Brain-CODE require researcher registration, application or governance approval. Do not use personal credentials or bypass these gates. NeuroMRI/BrainDx-10 (2026) is an open CC BY 4.0 25,963-image collection, but class/source confounding, source labels, augmented samples and no patient identifiers make patient-level evaluation impossible from the release alone. It has not been used for performance claims.

All repeated recordings were held together by participant for the relevant split. GitHub Actions downloads public ALAMEDA sources, verifies their checksums and publishes artifacts (30-day retention). CI success is not clinical validation.


## Additional real MS wearable cohort — BarKA-MS

Source record: https://zenodo.org/records/17485784 (CC BY 4.0). The workflow downloads the 196 MB minute-level Fitbit table and a clinical outcomes table containing participant-matched EDSS and FSMC fatigue scores at weeks 0, 4 and 8. It aggregates data by participant and phase, then uses grouped CV so the same participant's rehabilitation and home periods cannot cross folds. The intended endpoints are week-4 fatigue from Rehabilitation-phase signals and week-8 fatigue from Home-phase signals. The workflow result artifact will contain metrics, plots and hashed out-of-fold predictions; raw minute-level data are not included. This is fatigue monitoring research in an MS-only cohort, not MS diagnosis. Results are pending the new workflow run and will be added here only after execution.
