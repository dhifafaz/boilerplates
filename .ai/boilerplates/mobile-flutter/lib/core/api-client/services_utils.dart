/// Cleans API request body from null values, empty strings, and empty lists.
Map<String, dynamic> getBodyAPI(Map<String, dynamic> body) {
  final cleaned = <String, dynamic>{};
  body.forEach((key, value) {
    if (value != null) {
      if (value is String && value.trim().isEmpty) {
        // skip empty string
      } else if (value is List && value.isEmpty) {
        // skip empty list
      } else {
        cleaned[key] = value;
      }
    }
  });
  return cleaned;
}

/// Converts map to simple query string, for example `limit=10&skip=20`.
String getParamsFromBody(Map<String, dynamic> body) {
  String params = '';
  for (var i = 0; i < body.keys.length; i++) {
    if (List.from(body.values)[i] != null && List.from(body.values)[i] != '') {
      params +=
          '${i == 0 ? '' : '&'}${List.from(body.keys)[i]}=${List.from(body.values)[i]}';
    }
  }
  return params;
}
