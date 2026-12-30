import 'package:flutter/material.dart';
import 'chat_message.dart';
import 'wonder_service.dart';

class WonderHomePage extends StatefulWidget {
  final String baseUrl;

  const WonderHomePage({
    super.key,
    required this.baseUrl,
  });

  @override
  State<WonderHomePage> createState() => _WonderHomePageState();
}

class _WonderHomePageState extends State<WonderHomePage> {
  static const _bgColor = Color(0xFF06090D);
  static const _surfaceColor = Color(0xFF0F1622);
  static const _accentColor = Color(0xFF37D0FF);

  late final WonderService _service;
  final TextEditingController _inputController = TextEditingController();
  final ScrollController _scrollController = ScrollController();

  final List<ChatMessage> _messages = [];
  bool _isLoadingHistory = true;
  bool _isSending = false;
  String? _errorText;

  @override
  void initState() {
    super.initState();
    _service = WonderService(baseUrl: widget.baseUrl);
    _loadHistory();
  }

  @override
  void dispose() {
    _inputController.dispose();
    _scrollController.dispose();
    super.dispose();
  }

  void _scrollToBottom() {
    WidgetsBinding.instance.addPostFrameCallback((_) {
      if (!_scrollController.hasClients) return;
      _scrollController.animateTo(
        _scrollController.position.maxScrollExtent,
        duration: const Duration(milliseconds: 220),
        curve: Curves.easeOut,
      );
    });
  }

  Future<void> _loadHistory() async {
    setState(() {
      _isLoadingHistory = true;
      _errorText = null;
    });
    try {
      final items = await _service.fetchHistory();
      if (!mounted) return;
      setState(() {
        _messages
          ..clear()
          ..addAll(items);
      });
      _scrollToBottom();
    } catch (e) {
      if (!mounted) return;
      setState(() => _errorText = e.toString());
    } finally {
      if (mounted) setState(() => _isLoadingHistory = false);
    }
  }

  Future<void> _sendMessage() async {
    final text = _inputController.text.trim();
    if (text.isEmpty || _isSending) return;

    _inputController.clear();
    setState(() {
      _isSending = true;
      _errorText = null;
    });

    try {
      final saved = await _service.sendWonder(text);
      if (!mounted) return;
      setState(() => _messages.add(saved));
      _scrollToBottom();
    } catch (e) {
      if (!mounted) return;
      setState(() => _errorText = e.toString());
    } finally {
      if (mounted) setState(() => _isSending = false);
    }
  }

  Widget _bubble(String text, {required bool isUser}) {
    return Align(
      alignment: isUser ? Alignment.centerRight : Alignment.centerLeft,
      child: Container(
        margin: const EdgeInsets.symmetric(vertical: 5),
        padding: const EdgeInsets.symmetric(horizontal: 14, vertical: 10),
        constraints: const BoxConstraints(maxWidth: 520),
        decoration: BoxDecoration(
          color: isUser ? _accentColor.withValues(alpha: 0.14) : _surfaceColor,
          borderRadius: BorderRadius.circular(12),
          border: Border.all(
            color: isUser ? _accentColor : Colors.white12,
          ),
        ),
        child: SelectableText(
          text,
          style: const TextStyle(color: Colors.white, height: 1.35),
        ),
      ),
    );
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      backgroundColor: _bgColor,
      appBar: AppBar(
        backgroundColor: _surfaceColor,
        title: const Text('WONDER // LINK'),
        actions: [
          IconButton(
            onPressed: _isLoadingHistory ? null : _loadHistory,
            icon: const Icon(Icons.refresh),
            tooltip: 'Muat ulang riwayat',
          ),
        ],
      ),
      body: Column(
        children: [
          if (_errorText != null)
            Container(
              width: double.infinity,
              color: Colors.red.withValues(alpha: 0.18),
              padding: const EdgeInsets.symmetric(horizontal: 12, vertical: 8),
              child: Text(
                _errorText!,
                style: const TextStyle(color: Colors.redAccent, fontSize: 12),
              ),
            ),
          Expanded(
            child: _isLoadingHistory
                ? const Center(
                    child: CircularProgressIndicator(color: _accentColor),
                  )
                : ListView.builder(
                    controller: _scrollController,
                    padding: const EdgeInsets.all(14),
                    itemCount: _messages.length,
                    itemBuilder: (context, index) {
                      final item = _messages[index];
                      return Column(
                        crossAxisAlignment: CrossAxisAlignment.stretch,
                        children: [
                          _bubble(item.message, isUser: true),
                          if (item.reply.isNotEmpty)
                            _bubble(item.reply, isUser: false),
                        ],
                      );
                    },
                  ),
          ),
          if (_isSending)
            const Padding(
              padding: EdgeInsets.only(bottom: 6),
              child: Text(
                'WONDER sedang memproses...',
                style: TextStyle(color: _accentColor, fontSize: 12),
              ),
            ),
          Container(
            color: _surfaceColor,
            padding: const EdgeInsets.fromLTRB(12, 10, 12, 14),
            child: Row(
              children: [
                Expanded(
                  child: TextField(
                    controller: _inputController,
                    enabled: !_isSending,
                    style: const TextStyle(color: Colors.white),
                    onSubmitted: (_) => _sendMessage(),
                    decoration: InputDecoration(
                      hintText: 'Kirim perintah ke WONDER...',
                      hintStyle: const TextStyle(color: Colors.white38),
                      filled: true,
                      fillColor: _bgColor,
                      contentPadding: const EdgeInsets.symmetric(
                        horizontal: 14,
                        vertical: 12,
                      ),
                      enabledBorder: OutlineInputBorder(
                        borderRadius: BorderRadius.circular(10),
                        borderSide: const BorderSide(color: Colors.white12),
                      ),
                      focusedBorder: OutlineInputBorder(
                        borderRadius: BorderRadius.circular(10),
                        borderSide: const BorderSide(color: _accentColor),
                      ),
                    ),
                  ),
                ),
                const SizedBox(width: 10),
                ElevatedButton(
                  onPressed: _isSending ? null : _sendMessage,
                  style: ElevatedButton.styleFrom(
                    backgroundColor: _accentColor,
                    foregroundColor: _bgColor,
                    padding: const EdgeInsets.symmetric(
                      horizontal: 18,
                      vertical: 14,
                    ),
                  ),
                  child: const Text('SEND'),
                ),
              ],
            ),
          ),
        ],
      ),
    );
  }
}