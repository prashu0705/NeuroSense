import 'dart:async';
import 'dart:convert';
import 'dart:io';
import 'package:flutter/material.dart';
import 'package:path_provider/path_provider.dart';
import 'package:record/record.dart';
import 'package:sensors_plus/sensors_plus.dart';
import 'ppg_capture.dart';

void main() => runApp(const NeuroSenseApp());

class NeuroSenseApp extends StatelessWidget {
  const NeuroSenseApp({super.key});
  @override
  Widget build(BuildContext context) => MaterialApp(
    title: 'NeuroSense Research',
    theme: ThemeData(colorSchemeSeed: Colors.teal, useMaterial3: true),
    home: const CapturePage(),
  );
}

class CapturePage extends StatefulWidget {
  const CapturePage({super.key});
  @override
  State<CapturePage> createState() => _CapturePageState();
}

class _CapturePageState extends State<CapturePage> {
  final recorder = AudioRecorder();
  final taps = <Map<String, dynamic>>[];
  final motion = <Map<String, dynamic>>[];
  DateTime? tapStart;
  StreamSubscription<AccelerometerEvent>? accel;
  StreamSubscription<GyroscopeEvent>? gyro;
  bool audioOn = false, motionOn = false;
  String status = 'Research prototype — no diagnosis';
  String? audioPath;

  void startTaps() { taps.clear(); tapStart = DateTime.now(); setState(() => status = 'Tap repeatedly'); }
  void addTap() {
    if (tapStart != null) {
      taps.add({'t_ms': DateTime.now().difference(tapStart!).inMilliseconds});
      setState(() {});
    }
  }
  void endTaps() { tapStart = null; setState(() => status = 'Taps: ${taps.length}'); }

  Future<void> toggleAudio() async {
    if (audioOn) { await recorder.stop(); setState(() => audioOn = false); return; }
    if (!await recorder.hasPermission()) { setState(() => status = 'Microphone permission denied'); return; }
    final dir = await getApplicationDocumentsDirectory();
    audioPath = '${dir.path}/voice_${DateTime.now().millisecondsSinceEpoch}.m4a';
    await recorder.start(const RecordConfig(encoder: AudioEncoder.aacLc), path: audioPath!);
    setState(() => audioOn = true);
  }

  Future<void> startMotion() async {
    motion.clear(); motionOn = true;
    accel = accelerometerEventStream().listen((e) => motion.add({
      'kind': 'accel', 't': DateTime.now().millisecondsSinceEpoch, 'x': e.x, 'y': e.y, 'z': e.z
    }));
    gyro = gyroscopeEventStream().listen((e) => motion.add({
      'kind': 'gyro', 't': DateTime.now().millisecondsSinceEpoch, 'x': e.x, 'y': e.y, 'z': e.z
    }));
    setState(() => status = 'Motion capture active');
  }
  Future<void> stopMotion() async { await accel?.cancel(); await gyro?.cancel(); setState(() => motionOn = false); }

  Future<void> exportSession() async {
    final dir = await getApplicationDocumentsDirectory();
    final file = File('${dir.path}/neurosense_${DateTime.now().millisecondsSinceEpoch}.json');
    await file.writeAsString(const JsonEncoder.withIndent('  ').convert({
      'schema_version': '0.1', 'created_at_utc': DateTime.now().toUtc().toIso8601String(),
      'notice': 'Research data only; no diagnosis', 'tapping_events': taps,
      'motion_events': motion, 'voice_file_local_path': audioPath,
    }));
    setState(() => status = 'Saved locally: ${file.path}');
  }

  @override
  void dispose() { accel?.cancel(); gyro?.cancel(); recorder.dispose(); super.dispose(); }

  @override
  Widget build(BuildContext context) => Scaffold(
    appBar: AppBar(title: const Text('NeuroSense Research')),
    body: ListView(padding: const EdgeInsets.all(16), children: [
      const Card(child: Padding(padding: EdgeInsets.all(12), child: Text(
        'Research-only acquisition. These tasks do not diagnose neurological disease.'))),
      Text(status),
      const SizedBox(height: 12),
      const Text('Finger tapping', style: TextStyle(fontWeight: FontWeight.bold)),
      Wrap(spacing: 8, children: [
        ElevatedButton(onPressed: startTaps, child: const Text('Start')),
        ElevatedButton(onPressed: addTap, child: const Text('Tap')),
        OutlinedButton(onPressed: endTaps, child: const Text('Finish')),
      ]),
      Text('Taps: ${taps.length}'),
      const Divider(),
      const Text('Voice recording', style: TextStyle(fontWeight: FontWeight.bold)),
      ElevatedButton(onPressed: toggleAudio, child: Text(audioOn ? 'Stop recording' : 'Record voice')),
      const Divider(),
      const Text('Motion sensors', style: TextStyle(fontWeight: FontWeight.bold)),
      Wrap(spacing: 8, children: [
        ElevatedButton(onPressed: motionOn ? null : startMotion, child: const Text('Start motion')),
        OutlinedButton(onPressed: motionOn ? stopMotion : null, child: const Text('Stop motion')),
      ]),
      Text('Motion samples: ${motion.length}'),
      const Divider(),
      OutlinedButton.icon(
        onPressed: () => Navigator.of(context).push(MaterialPageRoute(builder: (_) => const PpgCapturePage())),
        icon: const Icon(Icons.favorite_outline), label: const Text('Experimental camera PPG')),
      const SizedBox(height: 16),
      FilledButton.icon(onPressed: exportSession, icon: const Icon(Icons.save_alt),
        label: const Text('Export session locally')),
    ]),
  );
}
