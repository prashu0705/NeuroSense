# Dataset acquisition and source register

Check the source's live access terms, licence, consent scope, data-use agreement and label provenance before reuse. Data stay local; never commit raw participant files or recordings to the public repo.

## Multiple sclerosis — mobile and wearable cohort
**Modeling Multiple Sclerosis using Mobile and Wearable Sensor Data**
- Official record: https://zenodo.org/records/10497826 (DOI: 10.5281/zenodo.10497826)
- 2024 cohort: 74 people with MS and 30 healthy controls.
- Modalities include arm-worn heart-rate, smartphone app data (e.g. phone locks), hospital health-record variables and validated self-report questionnaires.
- Archive is about 3 GB. List assets with `python scripts/fetch_zenodo.py --record 10497826 --list`; download only a selected filename with checksum verification.
- Nature npj Digital Medicine data/code availability: https://www.nature.com/articles/s41746-024-01025-8
- Small feasibility cohort; avoid broad generalisation claims.

## Parkinson's — mPower
- Synapse portal: https://www.synapse.org/Synapse:syn4993293/datasets/
- Includes mobile touchscreen, accelerometer, microphone, gyroscope and magnetometer; tasks include phonation, gait, motor coordination and cognition.
- Qualified researcher access, validated Synapse account, data-use statement and terms apply. Use `scripts/synapse_download.py` only after authorisation.
- Study help/consent: https://parkinsonmpower.org/study/help and https://parkinsonmpower.org/study/consent
- Research code: https://github.com/Sage-Bionetworks/mPowerRerun and https://github.com/GuanLab/PDDB
- Verify the distinction between self-report and clinical labels.

## MCI / dementia — DementiaBank
- Access tiers: https://talkbank.org/dementia/access.html
- Most participant data are controlled access; registered established researchers request access and agree to TalkBank Ground Rules.
- Speech, transcripts and structured interview tasks can support specific cognitive/language research. Account for age, language, education and recording protocol confounds.

## Stroke / aphasia — AphasiaBank
- https://aphasia.talkbank.org/
- Check current TalkBank terms. Use for aphasia/language function research, not as an all-stroke diagnostic dataset. Predefine a functional endpoint.

## Epilepsy — EEG cohort (not phone sensor diagnosis)
- CHB-MIT Scalp EEG Database: https://physionet.org/content/chbmit/1.0.0/
- Use established EEG data and event annotations for seizure research. Phone motion and camera PPG are not seizure detectors.

## Alzheimer's / MCI imaging cohort (separate candidate)
- ADNI data access: https://adni.loni.usc.edu/data-samples/access-data/
- Requires application and data-use commitments. This is not a smartphone cohort; do not merge it with mobile cohorts without matched participants and compatible outcomes.

## Brain lesions / tumours — separate MRS extension
- Mendeley current v3 page: https://data.mendeley.com/datasets/v3gwhkyjsg/3
- DOI: https://doi.org/10.17632/v3gwhkyjsg.3
- Data paper: https://pmc.ncbi.nlm.nih.gov/articles/PMC11803204/
- Paper describes MRI, MRS and expert diagnoses acquired at 1.5 T. Check the v3 page for downloadable files before assuming the archive is available; its metadata and file-list presentations have differed.
- MRSDB: https://mrsdb.spectroscopy.org/
- Osprey: https://github.com/schorschinho/osprey ; FID-A: https://github.com/CIC-methods/FID-A
- Record scanner vendor, field strength, sequence, TE/TR, voxel, fitting-software version, linewidth, SNR and CRLB/uncertainty.

## Intake checklist
Read data descriptor; verify licence/DUA/consent and redistribution conditions; record version/access date/hash; document cohort/labels/endpoint/metadata; define participant splits before modelling; inspect modality missingness; keep raw data outside Git.
