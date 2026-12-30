class ChatMessage {
  final int? id;
  final String message;
  final String reply;
  final String createdAt;

  const ChatMessage({
    this.id,
    required this.message,
    required this.reply,
    required this.createdAt,
  });

  factory ChatMessage.fromJson(Map<String, dynamic> json) {
    return ChatMessage(
      id: json['id'] as int?,
      message: (json['message'] ?? '').toString(),
      reply: (json['reply'] ?? '').toString(),
      createdAt: (json['created_at'] ?? '').toString(),
    );
  }
} 