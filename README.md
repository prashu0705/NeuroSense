# NeuroSense
**A modular research platform for disease-specific neurological digital biomarkers, with a separately evaluated brain MRS/MRSI extension.**

> Research software only. Not a medical device or diagnostic tool. Never use outputs for diagnosis, triage, emergency detection or treatment decisions.

## Real datasets now integrated
- **Parkinson's voice classification:** UCI dataset 174, 195 recordings from 31 participants (23 PD, 8 healthy), with subject-held-out classification.
- **Parkinson's progression:** UCI dataset 189, 5,875 home voice recordings from 42 participants with early-stage PD; subject-held-out UPDRS regression.
- **Brain MRS reference:** open MRS meta-analysis tables with pooled healthy and clinical group metabolite estimates; descriptive group-level analysis only, not patient-level classification.
- **Multiple sclerosis movement data:** ALAMEDA Smart Belt Dataset, 17,135 samples of 100 Hz belt accelerometer/gyroscope data, downloaded and summarized by the real-data GitHub Actions workflow. The source does not supply healthy-control or clinical diagnosis labels, so this is exploratory mobility characterization only.

Dataset licences, limitations, provenance and citations are documented in `data/public/DATASET_ATTRIBUTION.md` and `datasets/README.md`.

## Run real experiments locally
```bash
pip install -e ".[dev,dashboard]"
pytest
python scripts/train_uci_parkinsons.py --data-dir data/public --output outputs/uci_parkinsons
python scripts/analyze_mrs_meta.py --clinical data/public/mrs_clinical_concentration_meta.csv \
 --healthy data/public/mrs_healthy_concentration_meta.csv --output outputs/mrs_meta
streamlit run dashboard/app.py
```
The experiment script uses subject-held-out splits. It must not be evaluated by randomly splitting recording rows.

## Multiple sclerosis dataset workflow
```bash
python scripts/fetch_zenodo.py --record 10782633 --list
python scripts/fetch_zenodo.py --record 10782633 --filename B4_MS_Jan_2024_cleaned.csv --output data/raw/alameda
python scripts/fetch_zenodo.py --record 10782633 --filename B6_MS_Jan_2024_cleaned.csv --output data/raw/alameda
python scripts/process_alameda_ms.py --input data/raw/alameda/B4_MS_Jan_2024_cleaned.csv data/raw/alameda/B6_MS_Jan_2024_cleaned.csv --output outputs/alameda_ms
```
This source provides MS belt sensor signals but no disease-control labels; do not train an MS diagnosis model on it.

## CI and generated outputs
GitHub Actions runs software tests plus the real UCI experiments, MRS descriptive analysis and ALAMEDA MS sensor inspection. Results, plots, model checkpoints and processed sensor summaries are uploaded as a workflow artifact. Metrics are generated from source data at run time; no placeholder results are committed.
