# NeuroSense
**A modular research platform for disease-specific neurological digital biomarkers, with a separately evaluated brain MRS/MRSI extension.**

> Research software only. Not a medical device or diagnostic tool. Never use model outputs for diagnosis, triage, emergency detection, or treatment decisions.

## Scope: multiple neurological research tracks

NeuroSense is not a universal brain-disease classifier. Each condition needs its own cohort, label provenance, endpoint, and validation.

| Track | Candidate signals | Research endpoint |
|---|---|---|
| Parkinson's disease | Voice, tapping, gait/IMU | Digital motor and speech phenotypes |
| MCI / dementia | Speech, language, structured cognitive tasks | Cohort-specific cognitive/language phenotype |
| Multiple sclerosis | Gait, balance, hand motor tasks, fatigue and wearable signals | Mobility / symptom burden |
| Stroke / aphasia recovery | Speech/language, upper-limb task performance | Functional impairment or longitudinal recovery |
| Epilepsy | Clinician-confirmed event diary; EEG in separate datasets | Event characterization; phone motion is exploratory only |
| Brain lesions / tumours | MRS/MRSI metabolite profiles | Separate spectroscopy-based lesion classification |

Phone sensors do not measure brain metabolites. MRS remains a separate analysis track. Cross-modal fusion is permitted only for matched participant-level smartphone + MRS data with compatible labels and protocol metadata.

## Repository layout

- `flutter_app/`: Flutter acquisition app prototype (voice, tapping, motion).
- `backend/`: FastAPI research API.
- `neurosense/`: signal processing, dataset schema, training and MRS module.
- `datasets/`: source manifest, acquisition notes and feature contract.
- `experiments/`: pre-registered experiment plan and configs.
- `dashboard/`: Streamlit results viewer.
- `docs/`: protocol, paper outline, ethics, data dictionary and references.
- `.github/workflows/`: CI tests.

## Quick start — Python

Python 3.10–3.12 recommended.

```bash
python -m venv .venv
source .venv/bin/activate
pip install -e ".[dev,dashboard]"
pytest
```

Build a participant-level harmonised CSV using `datasets/FEATURE_SCHEMA.md`. Then:

```bash
neurosense validate --input /path/to/features.csv
neurosense train --input /path/to/features.csv --target target --group participant_id --track parkinsons --output outputs/parkinsons
streamlit run dashboard/app.py
```

The training pipeline uses participant-grouped holdout and GroupKFold cross-validation. It saves fitted baselines, metrics JSON, and diagnostic plots. No metrics are included until real, legally accessed data are analysed.

## Flutter

```bash
cd flutter_app
flutter pub get
flutter run
```

Add microphone permissions to Android/iOS platform manifests; see `flutter_app/README.md`. The app saves locally and does not silently upload raw recordings. Device sampling rates differ.

## Dataset acquisition

See `datasets/README.md` and `datasets/manifest.yaml`. Some sources require registration, data-use agreements, ethics approval or researcher credentials. Verify each record's latest licence, cohort, labels and permitted use. Never commit participant data, identifiable recordings, access tokens or consent documents.

## Research integrity

- Split by participant before feature selection, scaling, imputation or tuning.
- Keep external sites/cohorts untouched until final evaluation.
- Do not conflate self-reported and clinician-confirmed labels.
- Do not treat absent modalities as zero.
- Do not fuse unrelated MRS and smartphone cohorts.
- Report balanced accuracy, macro-F1, sensitivity, specificity, AUROC/AUPRC, calibration and confidence intervals, not accuracy alone.
- Report subgroup performance and device/site shift where sample sizes permit.
- No fabricated results. Software unit tests are not clinical validation.

## MRS extension

The MRS module accepts metabolite/QC tables exported from specialist processing. Use validated tools such as Osprey or FID-A for raw spectroscopy processing and record sequence, TE/TR, field strength, voxel, vendor, linewidth, SNR and fitting uncertainty/CRLB. NeuroSense does not replace clinical spectral fitting or radiology review.

## Ethics and safety

Prospective collection requires institutional ethics approval, informed consent, clinician-defined endpoints, withdrawal/deletion procedures and secure storage. No clinical decision support is provided.
