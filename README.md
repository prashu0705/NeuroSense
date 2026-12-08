# NeuroSense
**A modular research platform for disease-specific neurological digital biomarkers, with a separately evaluated brain MRS/MRSI extension.**

> Research software only. Not a medical device or diagnostic tool. Never use outputs for diagnosis, triage, emergency detection or treatment decisions.

## Disease-specific tracks

| Track | Candidate signals | Research endpoint |
|---|---|---|
| Parkinson's disease | Voice, tapping, gait/IMU | Motor and speech digital phenotypes |
| MCI / dementia | Speech, language and cognitive tasks | Cohort-specific cognitive/language phenotype |
| Multiple sclerosis | Gait, balance, fatigue and wearable signals | Mobility/symptom burden |
| Stroke / aphasia recovery | Speech/language and upper-limb tasks | Functional impairment / recovery |
| Epilepsy | Clinician-confirmed event diary; EEG cohort | Event characterization; phone motion is exploratory only |
| Brain lesions / tumours | MRS/MRSI | Separate spectroscopy-based lesion analysis |

There is no universal phone-based brain-disease detector. Every track needs its own cohort, label provenance, endpoint and validation. Phone sensors do not measure brain metabolites. MRS remains a separate module; cross-modal fusion is valid only with matched participant-level phone + MRS records.

## Repository
- `flutter_app/`: Flutter acquisition (voice, finger tapping, IMU and experimental camera PPG).
- `backend/`: FastAPI research API.
- `neurosense/`: signal processing, schema, grouped training and MRS QC.
- `datasets/`: source register, access conditions and feature schema.
- `scripts/`: Zenodo download/checksum, Synapse download, archive inspection and feature mapping.
- `dashboard/`: Streamlit results viewer.
- `docs/`: research protocol, paper outline, ethics, runbook and results status.
- `.github/workflows/`: Python + Flutter CI.

## Python setup
Python 3.10–3.12:
```bash
python -m venv .venv
source .venv/bin/activate
pip install -e ".[dev,dashboard]"
pytest
```

## Datasets
Use `docs/SETUP_AND_RUNBOOK.md` for exact acquisition and modelling commands. Start with the official MS mobile/wearable Zenodo record:
```bash
python scripts/fetch_zenodo.py --record 10497826 --list
```
Only download a selected source file after reviewing size and terms. The MS archive is ~3 GB. mPower and DementiaBank have researcher/controlled-access requirements. The MRS lesion dataset's current Mendeley version/file availability must be verified before download.

Never commit raw participant files, recordings, clinical metadata, tokens or consent documents.

## Train and dashboard
Prepare a participant-level harmonised table using `datasets/FEATURE_SCHEMA.md`:
```bash
neurosense validate --input data/processed/features.csv
neurosense train --input data/processed/features.csv --target target --group participant_id \
 --track multiple_sclerosis --output outputs/multiple_sclerosis
streamlit run dashboard/app.py
```
Training runs stratified participant-grouped holdout/CV, four transparent baselines, bootstrap intervals, model comparison, confusion, ROC/PR and permutation-importance plots. Metrics are generated only from supplied real data; no benchmark values are fabricated.

## MRS extension
Use specialist MRS processing (e.g. Osprey/FID-A) and export metabolite/QC tables. NeuroSense applies study-configured QC and trains MRS separately. Record scanner vendor, field strength, sequence, TE/TR, voxel, fitting version, linewidth, SNR and CRLB/uncertainty.

## Ethics and reproducibility
Split by participant before preprocessing/feature selection/tuning. Keep external cohorts untouched. Do not conflate self-reported and clinician labels, zero-fill absent modalities or fuse unrelated cohorts. Report cohort flow, missingness, balanced accuracy, macro-F1, sensitivity, specificity, AUROC/AUPRC, calibration, confidence intervals, subgroup and external-site performance. Prospective collection requires ethics approval, consent, safe task procedures and secure storage.
