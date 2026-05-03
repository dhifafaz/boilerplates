import 'package:boilerplate_mobile/core/localization/utils/constant_dictionary.dart';
import 'package:boilerplate_mobile/features/example/models/enums/example_todo_state_enum.dart';
import 'package:boilerplate_mobile/features/example/models/example_todo_model.dart';
import 'package:boilerplate_mobile/features/example/view-models/example_todos_view_model.dart';
import 'package:flutter/material.dart';
import 'package:flutter_hooks/flutter_hooks.dart';
import 'package:provider/provider.dart';

/// Todo item display widget with `Complete` and `Delete` action menu.
class TodosItemWidget extends HookWidget {
  const TodosItemWidget({super.key, required this.data});

  final ExampleTodoModel data;

  @override
  Widget build(BuildContext context) {
    final isLoading = useState(false);

    return Consumer<ExampleTodosViewModel>(
      builder: (context, todosItem, _) {
        return ListTile(
          dense: true,
          contentPadding: EdgeInsets.only(left: 16),
          title: Text('${data.todo}'),
          trailing: isLoading.value
              ? const Padding(
                  padding: EdgeInsets.only(right: 16),
                  child: SizedBox(
                    width: 15,
                    height: 15,
                    child: CircularProgressIndicator(),
                  ),
                )
              : PopupMenuButton(
                  itemBuilder: (context) {
                    return [
                      if (data.completed == false)
                        PopupMenuItem(
                          child: Text(ConstantDictionary().finish),
                          onTap: () {
                            isLoading.value = true;
                            todosItem.updateTodos(
                              todos: ExampleTodoModel(
                                id: data.id,
                                completed:
                                    data.completed ==
                                        ExampleTodoStateEnum.completed
                                    ? ExampleTodoStateEnum.pending
                                    : ExampleTodoStateEnum.completed,
                                todo: data.todo,
                                userId: data.userId,
                              ),
                              onSuccess: () {
                                isLoading.value = false;
                              },
                              onError: (message) {
                                isLoading.value = false;
                              },
                            );
                          },
                        ),
                      PopupMenuItem(
                        child: Text(ConstantDictionary().delete),
                        onTap: () {
                          isLoading.value = true;
                          todosItem.deleteTodos(
                            todos: ExampleTodoModel(
                              id: data.id,
                              completed: ExampleTodoStateEnum.completed,
                              todo: data.todo,
                              userId: data.userId,
                            ),
                            onSuccess: () {
                              isLoading.value = false;
                            },
                            onError: (message) {
                              isLoading.value = false;
                            },
                          );
                        },
                      ),
                    ];
                  },
                ),
          subtitle: Text(
            '${ConstantDictionary().status} : ${data.completed == ExampleTodoStateEnum.completed ? ConstantDictionary().finish : ConstantDictionary().unfinished}',
          ),
        );
      },
    );
  }
}
