enum ExampleTodoStateEnum {
  all,
  pending,
  completed;

  String get title {
    switch (this) {
      case ExampleTodoStateEnum.all:
        return 'All';
      case ExampleTodoStateEnum.pending:
        return 'Pending';
      case ExampleTodoStateEnum.completed:
        return 'Completed';
    }
  }
}
