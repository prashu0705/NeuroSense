# Flutter acquisition prototype

Tasks: finger tapping, microphone recording (WAV), accelerometer/gyroscope capture, experimental camera optical-intensity/PPG and explicit local JSON export.

Run `flutter pub get` and `flutter run`. If Android/iOS platform folders are absent, generate them using `flutter create . --platforms=android,ios`. Add Android `CAMERA` and `RECORD_AUDIO` permissions plus iOS `NSCameraUsageDescription` and `NSMicrophoneUsageDescription`. Camera permissions are requested by the camera plugin/OS. Follow current plugin setup instructions.

The camera PPG prototype samples average central image intensity and stores timestamps. iOS BGRA samples a green-channel proxy; Android YUV420 samples luma, not calibrated green PPG. The Python extractor resamples irregular timestamps. Benchmark each device/protocol against a reference pulse instrument before interpretation. PPG is sensitive to contact pressure, motion, ambient light, temperature and device processing; it is not ECG-equivalent HRV or diagnostic.

Convert a local session to a feature row from the repository root:
```bash
python scripts/session_to_features.py --session /path/to/neurosense_session.json \
 --participant-id P001 --target control --track parkinsons \
 --output data/processed/P001.csv
``
The WAV path is read from the session JSON. Concatenate participant rows only after applying the study's prespecified aggregation and label rules.

No GPS, contacts or silent uploads. Human research requires ethics approval, informed consent and secure storage.
