import 'package:boilerplate_mobile/features/example/models/enums/example_todo_state_enum.dart';
import 'package:boilerplate_mobile/features/example/models/example_todo_model.dart';
import 'package:boilerplate_mobile/features/example/services/example_todos_services.dart';

/// Todo repository that acts as a layer between ViewModel and remote service.
class ExampleTodosRepositories {
  final ExampleTodosServices _remoteTodosService;

  ExampleTodosRepositories({required ExampleTodosServices remoteTodosService})
    : _remoteTodosService = remoteTodosService;

  Future<List<ExampleTodoModel>> getListTodos({
    required int limit,
    required int skip,
  }) async {
    var params = {'limit': limit, 'skip': skip};
    return await _remoteTodosService.fetch(params: params);
  }

  Future<ExampleTodoModel?> addTodos({
    required ExampleTodoModel data,
    required Function(String message) onError,
  }) async {
    var params = data.toJson();
    return await _remoteTodosService.post(
      params: params,
      onError: (message) {
        onError(message);
      },
    );
  }

  Future<ExampleTodoModel?> updateTodos({
    required ExampleTodoModel data,
    required Function(String message) onError,
  }) async {
    return await _remoteTodosService.update(
      status: data.completed ?? ExampleTodoStateEnum.pending,
      id: (data.id ?? 0).toString(),
      onError: (message) {
        onError(message);
      },
    );
  }

  Future<ExampleTodoModel?> deleteTodos({
    required ExampleTodoModel data,
    required Function(String message) onError,
  }) async {
    return await _remoteTodosService.delete(
      id: (data.id ?? 0).toString(),
      onError: (message) {
        onError(message);
      },
    );
  }
}
