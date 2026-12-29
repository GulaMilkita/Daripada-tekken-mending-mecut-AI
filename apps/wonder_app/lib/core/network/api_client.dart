import 'dart:convert';
import 'package:http/http.dart' as http;

typedef JsonMap = Map<String, dynamic>;

class ApiClient {
  ApiClient({
    this.baseUrl = 'http://127.0.0.1:8000',
    this.timeout = const Duration(seconds: 10),
  });

  final String baseUrl;
  final Duration timeout;

  Future<JsonMap> getJson(String path) async {
    final uri = Uri.parse('$baseUrl$path');
    final response = await http.get(uri).timeout(timeout);
    return _decodeResponse(response);
  }

  Future<JsonMap> postJson(String path, JsonMap body) async {
    final uri = Uri.parse('$baseUrl$path');
    final response = await http
        .post(
          uri,
          headers: {'Content-Type': 'application/json'},
          body: jsonEncode(body),
        )
        .timeout(timeout);
    return _decodeResponse(response);
  }

  JsonMap _decodeResponse(http.Response response) {
    final decoded = response.body.isEmpty
        ? <String, dynamic>{}
        : jsonDecode(response.body) as JsonMap;

    if (response.statusCode < 200 || response.statusCode >= 300) {
      throw Exception('HTTP ${response.statusCode}: $decoded');
    }
    return decoded;
  }
}