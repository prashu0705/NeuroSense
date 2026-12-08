# Preregistered experiment plan

## Common rules
One primary endpoint per dataset. Participant-level split before all learned preprocessing. Report sample counts and missingness. A patient-level label must be supported by dataset documentation. Never pool disease cohorts as though labels and controls were interchangeable.

## E01 — single-modality baselines
For each cohort separately, train models with one modality at a time (voice, tapping, IMU, PPG, cognitive task, or clinical wearable features). Compare logistic regression, random forest, extra trees and RBF-SVM.

## E02 — matched late fusion
Train fusion only on participants with two or more modalities observed in the same prespecified window. Compare against unimodal performance on the exact same participant subset. No synthetic matching across unrelated datasets.

## E03 — missing-modality robustness
Compare complete-case analysis with modality-specific experts. Explicitly represent missingness; do not impute absent modalities as physical zero values.

## E04 — external generalisation
Hold out a complete site, cohort or device group before all tuning. Do not use external data to select features/hyperparameters.

## E05 — MRS extension
Analyse metabolite/QC features separately for the MRS lesion cohort. Prespecify CRLB/SNR/linewidth thresholds and test sensitivity to reasonable QC changes. Do not fuse with smartphone measures unless same participant IDs are linked under permitted access.

## E06 — calibration and explanation
Report Brier score/calibration for binary tasks and permutation importance. Explanations describe model behaviour, not causal disease mechanisms.

## E07 — subgroup robustness
Where powered, stratify by age, sex, site, device/OS, disease stage and medication state. Always report denominators and uncertainty.
