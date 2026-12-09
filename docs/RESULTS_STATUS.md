# Results status
This file is a quick pointer. Full data provenance, participant-aware validation and metric tables are in docs/REAL_DATA_RESULTS.md.

Real experiments already run:
- UCI PD voice: subject-level nested CV AUC 0.839, balanced accuracy 0.625, sensitivity 0.875, specificity 0.375.
- UCI PD telemonitoring: UPDRS regression below mean baseline (negative R²).
- ALAMEDA PD symptom targets: mostly near chance, 11 subjects only.
- ALAMEDA stroke rehab task recognition: BAcc 0.235, macro-F1 0.230; 11 people, 14 tasks.
- Stroke sensor-to-clinical correlation analysis: 11 people and 282 comparisons; none survives BH correction.
- ALAMEDA MS Smart Belt: real sensor traces but no diagnosis/severity labels; 4 time-linked insole/EDSS records, not enough to train.
- MRS: pooled meta-analysis reference data, not patient spectra.

GitHub Actions downloads public ALAMEDA files, verifies checksums, executes experiments and stores reports/models/plots as 30-day artifacts. Software tests and workflow success are not clinical validation.


BarKA-MS: Open Fitbit and clinical dataset integrated into the automated workflow (Zenodo 17485784). Participant-grouped fatigue-regression experiment added; results are pending execution. This is an MS-only fatigue-monitoring task, not diagnosis.
