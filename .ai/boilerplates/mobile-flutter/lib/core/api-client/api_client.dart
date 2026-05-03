import 'dart:async';
import 'dart:convert';
import 'dart:io';

import 'package:boilerplate_mobile/core/api-client/session/utils/session_utils.dart';
import 'package:http/http.dart' as http;
import 'package:http_parser/http_parser.dart' as http_parser;
import 'package:mime/mime.dart';

/// Main HTTP client that adds authentication headers and content type
/// before requests are sent to the server.
///
/// This implementation uses `http.BaseClient` so it can be used throughout
/// API services as request middleware.
class ApiClient extends http.BaseClient {
  final String _baseUrl;
  ApiClient({required String baseUrl}) : _baseUrl = baseUrl;

  final Map<String, String> _headers = {};

  @override
  Future<http.StreamedResponse> send(http.BaseRequest request) async {
    String? accessToken;
    String? refreshToken;
    String? tokenType;

    var session = await SessionUtils.getUserSession();
    if (session != null) {
      accessToken = session.token;
      refreshToken = session.refreshToken;
      tokenType = session.tokenType;
    }

    if (accessToken != null && accessToken.isNotEmpty) {
      if (tokenType == 'bearer') {
        request.headers['Authorization'] = 'Bearer $accessToken';
      } else {
        String cookieString = 'token=$accessToken';
        if (refreshToken != null && refreshToken.isNotEmpty) {
          cookieString += '; refresh_token=$refreshToken';
        }
        request.headers['Cookie'] = cookieString;
      }
    }

    if (request is http.Request && request.method != 'GET') {
      if (request.method == 'DELETE' && request.body.isEmpty) {
        // Do not add Content-Type for empty DELETE requests
      } else {
        request.headers['Content-Type'] = 'application/json';
      }
    }

    request.headers.addAll(_headers);

    return request.send();
  }

  Future<http.Response> getResponse(
    String endpoint, {
    Map<String, String>? headers,
    Object? body,
    Encoding? encoding,
    String? baseUrl,
  }) async {
    if (headers != null) {
      _headers.addAll(headers);
    }
    return super.get(
      Uri.parse((baseUrl ?? _baseUrl) + endpoint),
      headers: headers,
    );
    // .timeout(const Duration(seconds: 30));
  }

  Future<http.Response> postResponse(
    String endpoint, {
    Map<String, String>? headers,
    Object? body,
    Encoding? encoding,
    String? baseUrl,
  }) async {
    if (headers != null) {
      _headers.addAll(headers);
    }
    return super.post(
      Uri.parse((baseUrl ?? _baseUrl) + endpoint),
      headers: headers,
      body: body,
      encoding: encoding,
    );
    // .timeout(const Duration(seconds: 15));
  }

  Future<http.StreamedResponse> postSingleMultipart(
    String endpoint, {
    Map<String, String>? headers,
    required String fileFieldName,
    required File file, // Accept a single File object
    Map<String, String>? fields,
    String? baseUrl,
  }) async {
    final uri = Uri.parse((baseUrl ?? _baseUrl) + endpoint);
    final request = http.MultipartRequest('POST', uri);

    if (headers != null) {
      request.headers.addAll(headers);
    }
    if (fields != null) {
      request.fields.addAll(fields);
    }

    // Handle a single file
    if (await file.exists()) {
      final fileName = file.path.split('/').last;
      final mimeType = lookupMimeType(file.path) ?? 'application/octet-stream';

      request.files.add(
        await http.MultipartFile.fromPath(
          fileFieldName,
          file.path,
          filename: fileName,
          contentType: http_parser.MediaType.parse(mimeType),
        ),
      );
    } else {
      // Optionally throw an error or handle the case where the file doesn't exist
      throw FileSystemException('File not found', file.path);
    }

    return send(request);
  }

  Future<http.StreamedResponse> postMultipart(
    String endpoint, {
    Map<String, String>? headers,
    required String fileFieldName,
    required List<int> fileBytes,

    /// Delete request to the endpoint.
    ///
    /// [endpoint] is the endpoint of the request.
    ///
    /// [headers] is the headers of the request.
    ///
    /// [body] is the body of the request.
    ///
    /// [encoding] is the encoding of the request.
    ///
    /// Returns the response of the request.
    required String fileName,
    String? fileType,
    Map<String, String>? fields,
    String? baseUrl,
  }) async {
    final uri = Uri.parse((baseUrl ?? _baseUrl) + endpoint);

    final request = http.MultipartRequest('POST', uri);

    if (headers != null) {
      request.headers.addAll(headers);
    }
    if (fields != null) {
      request.fields.addAll(fields);
    }
    request.files.add(
      http.MultipartFile.fromBytes(
        fileFieldName,
        fileBytes,
        filename: fileName,
        contentType: http_parser.MediaType.parse(
          fileType ?? 'application/octet-stream',
        ),
      ),
    );

    return send(request);
  }

  Future<http.Response> putResponse(
    String endpoint, {
    Map<String, String>? headers,
    Object? body,
    Encoding? encoding,
    String? baseUrl,
  }) async {
    if (headers != null) {
      _headers.addAll(headers);
    }
    return super.put(
      Uri.parse((baseUrl ?? _baseUrl) + endpoint),
      headers: headers,
      body: body,
      encoding: encoding,
    );
    // .timeout(const Duration(seconds: 15));
    /*************  ✨ Windsurf Command ⭐  *************/
    /*******  df135e05-3122-4382-95a9-1dc3b800b556  *******/
  }

  Future<http.Response> deleteResponse(
    String endpoint, {
    Map<String, String>? headers,
    Object? body,
    Encoding? encoding,
    String? baseUrl,
  }) async {
    if (headers != null) {
      _headers.addAll(headers);
    }
    return super.delete(
      Uri.parse((baseUrl ?? _baseUrl) + endpoint),
      headers: headers,
      body: body,
      encoding: encoding,
    );
    // .timeout(const Duration(seconds: 30)
  }
}
