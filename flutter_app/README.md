# Flutter acquisition prototype

Tasks:
- finger tapping with timestamps;
- microphone recording;
- accelerometer/gyroscope capture;
- experimental camera optical-intensity/PPG capture (camera + torch; platform-dependent output);
- explicit local JSON export.

Run `flutter pub get` and `flutter run`. Add Android `RECORD_AUDIO` and iOS `NSMicrophoneUsageDescription` permissions. Camera permissions are handled by the camera plugin/OS. Follow current plugin setup instructions.

The camera PPG prototype samples average central image intensity. iOS BGRA uses a green-channel proxy; Android YUV420 uses luma, which is not a calibrated green PPG channel. This is experimental and must be benchmarked against a reference pulse oximeter/ECG under a study protocol before use. No diagnosis. Do not collect GPS, contacts or silent uploads. Human research requires ethics approval and consent.
