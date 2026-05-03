import 'package:boilerplate_mobile/core/api-client/api_client.dart';
import 'package:boilerplate_mobile/features/example/repositories/example_todos_repositories.dart';
import 'package:boilerplate_mobile/features/example/services/remote/example_remote_todos_service.dart';
import 'package:boilerplate_mobile/features/example/view-models/example_todos_view_model.dart';
import 'package:boilerplate_mobile/features/example/views/example_add_todos_view.dart';
import 'package:boilerplate_mobile/features/example/views/example_todos_view.dart';

import 'package:go_router/go_router.dart';
import 'package:provider/provider.dart';

/// List of routes specific to Todos feature.
///
/// Builds GoRouter routes and prepares `ChangeNotifierProvider`
/// for `ExampleTodosViewModel` dependencies.
class TodosRoutes {
  static List<GoRoute> getRoutes() {
    return [
      GoRoute(
        path: ExampleTodosView.routeName,
        name: ExampleTodosView.routeName,
        builder: (context, state) {
          return ChangeNotifierProvider(
            create: (context) => ExampleTodosViewModel(
              todosRepository: ExampleTodosRepositories(
                remoteTodosService: ExampleRemoteTodosService(
                  apiClient: context.read<ApiClient>(),
                ),
              ),
            ),
            builder: (context, _) {
              return ExampleTodosView();
            },
          );
        },
      ),
      GoRoute(
        path: ExampleTAddTodosView.routeName,
        name: ExampleTAddTodosView.routeName,
        builder: (context, state) {
          return ChangeNotifierProvider(
            create: (context) => ExampleTodosViewModel(
              todosRepository: ExampleTodosRepositories(
                remoteTodosService: ExampleRemoteTodosService(
                  apiClient: context.read<ApiClient>(),
                ),
              ),
            ),
            builder: (context, _) {
              return ExampleTAddTodosView();
            },
          );
        },
      ),
    ];
  }
}
