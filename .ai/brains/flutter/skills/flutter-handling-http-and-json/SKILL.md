---
name: flutter-data-integration
description: Mandatory guide for API integration, JSON parsing, and data mapping. Use this skill WHENEVER you create a Model, fetch data from an API, write a Service class, handle multipart uploads, or implement a Repository. You MUST consult this skill to ensure strict null-safety, avoid forbidden code-generation, utilize all ApiClient capabilities, and use compute() for large payloads.
---

# Data Integration & Services

This skill ensures that our application communicates safely with external APIs. We enforce strict manual parsing, robust null-safety, and the exclusive use of our custom `ApiClient` to prevent runtime crashes and ensure consistent authentication headers.

## Contents
- [The Core Integration Philosophy](#the-core-integration-philosophy)
- [Layer Responsibilities](#layer-responsibilities)
- [Integration Implementation Workflow](#integration-implementation-workflow)
- [Examples](#examples)

## The Core Integration Philosophy
Understanding **why** we do data integration this way is critical:
- **No Code Generation:** We DO NOT use packages like `freezed` or `json_serializable`. **Why?** Writing `fromJson` manually gives us 100% control over edge cases and keeps the build clean.
- **Strict Null-Safety (Defensive Programming):** NEVER trust the API response. ALWAYS use fallback values (`??`) during parsing.
- **Centralized ApiClient Only:** All requests MUST go through `ApiClient`. **Why?** It automatically handles Bearer tokens, cookies, and Session management.
- **Strongly Typed Services:** Services must parse JSON and return strictly typed Models. This allows Repositories to focus purely on orchestration logic (e.g., Local vs Remote).
- **Prevent UI Jank:** Massive JSON payloads must be parsed in a background isolate using `compute()`.

## Layer Responsibilities
- **Models:** Pure immutable data structures with manual `fromJson` and `toJson`.
- **Services (The Parsers):** Use `ApiClient` to fetch data and parse it into Models. Returns `Future<Model>` or `Future<List<Model>>`.
- **Repositories (The Orchestrators):** Manage data flow, handle caching logic, and high-level error routing.

## Integration Implementation Workflow

- [ ] **Step 1: Create the Model.** Define properties and write the manual `fromJson` with `??` fallbacks.
- [ ] **Step 2: Define Service Contract.** Create an `abstract class` for the feature's service.
- [ ] **Step 3: Implement Service with ApiClient.** Choose the appropriate method: `getResponse`, `postResponse`, `putResponse`, `deleteResponse`, `postSingleMultipart`, or `postMultipart`.
- [ ] **Step 4: Background Parsing (If Needed).** If expecting >1000 items, create a top-level parsing function and use `compute()`.
- [ ] **Step 5: Build Repository.** Inject the Services and orchestrate the data flow.

## Examples

### 1. Utilizing the Full ApiClient Suite
Your service implementation must use the specific `ApiClient` method that matches the required HTTP verb.

```dart
// lib/features/example/services/remote_example_services.dart
import 'dart:convert';
import 'dart:io';
import 'package:core/api-client/api_client.dart';

class RemoteExampleServices extends ExampleServices {
  final ApiClient _apiClient;
  RemoteExampleServices({required ApiClient apiClient}) : _apiClient = apiClient;

  // 1. GET: Fetching data
  @override
  Future<List<ExampleModel>> fetchItems() async {
    final response = await _apiClient.getResponse('/items');
    if (response.statusCode == HttpStatus.ok) {
      final decoded = jsonDecode(response.body);
      final List<dynamic> list = decoded['data'] ?? [];
      return list.map((e) => ExampleModel.fromJson(e)).toList();
    }
    throw Exception('Failed to fetch items');
  }

  // 2. POST: Creating data
  @override
  Future<ExampleModel> createItem(Map<String, dynamic> data) async {
    final response = await _apiClient.postResponse('/items', body: jsonEncode(data));
    if (response.statusCode <= HttpStatus.accepted) {
      return ExampleModel.fromJson(jsonDecode(response.body));
    }
    throw Exception('Failed to create item');
  }

  // 3. PUT: Updating data
  @override
  Future<ExampleModel> updateItem(String id, Map<String, dynamic> data) async {
    final response = await _apiClient.putResponse('/items/$id', body: jsonEncode(data));
    if (response.statusCode <= HttpStatus.accepted) {
      return ExampleModel.fromJson(jsonDecode(response.body));
    }
    throw Exception('Failed to update item');
  }

  // 4. DELETE: Removing data
  @override
  Future<void> deleteItem(String id) async {
    final response = await _apiClient.deleteResponse('/items/$id');
    if (response.statusCode > HttpStatus.accepted) throw Exception('Delete failed');
  }

  // 5. POST MULTIPART (FILE): Uploading a physical file
  @override
  Future<void> uploadAvatar(File imageFile) async {
    final response = await _apiClient.postSingleMultipart(
      '/user/avatar',
      fileFieldName: 'avatar',
      file: imageFile,
      fields: {'type': 'profile_picture'},
    );
    if (response.statusCode > HttpStatus.accepted) throw Exception('Upload failed');
  }

  // 6. POST MULTIPART (BYTES): Uploading binary data
  @override
  Future<void> uploadDocument(String name, List<int> bytes) async {
    final response = await _apiClient.postMultipart(
      '/user/document',
      fileFieldName: 'doc',
      fileBytes: bytes,
      fileName: name,
      fileType: 'application/pdf',
    );
    if (response.statusCode > HttpStatus.accepted) throw Exception('Byte upload failed');
  }
}
```

### 2. Clean Repository Implementation
Since the service handles parsing, the repository remains focused on business logic.

```dart
// lib/features/example/repositories/example_repositories.dart
class ExampleRepositories {
  final ExampleServices _remote;
  ExampleRepositories({required ExampleServices remote}) : _remote = remote;

  Future<List<ExampleModel>> getItems() async {
    try {
      return await _remote.fetchItems();
    } catch (e) {
      return []; // Safe fallback
    }
  }
}
```

### 3. Background Parsing with `compute()` (For Massive Payloads)
When dealing with massive JSON arrays, move the parsing to a background isolate. The parsing function MUST be top-level (outside any class).

```dart
import 'dart:convert';
import 'dart:io';
import 'package:flutter/foundation.dart'; // Required for compute()
import 'package:core/api-client/api_client.dart';

// 1. TOP-LEVEL FUNCTION (Critical: Cannot be a class method)
List<HeavyModel> _parseMassiveDataInBackground(String responseBody) {
  final decoded = jsonDecode(responseBody);
  final List<dynamic> list = decoded['data'] ?? [];
  return list.map((e) => HeavyModel.fromJson(e as Map<String, dynamic>)).toList();
}

class RemoteHeavyDataServices extends HeavyDataServices {
  final ApiClient _apiClient;
  RemoteHeavyDataServices({required ApiClient apiClient}) : _apiClient = apiClient;

  @override
  Future<List<HeavyModel>> fetchMassiveData() async {
    final response = await _apiClient.getResponse('/massive-endpoint');
    
    if (response.statusCode == HttpStatus.ok) {
      // 2. USE COMPUTE to prevent UI Jank
      return await compute(_parseMassiveDataInBackground, response.body);
    }
    throw Exception('Failed to fetch massive data');
  }
}
```