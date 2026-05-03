import 'package:flutter/material.dart';

mixin ExampleMixinTodosPaginationViewModel on ChangeNotifier {
  int limit = 30;
  int skip = 0;

  void resetPagination() {
    skip = 0;
    notifyListeners();
  }
}
