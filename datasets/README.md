# Dataset acquisition and source register

Check each live source's licence, consent scope, data-use agreement, label provenance and publication terms before reuse. Datasets remain local; do not commit raw participant files or recordings.

## Multiple sclerosis — mobile and wearable cohort
**Modeling Multiple Sclerosis using Mobile and Wearable Sensor Data**
- Official record: https://zenodo.org/records/10497826 (DOI: 10.5281/zenodo.10497826)
- 2024 cohort: 74 people with MS and 30 healthy controls.
- Modalities include arm-worn heart rate, smartphone app data (e.g. phone locks), hospital health-record variables and validated self-report questionnaires.
- Archive is about 3 GB. List files: `python scripts/fetch_zenodo.py --record 10497826 --list`. Download a selected filename with `--filename NAME --allow-large`; the script verifies the record checksum.
- Data paper/code: https://www.nature.com/articles/s41746-024-01025-8
- Small feasibility cohort; avoid generalisability claims.

## Parkinson's — mPower
- Synapse portal: https://www.synapse.org/Synapse:syn4993293/datasets/
- Mobile touchscreen, accelerometer, microphone, gyroscope and magnetometer; tasks include phonation, gait, motor coordination and cognition.
- Requires qualified researcher access, validated Synapse account, data-use statement and terms. After authorisation, set `SYNAPSE_AUTH_TOKEN`, install `pip install synapseclient`, select the approved entity ID and use `scripts/synapse_download.py`.
- Study help/consent: https://parkinsonmpower.org/study/help and https://parkinsonmpower.org/study/consent
- Reproduction and related code: https://github.com/Sage-Bionetworks/mPowerRerun ; https://github.com/GuanLab/PDDB
- Verify which labels are self-reported and which are clinical.

## MCI / dementia — DementiaBank
- Access tiers: https://talkbank.org/dementia/access.html
- Most participant data are controlled access; registered established researchers request access and agree to TalkBank Ground Rules.
- Speech/transcripts/structured interview tasks can support cognitive-language research. Account for language, age, education and recording confounders.

## Stroke / aphasia — AphasiaBank
- https://aphasia.talkbank.org/
- Confirm current access terms. Use for aphasia/language-function research, not all-stroke diagnosis.

## Epilepsy — EEG cohort
- CHB-MIT Scalp EEG Database: https://physionet.org/content/chbmit/1.0.0/
- Use established EEG records and expert event annotations. Phone movement/PPG is not a seizure detector.

## Alzheimer's / MCI imaging
- ADNI access: https://adni.loni.usc.edu/data-samples/access-data/
- Requires application and data-use commitments. Imaging cohort is not a smartphone cohort; do not merge unrelated cohorts.

## Brain lesions / tumours — separate MRS extension
- Current Mendeley v3 page: https://data.mendeley.com/datasets/v3gwhkyjsg/3
- DOI: https://doi.org/10.17632/v3gwhkyjsg.3 ; data paper: https://pmc.ncbi.nlm.nih.gov/articles/PMC11803204/
- Paper describes MRI, MRS and expert diagnoses acquired at 1.5 T. Verify version 3's current downloadable files before assuming the archive is retrievable; live catalogue representations have differed.
- MRSDB: https://mrsdb.spectroscopy.org/
- Osprey: https://github.com/schorschinho/osprey ; FID-A: https://github.com/CIC-methods/FID-A
- Record vendor, field strength, sequence, TE/TR, voxel, fitting software/version, linewidth, SNR and CRLB/uncertainty.

## Intake checklist
Read data descriptor; verify licence/DUA/consent; record version/access date/hash; document cohort, labels, endpoint and metadata; define participant splits before modelling; inspect modality missingness; keep raw files outside Git.
