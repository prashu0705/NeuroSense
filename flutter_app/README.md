# Flutter acquisition prototype

Tasks:
- finger tapping with timestamps;
- microphone recording;
- accelerometer and gyroscope capture;
- experimental camera optical-intensity / PPG capture;
- explicit local JSON export.

Run `flutter pub get` and `flutter run`. Add Android `RECORD_AUDIO`, and iOS `NSMicrophoneUsageDescription` plus `NSCameraUsageDescription`. Camera permissions are handled through the camera plugin and OS prompt. Follow current plugin setup instructions.

The camera PPG prototype samples average central image intensity and stores timestamps. iOS BGRA samples a green-channel proxy; Android YUV420 samples luma, not a calibrated green PPG channel. The Python PPG extractor resamples irregular camera frame timestamps. Benchmark every device/protocol against a reference pulse instrument before research interpretation. Camera PPG is sensitive to contact pressure, motion, ambient light, skin temperature and device processing. It is not ECG-equivalent HRV and not diagnostic.

No GPS, contacts or silent uploads. Human research requires ethics approval, consent and a secure handling plan.
