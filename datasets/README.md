# Dataset acquisition guide

Use data only under the current owner's access, licence and data-use terms. This repository does not bypass access controls. Never commit raw recordings, raw participant data, consent forms, access tokens or private metadata.

## Smartphone / digital biomarker cohorts

### Parkinson's — mPower
- Portal: https://www.synapse.org/Synapse:syn4993293
- Smartphone tasks include tapping, phonation/voice and walking; review study-specific schema and label provenance.
- Reproduction code: https://github.com/Sage-Bionetworks/mPowerRerun
- Related PD research code: https://github.com/GuanLab/PDDB
- Access may require Synapse account validation and researcher/data-use terms. Check which labels are self-report versus clinically confirmed.

### Multiple sclerosis — mobile/wearable dataset
- DOI: https://doi.org/10.5281/zenodo.10497826
- Dataset description reports a small cohort (74 MS participants and 30 controls) with wearable heart-rate, smartphone-derived, health-record and self-reported information.
- Verify the live Zenodo record, exact files, version, licence and permitted use before download. Small cohort: use conservative models and participant-level validation.

### MCI / dementia — DementiaBank
- Access: https://talkbank.org/dementia/access/Repository
- Researcher registration and data-use agreement apply. Verify corpus-specific labels, language, task, recording protocol and allowed redistribution.
- Age, education, language and interview protocol may confound speech classification.

### Stroke / aphasia — AphasiaBank
- Access: https://aphasia.talkbank.org/
- Check registration and data terms. Appropriate for aphasia/language-function research, not a general stroke diagnostic dataset.
- Define a functional endpoint, not an undifferentiated "stroke detection" label.

### Epilepsy
Phone motion alone is not a reliable general seizure detector. Use event diaries as exploratory patient-reported context and/or established EEG datasets with proper diagnosis labels; keep EEG research distinct from smartphone sensing.

## Separate brain MRS / MRSI cohort
- Brain lesion MRI + associated MRS dataset: https://data.mendeley.com/datasets/v3gwhkyjsg/3
- MRSDB catalogue: https://mrsdb.spectroscopy.org/
- Osprey processing: https://github.com/schorschinho/osprey
- FID-A processing: https://github.com/CIC-methods/FID-A

Verify dataset version, licence, participant-level linking, diagnostic labels, sequence and QC fields. Raw spectroscopy should be processed with validated specialist software. Record vendor, field strength, sequence, TE/TR, voxel, fitting-software version, linewidth, SNR and CRLB/uncertainty.

## Acquisition checklist
1. Read data descriptor and original paper.
2. Verify licence, consent scope, permitted uses and publication conditions.
3. Secure ethics approval for new human data collection.
4. Create a data dictionary and label-provenance table.
5. Hash source files and record version/date.
6. Define participant-level splits before preprocessing/tuning.
7. Document missingness; never encode absent modality as zero.
8. Keep raw files outside Git.
