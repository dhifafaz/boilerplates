import 'dart:convert';
import 'dart:io';

import 'package:boilerplate_mobile/core/api-client/api_client.dart';
import 'package:boilerplate_mobile/core/api-client/services_utils.dart';
import 'package:boilerplate_mobile/features/example/models/enums/example_todo_state_enum.dart';
import 'package:boilerplate_mobile/features/example/models/example_todo_model.dart';
import 'package:boilerplate_mobile/features/example/services/example_todos_services.dart';

/// Remote service implementation for Todo example.
///
/// Performs HTTP requests to `/todos` endpoint for fetch, add, update, and
/// delete Todo data.
class ExampleRemoteTodosService extends ExampleTodosServices {
  final ApiClient _apiClient;

  ExampleRemoteTodosService({required ApiClient apiClient})
    : _apiClient = apiClient;
  @override
  Future<List<ExampleTodoModel>> fetch({required dynamic params}) async {
    try {
      var paramsUrl = params as Map<String, dynamic>;
      var response = await _apiClient.getResponse(
        '/todos?${getParamsFromBody(paramsUrl)}',
      );
      if (response.statusCode == HttpStatus.ok) {
        var result = jsonDecode(response.body);
        List list = result['todos'];
        return list.map((e) => ExampleTodoModel.fromJson(e)).toList();
      } else {
        return [];
      }
    } catch (e) {
      return [];
    }
  }

  @override
  Future<ExampleTodoModel?> post({
    required dynamic params,
    required Function(String message) onError,
  }) async {
    try {
      var paramsBody = params as Map<String, dynamic>;
      var response = await _apiClient.postResponse(
        '/todos/add',
        body: jsonEncode(paramsBody),
      );
      if (response.statusCode <= HttpStatus.accepted) {
        var result = jsonDecode(response.body);
        return ExampleTodoModel.fromJson(result);
      } else {
        onError.call('Gagal menambahkan data');
        return null;
      }
    } catch (e) {
      onError.call('Terjadi Kesalahan');
      return null;
    }
  }

  @override
  Future<ExampleTodoModel?> update({
    required ExampleTodoStateEnum status,
    required String id,
    required Function(String message) onError,
  }) async {
    try {
      var response = await _apiClient.putResponse(
        '/todos/$id',
        body: jsonEncode({'completed': status}),
      );
      if (response.statusCode <= HttpStatus.accepted) {
        var result = jsonDecode(response.body);
        return ExampleTodoModel.fromJson(result);
      } else {
        onError.call('Gagal Mengupdate Data');
        return null;
      }
    } catch (e) {
      onError.call('Terjadi Kesalahan');
      return null;
    }
  }

  @override
  Future<ExampleTodoModel?> delete({
    required String id,
    required Function(String message) onError,
  }) async {
    try {
      var response = await _apiClient.deleteResponse('/todos/$id');
      if (response.statusCode <= HttpStatus.accepted) {
        var result = jsonDecode(response.body);
        return ExampleTodoModel.fromJson(result);
      } else {
        onError.call('Gagal Menghapus Data');
        return null;
      }
    } catch (e) {
      onError.call('Terjadi Kesalahan');
      return null;
    }
  }
}
