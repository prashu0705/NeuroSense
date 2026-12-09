# Real dataset register and acquisition

Datasets are not interchangeable. Each research track needs its own cohort, endpoint and validation. See `data/public/DATASET_ATTRIBUTION.md` for attribution of the included public source files.

## Integrated into this repository now

### Parkinson's voice classification — UCI dataset 174
- `data/public/uci_parkinsons_classification.csv`
- 195 repeated voice recordings from 31 participants: 23 PD, 8 healthy.
- Source: https://archive.ics.uci.edu/dataset/174/parkinsons — CC BY 4.0.
- The experiment parses participant IDs from recording names and performs subject-held-out classification. Repeated voice recordings from one person never cross the train/test split.

### Parkinson's progression — UCI dataset 189
- `data/public/uci_parkinsons_telemonitoring.csv`
- 5,875 home voice recordings from 42 participants with early-stage PD.
- Inputs: 16 biomedical voice measures. Targets: motor_UPDRS and total_UPDRS.
- This is a within-disease symptom-severity regression cohort, **not a PD/control classifier**.
- Source: https://archive.ics.uci.edu/dataset/189/parkinsons+telemonitoring — CC BY 4.0.
- Subject-held-out regression with age, sex, test_time and subject ID excluded from predictors.

### Brain MRS reference database — meta-analysis
- `data/public/mrs_clinical_concentration_meta.csv`
- `data/public/mrs_healthy_concentration_meta.csv`
- Published group-level pooled MRS metabolite values and confidence intervals, compiled in the open MRS database.
- Source: https://github.com/agudmundson/mrs-database
- Publication: Gudmundson et al. (2023), https://doi.org/10.1016/j.ab.2023.115227.
- These are **meta-analysis summaries**, not per-person spectra. The included analysis produces descriptive plots and metabolite-reference comparisons, not patient-level disease classification.

## Downloaded during the real-data workflow

### Multiple sclerosis — ALAMEDA Smart Belt Dataset
- Zenodo record: https://zenodo.org/records/10782633
- DOI: 10.5281/zenodo.10782633
- Open CC BY 4.0 record. Files: `B4_MS_Jan_2024_cleaned.csv` (444.1 kB) and `B6_MS_Jan_2024_cleaned.csv` (679.4 kB).
- Described as 17,135 samples of 100 Hz belt accelerometer/gyroscope data collected from people with MS.
- Retrieved in GitHub Actions into a job workspace using `scripts/fetch_zenodo.py`; processed into descriptive 5-second sensor windows and uploaded as a workflow artifact.
- The published record does not provide healthy control labels or per-window clinical diagnosis/severity labels, so we do not claim MS detection from it. It is used for exploratory movement-signal characterization only.

## Additional datasets with access limitations

- **mPower:** https://www.synapse.org/Synapse:syn4993293/datasets/ — researcher qualification and data-use terms required. Use `scripts/synapse_download.py` only with your authorised token and a selected permitted entity.
- **DementiaBank:** https://talkbank.org/dementia/access.html — registration/controlled access applies to many corpora.
- **AphasiaBank:** https://aphasia.talkbank.org/ — check current TalkBank access terms.
- **ADNI:** https://adni.loni.usc.edu/data-samples/access-data/ — application and data-use agreement.
- **CHB-MIT EEG:** https://physionet.org/content/chbmit/1.0.0/ — openly licensed but about 42.6 GB total; only use a clearly defined subset and patient-wise seizure split.

## MRS lesion dataset caveat
The previously considered Mendeley brain-lesion MRI+MRS record v3 currently has metadata only and its version-comparison page states that files are not available. Do not base a training pipeline on a dataset file that cannot be downloaded. The included MRS meta-analysis is a genuine source but is group-level, not raw patient data.
