import 'package:boilerplate_mobile/features/example/models/enums/example_todo_state_enum.dart';

/// Data model for Todo example entity.
///
/// Stores task information, completion status, and user id.
class ExampleTodoModel {
  final int? id;
  final String? todo;
  final ExampleTodoStateEnum? completed;
  final int? userId;
  ExampleTodoModel({this.id, this.todo, this.completed, this.userId});

  Map<String, dynamic> toJson({bool statusComplete = false}) {
    return <String, dynamic>{
      'todo': todo,
      'completed': statusComplete,
      'userId': userId,
    };
  }

  factory ExampleTodoModel.fromJson(Map<String, dynamic> json) {
    return ExampleTodoModel(
      id: json['id'] != null ? json['id'] as int : null,
      todo: json['todo'] != null ? json['todo'] as String : null,
      completed: json['completed'] != null
          ? ExampleTodoStateEnum.values.firstWhere(
              (e) => e.name == json['completed'],
              orElse: () => ExampleTodoStateEnum.pending,
            )
          : null,
      userId: json['userId'] != null ? json['userId'] as int : null,
    );
  }
}
