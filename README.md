# NeuroSense
**A modular research platform for disease-specific neurological digital biomarkers, with a separately evaluated brain MRS/MRSI extension.**

> Research software only. Not a medical device or diagnostic tool. Never use outputs for diagnosis, triage, emergency detection, or treatment decisions.

## Disease-specific research tracks

| Track | Candidate signals | Research endpoint |
|---|---|---|
| Parkinson's disease | Voice, tapping, gait/IMU | Motor and speech digital phenotypes |
| MCI / dementia | Speech, language and cognitive tasks | Cohort-specific cognitive/language phenotype |
| Multiple sclerosis | Gait, balance, hand motor tasks, fatigue and wearable signals | Mobility/symptom burden |
| Stroke / aphasia recovery | Speech/language and upper-limb task performance | Functional impairment / recovery |
| Epilepsy | Clinician-confirmed event diary; EEG in separate cohorts | Event characterization; phone motion is exploratory only |
| Brain lesions / tumours | MRS/MRSI | Separate spectroscopy-based lesion analysis |

There is no universal phone-based brain-disease detector. Every track needs its own cohort, label provenance, endpoint and external validation. Phone sensors do not measure brain metabolites. MRS remains a separate module; cross-modal fusion is valid only with matched participant-level phone + MRS records and compatible labels.

## Repository

- `flutter_app/`: Flutter acquisition prototype: voice, finger tapping, IMU and experimental camera-PPG.
- `backend/`: FastAPI research API.
- `neurosense/`: signal processing, schema, training and MRS QC.
- `datasets/`: data sources, licences/access notes and schemas.
- `scripts/`: explicit dataset download, archive inspection and tabular harmonisation helpers.
- `dashboard/`: Streamlit results viewer.
- `docs/`: research protocol, paper outline, ethics and results status.
- `.github/workflows/`: Python and Flutter CI.

## Python setup

Python 3.10–3.12:
```bash
python -m venv .venv
source .venv/bin/activate
pip install -e ".[dev,dashboard]"
pytest
```

## Dataset acquisition

See `datasets/README.md`. Start by listing the official Zenodo record files:
```bash
python scripts/fetch_zenodo.py --record 10497826 --list
```
Download a chosen file only after reviewing its size and terms:
```bash
python scripts/fetch_zenodo.py --record 10497826 --filename Dataset.zip --output data/raw/ms --allow-large
python scripts/inspect_archive.py data/raw/ms/Dataset.zip
```
The MS archive is about 3 GB. The script verifies the repository-provided checksum. mPower and DementiaBank have researcher/controlled-access requirements; see source guides. MRS dataset version 3 is described in the data paper, but the current Mendeley version's file listing should be verified before assuming a file is downloadable.

**Never commit raw participant files, audio, clinical metadata, access tokens or consent forms.** Git LFS is not a substitute for data-use permissions.

## Harmonise and train

One row per participant/defined analysis window; see `datasets/FEATURE_SCHEMA.md`.
```bash
python scripts/map_features.py --input path/to/source.csv --output data/processed/features.csv \
  --participant-col subject_id --target-col diagnosis --track multiple_sclerosis \
  --features feature_a,feature_b,feature_c
neurosense validate --input data/processed/features.csv
neurosense train --input data/processed/features.csv --target target --group participant_id \
  --track multiple_sclerosis --output outputs/multiple_sclerosis
streamlit run dashboard/app.py
```
Training uses participant-grouped, stratified holdout and grouped CV, four baselines, confidence intervals, calibration/ROC/PR plots and permutation importance. No medical metrics are included until a real, legally accessed cohort has been analysed.

## MRS extension

Use specialist spectroscopy software (e.g. Osprey/FID-A) for raw MRS processing and fitting. NeuroSense imports metabolite + QC tables and filters using **study-configured** thresholds. Record field strength, vendor, sequence, TE/TR, voxel, linewidth, SNR, fitting-software version and CRLB/uncertainty. Do not treat different acquisition protocols as interchangeable.

## Ethics and reproducibility

Split by participant before preprocessing, feature selection, scaling or tuning. Do not fuse unrelated cohorts or zero-fill absent modalities. Report cohort flow, missingness, balanced accuracy, macro-F1, sensitivity, specificity, AUROC/AUPRC, calibration, participant-bootstrap CIs, subgroup and external-site performance. Distinguish self-report from clinician-confirmed labels. Prospective collection requires ethics approval, consent, withdrawal/deletion process, secure storage and safe task protocols.
