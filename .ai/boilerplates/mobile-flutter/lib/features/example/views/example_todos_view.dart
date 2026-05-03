import 'package:boilerplate_mobile/core/localization/enums/language_enum.dart';
import 'package:boilerplate_mobile/core/localization/utils/constant_dictionary.dart';
import 'package:boilerplate_mobile/core/localization/view-models/localization_view_model.dart';
import 'package:boilerplate_mobile/core/widgets/app-bar/custom_appbar_widget.dart';
import 'package:boilerplate_mobile/features/example/view-models/example_todos_view_model.dart';
import 'package:boilerplate_mobile/features/example/views/example_add_todos_view.dart';
import 'package:boilerplate_mobile/features/example/views/widgets/todos_item_widget.dart';
import 'package:easy_localization/easy_localization.dart';
import 'package:flutter/material.dart';
import 'package:flutter_hooks/flutter_hooks.dart';
import 'package:go_router/go_router.dart';
import 'package:provider/provider.dart';

/// Main Todos list page that displays task list and infinite scroll.
class ExampleTodosView extends HookWidget {
  const ExampleTodosView({super.key});

  static final routeName = '/example-todos-view';

  @override
  Widget build(BuildContext context) {
    final scrollController = useScrollController();

    useEffect(() {
      void getData() async {
        WidgetsBinding.instance.addPostFrameCallback((_) {
          Provider.of<ExampleTodosViewModel>(
            context,
            listen: false,
          ).getListTodos();
        });
      }

      getData();

      void scrollListener() {
        if (scrollController.position.pixels ==
                scrollController.position.maxScrollExtent &&
            context.read<ExampleTodosViewModel>().isLastListTodos == false) {
          context.read<ExampleTodosViewModel>().getMoreListTodos();
        }
      }

      scrollController.addListener(scrollListener);

      return () {
        scrollController.removeListener(scrollListener);
      };
    }, [scrollController]);

    return Scaffold(
      appBar: CustomAppBarWidget(
        title: Text(ConstantDictionary().appbarTitle),
        actions: [
          IconButton(
            onPressed: () async {
              await context.read<LocalizationViewModel>().saveLocale(
                context.locale == const Locale('id')
                    ? LanguageEnum.english
                    : LanguageEnum.indonesia,
                context,
              );
            },
            icon: const Icon(Icons.language),
          ),
        ],
      ),
      body: Consumer<ExampleTodosViewModel>(
        builder: (context, todos, _) {
          if (todos.loadingGetListTodos) {
            return const Center(child: CircularProgressIndicator());
          } else if (todos.messageError.isNotEmpty) {
            return Center(child: Text(todos.messageError));
          } else {
            if (todos.listTodos.isEmpty) {
              return Center(child: Text(ConstantDictionary().noData));
            } else {
              return RefreshIndicator(
                onRefresh: () async {
                  todos.getListTodos();
                },
                child: ListView.separated(
                  controller: scrollController,
                  padding: EdgeInsets.symmetric(horizontal: 16),
                  itemCount: todos.isLastListTodos
                      ? todos.listTodos.length
                      : todos.listTodos.length + 1,
                  separatorBuilder: (context, index) {
                    return SizedBox(height: 12);
                  },
                  itemBuilder: (context, index) {
                    if (index < todos.listTodos.length) {
                      var data = todos.listTodos[index];
                      return TodosItemWidget(data: data);
                    } else {
                      return const Padding(
                        padding: EdgeInsets.symmetric(horizontal: 16),
                        child: Center(child: CircularProgressIndicator()),
                      );
                    }
                  },
                ),
              );
            }
          }
        },
      ),
      floatingActionButton: FloatingActionButton(
        onPressed: () {
          context.pushNamed(ExampleTAddTodosView.routeName);
        },
        child: const Icon(Icons.add),
      ),
    );
  }
}
