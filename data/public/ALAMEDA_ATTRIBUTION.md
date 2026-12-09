# ALAMEDA real dataset attribution

The following public Zenodo sources are used by NeuroSense workflows. Preserve the record DOI, record authors/curators, source data descriptions and CC BY 4.0 attribution notices where applicable. Check live record metadata before redistribution.

- MS Smart Belt Dataset - ALAMEDA, DOI: 10.5281/zenodo.10782633, https://zenodo.org/records/10782633. 17,135 sensor samples from people with MS; belt accelerometer/gyroscope at 100 Hz.
- ALAMEDA PD Dyskinesia, DOI: 10.5281/zenodo.10724649, https://zenodo.org/records/10724649. 92 accelerometer-derived features and dyskinesia-related labels. See source record for clinical annotation and processing details.
- Parkinson's Disease Tremor Dataset - ALAMEDA, DOI: 10.5281/zenodo.10782573, https://zenodo.org/records/10782573. 92 accelerometer-derived features and four binary tremor labels.
- ALAMEDA Insoles Data with Medical Annotations, DOI: 10.5281/zenodo.10724684, https://zenodo.org/records/10724684. Paired insole/annotation archives described as covering PD, MS and stroke.
- Stroke case Smart Belt Dataset, DOI: 10.5281/zenodo.10785201, https://zenodo.org/records/10785201. Raw belt accelerometer/gyroscope from stroke patients; large files.
- All Tasks stroke rehabilitation activity data (Zenodo record metadata title is “All Tasks- Multiple Sclerosis - ALAMEDA Bracelet Data”), DOI: 10.5281/zenodo.10785265, https://zenodo.org/records/10785265. Source description says 11 annotated stroke patients and task/activity labels; confirm this source-label discrepancy before modeling.

The GitHub Actions workflow downloads selected files and records MD5 checksums in its logs. Raw human movement data is not committed to the public Git tree by default; it is provided as a downloadable workflow artifact with 30-day retention. This reduces accidental permanent redistribution while retaining reproducibility.
