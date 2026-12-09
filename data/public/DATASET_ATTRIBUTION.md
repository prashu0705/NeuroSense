# Included open research data — attribution and scope

All dataset files in this folder are included for research reproducibility. Preserve the source citations and CC BY 4.0 attribution notices when redistributing.

## 1. Oxford Parkinson's Disease Detection Dataset (classification)
- Source: UCI Machine Learning Repository, dataset 174.
- DOI: https://doi.org/10.24432/C5ZS3N
- Official record: https://archive.ics.uci.edu/dataset/174/parkinsons
- Licence shown by UCI: CC BY 4.0.
- 195 voice recordings from 31 people (23 with Parkinson's, 8 healthy); repeated recordings per person.
- File: `uci_parkinsons_classification.csv`.
- Citation: Little MA, McSharry PE, Hunter EJ, Ramig LO (2009). Suitability of dysphonia measurements for telemonitoring of Parkinson's disease. IEEE Transactions on Biomedical Engineering, 56(4), 1015–1022.
- The dataset is a small voice-measurement cohort, not smartphone data and not a representative population screening sample.

## 2. Oxford Parkinson's Disease Telemonitoring Dataset (progression)
- Source: UCI Machine Learning Repository, dataset 189.
- DOI: https://doi.org/10.24432/C5ZS3N (verify record citation at UCI).
- Official record: https://archive.ics.uci.edu/dataset/189/parkinsons+telemonitoring
- Licence shown by UCI: CC BY 4.0.
- 5,875 home voice recordings from 42 participants with early-stage Parkinson's disease. Targets are clinician motor_UPDRS and total_UPDRS values, linearly interpolated between visits.
- File: `uci_parkinsons_telemonitoring.csv`.
- Citation: Tsanas A, Little MA, McSharry PE, Ramig LO (2010). Accurate telemonitoring of Parkinson's disease progression by non-invasive speech tests. IEEE Transactions on Biomedical Engineering.
- All subjects have PD: this is UPDRS regression, not disease-vs-healthy classification.

## 3. Brain MRS meta-analysis reference tables
- Source repository: https://github.com/agudmundson/mrs-database
- Publication: Gudmundson AT et al. (2023). Meta-analysis and open-source database for in vivo brain Magnetic Resonance spectroscopy in health and disease. Analytical Biochemistry, 676, 115227. https://doi.org/10.1016/j.ab.2023.115227
- Included files: `mrs_clinical_concentration_meta.csv` and `mrs_healthy_concentration_meta.csv`.
- These are **study/group-level pooled meta-analysis summaries** (metabolite, group, N, mean, SD, CI), not individual spectra or patient-level records. They support descriptive comparison and reference exploration only, not patient-level ML classification or diagnosis.
- The upstream GitHub repository includes an MIT licence. Cite the original meta-analysis in any publication.

No raw patient identifiers or private recordings are included.
