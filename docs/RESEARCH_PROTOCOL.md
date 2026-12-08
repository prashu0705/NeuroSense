# NeuroSense research protocol (draft; supervisor and ethics review required)

## Aim
Evaluate condition-specific neurological digital biomarkers from smartphone and wearable signals, with a separately analysed MRS/MRSI extension for brain-lesion research.

## Track-specific primary questions
- Parkinson's: do voice, finger-tapping and gait descriptors distinguish a defined, labelled cohort and correlate with validated motor assessments?
- MCI/dementia: do speech/language and structured task features associate with a specific corpus label after accounting for language, age, education and recording protocol?
- Multiple sclerosis: can mobile/wearable measures quantify mobility, fatigue or symptom burden in the described cohort?
- Stroke/aphasia: can speech and upper-limb task measures quantify language/motor function after a known event?
- Epilepsy: can event diaries support event characterization? Phone motion/PPG is not a seizure detector.
- MRS: do metabolite and spectral-QC features support lesion classification in a separate dataset?

## Cohort definitions and labels
Create one protocol per dataset and task. Record inclusion/exclusion criteria, diagnosis source, diagnostic criteria, stage, medication state, control definition, site, device, acquisition protocol and missingness. Preserve distinctions between self-report, electronic health record and clinician-confirmed labels.

## Smartphone acquisition
Use fixed scripted tasks and record duration, instructions, device/OS, sensor sampling rate, sensor availability and session metadata. Do not collect GPS, contacts or advertising IDs. Audio should be consented and encrypted; local feature extraction is preferred. PPG must be benchmarked against a reference device under the same conditions before any physiological interpretation.

## MRS extension
Use validated spectroscopy processing/fitting software. Record scanner vendor, field strength, sequence, TE/TR, voxel position, preprocessing/fitting version, linewidth, SNR and CRLB/uncertainty. Define QC thresholds per sequence and fitting workflow before outcome analysis. Do not assume metabolite values from different protocols are directly interchangeable.

## Design and leakage control
Split by participant before imputation, feature selection, scaling, augmentation or tuning. Do not put repeated visits from one person across partitions. Use stratified grouped splitting when class counts support it. Keep an external site/cohort entirely untouched. Fuse modalities only for participants with matched data and compatible time windows.

## Statistics
Report cohort flow, class balance, missingness, balanced accuracy, macro-F1, sensitivity, specificity, AUROC/AUPRC for binary tasks, calibration, confidence intervals and subgroup performance. Compare each modality with matched-participant fusion. Use participant-level bootstrap for uncertainty. Report confidence intervals and sample denominators. Avoid unsupported accuracy-only claims.

## Ethics and safety
Prospective collection requires institutional ethics approval, informed consent, withdrawal/deletion procedures, secure data storage and a task safety protocol. Walking/balance tasks require a safe setting and supervision as appropriate. This system must not diagnose, triage, trigger emergency response or recommend treatment.
