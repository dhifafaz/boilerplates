import 'package:boilerplate_mobile/core/localization/utils/constant_dictionary.dart';
import 'package:boilerplate_mobile/core/widgets/input/text-input/custom_text_input_widget.dart';
import 'package:boilerplate_mobile/features/example/models/example_todo_model.dart';
import 'package:boilerplate_mobile/features/example/view-models/example_todos_view_model.dart';
import 'package:flutter/material.dart';
import 'package:flutter_hooks/flutter_hooks.dart';
import 'package:go_router/go_router.dart';
import 'package:provider/provider.dart';

/// Form page for adding new Todo.
///
/// Uses hook controller to manage text input and call
/// ViewModel when `Add` button is pressed.
class ExampleTAddTodosView extends HookWidget {
  const ExampleTAddTodosView({super.key});

  static final routeName = '/example-add-todos-view';

  @override
  Widget build(BuildContext context) {
    final textController = useTextEditingController();

    return Stack(
      children: [
        Scaffold(
          appBar: AppBar(title: Text(ConstantDictionary().formTitleAddTodos)),
          body: Padding(
            padding: const EdgeInsets.all(16.0),
            child: Column(
              children: [
                CustomTextInputWidget(
                  controller: textController,
                  hintText: ConstantDictionary().formHintTextActivityInput,
                ),
                const SizedBox(height: 16),
                FilledButton(
                  onPressed: () {
                    if (textController.text.trim().isEmpty) {
                      ScaffoldMessenger.of(context).showSnackBar(
                        SnackBar(
                          content: Text(
                            ConstantDictionary().formValidationMinimumCharacter,
                          ),
                        ),
                      );
                    } else {
                      Provider.of<ExampleTodosViewModel>(
                        context,
                        listen: false,
                      ).addTodos(
                        todos: ExampleTodoModel(
                          id: DateTime.now().millisecondsSinceEpoch,
                          todo: textController.text.trim(),
                          userId: 111,
                        ),
                        onSuccess: () {
                          context.pop(context);
                        },
                        onError: (message) {
                          ScaffoldMessenger.of(
                            context,
                          ).showSnackBar(SnackBar(content: Text(message)));
                        },
                      );
                    }
                  },
                  child: Text(ConstantDictionary().formButtonTextAdd),
                ),
              ],
            ),
          ),
        ),
        if (context.watch<ExampleTodosViewModel>().loadingAddTodos)
          Positioned.fill(
            child: Container(
              color: Theme.of(
                context,
              ).colorScheme.outline.withValues(alpha: .2),
              child: const Center(child: CircularProgressIndicator()),
            ),
          ),
      ],
    );
  }
}
