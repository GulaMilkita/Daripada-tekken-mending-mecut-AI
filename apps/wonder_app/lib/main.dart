// ignore_for_file: deprecated_member_use
import 'package:flutter/material.dart';
import 'features/wonder/wonder_service.dart';

void main() {
  runApp(const WonderApp());
}

class WonderApp extends StatelessWidget {
  const WonderApp({super.key});

  @override
  Widget build(BuildContext context) {
    return MaterialApp(
      title: 'Wonder DEMO',
      theme: ThemeData(
        colorScheme: ColorScheme.fromSeed(seedColor: Colors.deepPurple),
      ),
      home: const WonderHomePage(),
    );
  }
}

class WonderHomePage extends StatefulWidget {
  const WonderHomePage({super.key});

  @override
  State<WonderHomePage> createState() => _WonderHomePageState();
}

class _WonderHomePageState extends State<WonderHomePage> {
  final WonderService _wonderService = WonderService();
  final TextEditingController _promptController = TextEditingController();

  String _status = 'Siap. Tes /health atau kirim prompt ke /wonder.';
  bool _isLoading = false;

  @override
  void dispose() {
    _promptController.dispose();
    super.dispose();
  }

  Future<void> _checkHealth() async {
    setState(() {
      _isLoading = true;
      _status = 'Menghubungi /health...';
    });

    try {
      final result = await _wonderService.fetchHealth();
      setState(() {
        _status = 'Berhasil terhubung!\nRespons: $result';
      });
    } catch (e) {
      setState(() {
        _status = 'Gagal terhubung:\n$e';
      });
    } finally {
      setState(() {
        _isLoading = false;
      });
    }
  }

  Future<void> _sendPrompt() async {
    final text = _promptController.text.trim();
    if (text.isEmpty) return;

    setState(() {
      _isLoading = true;
      _status = 'Mengirim ke /wonder...';
    });

    try {
      final result = await _wonderService.sendPrompt(text);
      setState(() {
        _status = 'Balasan WONDER:\n${result['reply'] ?? result}';
      });
    } catch (e) {
      setState(() {
        _status = 'Gagal kirim /wonder:\n$e';
      });
    } finally {
      setState(() {
        _isLoading = false;
      });
    }
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(
        backgroundColor: Theme.of(context).colorScheme.inversePrimary,
        title: const Text('Wonder DEMO'),
      ),
      body: Padding(
        padding: const EdgeInsets.all(24),
        child: Center(
          child: ConstrainedBox(
            constraints: const BoxConstraints(maxWidth: 600),
            child: Column(
              mainAxisAlignment: MainAxisAlignment.center,
              children: [
                ElevatedButton(
                  onPressed: _isLoading ? null : _checkHealth,
                  child: Text(_isLoading ? 'Loading...' : 'Tes Koneksi /health'),
                ),
                const SizedBox(height: 20),
                Row(
                  children: [
                    Expanded(
                      child: TextField(
                        controller: _promptController,
                        onSubmitted: (_) => _isLoading ? null : _sendPrompt(),
                        decoration: const InputDecoration(
                          hintText: 'Ketik prompt untuk WONDER...',
                          border: OutlineInputBorder(),
                        ),
                      ),
                    ),
                    const SizedBox(width: 12),
                    ElevatedButton(
                      onPressed: _isLoading ? null : _sendPrompt,
                      child: const Text('Kirim'),
                    ),
                  ],
                ),
                const SizedBox(height: 24),
                SelectableText(
                  _status,
                  textAlign: TextAlign.center,
                ),
              ],
            ),
          ),
        ),
      ),
    );
  }
}