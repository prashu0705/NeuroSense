# Dataset acquisition and source register

Dataset discovery is not the same as permission to reuse. Check the live source record, data descriptor, licence, consent scope, access criteria and publication rules before download. Data remain local and are not committed to Git.

## 1. Multiple sclerosis — most immediately accessible digital cohort
**Modeling Multiple Sclerosis using Mobile and Wearable Sensor Data**
- Official record: https://zenodo.org/records/10497826
- DOI: https://doi.org/10.5281/zenodo.10497826
- 2024 dataset; 74 people with MS and 30 healthy controls.
- Modalities include arm-worn heart-rate measurements, smartphone app data (e.g. phone locks), hospital health-record fields and self-reported validated questionnaires.
- Archive is approximately 3 GB. Use `scripts/fetch_zenodo.py` to list and download selected files; checksum verification is included.
- It is a small feasibility cohort. Avoid high-capacity models and claims of broad generalisability.

## 2. Parkinson's — mPower
- Synapse study portal: https://www.synapse.org/Synapse:syn4993293
- mPower public researcher portal: https://www.synapse.org/Synapse:syn4993293/datasets/
- Device/task metadata include touchscreen, accelerometer, microphone, gyroscope and magnetometer; assessments include phonation, gait, motor coordination and cognition.
- Requires qualified researcher access, a validated Synapse account, data-use statement and terms. Do not scrape or bypass access.
- Reproduction code: https://github.com/Sage-Bionetworks/mPowerRerun
- Related code: https://github.com/GuanLab/PDDB
- Read label provenance carefully; reported outcomes and clinical assessments are not interchangeable.

## 3. MCI / dementia — DementiaBank
- Access tiers: https://talkbank.org/dementia/access.html
- The corpus has open, registration-required and controlled-access resources. Most participant data require registered established researcher status and a request/data-use agreement.
- Speech, transcripts and structured interview tasks can support language/cognition research.
- Language, education, age, interview task and microphone conditions are confounders.

## 4. Stroke / aphasia — AphasiaBank
- https://aphasia.talkbank.org/
- Check current registration and reuse conditions. Suitable for aphasia/language function research, not undifferentiated stroke diagnosis.
- Define a specific endpoint such as language impairment score or task performance.

## 5. Brain lesions / tumours — separate MRS/MRSI cohort
**Brain lesion MRI and co-related MRS Spectroscopy Dataset**
- Current version 3 page: https://data.mendeley.com/datasets/v3gwhkyjsg/3
- DOI: https://doi.org/10.17632/v3gwhkyjsg.3
- Data paper: https://pmc.ncbi.nlm.nih.gov/articles/PMC11803204/
- Data paper describes MRI, MRS and expert diagnosis; acquisition at 1.5 T at Al-Andalus Oncology Centre. Version 3's live files must be inspected before assuming downloadable archive availability.
- Mendeley version 3 metadata page lists CC BY 4.0; confirm the exact file/version licence and patient-level linkage before reuse.
- MRSDB catalogue: https://mrsdb.spectroscopy.org/
- Osprey: https://github.com/schorschinho/osprey
- FID-A: https://github.com/CIC-methods/FID-A
- Do not use the dataset as a general neurodegeneration cohort; its described scope is brain lesions.

## 6. Epilepsy
Ordinary phone motion/PPG cannot diagnose seizures. For epilepsy model development, use labelled EEG cohorts with appropriate permissions and clinician-confirmed event labels; treat phone event diaries as exploratory patient-reported context only.

## Required intake record
For every dataset version, save: source URL/DOI, date accessed, licence/terms, source paper, cohort size, participant count, endpoint, label provenance, modality availability, file checksums, site/device details, inclusion/exclusion criteria and missingness. Do not place raw files in this repository.
