# NeuroSense setup and experiment runbook

This runbook assumes that the repository has been cloned and the user has the right to access the selected dataset.

## A. Environment
```bash
python -m venv .venv
source .venv/bin/activate
pip install -e ".[dev,dashboard]"
pytest
```
For an Android/iOS acquisition build, install Flutter stable and Xcode/Android Studio as appropriate, then:
```bash
cd flutter_app
flutter pub get
flutter run
```
Generate platform folders if missing with `flutter create . --platforms=android,ios`, then add microphone/camera usage descriptions and inspect OS permissions. Do not begin prospective collection without ethics approval and consent.

## B. MS mobile/wearable cohort (Zenodo)
1. Read the dataset paper and current record, licence, README and data dictionary.
2. List the real filenames and sizes:
```bash
python scripts/fetch_zenodo.py --record 10497826 --list
```
3. Choose a source filename shown by the listing; after checking local disk/storage and terms:
```bash
python scripts/fetch_zenodo.py --record 10497826 --filename "Dataset.zip" --output data/raw/ms --allow-large
python scripts/inspect_archive.py data/raw/ms/Dataset.zip
```
4. Inspect source data dictionary and identify participant, endpoint, modality and numeric feature columns. Do not guess column semantics.
5. Harmonise with a mapping appropriate to the actual downloaded file:
```bash
python scripts/map_features.py --input path/to/source.csv --output data/processed/ms_features.csv \
 --participant-col participant_id --target-col cohort_label --track multiple_sclerosis \
 --features feature_1,feature_2,feature_3
```
Replace example column names with the exact official schema. Keep self-report and clinical labels distinct.

## C. Parkinson's mPower (Synapse qualified-researcher access)
1. Complete Synapse's qualification, data-use statement and terms.
2. Select the permitted file/entity in the Synapse portal; do not assume every study entity is available to every researcher.
3. Install `pip install synapseclient` and set `SYNAPSE_AUTH_TOKEN` in your local environment (never commit it).
4. Download only the selected entity:
```bash
python scripts/synapse_download.py --synapse-id synXXXXXXXX --output data/raw/mpower
```
5. Use official mPower data dictionary and task metadata to produce features. Record whether diagnosis is self-reported or clinician-assessed.

## D. DementiaBank / AphasiaBank / ADNI / EEG
- DementiaBank: follow access tiers and controlled-access application at https://talkbank.org/dementia/access.html. Most data are not anonymous open downloads.
- AphasiaBank: follow current TalkBank access and terms at https://aphasia.talkbank.org/.
- ADNI: obtain account/application approval and data-use agreement at https://adni.loni.usc.edu/data-samples/access-data/.
- CHB-MIT EEG: download only under PhysioNet's current credentialing/terms at https://physionet.org/content/chbmit/1.0.0/. This is an EEG track, not phone sensing.
Do not write an automated downloader that bypasses any controlled portal.

## E. Independent MRS extension
1. Open the current Mendeley dataset version and confirm the files are actually available for download; the catalogue and version-comparison views have not always presented consistent file availability.
2. Read the data paper: https://pmc.ncbi.nlm.nih.gov/articles/PMC11803204/.
3. Process the raw spectroscopy through a specialist workflow (e.g. Osprey/FID-A) and export metabolite estimates and QC fields. Record scanner, field strength, sequence, TE/TR, voxel, fitting software/version, linewidth, SNR and CRLB.
4. Run study-defined quality control:
```bash
python scripts/validate_mrs_table.py --input data/raw/mrs/metabolites.csv \
 --output data/processed/mrs_qc.csv --max-crlb 20 --min-snr 5 --max-linewidth 10
```
These values are only initial configurable parameters. Justify/adjust them for the actual scanner, acquisition and fitting method before analysis.
5. Train the MRS model separately:
```bash
neurosense validate --input data/processed/mrs_qc.csv
neurosense train --input data/processed/mrs_qc.csv --target target --group participant_id \
 --track brain_lesions_mrs --output outputs/brain_lesions_mrs
```
Do not combine MRS data from unrelated patients with smartphone records.

## F. Train a disease-specific phone/wearable model
```bash
neurosense validate --input data/processed/ms_features.csv
neurosense train --input data/processed/ms_features.csv --target target --group participant_id \
 --track multiple_sclerosis --output outputs/multiple_sclerosis
streamlit run dashboard/app.py
```
Each track needs its own feature table and target. For early experiments, start with the smaller transparent baselines. Do not use the held-out test set for feature/model selection. Keep sites/devices external if possible.

## G. Deliver the report
For each track archive:
- source version, licence/DUA and data dictionary;
- participant counts and exclusions;
- label provenance, modality coverage and missingness;
- participant train/test split strategy;
- metrics, 95% participant-bootstrap intervals, ROC/PR/confusion/permutation importance plots;
- device/site/subgroup analysis where adequately powered;
- known failure modes and external-validation status.

Only dataset-backed experiments belong in a paper's Results section. CI passing confirms software tests; it is not clinical validation.
