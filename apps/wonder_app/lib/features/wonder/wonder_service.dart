import 'dart:convert';
import 'package:http/http.dart' as http;
import 'chat_message.dart';

class WonderService {
  final String baseUrl;
  final http.Client _client;

  WonderService({
    required this.baseUrl,
    http.Client? client,
  }) : _client = client ?? http.Client();

  Future<List<ChatMessage>> fetchHistory({int limit = 50}) async {
    final uri = Uri.parse('$baseUrl/history?limit=$limit');
    final res = await _client.get(uri).timeout(const Duration(seconds: 15));

    if (res.statusCode < 200 || res.statusCode >= 300) {
      throw Exception('Gagal memuat riwayat (${res.statusCode})');
    }

    final data = jsonDecode(res.body) as Map<String, dynamic>;
    final rawItems = (data['items'] as List<dynamic>? ?? []);
    return rawItems
        .map((item) => ChatMessage.fromJson(item as Map<String, dynamic>))
        .toList();
  }

  Future<ChatMessage> sendWonder(String message) async {
    final uri = Uri.parse('$baseUrl/wonder');
    final res = await _client
        .post(
          uri,
          headers: {'Content-Type': 'application/json'},
          body: jsonEncode({'message': message}),
        )
        .timeout(const Duration(seconds: 20));

    if (res.statusCode < 200 || res.statusCode >= 300) {
      throw Exception('Gagal kirim pesan (${res.statusCode})');
    }

    final data = jsonDecode(res.body) as Map<String, dynamic>;
    return ChatMessage(
      id: data['id'] as int?,
      message: message,
      reply: (data['reply'] ?? '').toString(),
      createdAt: (data['created_at'] ?? '').toString(),
    );
  }
}