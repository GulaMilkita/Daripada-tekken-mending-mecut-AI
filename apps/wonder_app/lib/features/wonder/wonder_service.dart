import '../../core/network/api_client.dart';

typedef JsonMap = Map<String, dynamic>;

class WonderService {
  WonderService({ApiClient? client}) : _client = client ?? ApiClient();

  final ApiClient _client;

  Future<JsonMap> fetchHealth() {
    return _client.getJson('/health');
  }

  Future<JsonMap> sendPrompt(String message) {
    return _client.postJson('/wonder', {'message': message});
  }
}