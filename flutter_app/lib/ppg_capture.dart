import 'dart:async';
import 'dart:convert';
import 'dart:io';
import 'package:camera/camera.dart';
import 'package:flutter/material.dart';
import 'package:path_provider/path_provider.dart';

class PpgCapturePage extends StatefulWidget {
  const PpgCapturePage({super.key});
  @override
  State<PpgCapturePage> createState() => _PpgCapturePageState();
}

class _PpgCapturePageState extends State<PpgCapturePage> {
  CameraController? controller;
  final samples = <Map<String, dynamic>>[];
  DateTime? started;
  bool capturing = false;
  String message = 'Place a fingertip gently over the rear camera and torch.';
  int frameCounter = 0;

  @override
  void initState() { super.initState(); _initCamera(); }

  Future<void> _initCamera() async {
    try {
      final cameras = await availableCameras();
      if (cameras.isEmpty) { setState(() => message = 'No camera is available.'); return; }
      final rear = cameras.firstWhere((c) => c.lensDirection == CameraLensDirection.back,
        orElse: () => cameras.first);
      final c = CameraController(rear, ResolutionPreset.low, enableAudio: false,
        imageFormatGroup: Platform.isIOS ? ImageFormatGroup.bgra8888 : ImageFormatGroup.yuv420);
      await c.initialize();
      controller = c;
      await c.setFlashMode(FlashMode.torch);
      if (mounted) setState(() => message = 'Ready. Start a 30-second resting pulse sample.');
    } catch (e) {
      if (mounted) setState(() => message = 'Camera initialisation failed: $e');
    }
  }

  void _onFrame(CameraImage image) {
    if (!capturing || image.planes.isEmpty || started == null) return;
    if (DateTime.now().difference(started!) >= const Duration(seconds: 30)) {
      stopCapture();
      return;
    }
    frameCounter++;
    if (frameCounter % 2 != 0) return;
    final plane = image.planes.first;
    final bytes = plane.bytes;
    final width = image.width, height = image.height;
    // Central ROI; iOS BGRA samples green. Android YUV420 samples luma,
    // which is only an optical-intensity proxy and not calibrated green PPG.
    double sum = 0; int count = 0;
    final x0 = (width * 0.35).round(), x1 = (width * 0.65).round();
    final y0 = (height * 0.35).round(), y1 = (height * 0.65).round();
    for (int y = y0; y < y1; y += 3) {
      for (int x = x0; x < x1; x += 3) {
        final idx = y * plane.bytesPerRow + (Platform.isIOS ? x * 4 + 1 : x);
        if (idx >= 0 && idx < bytes.length) { sum += bytes[idx]; count++; }
      }
    }
    if (count == 0) return;
    samples.add({'t_ms': DateTime.now().difference(started!).inMilliseconds,
      'optical_intensity': sum / count});
  }

  Future<void> startCapture() async {
    if (controller == null || !controller!.value.isInitialized) return;
    samples.clear(); frameCounter = 0; started = DateTime.now(); capturing = true;
    try {
      await controller!.startImageStream(_onFrame);
      if (mounted) setState(() => message = 'Capturing for 30 seconds. Keep fingertip still; do not press hard.');
    } catch (e) { capturing = false; if (mounted) setState(() => message = 'Could not start image stream: $e'); }
  }

  Future<void> stopCapture() async {
    if (!capturing) return;
    capturing = false;
    if (controller?.value.isStreamingImages ?? false) await controller!.stopImageStream();
    if (mounted) setState(() => message = 'Captured ${samples.length} intensity samples. Export to local storage.');
  }

  Future<void> exportCapture() async {
    final dir = await getApplicationDocumentsDirectory();
    final file = File('${dir.path}/neurosense_ppg_${DateTime.now().millisecondsSinceEpoch}.json');
    await file.writeAsString(const JsonEncoder.withIndent('  ').convert({
      'schema_version': '0.1', 'modality': 'camera_optical_intensity_ppg_experimental',
      'notice': 'Not ECG; exploratory pulse signal only; no diagnosis.', 'samples': samples,
    }));
    if (mounted) setState(() => message = 'Saved locally: ${file.path}');
  }

  @override
  void dispose() {
    if (capturing && (controller?.value.isStreamingImages ?? false)) {
      controller!.stopImageStream();
    }
    controller?.setFlashMode(FlashMode.off);
    controller?.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) => Scaffold(
    appBar: AppBar(title: const Text('Experimental camera PPG')),
    body: ListView(padding: const EdgeInsets.all(16), children: [
      const Text('Research-only optical pulse recording. Results are not a medical measurement.',
        style: TextStyle(fontWeight: FontWeight.bold)),
      const SizedBox(height: 12),
      if (controller?.value.isInitialized ?? false)
        AspectRatio(aspectRatio: controller!.value.aspectRatio, child: CameraPreview(controller!))
      else const SizedBox(height: 180, child: Center(child: CircularProgressIndicator())),
      const SizedBox(height: 12), Text(message),
      Wrap(spacing: 8, children: [
        FilledButton(onPressed: capturing ? null : startCapture, child: const Text('Start')),
        OutlinedButton(onPressed: capturing ? stopCapture : null, child: const Text('Stop')),
        OutlinedButton(onPressed: samples.isEmpty || capturing ? null : exportCapture,
          child: const Text('Export locally')),
      ]),
      Text('Samples: ${samples.length}'),
      const Text('Camera PPG is sensitive to device, contact, motion, light and temperature. Android Y-luma is only a brightness proxy. Validate every device/protocol before research use.'),
    ]),
  );
}
