# Real dataset register

Check each official record's version, licence, consent scope and data-use rules before reuse. Large clinical datasets are fetched into Actions artifacts, not permanently copied into the public Git tree.

## Persistently included
- UCI Parkinson's voice dataset 174: https://archive.ics.uci.edu/dataset/174/parkinsons — 195 recordings; subject-level classification; CC BY 4.0.
- UCI Parkinson's telemonitoring dataset 189: https://archive.ics.uci.edu/dataset/189/parkinsons+telemonitoring — 5,875 recordings from 42 diagnosed PD participants; UPDRS regression only.
- MRS meta-analysis tables: https://github.com/agudmundson/mrs-database — pooled group-level literature measurements, not patient spectra.

## Downloaded by NeuroSense Real Dataset Experiments
- ALAMEDA PD dyskinesia: https://zenodo.org/records/10724649 — 4,151 symptom windows, 11 participants, 92 accelerometer-derived features.
- ALAMEDA PD tremor: https://zenodo.org/records/10782573 — 4,151 windows, 11 participants, four symptom targets.
- ALAMEDA MS Smart Belt: https://zenodo.org/records/10782633 — B4/B6, 17,135 total sensor samples, 100 Hz; no control/clinical severity labels in this record.
- ALAMEDA smart insoles: https://zenodo.org/records/10724684 — derived gait summary JSON and annotation workbooks; exact date/time matching yields four MS 6mWT/EDSS pairs only.
- ALAMEDA stroke rehabilitation: https://zenodo.org/records/10785265 — 1.26M sensor rows, 11 participants, 14 task labels; activity recognition, not diagnosis.

## Other real but access/quality constrained datasets
- BarKA-MS Fitbit/fatigue: https://zenodo.org/records/17485784 — minute-level Fitbit heart rate, steps and sleep plus EDSS/FSMC fatigue at weeks 0/4/8; open CC BY 4.0, but 196 MB. Candidate follow-up cohort not yet integrated into the pipeline.
- Floodlight Open MS: Midaglia et al. 2024, https://www.nature.com/articles/s41598-024-60013-2 — 1,350 self-declared MS and 1,133 non-MS participants; smartphone hand motor/cognition/gait tasks; study portal data access may now be archived/wound down.
- ONDRI/Brain-CODE: https://portal.conp.ca/dataset?id=projects%2Fbraincode_ONDRI_Foundation_Study_Baseline_Data_Release — 520 participants across AD, MCI, PD, ALS, FTD and cerebrovascular disease; access requires application and governance approval.
- mPower: https://www.synapse.org/Synapse:syn4993293/datasets/ — researcher qualification/data-use terms; use scripts/synapse_download.py with your own authorised token.
- DementiaBank/AphasiaBank: TalkBank registration and controlled terms for many corpora.
- ADNI: application/data-use agreement required.
- NeuroMRI/BrainDx-10, 2026: https://data.mendeley.com/datasets/pkmft4d27w/1 — 25,963 MRI images, 10 classes, CC BY 4.0. Not integrated because there are no patient IDs, labels are inherited from source datasets, augmented copies exist, and class/source confounding is substantial. An image-random split would not support patient-level generalisation claims.
- Raw brain lesion MRI/MRS Mendeley v3: previously cited record did not expose downloadable files on inspection. MRS patient-level training is not currently possible.

See docs/REAL_DATA_RESULTS.md for the experiments and limits.
