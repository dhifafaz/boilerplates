import 'dart:convert';

import 'package:boilerplate_mobile/core/api-client/session/constants.dart';
import 'package:boilerplate_mobile/core/api-client/session/models/session_model.dart';
import 'package:shared_preferences/shared_preferences.dart';

/// Static helper for storing and retrieving user session data from
/// `SharedPreferences`.
class SessionUtils {
  /// Get user session from local storage.
  static Future<SessionModel?> getUserSession() async {
    final prefs = await SharedPreferences.getInstance();
    var session = prefs.getString(sessionToken);
    if (session == null) {
      return null;
    } else {
      return jsonDecode(session);
    }
  }

  /// Save user session to local storage.
  static Future<bool> saveUserSession(SessionModel userSession) async {
    try {
      final prefs = await SharedPreferences.getInstance();
      var session = userSession.toJson();
      var sessionJson = jsonEncode(session);
      return prefs.setString(sessionToken, sessionJson);
    } catch (e) {
      return false;
    }
  }

  /// Delete user session from local storage.
  static Future<bool> deleteUserSession() async {
    final prefs = await SharedPreferences.getInstance();
    return prefs.remove(sessionToken);
  }

  /// Check if user session has expired.
  ///
  /// If session data doesn't exist or there's an error when reading, then it's considered
  /// that the session has expired.
  static Future<bool> checkSessionExpired() async {
    try {
      SessionModel? data = await getUserSession();

      if (data != null) {
        var result = DateTime.now().isAfter(data.expire);
        return result;
      } else {
        return true;
      }
    } catch (e) {
      return true;
    }
  }
}
