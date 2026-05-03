import 'package:boilerplate_mobile/features/example/models/enums/example_todo_state_enum.dart';
import 'package:boilerplate_mobile/features/example/models/example_todo_model.dart';

/// Todo service abstraction implemented by remote service.
///
/// Separates API operation definitions from transport/data implementation.
abstract class ExampleTodosServices {
  Future<ExampleTodoModel?> post({
    required dynamic params,
    required Function(String message) onError,
  }) async {
    throw UnimplementedError();
  }

  Future<ExampleTodoModel?> update({
    required ExampleTodoStateEnum status,
    required String id,
    required Function(String message) onError,
  }) async {
    throw UnimplementedError();
  }

  Future<List<ExampleTodoModel>> fetch({required dynamic params}) async {
    throw UnimplementedError();
  }

  Future<ExampleTodoModel?> delete({
    required String id,
    required Function(String message) onError,
  }) async {
    throw UnimplementedError();
  }
}
