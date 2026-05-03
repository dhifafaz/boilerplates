/// Representation of user session stored locally.
///
/// This model stores access token, refresh token, token type, and session
/// expiration time for authentication validation.
class SessionModel {
  final DateTime expire;
  final String token;
  final String? refreshToken;
  final String tokenType;

  SessionModel({
    required this.expire,
    required this.token,
    this.refreshToken,
    this.tokenType = 'cookie',
  });

  factory SessionModel.fromJson(Map<String, dynamic> json) {
    return SessionModel(
      expire: DateTime.parse(json['expire']),
      token: json['token'],
      refreshToken: json['refreshToken'],
      tokenType: json['tokenType'] ?? 'cookie',
    );
  }

  Map<String, dynamic> toJson() {
    return {
      'expire': expire.toIso8601String(),
      'token': token,
      'refreshToken': refreshToken,
      'tokenType': tokenType,
    };
  }
}
