# Real ALAMEDA datasets integrated and under inspection

In addition to the UCI Parkinson voice tables and brain MRS meta-analysis references, NeuroSense now pulls the following public ALAMEDA datasets at reproducible workflow time:

- **MS Smart Belt** (Zenodo 10782633): 17,135 100 Hz accelerometer/gyroscope samples from people with MS. Raw signals are checksum-verified and summarized in patient/belt-specific windows. No disease-control labels are provided in this source, so this track is descriptive only.
- **Parkinson's dyskinesia** (Zenodo 10724649): 92 accelerometer-derived features, participant IDs and two dyskinesia-related binary annotations per window. Source description reports clinical MDS-UPDRS III annotation; candidate for subject-held-out dyskinesia classification after schema/label review.
- **Parkinson's tremor** (Zenodo 10782573): 92 accelerometer-derived features, participant IDs and four binary tremor-related targets (rest constancy, kinetic, postural and rest tremor). Candidate for subject-held-out movement phenotype classification.
- **ALAMEDA insoles with medical annotations** (Zenodo 10724684): small paired insole and annotation archives described by the source as covering Parkinson's disease, MS and stroke. Archive contents and label availability are inspected in CI before any modeling is selected.
- **Stroke rehabilitation tasks** (Zenodo 10785265): annotated accelerometer data from 11 stroke patients with activity/task labels. This is a rehabilitation-task recognition problem, not stroke diagnosis. The file is kept as a workflow artifact because it is about 103 MB.

The workflow downloads files from the original Zenodo records, verifies MD5 checksums, reports the actual schemas and label counts, and publishes source data plus inspection results as a time-limited GitHub Actions artifact. Review each record's current licence/attribution and cohort definitions before redistributing or publishing.

See [workflow](../.github/workflows/real-datasets.yml), [dataset source register](README.md), and the runbook.
