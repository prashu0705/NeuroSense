# NeuroSense
**A modular neurological research platform combining smartphone digital biomarkers, disease-specific datasets and a separate brain MRS/MRSI extension.**

Research prototype only. Not a medical device or diagnostic tool. Do not use model outputs for diagnosis, triage, emergency detection or treatment decisions.

## Real datasets used
- UCI Parkinson voice classification (195 recordings; participant-level nested CV).
- UCI Parkinson telemonitoring (5,875 recordings; 42 diagnosed PD participants; UPDRS severity regression).
- ALAMEDA Parkinson dyskinesia/tremor data (4,151 windows each, 11 participants; symptom-window classification).
- ALAMEDA stroke rehabilitation activity data (1.26M 50-Hz samples, 11 participants, 14 activity tasks; patient-held-out activity recognition).
- ALAMEDA MS Smart Belt (17,135 100-Hz accelerometer/gyroscope samples) and smart-insole summaries with strict time-matched EDSS annotations.
- Brain MRS pooled meta-analysis reference tables (literature group summaries, not patient spectra).

Complete metrics, dataset sources and limitations: docs/REAL_DATA_RESULTS.md. Raw ALAMEDA downloads, models, plots and evaluation reports are available through the NeuroSense Real Dataset Experiments workflow artifacts (30-day retention); raw clinical files are not kept permanently in the public Git tree.

## Results at a glance
- PD voice: ROC-AUC 0.839, BAcc 0.625, sensitivity 0.875, specificity 0.375 (small cohort; not clinical validation).
- PD UPDRS severity regressors did worse than mean baselines.
- ALAMEDA PD symptom models were near chance.
- Stroke rehab task recognition: BAcc 0.235, macro-F1 0.230 vs dummy macro-F1 0.013. This is activity recognition, not stroke detection.
- MS belt data lack case/control or per-window severity labels; 4 strict insole/EDSS matches only.
- MRS data are pooled meta-analysis summaries, not individual spectra.

## Run locally
Python 3.10–3.12:
```bash
pip install -e ".[dev,dashboard]"
pytest
python scripts/train_uci_parkinsons.py --data-dir data/public --output outputs/uci_parkinsons
python scripts/analyze_mrs_meta.py --clinical data/public/mrs_clinical_concentration_meta.csv --healthy data/public/mrs_healthy_concentration_meta.csv --output outputs/mrs_meta
streamlit run dashboard/app.py
```
ALAMEDA downloads and model runs are documented in docs/SETUP_AND_RUNBOOK.md and automated in .github/workflows/real-datasets.yml.

## Disease-specific scope
There is no universal brain disease classifier. Parkinson symptom labels, MS wearable summaries, stroke rehabilitation activity, and MRS reference measurements represent different cohorts and endpoints. Do not fuse unrelated cohorts or infer a diagnosis from an activity class.

mPower/DementiaBank/ADNI/ONDRI access requires research terms or approval. New human collection requires ethics approval, consent and secure handling. See docs/ETHICS_AND_PRIVACY.md.
