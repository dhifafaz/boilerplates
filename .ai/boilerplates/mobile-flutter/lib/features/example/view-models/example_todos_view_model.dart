import 'package:boilerplate_mobile/features/example/models/example_todo_model.dart';
import 'package:boilerplate_mobile/features/example/repositories/example_todos_repositories.dart';
import 'package:boilerplate_mobile/features/example/view-models/mixin/example_mixin_todos_pagination_view_model.dart';
import 'package:flutter/material.dart';

/// ViewModel for Todos page.
///
/// Manages todos list state, loading state, and CRUD operations on
/// Todo repository.
class ExampleTodosViewModel extends ChangeNotifier
    with ExampleMixinTodosPaginationViewModel {
  final ExampleTodosRepositories _todosRepository;

  ExampleTodosViewModel({required ExampleTodosRepositories todosRepository})
    : _todosRepository = todosRepository;

  List<ExampleTodoModel> listTodos = [];
  bool loadingGetListTodos = false;
  bool isLastListTodos = false;
  String messageError = '';

  bool loadingAddTodos = false;
  bool loadingUpdateTodos = false;
  bool loadingDeleteTodos = false;

  Future<void> getListTodos() async {
    loadingGetListTodos = true;
    isLastListTodos = false;
    resetPagination();
    notifyListeners();
    var result = await _todosRepository.getListTodos(limit: limit, skip: skip);
    listTodos = result;
    loadingGetListTodos = false;
    notifyListeners();
    return;
  }

  Future<void> getMoreListTodos() async {
    var result = await _todosRepository.getListTodos(
      limit: limit,
      skip: listTodos.length,
    );
    if (result.length < limit) {
      isLastListTodos = true;
    }
    listTodos.addAll(result);
    notifyListeners();
  }

  Future<void> addTodos({
    required ExampleTodoModel todos,
    required Function() onSuccess,
    required Function(String message) onError,
  }) async {
    loadingAddTodos = true;
    notifyListeners();
    var result = await _todosRepository.addTodos(data: todos, onError: onError);
    if (result != null) {
      var listData = [todos] + listTodos;
      listTodos = listData;
      onSuccess.call();
    }
    loadingAddTodos = false;
    notifyListeners();
  }

  Future<void> updateTodos({
    required ExampleTodoModel todos,
    required Function() onSuccess,
    required Function(String message) onError,
  }) async {
    loadingUpdateTodos = true;
    notifyListeners();
    var result = await _todosRepository.updateTodos(
      data: todos,
      onError: (message) {
        var index = listTodos.indexWhere((element) => element.id == todos.id);
        listTodos[index] = todos;
        onError.call(message);
      },
    );
    if (result != null) {
      var index = listTodos.indexWhere((element) => element.id == todos.id);
      listTodos[index] = todos;
      onSuccess.call();
    }
    loadingUpdateTodos = false;
    notifyListeners();
    return;
  }

  Future<void> deleteTodos({
    required ExampleTodoModel todos,
    required Function() onSuccess,
    required Function(String message) onError,
  }) async {
    loadingDeleteTodos = true;
    notifyListeners();
    var result = await _todosRepository.deleteTodos(
      data: todos,
      onError: (message) {
        listTodos.removeWhere((element) => element.id == todos.id);
        onError.call(message);
      },
    );
    if (result != null) {
      listTodos.removeWhere((element) => element.id == todos.id);
      onSuccess.call();
    }
    loadingDeleteTodos = false;
    notifyListeners();
    return;
  }
}
