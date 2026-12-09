# Real data status

## Integrated source data
- UCI Parkinson's classification: real source CSV included; 195 recordings / 31 subjects.
- UCI Parkinson's telemonitoring: real source CSV included; 5,875 recordings / 42 subjects.
- MRS clinical and healthy pooled meta-analysis tables included; group-level literature summaries, not patient spectra.
- ALAMEDA MS Smart Belt files are downloaded in the dataset workflow at runtime; the files contain wearable time-series data without healthy-control or clinical severity labels.

## Results
The GitHub Actions workflow `NeuroSense Real Dataset Experiments` runs subject-held-out UCI classification/regression, MRS descriptive plots and ALAMEDA sensor-window summaries. The workflow artifact stores metrics, plots, model checkpoints and processed features. Results are produced only by that execution, not pre-populated or fabricated.

## Limits
No current public, downloadable, labelled, patient-level brain MRS tumour dataset was verified. Mendeley v3 of the previously cited lesion-MRS dataset is metadata-only. The included meta-analysis offers published pooled metabolite reference estimates, which cannot support individual patient diagnosis classification.
