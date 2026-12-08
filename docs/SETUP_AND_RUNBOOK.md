# NeuroSense setup and experiment runbook

## A. Environment
```bash
python -m venv .venv
source .venv/bin/activate
pip install -e ".[dev,dashboard]"
pytest
```
For Flutter, install Flutter stable and platform tooling, then `cd flutter_app && flutter pub get && flutter run`. If missing, create iOS/Android folders with `flutter create . --platforms=android,ios`. Add microphone/camera permission descriptions. Never collect prospective human data without ethics approval and informed consent.

## B. Smartphone session collection and feature extraction
Run the Flutter acquisition app; export one session JSON. It records tapping and motion timestamps, voice WAV path and optional camera-PPG sample series. Use a pseudonymous study participant code and a label from the approved study design:
```bash
python scripts/session_to_features.py --session /path/to/session.json \
 --participant-id P001 --target case --track parkinsons \
 --output data/processed/P001.csv
```
Repeat for each approved participant, combine one participant-level row per analysis window, and document how multiple sessions were aggregated. Do not infer labels from sensor traces or file names.

## C. MS mobile/wearable cohort (Zenodo)
```bash
python scripts/fetch_zenodo.py --record 10497826 --list
python scripts/fetch_zenodo.py --record 10497826 --filename "Dataset.zip" --output data/raw/ms --allow-large
python scripts/inspect_archive.py data/raw/ms/Dataset.zip
```
The archive is ~3 GB. Check the live record, selected filename, data dictionary and licence. Map only source columns whose meaning you understand:
```bash
python scripts/map_features.py --input path/to/source.csv --output data/processed/ms.csv \
 --participant-col subject_id --target-col cohort_label --track multiple_sclerosis \
 --features numeric_feature_1,numeric_feature_2
```

## D. Parkinson's mPower (qualified Synapse access)
Complete Synapse qualification/terms; select an approved file ID; set `SYNAPSE_AUTH_TOKEN`; install `pip install synapseclient`:
```bash
python scripts/synapse_download.py --synapse-id synXXXXXXXX --output data/raw/mpower
```
Use official mPower data dictionary. Keep self-reported and clinical labels distinct.

## E. DementiaBank / AphasiaBank / ADNI / EEG
DementiaBank: https://talkbank.org/dementia/access.html (most participant data controlled access). AphasiaBank: https://aphasia.talkbank.org/ (follow TalkBank terms). ADNI: https://adni.loni.usc.edu/data-samples/access-data/ (application/data-use). CHB-MIT EEG: https://physionet.org/content/chbmit/1.0.0/ (current credentialing/terms). Do not bypass controlled portals.

## F. Independent MRS extension
Check the current Mendeley dataset version and verify downloadable files; read https://pmc.ncbi.nlm.nih.gov/articles/PMC11803204/. Process spectra with specialist software (Osprey/FID-A), export metabolites and QC fields, and retain sequence/TE/TR/field strength/vendor/voxel/fitting version/linewidth/SNR/CRLB:
```bash
python scripts/validate_mrs_table.py --input data/raw/mrs/metabolites.csv \
 --output data/processed/mrs_qc.csv --max-crlb 20 --min-snr 5 --max-linewidth 10
neurosense train --input data/processed/mrs_qc.csv --target target --group participant_id \
 --track brain_lesions_mrs --output outputs/brain_lesions_mrs
```
QC values are initial configurable parameters; justify them for the acquisition/fitting pipeline. Do not fuse unrelated MRS and phone cohorts.

## G. Train a condition-specific model and view outputs
```bash
neurosense validate --input data/processed/ms.csv
neurosense train --input data/processed/ms.csv --target target --group participant_id \
 --track multiple_sclerosis --output outputs/multiple_sclerosis
streamlit run dashboard/app.py
```
Keep external sites untouched. Use matched-subject late fusion only. Report cohort flow, class balance, missingness, metrics, confidence intervals, plots, subgroup results and external-validation status. CI success is software validation only, not clinical validation.
